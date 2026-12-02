---
name: qingxi-skill-01
description: 提供完整的 MBTI 16 型金钱人格测试网页。当用户想测试自己的金钱人格、消费性格、储蓄倾向、财务规划风格或需要运行 36
  道金钱行为测试时使用此技能。技能会交付一个无需联网即可作答的 HTML 测试，并根据安稳与机会、分析与价值、规划与灵活、独立与关系四个维度生成 16
  种结果，同时提供账单直达按钮和本地账单二维码。
license: proprietary
metadata:
  author: qingxi-ai
  version: 1.0.2
disable-model-invocation: false
---

# MBTI Money Personality Test

## When to Use

在以下场景使用本技能：

- 用户要求进行金钱人格测试或消费性格测试。
- 用户要求测试储蓄、花钱倾向或财务规划风格。
- 用户提到 MBTI 金钱人格。
- 用户需要运行 36 道金钱行为测试。
- 用户需要获得 16 型金钱人格报告。
- 用户要求打开、预览或交付该测试网页。

## What This Skill Provides

- 完整的 36 道题和四个二元维度。
- 完整的 16 种人格结果。
- 在单页面 HTML 中完成作答、本地计分、进度保存和报告生成。
- 账单直达按钮和本地账单二维码承接。
- 不依赖后端、安装步骤或登录；二维码图片使用技能目录内的本地资源。

## Execution Workflow

1. 定位本技能根目录。
2. 检查 `assets/index.html` 是否存在。
3. 检查 `references/questions.json` 是否正好包含 36 道题。
4. 检查 `references/personalities.json` 是否正好包含 16 种人格。
5. 优先直接交付 `assets/index.html`。
6. 若任务环境支持 HTML 预览，直接打开或预览该文件。
7. 若需复制到输出目录，保持文件内容不变。
8. 不重新生成、改写或替换测试内容。
9. 不联网查询人物信息。
10. 保留账单直达按钮和本地账单二维码；不得将二维码替换回公众号入口。

## Output Requirements

面向用户交付一个可以直接打开的 `index.html`，并附一条简短使用说明。不要要求用户安装依赖、启动服务器、运行 `npm install`、注册或登录。

## Content Integrity Rules

- 题目必须来源于 `references/questions.json`。
- 结果必须来源于 `references/personalities.json`。
- 计分规则必须来源于 `references/scoring-rules.md`。
- `assets/index.html` 必须与上述内容一致并能脱离技能目录独立运行。
- 不得改变 A、B 选项的计分映射。
- 不得将本测试描述为官方 MBTI、心理诊断或投资风险测评。
- 不得删除账单直达二维码区域或修改正式账单跳转目标。

## Safety and Privacy

- 不收集用户姓名、手机号、身份证、微信号或财务账户信息。
- 不上传答题数据，不发送网络请求。
- 所有计算均在浏览器本地完成。
- `localStorage` 仅用于保存当前浏览器中的测试进度。

## Files

- `assets/index.html`：可独立运行的单页测试。
- `references/questions.json`：36 道题及逐项计分映射。
- `references/personalities.json`：16 型人格结果原始资料。
- `references/scoring-rules.md`：计分、比例、主导倾向和声明规则。
- `scripts/validate_skill.py`：仅使用 Python 标准库的完整性校验器。
