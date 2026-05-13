#!/usr/bin/env python3
"""Generate cover image from HTML template by replacing placeholders and cropping screenshot."""

import sys
import os
from pathlib import Path

def generate_cover_html(template_path: str, title: str, subtitle: str, output_path: str):
    """Replace {{TITLE}} and {{SUBTITLE}} in template, write to output."""
    html = Path(template_path).read_text(encoding='utf-8')
    html = html.replace('{{TITLE}}', title).replace('{{SUBTITLE}}', subtitle)
    Path(output_path).write_text(html, encoding='utf-8')
    print(f"Generated HTML: {output_path}")

def crop_cover(screenshot_path: str, output_path: str, width: int = 900, height: int = 383):
    """Crop the center 900x383 area from a browser screenshot."""
    from PIL import Image
    img = Image.open(screenshot_path)
    w, h = img.size
    left = (w - width) // 2
    top = 0
    crop = img.crop((left, top, left + width, top + height))
    crop.save(output_path)
    print(f"Cropped cover: {output_path} ({width}x{height})")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage:")
        print("  generate_cover.py html <template> <title> <subtitle> <output.html>")
        print("  generate_cover.py crop <screenshot.png> <output.png>")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == 'html':
        generate_cover_html(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == 'crop':
        crop_cover(sys.argv[2], sys.argv[3])
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
