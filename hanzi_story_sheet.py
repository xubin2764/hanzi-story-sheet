#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hanzi-story-sheet: print one big-character A4 story sheet for early readers.

Write a short story using (mostly) characters your child has already learned,
check it against a learned-character list, and render it as a one-page A4 PDF
with large type that a preschooler can read aloud.

Story file format: UTF-8 text, first line = title, remaining lines = paragraphs.

Usage:
    python3 hanzi_story_sheet.py examples/story_sample.txt \
        --charset charset.sample.json --out story_sample.pdf
    python3 hanzi_story_sheet.py story.txt --charset my_charset.json \
        --image illustration.webp --sheet-title "每日故事纸" --number 1
    python3 hanzi_story_sheet.py story.txt --charset my_charset.json --check-only
"""
import argparse
import html
import json
import math
import pathlib
import re
import sys
from collections import Counter

HANZI = re.compile(r"[\u4e00-\u9fff]")


def load_charset(path):
    """Load a charset JSON: {"chars": "...", "extra": "..."} (extra optional)."""
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    return set(data["chars"]) | set(data.get("extra", ""))


def load_story(path):
    lines = [ln.strip() for ln in pathlib.Path(path).read_text(encoding="utf-8").strip().split("\n") if ln.strip()]
    if len(lines) < 2:
        raise ValueError("story file needs a title line and at least one paragraph")
    return lines[0], lines[1:]


def check(title, paras, known, limit):
    """Report charset coverage and new-character rate. Returns stats dict."""
    body_hanzi = HANZI.findall("".join(paras))
    new = [c for c in body_hanzi if c not in known]
    total = len(body_hanzi)
    rate = len(new) / total if total else 0.0
    stats = {
        "title": title,
        "paragraphs": len(paras),
        "total_hanzi": total,
        "new_occurrences": len(new),
        "new_rate": rate,
        "new_chars": Counter(new),
        "coverage": 1.0 - rate,
        "passed": rate <= limit,
    }
    print(f"title: {title}")
    print(f"paragraphs: {len(paras)}, total hanzi: {total}")
    print(f"charset coverage: {stats['coverage'] * 100:.1f}% in-set")
    print(f"new-char occurrences: {len(new)} ({rate * 100:.1f}%)")
    print(f"distinct new chars: {dict(stats['new_chars'])}")
    print(f"limit {limit * 100:.0f}% -> {'PASS' if stats['passed'] else 'FAIL'}")
    return stats


def build_html(title, paras, image_path, sheet_title, number, date_str, img_h_mm, font_pt):
    paras_html = "\n".join(f"<p>{html.escape(p)}</p>" for p in paras)
    img_html = ""
    if image_path:
        img_html = f'<img class="hero" src="{pathlib.Path(image_path).resolve().as_uri()}">'
    meta = ""
    if number is not None or date_str:
        bits = []
        if number is not None:
            bits.append(f"第 {number} 张")
        if date_str:
            bits.append(date_str)
        meta = " · ".join(bits)
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 0; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:210mm; height:297mm; padding:10mm 12mm; font-family:"Noto Sans CJK SC","Noto Sans SC",sans-serif; color:#333; }}
.top {{ display:flex; justify-content:space-between; font-size:10.5pt; color:#999; margin-bottom:4mm; }}
h1 {{ text-align:center; font-size:34pt; letter-spacing:6px; color:#e07b39; margin-bottom:4mm; font-weight:900; }}
img.hero {{ width:100%; height:{img_h_mm}mm; object-fit:cover; object-position:center 62%; border-radius:6mm; }}
.story {{ margin-top:5mm; font-size:{font_pt}pt; line-height:1.5; font-weight:600; color:#3a3a3a; }}
.story p {{ margin-bottom:1.5mm; }}
.foot {{ margin-top:5mm; border-top:1.5px dashed #f0b27a; padding-top:3mm; font-size:12pt; color:#b07a45; display:flex; justify-content:space-between; }}
.star {{ font-size:16pt; color:#e07b39; }}
</style></head><body>
<div class="top"><span>{html.escape(sheet_title)}</span><span>{html.escape(meta)}</span></div>
<h1>{html.escape(title)}</h1>
{img_html}
<div class="story">{paras_html}</div>
<div class="foot"><span>陪着孩子，一起慢慢读。</span><span>读完啦，画一颗星星 <span class="star">☆</span></span></div>
</body></html>"""


def render_pdf(title, paras, image_path, sheet_title, number, date_str, out_path, preview_path=None):
    """Render to a one-page A4 PDF, shrinking image/font tiers until it fits."""
    from playwright.sync_api import sync_playwright

    # (image height mm, font pt) tiers, largest first: keep type as big as one page allows.
    tiers = [(84, 23), (76, 21.5), (66, 20), (58, 18.5), (50, 17.5), (44, 16.5)]
    if not image_path:
        tiers = [(0, 26), (0, 23), (0, 21.5), (0, 20), (0, 18.5), (0, 17)]
    out_path = pathlib.Path(out_path)
    tmp_html = out_path.with_suffix(".html")
    pages = None
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 794, "height": 1123})
        for img_h, font in tiers:
            tmp_html.write_text(
                build_html(title, paras, image_path, sheet_title, number, date_str, img_h, font),
                encoding="utf-8",
            )
            page.goto(tmp_html.resolve().as_uri())
            page.wait_for_timeout(600)
            page.pdf(path=str(out_path), format="A4", print_background=True)
            m = re.search(rb"/Count (\d+)", out_path.read_bytes())
            pages = int(m.group(1)) if m else None
            if pages == 1:
                break
        if preview_path:
            page.screenshot(path=str(preview_path))
        browser.close()
    tmp_html.unlink(missing_ok=True)
    return pages


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a children's story against a learned-character list and render a one-page A4 big-character PDF sheet.")
    ap.add_argument("story", help="story text file (first line = title, rest = paragraphs)")
    ap.add_argument("--charset", required=True, help='charset JSON file: {"chars": "...", "extra": "..."}')
    ap.add_argument("--image", help="optional illustration image (webp/png/jpg)")
    ap.add_argument("--out", help="output PDF path (default: story filename with .pdf suffix)")
    ap.add_argument("--preview", help="optional preview PNG path")
    ap.add_argument("--sheet-title", default="每日故事纸", help="header text on the sheet (default: 每日故事纸)")
    ap.add_argument("--number", type=int, help="sheet number shown in the header")
    ap.add_argument("--date", dest="date_str", help="date string shown in the header, e.g. 2026-12-14")
    ap.add_argument("--limit", type=float, default=0.15, help="max allowed new-character rate (default: 0.15)")
    ap.add_argument("--check-only", action="store_true", help="only run the charset check, do not render a PDF")
    args = ap.parse_args(argv)

    title, paras = load_story(args.story)
    known = load_charset(args.charset)
    stats = check(title, paras, known, args.limit)
    if args.check_only:
        return 0 if stats["passed"] else 1

    out = args.out or str(pathlib.Path(args.story).with_suffix(".pdf"))
    pages = render_pdf(title, paras, args.image, args.sheet_title, args.number, args.date_str, out, args.preview)
    print(f"PDF written: {out} ({pages} page{'s' if pages != 1 else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
