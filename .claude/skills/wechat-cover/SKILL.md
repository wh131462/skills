---
name: wechat-cover
description: 根据文章标题（必填）、作者、正文，生成微信公众号封面图——首图 900×383 + 次图 383×383，PNG 文件。触发：用户提到"公众号封面 / 微信封面 / 文章封面 / wechat cover / 头图 / 次图 / banner"，或给出标题并要求配图。即使没明说"封面"，只要在准备推送公众号并需要头图，就应触发。通过 HTML 模板 + Playwright 截图渲染，支持 tech / finance / life / humanity / minimal / bold 六种内置风格智能匹配，也支持用户传 `--bg` 用自定义背景图（image 风格）。
---

# wechat-cover

生成微信公众号封面：首图 **900×383** + 次图 **383×383**，PNG 输出。

## 输入契约

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` | ✅ | 标题，主视觉文字 |
| `author` | | 署名。不填则隐藏（不要用"佚名"占位） |
| `content` | | 正文或摘要，用于风格匹配和抽副标题 |
| `style` | | 指定风格，不填则自动推断 |
| `bg` | | 背景图路径或 URL（传了自动切 `image` 风格） |
| `overlay` | | `dark / light / full`，仅 image 风格生效 |

拿到 title 就能开工，不要一次追问五六个问题。

## 风格库

| key | 适用 | 基调 |
|---|---|---|
| `tech` | 科技 / AI / 编程 | 深色 + 青紫霓虹 + 等宽字体 |
| `finance` | 财经 / 投资 / 商业 | 深蓝 + 金色点缀 + 衬线 |
| `life` | 生活 / 美食 / 旅行 | 暖色渐变 + 圆润字体 |
| `humanity` | 人文 / 读书 / 评论 | 米白 + 墨色 + 宋体 + 朱文印 |
| `minimal` | 通用 / 纯文字 | 浅米底 + 无衬线 + 留白 |
| `bold` | 观点 / 态度强 | 浅米底 + 黑字 + 左侧红条 |
| `image` | 用户传背景图 | 用户图 + 渐变蒙版 |

完整颜色/字体/装饰定义以模板 [templates/main-900x383.html](templates/main-900x383.html) 里的 CSS 变量为准。自动匹配规则见 [references/style-matching.md](references/style-matching.md)。

## 使用

```bash
# 自动选风格
python scripts/render.py --title "标题" --author "作者" --content "摘要"

# 指定风格
python scripts/render.py --title "标题" --style tech

# 用背景图（自动切 image 风格）
python scripts/render.py --title "标题" --bg ./bg.jpg --overlay dark
```

常用可选参数：`--output-dir`（默认 `./wechat-covers`）、`--main-only` / `--thumb-only`、`--debug-html`。

Playwright 未装时：`pip install playwright && playwright install chromium`。

## 背景图

传 `--bg`（本地路径自动转 base64 嵌入，URL 原样传给浏览器）即切到 image 风格。三种蒙版：

- `dark`（默认）：左深右透的渐变，白字。大多数照片通用
- `light`：左浅右透的渐变，黑字。适合本身偏亮/偏柔和的图（樱花、雪景、米色调）
- `full`：整张半透明深色，适合画面太复杂需要彻底压暗的情况

判断：偏暗/有人物用 `dark`；偏亮/留白多用 `light`；不确定用 `dark` 兜底。

用户没有现成背景图时，推荐去 [Unsplash](https://unsplash.com) / [Pexels](https://pexels.com) / [Pixabay](https://pixabay.com) 找免费可商用图，中式风格可以看 [觅知网](https://www.51miz.com) 或 [故宫博物院开放素材](https://digicol.dpm.org.cn)。让用户下载到本地再 `--bg /path/...` 传进来——skill 本身不做自动下载。

## 输出格式

给用户的消息：

```
已生成封面图：

首图（900×383）：/abs/path/to/main.png
![首图](/abs/path/to/main.png)

次图（383×383）：/abs/path/to/thumb.png
![次图](/abs/path/to/thumb.png)

风格：tech（根据标题"..."推断，如需更换可指定 --style=life/finance/...）
```

不要贴 HTML 源码，用户要的是图。

## 生成前检查

生成前扫一眼，明显跑偏就提醒用户：

1. **标题字数**：首图 ≤14 字最舒服，超长（>26 字）会自动缩到 26px 档，但仍建议用户精简
2. **订阅号列表会裁中心 1:1**：首图在列表里只显示中间 383px（x=258~641）。当前模板文字靠左 80px，小图里会丢一部分。真要上订阅号列表，建议 `minimal / image / bold` 这种视觉居中���强的风格
3. **头条下 1/3 会被微信标题覆盖**：底部约 128px 会被盖。模板里 author 和部分装饰在这区域，被挡没关系，**核心信息不要放这里**
4. **避免纯白底**：微信信息流灰底，纯白会边界模糊。内置风格已经回避了纯白；用户自己传纯白背景图时提醒他加 overlay

这些不是硬拦截，发现问题在消息里提一嘴即可，不要为此拒绝生成。

## 迭代建议

用户说"不太对/换一版"时：

1. 先换风格（改 `--style`）——八成问题换个风格就解决
2. 再调主色或 overlay
3. 最后才改模板

不要一上来就重写 HTML 模板。

## 内部约束（给自己看）

- 次图只放 2-4 字核心词，从标题里抽最长的实词。不要塞长标题
- 不加 logo / 公众号名称 / 日期——没要求就别猜
- 副标题：有 content 时取第一句 ≤20 字，没有就留空
- 字体通过 CSS CDN 引入，降级到 `PingFang SC / Noto Sans SC`
