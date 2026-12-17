"""Check that every icon a diagram page references is a real, listed icon file.

Usage: python tools/check_icon_refs.py [page.md ...]
With no arguments, checks every diagrams/*/*.md. For each <img src="..."> or Markdown image
whose path contains icons/, the path (relative to the page, %20 read as a space) must resolve to a
file listed in icons/manifest.csv. Catches made-up icon names in Markdown-only (tier 1) pages,
which no build step sees. HTML comments are skipped. Exit code 0 when all pass, 1 otherwise. Standard library only.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path
from urllib.parse import unquote

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "icons" / "manifest.csv"
COMMENTS = re.compile(r"<!--.*?-->", re.S)
REFS = re.compile(r"""<img\b[^>]*\bsrc\s*=\s*["']([^"']+)["']|!\[[^\]]*\]\(([^)\s]+)""", re.I)


def known_icons() -> set[Path]:
    with MANIFEST.open(newline="", encoding="utf-8") as fh:
        return {(REPO_ROOT / row["file"]).resolve() for row in csv.DictReader(fh)}


def check(page: Path, known: set[Path]) -> tuple[int, list[str]]:
    shown = page.relative_to(REPO_ROOT).as_posix()
    refs = [a or b for a, b in REFS.findall(COMMENTS.sub("", page.read_text(encoding="utf-8")))]
    icon_refs = [r for r in refs if "icons/" in r and "://" not in r]
    problems = [f"{shown}: {r} is not a file in icons/manifest.csv (see docs/adoption/icon-index.csv)"
                for r in icon_refs if (page.parent / unquote(r)).resolve() not in known]
    return len(icon_refs), problems


def main(argv: list[str]) -> int:
    pages = [Path(a).resolve() for a in argv[1:]] or sorted(REPO_ROOT.glob("diagrams/*/*.md"))
    known = known_icons()
    total, problems = 0, []
    for page in pages:
        count, found = check(page, known)
        total += count
        problems += found
    for p in problems:
        print(f"FAIL {p}")
    print(f"{'PASS' if not problems else 'FAIL'}: {len(pages)} pages, {total} icon references, "
          f"{len(problems)} unknown")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
