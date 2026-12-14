# hanzi-story-sheet

为学龄前孩子按「已学字表」写故事，检查生字率，并打印成一页 A4 大字故事纸。
Write short stories for preschoolers using the characters they have already
learned, check the new-character rate, and render a one-page A4 big-character
sheet for reading aloud.

## 项目缘起 / Why

这是我为自己孩子做的一个自用小工具，后来开源分享。孩子学了一批汉字之后，
市面上的故事书生字太多、读不下来；自己按他学过的字表写短故事，生字率
控制在 10%–15% 以内，再用大字排版打印成一页 A4，他就能自己指读。
没有复杂的目标，就是一个家长每天给孩子出一张故事纸的工具。

This is a small personal tool I built for my own child, shared as-is. After a
child learns a few hundred characters, most storybooks still contain too many
unknown characters. Writing short stories against the child's learned-character
list (keeping new characters under ~10–15%) and printing them in large type on
one A4 page lets the child read aloud independently.

## 功能 / Features

- **字表检查**：统计故事的汉字总数、字表覆盖率、生字出现次数与生字率，
  列出生字清单，并按阈值（默认 15%）给出 PASS/FAIL。
  Charset check: coverage, new-character rate and list, PASS/FAIL vs. a limit.
- **一页 A4 PDF**：大字排版（标题 + 可选插图 + 正文），自动从大到小试
  字号/图高档位，保证内容恰好占满一页、字尽量大。
  One-page A4 PDF in large type; font/image tiers shrink automatically so the
  story fits exactly one page at the largest readable size.
- **插图可选**：不给插图也能生成纯文字版。
  Illustration is optional.

## 安装 / Install

```bash
pip install -r requirements.txt
playwright install chromium
```

只需要 Python 3 和 Playwright（用无头 Chromium 把 HTML 排版打印成 PDF）。
系统里最好有中文字体（如 Noto Sans CJK SC），否则 PDF 里的汉字可能显示为方框。

## 用法 / Usage

故事文件是 UTF-8 纯文本：第一行是标题，其余每行一段。

字表文件是 JSON：`{"chars": "已学汉字串", "extra": "虚词串（可选）"}`。
仓库里的 `charset.sample.json` 是示例（某套 151 课识字表的前 80 课，
共 480 字），请换成你自己孩子的已学字表。

```bash
# 只检查生字率，不生成 PDF
python3 hanzi_story_sheet.py examples/story_sample.txt \
    --charset charset.sample.json --check-only

# 生成一页 A4 PDF（无插图）
python3 hanzi_story_sheet.py examples/story_sample.txt \
    --charset charset.sample.json --out story_sample.pdf

# 带插图、编号和日期
python3 hanzi_story_sheet.py my_story.txt --charset my_charset.json \
    --image illustration.webp --number 12 --date 2026-12-14 \
    --sheet-title "每日故事纸" --out sheet_012.pdf --preview sheet_012.png
```

常用参数：`--limit 0.10` 把生字率阈值改成 10%；`--sheet-title` 改页眉
文字；完整参数见 `python3 hanzi_story_sheet.py --help`。

## 说明 / Notes

- 这是个人自用工具的开源分享，功能就这么多，没有用户量或影响力可言；
  欢迎拿去改成适合你家孩子的样子。
  A personal tool shared openly — take it and adapt it for your own child.
- 排版按「一页读完」设计：故事太长会自动缩小字号，太短则字号封顶，
  建议正文 150–300 字、8–11 段。

## License

MIT，见 [LICENSE](LICENSE)。
