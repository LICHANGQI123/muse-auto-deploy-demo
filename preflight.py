#!/usr/bin/env python3
"""Preflight checks before pushing this site to GitHub Pages.

Stdlib only. Exits non-zero and prints every problem found.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent
problems: list[str] = []

# 1. Required files
for rel in ["content.md", "build.py", ".github/workflows/deploy-pages.yml", "README.md"]:
    if not (ROOT / rel).exists():
        problems.append(f"missing file: {rel}")

# 2. Content non-empty
content = ROOT / "content.md"
if content.exists() and len(content.read_text(encoding="utf-8").strip()) < 20:
    problems.append("content.md is nearly empty")

# 3. Workflow sanity (text checks; no YAML dependency)
wf_path = ROOT / ".github/workflows/deploy-pages.yml"
if wf_path.exists():
    wf = wf_path.read_text(encoding="utf-8")
    for needle, why in [
        ("pages: write", "workflow lacks pages: write permission"),
        ("id-token: write", "workflow lacks id-token: write permission"),
        ("actions/deploy-pages", "workflow never deploys to Pages"),
        ("path: dist", "workflow does not upload the dist build output"),
        ("python3 build.py", "workflow does not run the build step"),
        ("branches: [main]", "workflow does not trigger on push to main"),
    ]:
        if needle not in wf:
            problems.append(why)

# 4. Build output present and sane (run build.py first)
dist_index = ROOT / "dist/index.html"
if not dist_index.exists():
    problems.append("dist/index.html missing; run: python3 build.py")
elif "<h1>" not in dist_index.read_text(encoding="utf-8"):
    problems.append("dist/index.html has no <h1>; build output looks wrong")

# 5. No private material in what would be published
banned = ["何昌其", "林知夏", "沈清欢", "至尊人生", "NSFW", "password", "api_key", "token="]
for path in ROOT.rglob("*"):
    if path.is_dir() or "dist" in path.parts or path.name == "preflight.py":
        continue
    if path.suffix.lower() in {".md", ".py", ".yml", ".yaml", ".html", ".txt"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for word in banned:
            # README legitimately warns about these topics; only flag content.md
            if word in text and path.name == "content.md":
                problems.append(f"private/banned term '{word}' in content.md")

if problems:
    print("PREFLIGHT FAILED:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("PREFLIGHT OK: files, workflow, build output and content all check out.")
