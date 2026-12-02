#!/usr/bin/env python3
"""Validate the packaged MBTI money personality skill using only stdlib."""

from __future__ import annotations

import base64
import json
import re
import struct
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
EXPECTED_CODES = {
    "SAPI", "SAPR", "SAFI", "SAFR", "SVPI", "SVPR", "SVFI", "SVFR",
    "OAPI", "OAPR", "OAFI", "OAFR", "OVPI", "OVPR", "OVFI", "OVFR",
}
DIMENSION_SCORES = {"SO": {"S", "O"}, "AV": {"A", "V"}, "PF": {"P", "F"}, "IR": {"I", "R"}}
REQUIRED_FILES = {
    "SKILL.md",
    "README.md",
    "assets/index.html",
    "references/questions.json",
    "references/personalities.json",
    "references/scoring-rules.md",
    "scripts/validate_skill.py",
}


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"Missing file: {path.relative_to(ROOT)}")
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")
    return None


def extract_embedded_json(html: str, start_marker: str, end_marker: str, errors: list[str]):
    pattern = re.escape(start_marker) + r"\s*(.*?);\s*" + re.escape(end_marker)
    match = re.search(pattern, html, re.DOTALL)
    if not match:
        errors.append(f"Cannot locate embedded data after {start_marker.strip()}")
        return None
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid embedded JSON after {start_marker.strip()}: {exc}")
        return None


def validate() -> list[str]:
    errors: list[str] = []

    for relative in sorted(REQUIRED_FILES):
        if not (ROOT / relative).is_file():
            errors.append(f"Missing required file: {relative}")

    skill_path = ROOT / "SKILL.md"
    if skill_path.is_file():
        skill = skill_path.read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\s*\n(.*?)\n---\s*\n", skill, re.DOTALL)
        if not frontmatter:
            errors.append("SKILL.md must begin with YAML Frontmatter")
        else:
            yaml_text = frontmatter.group(1)
            name_match = re.search(r"(?m)^name:\s*([^\n]+?)\s*$", yaml_text)
            description_match = re.search(r"(?m)^description:\s*(.+?)\s*$", yaml_text)
            if not name_match or name_match.group(1).strip(" '\"") != "mbti-money-personality-test":
                errors.append("SKILL.md name must be mbti-money-personality-test")
            if not description_match or not description_match.group(1).strip(" '\""):
                errors.append("SKILL.md description must be non-empty")

    questions_data = load_json(ROOT / "references/questions.json", errors)
    flat_questions = []
    if questions_data is not None:
        dimensions = questions_data.get("dimensions")
        if not isinstance(dimensions, dict) or set(dimensions) != set(DIMENSION_SCORES):
            errors.append("questions.json must contain exactly SO, AV, PF and IR dimensions")
        else:
            for dimension, allowed_scores in DIMENSION_SCORES.items():
                questions = dimensions[dimension].get("questions")
                if not isinstance(questions, list) or len(questions) != 9:
                    errors.append(f"Dimension {dimension} must contain exactly 9 questions")
                    continue
                flat_questions.extend(questions)
                for question in questions:
                    if question.get("dimension") != dimension:
                        errors.append(f"Question {question.get('id')} has wrong dimension")
                    options = question.get("options")
                    if not isinstance(options, list) or len(options) != 2:
                        errors.append(f"Question {question.get('id')} must have exactly two options")
                        continue
                    if [option.get("key") for option in options] != ["A", "B"]:
                        errors.append(f"Question {question.get('id')} options must be A then B")
                    for option in options:
                        if option.get("score") not in allowed_scores:
                            errors.append(f"Question {question.get('id')} has invalid score {option.get('score')}")
                        if not str(option.get("text", "")).strip():
                            errors.append(f"Question {question.get('id')} has an empty option")
            ids = [question.get("id") for question in flat_questions]
            if len(flat_questions) != 36 or questions_data.get("total") != 36:
                errors.append("questions.json must contain exactly 36 questions")
            if sorted(ids) != list(range(1, 37)) or len(set(ids)) != 36:
                errors.append("Question ids must be unique and complete from 1 through 36")

    personalities_data = load_json(ROOT / "references/personalities.json", errors)
    personalities = []
    if personalities_data is not None:
        personalities = personalities_data.get("personalities", [])
        if not isinstance(personalities, list) or len(personalities) != 16 or personalities_data.get("total") != 16:
            errors.append("personalities.json must contain exactly 16 personalities")
        codes = {item.get("code") for item in personalities if isinstance(item, dict)}
        if codes != EXPECTED_CODES:
            errors.append(f"Personality codes differ: missing={sorted(EXPECTED_CODES - codes)}, extra={sorted(codes - EXPECTED_CODES)}")
        for item in personalities:
            if not isinstance(item, dict):
                errors.append("Each personality must be an object")
                continue
            for field in ("name", "description", "strengths", "blindSpots", "documentAdvice"):
                if not str(item.get(field, "")).strip():
                    errors.append(f"Personality {item.get('code')} is missing {field}")
            representative = item.get("representative")
            if not isinstance(representative, dict) or not str(representative.get("name", "")).strip() or not str(representative.get("description", "")).strip():
                errors.append(f"Personality {item.get('code')} has incomplete representative data")

    html_path = ROOT / "assets/index.html"
    if html_path.is_file():
        html = html_path.read_text(encoding="utf-8")
        lower_html = html.lower()
        if "http://" in lower_html or "https://" in lower_html:
            allowed_url = "https://m.qingxiapp.com/bill"
            external_urls = set(re.findall(r"https?://[^\"'<>\\s]+", html))
            if external_urls - {allowed_url}:
                errors.append(f"index.html contains unexpected external URL(s): {sorted(external_urls - {allowed_url})}")
        for forbidden in ("fetch(", "xmlhttprequest", "websocket(", "sendbeacon("):
            if forbidden in lower_html:
                errors.append(f"index.html contains forbidden network API: {forbidden}")
        embedded_questions = extract_embedded_json(
            html, "const QUESTIONS_DATA =", "const PERSONALITIES_DATA =", errors
        )
        embedded_personalities = extract_embedded_json(
            html, "const PERSONALITIES_DATA =", "const STORAGE_KEY =", errors
        )
        if questions_data is not None and embedded_questions != questions_data:
            errors.append("Embedded questions do not exactly match references/questions.json")
        if personalities_data is not None and embedded_personalities != personalities_data:
            errors.append("Embedded personalities do not exactly match references/personalities.json")
        for code in EXPECTED_CODES:
            if code not in html:
                errors.append(f"index.html does not contain personality code {code}")
        qr_path = ROOT / "assets/bill-qr.png"
        if not qr_path.is_file():
            errors.append("Missing bill QR image: assets/bill-qr.png")
        else:
            try:
                qr_data = qr_path.read_bytes()
                if not qr_data.startswith(b"\x89PNG\r\n\x1a\n"):
                    errors.append("Bill QR image is not a valid PNG")
                elif len(qr_data) < 24:
                    errors.append("Bill QR PNG is truncated")
                else:
                    width, height = struct.unpack(">II", qr_data[16:24])
                    if width != height or width < 220:
                        errors.append(f"Bill QR dimensions are unsuitable: {width}x{height}")
            except OSError as exc:
                errors.append(f"Cannot read bill QR image: {exc}")
        required_phrases = (
            "测试结束，真正了解自己的钱才刚开始",
            "去轻息看看",
            "手机上继续",
            "微信扫码进入轻息",
            "本测试属于自研行为倾向测试",
            "不是官方 MBTI",
            "不构成心理诊断",
            "重新测试",
            "localStorage",
        )
        for phrase in required_phrases:
            if phrase not in html:
                errors.append(f"index.html is missing required content: {phrase}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Skill validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("Skill validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
