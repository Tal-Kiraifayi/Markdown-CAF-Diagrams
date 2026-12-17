"""Insert or update the style-rules comment block at the top of every diagram page.

Usage: python tools/style_block.py [--check]
The rules come from the text block in docs/adoption/style-rules.md. Each target page gets them as
one HTML comment, first in the file. Targets: every diagrams/*/*.md, including the demo
templates diagrams/demo_azure-cloud and diagrams/demo_home-lab.
With --check, writes nothing and exits 1 on any drift, or when a page's HTML comments are
unbalanced outside code fences (a "-->" inside a comment ends it early and shows the rest). Standard library only (Python 3.11+).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE = REPO_ROOT / "docs" / "adoption" / "style-rules.md"
BEGIN = "<!-- CAF STYLE RULES (generated from docs/adoption/style-rules.md by tools/style_block.py; edit the source, not this copy)"
END = "END CAF STYLE RULES -->"
EXISTING = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n*", re.S)


def rules_text() -> str:
    match = re.search(r"```text\n(.*?)```", SOURCE.read_text(encoding="utf-8"), re.S)
    if not match:
        raise SystemExit(f"FAIL no ```text block in {SOURCE.relative_to(REPO_ROOT).as_posix()}")
    text = match.group(1)
    if "--" in text:
        raise SystemExit("FAIL the rules contain '--', which would end the HTML comment early")
    return text


def block() -> str:
    return f"{BEGIN}\n{rules_text()}{END}\n\n"


def with_block(page: str, blk: str) -> str:
    return blk + EXISTING.sub("", page, count=1).lstrip("\n")


FENCE = re.compile(r"^(`{3,}|~{3,}).*?^\1\s*$", re.S | re.M)


def comments_balanced(page: str) -> bool:
    prose = FENCE.sub("", page)
    return prose.count("<!--") == prose.count("-->")


def targets() -> list[Path]:
    return sorted(REPO_ROOT.glob("diagrams/*/*.md"))


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] and not check:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    blk = block()
    drift = []
    for path in targets():
        page = path.read_text(encoding="utf-8")
        new = with_block(page, blk)
        if new != page:
            drift.append(path)
            if not check:
                path.write_text(new, encoding="utf-8", newline="\n")
    shown = [p.relative_to(REPO_ROOT).as_posix() for p in drift]
    if check:
        for s in shown:
            print(f"FAIL {s}: style-rules block differs from docs/adoption/style-rules.md", file=sys.stderr)
        unbalanced = [p.relative_to(REPO_ROOT).as_posix() for p in targets()
                      if not comments_balanced(p.read_text(encoding="utf-8"))]
        for u in unbalanced:
            print(f"FAIL {u}: HTML comments unbalanced outside code fences", file=sys.stderr)
        ok = not drift and not unbalanced
        print(f"{'PASS' if ok else 'FAIL'}: {len(targets())} pages, block of {blk.count(chr(10)) - 1} lines")
        return 0 if ok else 1
    for s in shown:
        print(f"wrote {s}")
    print(f"{len(targets())} pages, {len(shown)} updated")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
