---
name: wechat-article
description: 微信公众号文章全流程：根据主题和要点撰写观点型文章、生成封面图、填充到公众号编辑器。当用户提到写公众号文章、生成封面图、填充公众号编辑器时触发。需要 Browser Relay 连接公众号后台。
---

# 微信公众号文章

完整流程：写文章 → 起标题 → 生成封面图 → 填充编辑器。

## 1. 写文章

用户提供主题和核心要点，按观点输出风格撰写。

风格要求（详见 [references/writing-style.md](references/writing-style.md)）：
- 纯观点，不装故事，不端着
- 逻辑层层递进，短句为主
- 用"第二个问题""第三个层面"推进
- 结尾克制，点到即止

字数控制在 800-1500 字。

## 2. 起标题

使用"为什么+反常识结论"句式，找到文章中最反直觉的点作为标题切入。

与用户确认标题后再进入下一步。

## 3. 生成封面图

公众号封面比例 2.35:1，尺寸 900×383px。

步骤：
1. 读取 `assets/cover-template.html`，替换 `{{TITLE}}` 和 `{{SUBTITLE}}`
2. 写入 `/tmp/cover_gen.html`
3. 启动本地 HTTP 服务：`python3 -m http.server 18923`（在 /tmp 目录）
4. 用 Chrome（profile=chrome）打开 `http://localhost:18923/cover_gen.html` 并截图
5. 用 `scripts/generate_cover.py crop` 裁切为 900×383
6. 保存到 `~/Downloads/` 并发送给用户确认

也可直接用 `scripts/generate_cover.py html` 一步生成 HTML：
```bash
python3 scripts/generate_cover.py html assets/cover-template.html "标题" "副标题" /tmp/cover_gen.html
python3 scripts/generate_cover.py crop /path/to/screenshot.png ~/Downloads/cover.png
```

注意：openclaw 内置浏览器缺中文字体，必须用 Chrome（profile=chrome）截图。

## 4. 填充编辑器

需要用户先在 Chrome 打开公众号编辑器（新建图文），并启动 Browser Relay。

填充方式详见 [references/editor-guide.md](references/editor-guide.md)：
- 标题：`#title` textarea，用 `.value` + `input`/`change` 事件
- 正文：`#ueditor_0 .ProseMirror`，用 ClipboardEvent paste 分批插入 HTML
- 正文分 3-4 批粘贴，每批先 `collapseToEnd()`
- 段落间空行用 `<p><br></p>`，加粗用 `<strong>`

填充完成后截图确认。
