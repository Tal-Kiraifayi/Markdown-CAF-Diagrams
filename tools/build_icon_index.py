"""Build the icon-name index an AI assistant is given, from icons/manifest.csv.

Usage: python tools/build_icon_index.py [--check]
Writes docs/adoption/icon-index.csv (name,file) and refreshes the same rows inside the starter
prompt, between its BEGIN ICON INDEX and END ICON INDEX lines. With --check, writes nothing and
exits 1 when either file is out of date. Standard library only (Python 3.11+).
"""

from __future__ import annotations

import csv
import io
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "icons" / "manifest.csv"
INDEX = REPO_ROOT / "docs" / "adoption" / "icon-index.csv"
PROMPT = REPO_ROOT / "docs" / "adoption" / "starter-prompt.md"
BLOCK = re.compile(r"(BEGIN ICON INDEX\n)(.*?)(END ICON INDEX)", re.S)


def display_name(file: str) -> str:
    """A short human name for an icon file, for example 'Virtual Networks' or 'Desktop Tower'."""
    stem = Path(file).stem
    stem = re.sub(r"^\d+-icon-service-", "", stem)              # Azure: 10061-icon-service-Virtual-Networks
    stem = re.sub(r"^ic_fluent_(.+)_\d+_(filled|regular)$", r"\1", stem)  # Fluent: ic_fluent_router_24_filled
    stem = re.sub(r" color icon$", "", stem)                       # Entra: Microsoft Entra ID color icon
    words = re.split(r"[-_]", stem)
    return " ".join(w[:1].upper() + w[1:] for w in words if w)


def index_rows() -> list[tuple[str, str]]:
    with MANIFEST.open(newline="", encoding="utf-8") as fh:
        files = [row["file"] for row in csv.DictReader(fh)]
    return sorted(((display_name(f), f) for f in files), key=lambda r: (r[1].split("/")[1], r[0]))


def index_csv(rows: list[tuple[str, str]]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["name", "file"])
    writer.writerows(rows)
    return out.getvalue()


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] and not check:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    text = index_csv(index_rows())
    prompt = PROMPT.read_text(encoding="utf-8")
    if not BLOCK.search(prompt):
        print(f"FAIL {PROMPT.relative_to(REPO_ROOT).as_posix()} has no BEGIN/END ICON INDEX block", file=sys.stderr)
        return 1
    new_prompt = BLOCK.sub(lambda m: m.group(1) + text + m.group(3), prompt, count=1)
    stale = [p for p, new in ((INDEX, text), (PROMPT, new_prompt))
             if not p.is_file() or p.read_text(encoding="utf-8") != new]
    for p in stale:
        shown = p.relative_to(REPO_ROOT).as_posix()
        if check:
            print(f"FAIL {shown} is out of date: run python tools/build_icon_index.py", file=sys.stderr)
        else:
            p.write_text(new_prompt if p == PROMPT else text, encoding="utf-8", newline="\n")
            print(f"wrote {shown}")
    if not stale:
        print(f"icon index up to date ({text.count(chr(10)) - 1} icons)")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
