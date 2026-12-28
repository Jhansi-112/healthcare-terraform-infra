#!/usr/bin/env python3
"""Lists every image used in README.md and docs/*.md that is missing.
Run from the repo root:  python3 tools/check_images.py"""
import glob, os, re

missing = 0
for md in ["README.md"] + sorted(glob.glob("docs/*.md")):
    text = open(md, encoding="utf-8").read()
    paths = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text) + re.findall(r'<img[^>]*src="([^"]+)"', text)
    for p in paths:
        if p.startswith("http"):
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(md), p))
        if not os.path.isfile(full):
            missing += 1
            print("MISSING:", full, "  (used in", md + ")")
print(f"\n{missing} image(s) missing." if missing else "All images found.")
