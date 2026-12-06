#!/usr/bin/env python3
"""Teleprompter law check: every section's spoken script must be 500 to 700 words.

Counts only the text under '### Script' in each '## S' section of course/**/*.md.
Cues in [BRACKETS] are not spoken and are not counted.
Usage: python3 scripts/count-words.py [--table]
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN, MAX = 500, 700
CUE = re.compile(r"\[[^\]]*\]")


def sections(text: str):
    for block in re.split(r"\n(?=## S)", text):
        if not block.startswith("## S"):
            continue
        title = block.splitlines()[0][3:].strip()
        m = re.search(r"### Script\n(.*?)(?=\n### |\Z)", block, re.S)
        spoken = CUE.sub(" ", m.group(1)) if m else ""
        words = len(re.findall(r"[A-Za-z0-9$%*'’\-.,]+", spoken))
        yield title, words


def main() -> int:
    bad, total, count = 0, 0, 0
    show = "--table" in sys.argv
    for path in sorted((ROOT / "course").rglob("m*.md")):
        for title, words in sections(path.read_text()):
            count += 1
            total += words
            ok = MIN <= words <= MAX
            bad += not ok
            if show or not ok:
                mark = "✓" if ok else "▲"
                print(f"{mark} {path.stem:32} {title[:48]:48} {words:4d} words  {words * 0.6 / 60:4.1f} min")
    print(f"{count} sections · {total} words · {total * 0.6 / 3600:.1f} hours at 100 WPM · {bad} outside 500-700")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
