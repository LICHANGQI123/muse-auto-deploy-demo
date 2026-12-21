#!/usr/bin/env python3
"""Minimal Markdown -> HTML builder (stdlib only).

Supports: # / ## headings, - lists, **bold**, paragraphs.
Enough to practice a build step in GitHub Actions without dependencies.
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
<title>{title}</title>
<style>
  body {{ font-family: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
         margin: 0; min-height: 100vh; display: grid; place-items: center;
         background: #101418; color: #e8edf2; }}
  main {{ max-width: 560px; padding: 32px 24px; }}
  h1 {{ font-size: 28px; }}
  p, li {{ line-height: 1.7; color: #c4ced8; }}
  code {{ background: #1c242d; padding: 1px 6px; border-radius: 4px; }}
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
        if line.startswith("## "):
            flush_list()
            blocks.append(f"<h2>{inline(line[3:])}</h2>")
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
    title, body = convert(SRC.read_text(encoding="utf-8"))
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
