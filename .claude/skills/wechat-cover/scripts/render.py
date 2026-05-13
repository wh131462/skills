#!/usr/bin/env python3
"""
微信公众号封面图渲染脚本。

HTML 模板 + Playwright 截图 -> PNG。
支持首图 (900x383) 和次图 (383x383)，风格通过 --style 切换。
"""

import argparse
import asyncio
import base64
import mimetypes
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"

STYLE_KEYWORDS = {
    "tech": [
        "AI", "GPT", "LLM", "大模型", "算法", "编程", "代码", "程序员", "开发者",
        "后端", "前端", "全栈", "框架", "源码", "架构", "性能", "调优", "部署",
        "容器", "Docker", "K8s", "云原生", "DevOps", "TypeScript", "Python",
        "Rust", "Go", "Java", "JavaScript", "React", "Vue", "Node",
        "机器学习", "深度学习", "神经网络", "transformer", "embedding", "RAG",
        "agent", "开源", "GitHub", "SDK", "API", "协议", "工程", "技术", "计算机",
    ],
    "finance": [
        "投资", "理财", "股票", "基金", "债券", "期货", "期权", "ETF", "指数",
        "A股", "港股", "美股", "财报", "估值", "市盈率", "PE", "现金流", "资产",
        "负债", "营收", "利润", "经济", "通胀", "加息", "降息", "美联储", "央行",
        "GDP", "财政", "货币", "汇率", "商业", "行业", "赛道", "风口", "创业",
        "融资", "并购", "上市", "IPO", "独角兽", "巴菲特", "价值投资", "资本", "财富",
    ],
    "life": [
        "生活", "日常", "美食", "餐厅", "食谱", "烹饪", "咖啡", "茶", "烘焙",
        "旅行", "旅游", "攻略", "民宿", "酒店", "城市", "海岛", "自驾",
        "家居", "装修", "收纳", "整理", "极简", "断舍离", "植物", "宠物", "猫", "狗",
        "穿搭", "时尚", "美妆", "护肤", "健身", "跑步", "瑜伽", "育儿", "亲子",
        "治愈", "慢生活", "周末", "假期", "春日", "夏日", "秋日", "冬日",
    ],
    "humanity": [
        "读书", "书评", "书单", "文学", "诗", "散文", "小说", "随笔", "杂文",
        "历史", "古代", "朝代", "王朝", "文化", "传统", "民俗", "节气", "国学",
        "古典", "哲学", "思想", "思考", "反思", "批评", "评论", "观察", "洞察",
        "艺术", "电影", "影评", "音乐", "乐评", "戏剧", "摄影",
        "人物", "传记", "大师", "先生", "鲁迅", "钱钟书", "木心", "杨绛",
    ],
    "bold": [
        "警告", "危险", "注意", "必看", "重磅", "突发", "揭秘", "真相", "内幕",
        "拒绝", "别再", "不要", "千万", "立刻", "马上",
        "观点", "立场", "态度", "反对", "撕", "怒", "怼", "硬刚",
        "独家", "首发", "紧急", "关键", "致命",
    ],
}

STYLE_PRIORITY = ["bold", "tech", "finance", "humanity", "life", "minimal"]


def pick_style(title: str, content: str = "") -> str:
    scores = {k: 0 for k in STYLE_KEYWORDS}
    title_lower = title.lower()
    content_lower = (content or "").lower()
    for style, kws in STYLE_KEYWORDS.items():
        for kw in kws:
            kw_l = kw.lower()
            if kw_l in title_lower:
                scores[style] += 2
            if content_lower and kw_l in content_lower:
                scores[style] += 1
    best_score = max(scores.values())
    threshold = 1 if len(title) <= 6 else 2
    if best_score < threshold:
        return "minimal"
    winners = [s for s, sc in scores.items() if sc == best_score]
    for s in STYLE_PRIORITY:
        if s in winners:
            return s
    return "minimal"


def extract_subtitle(content: str, max_len: int = 22) -> str:
    if not content:
        return ""
    text = content.strip()
    parts = re.split(r"[。！？!?\n]", text, maxsplit=1)
    first = parts[0].strip() if parts else ""
    if not first:
        return ""
    if len(first) > max_len:
        return first[:max_len].rstrip("，,、 ") + "…"
    return first


def extract_keyword(title: str) -> str:
    """从标题里抽 2-4 字核心词作为次图主视觉。"""
    cleaned = re.sub(r"[，。、！？!?,.\s\-—|：:《》【】()（）\"'\"'`~]+", " ", title).strip()
    tokens = [t for t in cleaned.split() if t]
    if not tokens:
        return title[:4]
    longest = max(tokens, key=len)
    if 2 <= len(longest) <= 6:
        return longest
    if len(longest) > 6:
        return longest[:4]
    return "".join(tokens)[:4] or title[:4]


def title_size_class(title: str) -> str:
    n = len(title)
    if n <= 10:
        return "len-s"
    if n <= 13:
        return "len-m"
    if n <= 16:
        return "len-l"
    if n <= 20:
        return "len-xl"
    if n <= 26:
        return "len-2l"
    return "len-3l"


def keyword_size_class(keyword: str) -> str:
    n = len(keyword)
    if n == 2:
        return ""
    if n == 3:
        return "len-3"
    if n == 4:
        return "len-4"
    return "len-long"


def resolve_bg_url(bg: str) -> str:
    """本地路径 -> base64 data URI；http(s) URL 原样返回。"""
    if not bg:
        return ""
    if bg.startswith(("http://", "https://", "data:")):
        return bg
    p = Path(bg).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"背景图不存在: {bg}")
    mime, _ = mimetypes.guess_type(p.name)
    mime = mime or "image/jpeg"
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def render_main_html(template: str, *, title: str, subtitle: str, author: str, style: str, seal: str, bg_url: str = "", overlay: str = "dark") -> str:
    subtitle_block = f'<div class="subtitle">{subtitle}</div>' if subtitle else ""
    author_block = f'<div class="author">{author}</div>' if author else ""
    bg_block = ""
    if style == "image" and bg_url:
        bg_block = (
            f'<div class="bg-image" style="background-image:url(\'{bg_url}\');"></div>'
            f'<div class="bg-overlay"></div>'
        )
    return (
        template
        .replace("{{STYLE}}", style)
        .replace("{{OVERLAY}}", overlay)
        .replace("{{BG_IMAGE_BLOCK}}", bg_block)
        .replace("{{TITLE_CLASS}}", title_size_class(title))
        .replace("{{TITLE}}", title)
        .replace("{{SUBTITLE_BLOCK}}", subtitle_block)
        .replace("{{AUTHOR_BLOCK}}", author_block)
        .replace("{{SEAL}}", seal)
    )


def render_thumb_html(template: str, *, keyword: str, style: str, bg_url: str = "", overlay: str = "dark") -> str:
    bg_block = ""
    if style == "image" and bg_url:
        bg_block = (
            f'<div class="bg-image" style="background-image:url(\'{bg_url}\');"></div>'
            f'<div class="bg-overlay"></div>'
        )
    return (
        template
        .replace("{{STYLE}}", style)
        .replace("{{OVERLAY}}", overlay)
        .replace("{{BG_IMAGE_BLOCK}}", bg_block)
        .replace("{{KEYWORD_CLASS}}", keyword_size_class(keyword))
        .replace("{{KEYWORD}}", keyword)
    )


async def html_to_png(html: str, output: Path, width: int, height: int) -> None:
    from playwright.async_api import async_playwright

    output.parent.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=2,
        )
        page = await context.new_page()
        await page.set_content(html, wait_until="networkidle")
        await page.wait_for_timeout(400)
        await page.screenshot(path=str(output), omit_background=False, full_page=False, clip={
            "x": 0, "y": 0, "width": width, "height": height,
        })
        await browser.close()


async def build(args: argparse.Namespace) -> dict:
    title = args.title.strip()
    author = (args.author or "").strip()
    content = (args.content or "").strip()
    bg_url_raw = (args.bg or "").strip()

    if bg_url_raw and not args.style:
        style = "image"
    else:
        style = args.style or pick_style(title, content)
        if style == "image" and not bg_url_raw:
            print("警告: style=image 但未提供 --bg，将回退到 minimal", file=sys.stderr)
            style = "minimal"

    bg_url = resolve_bg_url(bg_url_raw) if style == "image" else ""
    overlay = args.overlay or "dark"
    subtitle = extract_subtitle(content)
    keyword = extract_keyword(title)
    seal = title[0] if title else ""

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    results = {"style": style, "overlay": overlay if style == "image" else None, "main": None, "thumb": None}

    if not args.thumb_only:
        main_tpl = (TEMPLATES_DIR / "main-900x383.html").read_text(encoding="utf-8")
        main_html = render_main_html(
            main_tpl, title=title, subtitle=subtitle, author=author,
            style=style, seal=seal, bg_url=bg_url, overlay=overlay,
        )
        main_png = out_dir / "main.png"
        await html_to_png(main_html, main_png, 900, 383)
        results["main"] = str(main_png)

    if not args.main_only:
        thumb_tpl = (TEMPLATES_DIR / "thumb-383x383.html").read_text(encoding="utf-8")
        thumb_html = render_thumb_html(thumb_tpl, keyword=keyword, style=style, bg_url=bg_url, overlay=overlay)
        thumb_png = out_dir / "thumb.png"
        await html_to_png(thumb_html, thumb_png, 383, 383)
        results["thumb"] = str(thumb_png)

    if args.debug_html:
        if not args.thumb_only:
            (out_dir / "main.html").write_text(main_html, encoding="utf-8")
        if not args.main_only:
            (out_dir / "thumb.html").write_text(thumb_html, encoding="utf-8")

    return results


def main() -> None:
    ap = argparse.ArgumentParser(description="生成微信公众号封面图（首图 + 次图）")
    ap.add_argument("--title", required=True, help="文章标题")
    ap.add_argument("--author", default="", help="作者（可选）")
    ap.add_argument("--content", default="", help="文章内容或摘要，用于风格匹配和副标题")
    ap.add_argument("--style", choices=["tech", "finance", "life", "humanity", "minimal", "bold", "image"], help="指定风格；不传则自动推断（传 --bg 时自动切 image）")
    ap.add_argument("--bg", default="", help="背景图路径或 URL（会将本地文件转成 base64 嵌入）")
    ap.add_argument("--overlay", choices=["dark", "light", "full"], default="dark", help="背景图蒙版：dark=深色渐变(白字)、light=浅色渐变(黑字)、full=整张半透明深色，仅 style=image 生效")
    ap.add_argument("--output-dir", default="./wechat-covers", help="输出目录")
    ap.add_argument("--main-only", action="store_true", help="只生成首图")
    ap.add_argument("--thumb-only", action="store_true", help="只生成次图")
    ap.add_argument("--debug-html", action="store_true", help="同时保存渲染后的 HTML 便于调试")
    args = ap.parse_args()

    if args.main_only and args.thumb_only:
        print("--main-only 和 --thumb-only 不能同时指定", file=sys.stderr)
        sys.exit(2)

    results = asyncio.run(build(args))
    print(f"[style]  {results['style']}")
    if results["main"]:
        print(f"[main]   {results['main']}")
    if results["thumb"]:
        print(f"[thumb]  {results['thumb']}")


if __name__ == "__main__":
    main()
