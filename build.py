#!/usr/bin/env python3
"""Minimal Markdown -> HTML builder (stdlib only).

Supports: # / ## / ### headings, - lists, > quotes, --- rules,
**bold**, `code`, paragraphs. Enough for a product showcase page
built in GitHub Actions without dependencies.
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "content.md"
OUT_DIR = ROOT / "dist"
OUT = OUT_DIR / "index.html"

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="自动部署练习站：推送自动构建发布，每天定时自动运行更新。">
<title>{title}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
         margin: 0; background: #0d1117; color: #e8edf2; }}
  main {{ max-width: 760px; margin: 0 auto; padding: 56px 24px 72px; }}
  h1 {{ font-size: 40px; line-height: 1.25; margin: 0 0 8px;
        background: linear-gradient(90deg, #ffb454, #ff6b6b);
        -webkit-background-clip: text; background-clip: text; color: transparent; }}
  h2 {{ font-size: 24px; margin: 44px 0 14px; padding-left: 12px;
        border-left: 4px solid #ffb454; }}
  h2:first-of-type {{ border-left: none; padding-left: 0; margin-top: 4px;
        font-size: 28px; color: #ffd9a0; }}
  h3 {{ font-size: 18px; margin: 26px 0 8px; color: #ffd9a0; }}
  p, li {{ line-height: 1.8; color: #c4ced8; font-size: 16px; }}
  ul {{ padding: 0; list-style: none; }}
  li {{ background: #161c24; border: 1px solid #232d38; border-radius: 10px;
        padding: 12px 16px; margin: 10px 0; }}
  strong {{ color: #ffb454; }}
  blockquote {{ margin: 22px 0; padding: 14px 18px; background: #1a1409;
        border-left: 4px solid #ff6b6b; border-radius: 0 10px 10px 0; }}
  blockquote p {{ margin: 0; color: #ffd9a0; font-weight: 600; }}
  hr {{ border: none; border-top: 1px solid #232d38; margin: 44px 0 18px; }}
  code {{ background: #1c242d; padding: 1px 6px; border-radius: 4px; }}
  a {{ color: #ffb454; }}
</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def convert(md: str) -> tuple[str, str]:
    title = "自动部署练习站"
    blocks: list[str] = []
    list_items: list[str] = []

    def flush_list() -> None:
        if list_items:
            blocks.append("<ul>\n" + "\n".join(list_items) + "\n</ul>")
            list_items.clear()

    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            flush_list()
            continue
        if line == "---":
            flush_list()
            blocks.append("<hr>")
        elif line.startswith("### "):
            flush_list()
            blocks.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("## "):
            flush_list()
            blocks.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("> "):
            flush_list()
            blocks.append(f"<blockquote><p>{inline(line[2:])}</p></blockquote>")
        elif line.startswith("# "):
            flush_list()
            title = line[2:].strip()
            blocks.append(f"<h1>{inline(title)}</h1>")
        elif line.startswith("- "):
            list_items.append(f"<li>{inline(line[2:])}</li>")
        else:
            flush_list()
            blocks.append(f"<p>{inline(line)}</p>")
    flush_list()
    return title, "\n".join(blocks)


def main() -> None:
    import datetime

    title, body = convert(SRC.read_text(encoding="utf-8"))
    beijing = datetime.timezone(datetime.timedelta(hours=8))
    built_at = datetime.datetime.now(beijing).strftime("%Y-%m-%d %H:%M:%S")
    body += f"\n<hr>\n<p>本次构建时间（北京时间）：<strong>{built_at}</strong>，由 GitHub Actions 自动生成。</p>"
    OUT_DIR.mkdir(exist_ok=True)
    OUT.write_text(TEMPLATE.format(title=html.escape(title), body=body), encoding="utf-8")
    not_found = OUT_DIR / "404.html"
    not_found.write_text(
        TEMPLATE.format(
            title="页面不存在",
            body="<h1>页面不存在</h1>\n<p>这个地址没有内容，<a href=\"./\">回首页</a>看看。</p>",
        ),
        encoding="utf-8",
    )
    print(f"built {OUT} ({OUT.stat().st_size} bytes) + {not_found.name}")


if __name__ == "__main__":
    main()
