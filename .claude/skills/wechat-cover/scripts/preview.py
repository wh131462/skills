#!/usr/bin/env python3
"""不依赖 Playwright，直接把模板填好后输出 HTML，浏览器打开即可预览。"""

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from render import (
    render_main_html, render_thumb_html, extract_subtitle, extract_keyword,
)

SAMPLES = [
    {
        "key": "tech",
        "title": "从零实现一个 RAG 系统：向量检索与重排序",
        "author": "张三 · 工程师",
        "content": "本文介绍如何用 LLM + 向量数据库构建一套生产级的检索增强生成系统，重点讨论 embedding 模型选型与重排序策略。",
        "style": "tech",
    },
    {
        "key": "finance",
        "title": "巴菲特的护城河理论，今天还成立吗",
        "author": "李四",
        "content": "在 AI 重构产业格局的当下，传统价值投资框架是否需要更新？我们从近三年财报数据切入。",
        "style": "finance",
    },
    {
        "key": "life",
        "title": "一个人的周末早午餐：松饼与黑咖啡",
        "author": "",
        "content": "周日的晨光里，慢慢做一份松饼，配一杯手冲咖啡。",
        "style": "life",
    },
    {
        "key": "humanity",
        "title": "重读木心：在哥伦比亚的倒影",
        "author": "王五 · 读书札记",
        "content": "木心的散文像一幅长卷，需要慢慢展开来看。",
        "style": "humanity",
    },
    {
        "key": "minimal",
        "title": "关于产品设计的一些随想",
        "author": "佚名",
        "content": "",
        "style": "minimal",
    },
    {
        "key": "bold",
        "title": "别再用 useEffect 处理这种场景了",
        "author": "前端老兵",
        "content": "我看过太多项目把 useEffect 当成万能胶水，今天来聊聊它真正该做的事。",
        "style": "bold",
    },
    {
        "key": "tech-long",
        "title": "我用三个月时间从零搭建了一个支持千万级并发的实时消息系统",
        "author": "某互联网架构师",
        "content": "踩过的坑、走过的弯路、最终的架构方案。",
        "style": "tech",
    },
    {
        "key": "image-dark",
        "title": "雪山之下，我们谈论的是什么",
        "author": "旅行手记",
        "content": "高海拔的清晨，营地炊烟升起。",
        "style": "image",
        "bg": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1200&q=80",
        "overlay": "dark",
    },
    {
        "key": "image-light",
        "title": "春日里的那些小事",
        "author": "",
        "content": "樱花落在肩上，时间就慢了下来。",
        "style": "image",
        "bg": "https://images.unsplash.com/photo-1522383225653-ed111181a951?w=1200&q=80",
        "overlay": "light",
    },
]


def main():
    show_safe = "--safe" in sys.argv
    out = SKILL_ROOT / "preview"
    out.mkdir(exist_ok=True)
    main_tpl = (SKILL_ROOT / "templates" / "main-900x383.html").read_text(encoding="utf-8")
    thumb_tpl = (SKILL_ROOT / "templates" / "thumb-383x383.html").read_text(encoding="utf-8")

    index_rows = []
    for s in SAMPLES:
        title = s["title"]
        subtitle = extract_subtitle(s["content"])
        keyword = extract_keyword(title)
        seal = title[0] if title else ""
        bg_url = s.get("bg", "")
        overlay = s.get("overlay", "dark")

        main_html = render_main_html(
            main_tpl, title=title, subtitle=subtitle, author=s["author"],
            style=s["style"], seal=seal, bg_url=bg_url, overlay=overlay,
        )
        if show_safe:
            main_html = main_html.replace('<body data-style="', '<body class="debug-safe" data-style="')
        thumb_html = render_thumb_html(thumb_tpl, keyword=keyword, style=s["style"], bg_url=bg_url, overlay=overlay)

        (out / f"{s['key']}-main.html").write_text(main_html, encoding="utf-8")
        (out / f"{s['key']}-thumb.html").write_text(thumb_html, encoding="utf-8")

        index_rows.append({
            "key": s["key"],
            "title": title,
            "style": s["style"],
            "keyword": keyword,
        })

    index_items = "\n".join(
        f"""
        <section class="row">
          <header class="meta">
            <h3>{r['key']} <span class="tag">{r['style']}</span></h3>
            <p class="title-line">{r['title']}</p>
            <p class="kw">次图核心词：<b>{r['keyword']}</b></p>
          </header>
          <div class="frames">
            <iframe src="{r['key']}-main.html" style="width:900px;height:383px;border:1px solid #e5e5e5;"></iframe>
            <iframe src="{r['key']}-thumb.html" style="width:383px;height:383px;border:1px solid #e5e5e5;margin-left:24px;"></iframe>
          </div>
        </section>
        """
        for r in index_rows
    )

    index_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>wechat-cover preview</title>
<style>
body {{ font-family: -apple-system, 'PingFang SC', sans-serif; max-width: 1380px; margin: 32px auto; padding: 0 24px; color: #1f2937; }}
h1 {{ font-size: 22px; margin-bottom: 8px; }}
.intro {{ color: #6b7280; margin-bottom: 16px; }}
.row {{ padding: 20px 0; border-bottom: 1px solid #e5e7eb; }}
.meta {{ margin-bottom: 14px; }}
.meta h3 {{ font-size: 16px; margin-bottom: 6px; display: flex; align-items: center; gap: 8px; }}
.title-line {{ font-size: 14px; color: #4b5563; }}
.kw {{ font-size: 13px; color: #6b7280; margin-top: 2px; }}
.tag {{ background: #f3f4f6; color: #374151; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: 500; }}
.frames {{ display: flex; align-items: flex-start; }}
iframe {{ display: block; }}
</style></head>
<body>
<h1>wechat-cover 风格预览</h1>
<p class="intro">下方按微信公众号实际尺寸展示：左侧首图 900×383，右侧次图 383×383。</p>
{index_items}
</body></html>
"""
    (out / "index.html").write_text(index_html, encoding="utf-8")
    print(f"已生成预览：{out / 'index.html'}")


if __name__ == "__main__":
    main()
