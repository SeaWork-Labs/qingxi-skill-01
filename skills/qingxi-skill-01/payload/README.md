# MBTI 16 型金钱人格测试

版本：1.0.2

这是一个可直接上传到 SkillHub 的 Agent Skill。它提供 36 道金钱行为倾向题，在一个离线 HTML 页面中完成作答、进度保存、四维计分、16 型结果解读、结果复制和重新测试。

## 文件结构

```text
SKILL.md
README.md
assets/index.html
assets/bill-qr.png
references/questions.json
references/personalities.json
references/scoring-rules.md
scripts/validate_skill.py
```

## 使用与上传

1. 将 `mbti-money-personality-test.zip` 直接上传到 SkillHub，不要再套一层文件夹重新压缩。
2. 用户运行 Skill 后，Agent 应直接打开、预览或交付 `assets/index.html`。
3. `index.html` 可脱离其他文件独立运行；双击即可开始测试。
4. 不需要安装依赖、运行服务器、连接后端、注册或登录。

## 校验

在 Skill 根目录运行：

```bash
python3 scripts/validate_skill.py
```

成功时输出 `Skill validation passed.`。

## 数据来源与隐私

题目、计分映射、人格名称、解读、建议和代表人物均整理自《MBTI 16 型金钱人格测试》PDF。账单二维码为本地资源 `assets/bill-qr.png`，扫码后直达正式账单页面；页面按钮保留同一跳转目标。

页面不收集个人信息、不发送网络请求，所有计算在浏览器本地完成。`localStorage` 只保存当前浏览器中的未完成答题进度。

## 免责声明

本测试属于自研行为倾向测试，不是官方 MBTI，不构成心理诊断、金融风险测评或投资建议。结果仅反映本次选择倾向，不代表能力水平、资产状况或投资风险承受能力。
