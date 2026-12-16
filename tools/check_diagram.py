"""Check a built diagram SVG.

Usage: python tools/check_diagram.py diagrams/<name>/diagram.svg [...]
Exit code 0 when every check passes, 1 otherwise. Standard library only (Python 3.11+).

Checks:
  1. The SVG is well-formed XML with an <svg> root.
  2. No scripts, event handlers, foreignObject or external references: every href is a
     same-document fragment (#id) or a data:image/svg+xml;base64 URI, and every url(...) is url(#id).
  3. Every embedded icon decodes to bytes whose SHA-256 is listed in icons/manifest.csv,
     and every icon file in the manifest still has the listed SHA-256 on disk.
  4. The diagram carries a title, a version and a date (Well-Architected diagram guidance).
"""

from __future__ import annotations

import base64
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "icons" / "manifest.csv"
SVG_NS = "{http://www.w3.org/2000/svg}"
DATA_PREFIX = "data:image/svg+xml;base64,"
FORBIDDEN_TAGS = {"script", "foreignObject", "iframe", "object", "embed", "audio", "video"}
URL_FUNC = re.compile(r"url\(\s*['\"]?([^)'\"]*)['\"]?\s*\)")


def local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def load_manifest() -> tuple[dict[str, str], list[str]]:
    """Return {sha256: file} and a list of problems found checking files on disk."""
    by_hash: dict[str, str] = {}
    problems: list[str] = []
    with MANIFEST.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            path = REPO_ROOT / row["file"]
            if not path.is_file():
                problems.append(f"manifest file missing: {row['file']}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != row["sha256"]:
                problems.append(f"manifest hash mismatch on disk: {row['file']}")
            by_hash[row["sha256"]] = row["file"]
    return by_hash, problems


def check(svg_path: Path, by_hash: dict[str, str]) -> list[str]:
    problems: list[str] = []
    raw = svg_path.read_bytes()
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"not well-formed XML: {exc}"]
    if root.tag != f"{SVG_NS}svg":
        problems.append(f"root element is {root.tag}, expected svg")

    icons = 0
    for el in root.iter():
        tag = local(el.tag)
        if tag in FORBIDDEN_TAGS:
            problems.append(f"forbidden element <{tag}>")
        for name, value in el.attrib.items():
            attr = local(name)
            if attr.lower().startswith("on"):
                problems.append(f"event handler attribute {attr} on <{tag}>")
            if attr == "href":
                if value.startswith("#"):
                    continue
                if not value.startswith(DATA_PREFIX):
                    problems.append(f"external or non-icon href on <{tag}>: {value[:60]}")
                    continue
                try:
                    data = base64.b64decode(value[len(DATA_PREFIX):], validate=True)
                except ValueError:
                    problems.append(f"undecodable base64 icon on <{tag}>")
                    continue
                digest = hashlib.sha256(data).hexdigest()
                if digest not in by_hash:
                    problems.append(f"embedded icon not in manifest (sha256 {digest[:16]}...)")
                icons += 1
            for ref in URL_FUNC.findall(value):
                if not ref.startswith("#"):
                    problems.append(f"external url() in {attr} on <{tag}>: {ref[:60]}")
        if tag == "style" and el.text:
            if "@import" in el.text:
                problems.append("@import in <style>")
            for ref in URL_FUNC.findall(el.text):
                if not ref.startswith("#"):
                    problems.append(f"external url() in <style>: {ref[:60]}")

    texts = " ".join("".join(t.itertext()) for t in root.iter(f"{SVG_NS}text"))
    title = root.find(f"{SVG_NS}title")
    if title is None or not (title.text or "").strip():
        problems.append("no <title>")
    elif title.text.strip() not in texts:
        problems.append("title not drawn on the diagram")
    if not re.search(r"Version \S+", texts):
        problems.append("no version drawn on the diagram")
    if not re.search(r"\d{4}-\d{2}-\d{2}", texts):
        problems.append("no date drawn on the diagram")

    if icons == 0:
        problems.append("no embedded icons found")
    shown = svg_path.relative_to(REPO_ROOT).as_posix() if svg_path.is_relative_to(REPO_ROOT) else svg_path.name
    print(f"{shown}: {len(raw)} bytes, {icons} embedded icons, "
          f"{len(problems)} problems")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    by_hash, problems = load_manifest()
    print(f"icons/manifest.csv: {len(by_hash)} icons, {len(problems)} problems on disk")
    for arg in argv[1:]:
        problems += check(Path(arg).resolve(), by_hash)
    for p in problems:
        print(f"FAIL {p}")
    print("PASS" if not problems else "FAIL")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
