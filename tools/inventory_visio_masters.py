"""Inventory the masters in Microsoft's 365 Visio stencils (.vssx) and match each
icon master to its SVG twin in Microsoft's 365 SVG icon download.

Usage: python -I tools/inventory_visio_masters.py <m365-visio dir> <m365-svg dir> <out.csv> [pixel results]

The optional pixel results are the TSV that build_compare_page.py's page prints:
each master rendered by the prototype converter and matched by pixels against
every SVG of its colour family. With it, the twin is decided by pixels, and the
name match is kept beside it for comparison.

Reads the packages as zip files (data only); runs nothing from them.
"""
import csv
import difflib
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"v": "http://schemas.microsoft.com/office/visio/2012/main"}
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

# Stencil prefix -> colour theme (the brief's four families).
THEMES = (("msftblue", "msftblue"), ("teamspurple", "teamspurple"),
          ("productcolors", "productcolors"))

# Colour family -> m365-svg folders per shade.
SVG_FOLDERS = {
    "Microsoft Blue": {"light": "Microsoft Blue/48x48 Light Blue Icon",
                       "grey": "Microsoft Blue/48x48 Grey & Blue Icon",
                       "dark": "Microsoft Blue/48x48 Dark Blue Icon"},
    "Teams Purple": {"light": "Teams Purple/48x48 Light Purple Icon",
                     "grey": "Teams Purple/48x48 Grey & Purple Icon",
                     "dark": "Teams Purple/48x48 Dark Purple Icon"},
}
# Product-colour folders hold all shades in one folder, as Name_Light/_Gray/_Dark.
PRODUCT_FOLDERS = {
    "Microsoft Purple": "Microsoft Purple/48x48 SVG Icons",
    "Planner Green": "Planner Green/48x48 SVG Icons",
    "Project Green": "Project Green/48x48 SVG Icons",
    "SharePoint Teal": "SharePoint Teal/48x48 SVG Icon",
}
COLOUR_WORDS = r"(light|dark|blue|purple|grey|gray|green|teal|microsoft|planner|project|sharepoint|purpledark)"
TYPO_FIXES = {"mulitple": "multiple", "organizaton": "organization",
              "are": "area", "clockwiser": "clockwise"}


def helper_kind(stencil, name):
    """Return '' for an icon, else the kind of layout/helper master."""
    n = name.lower()
    if "palette" in n or n.startswith("theme colors") or n.endswith("theme"):
        return "palette"
    if "clip0_" in n:
        return "artifact (clip path left in stencil)"
    if stencil.startswith("Color Palettes"):
        return "palette"
    if stencil.startswith("Example Diagrams"):
        return "example diagram"
    if stencil.startswith("Basic Shapes"):
        if "connector" in n or "line" in n:
            return "connector/line"
        if "background" in n:
            return "background"
        return "layout shape"
    if not re.sub(r"[-\s.]*(dark|light)?\s*pu\s*$", "", n).strip():
        return "artifact (unnamed fragment)"
    return ""


def theme_of(stencil):
    for prefix, theme in THEMES:
        if stencil.startswith(prefix):
            return theme
    return "basic"


def shade_of(name):
    n = name.lower().replace("_", " ")
    if re.search(r"\bdark", n):
        return "dark"
    if re.search(r"\blight\b", n):
        return "light"
    if re.search(r"gr[ae]y", n):
        return "grey"
    if re.search(r"\b(blue|purple|green|teal)\s*$", n.strip(" .0123456789")):
        return "light"
    return "dark"  # concepts stencils: the unsuffixed name is the dark variant


def product_family(name):
    words = set(re.findall(r"[a-z]+", name.lower()))
    for fam in PRODUCT_FOLDERS:
        if set(fam.lower().split()) <= words:
            return fam
    return ""


def base_name(name):
    n = name.lower().replace("_", " ")
    n = re.sub(r"\.\d+$", "", n.strip())          # Visio duplicate suffix .11
    n = re.sub(r"^(b\d+|maste)\s*", "", n.strip())
    for wrong, right in TYPO_FIXES.items():
        n = re.sub(rf"\b{wrong}\b", right, n)
    n = re.sub(r"\bltr\b", "", n)
    n = re.sub(rf"\b{COLOUR_WORDS}\b", " ", n)
    n = re.sub(r"[-/._]+", " ", n)
    return re.sub(r"\s+", " ", n).strip()


def svg_base(path):
    return base_name(Path(path).stem)


def tokens(text):
    return frozenset(text.split())


def svg_shade(path):
    m = re.search(r"_(light|dark|gray|grey)$", Path(path).stem.lower())
    return {"gray": "grey"}.get(m.group(1), m.group(1)) if m else ""


def candidates(svg_root, theme, name, shade):
    """SVG files of the same colour family and shade."""
    if theme == "msftblue":
        folder = SVG_FOLDERS["Microsoft Blue"][shade]
    elif theme == "teamspurple":
        folder = SVG_FOLDERS["Teams Purple"][shade]
    elif theme == "productcolors":
        fam = product_family(name)
        if not fam:
            return []
        files = sorted((svg_root / PRODUCT_FOLDERS[fam]).glob("*.svg"))
        return [f for f in files if svg_shade(f) in (shade, "")]
    else:
        return []
    return sorted((svg_root / folder).glob("*.svg"))


def similarity(want, have):
    """Token-set match first (word order and duplicates ignored), then spelling."""
    a, b = tokens(want), tokens(have)
    jaccard = len(a & b) / len(a | b) if a | b else 0.0
    if a and b and (a <= b or b <= a):
        jaccard = max(jaccard, 0.85)
    spelling = difflib.SequenceMatcher(None, " ".join(sorted(a)), " ".join(sorted(b))).ratio()
    return 0.6 * jaccard + 0.4 * spelling


def confidence(want, have):
    """high: same words; medium: one name's words contain the other's;
    low: best guess with no containment."""
    a, b = tokens(want), tokens(have)
    if a == b:
        return "high"
    if a and b and (a <= b or b <= a):
        return "medium"
    return "low"


def best_twin(svg_root, theme, name, shade):
    want = base_name(name)
    best, score = None, 0.0
    for f in candidates(svg_root, theme, name, shade):
        s = similarity(want, svg_base(f))
        if s > score:
            best, score = f, s
    if best is None or score < 0.5:
        return "", f"{score:.2f}" if best else "", "none"
    return best.relative_to(svg_root).as_posix(), f"{score:.2f}", confidence(want, svg_base(best))


def drawing_of(xml_bytes, rels):
    root = ET.fromstring(xml_bytes)
    shapes = root.findall(".//v:Shape", NS)
    groups = sum(1 for s in shapes if s.get("Type") == "Group")
    foreign = root.findall(".//v:ForeignData", NS)
    rows = sorted({r.get("T") for r in root.findall(".//v:Section[@N='Geometry']/v:Row", NS)})
    gradient = any(c.get("V") == "1" for c in root.findall(".//v:Cell[@N='FillGradientEnabled']", NS))
    images = []
    for fd in foreign:
        rel = fd.find("v:Rel", NS)
        target = rels.get(rel.get(REL_NS + "id"), "") if rel is not None else ""
        images.append(f"{fd.get('ForeignType')}:{Path(target).suffix.lstrip('.').upper() or '?'}")
    if images:
        method = "embedded image " + "+".join(sorted(set(images)))
    elif groups:
        method = "grouped Visio geometry"
    else:
        method = "Visio geometry only"
    return method, len(shapes), groups, " ".join(rows), gradient


def master_rels(z, n):
    relpath = f"visio/masters/_rels/{Path(n).name}.rels"
    if relpath not in z.namelist():
        return {}
    r = ET.fromstring(z.read(relpath))
    return {e.get("Id"): e.get("Target") for e in r}


def load_pixel_results(path):
    import html
    res = {}
    if not path:
        return res
    text = open(path, encoding="utf-8").read()
    m = re.search(r'<pre id="result">(.*?)</pre>', text, re.S)
    for line in html.unescape(m.group(1) if m else text).splitlines():
        p = line.split("\t")
        if len(p) >= 2 and "|" in p[0]:
            res[p[0]] = p
    return res


TIE_IOU = 0.002


def decide(row, pix):
    """Pick the twin and its confidence from the name match and the pixel match."""
    name_twin = row["svg_twin"]
    if not pix:
        return name_twin, "", "", "name only (not rendered)"
    if pix[1] != "ok":
        return name_twin, "", "", "name only (prototype cannot render: custom fill pattern)"
    best, iou, cd = pix[2], float(pix[3]), float(pix[4])
    second, iou2, cd2 = ((pix[5], float(pix[6]), float(pix[7])) if len(pix) > 7 and pix[6]
                         else ("", 0.0, 255.0))
    if (best != name_twin and second == name_twin and iou - iou2 <= TIE_IOU
            and abs(cd - cd2) < 1):
        best = name_twin            # identical art in two files: keep the named one
    if iou >= 0.95 and cd < 5:
        conf = "verified by pixels" if best == name_twin else "verified by pixels; stencil name is wrong"
    elif iou >= 0.85 and cd < 5:
        conf = "likely (thin shapes: resampling lowers the score)" if best == name_twin else "likely; stencil name is wrong (checked by eye)"
    else:
        conf = "no twin found"
    return best, f"{iou:.3f}", f"{cd:.1f}", conf


def main(visio_dir, svg_dir, out_csv, pixel_results=""):
    visio_dir, svg_root = Path(visio_dir), Path(svg_dir)
    pixels = load_pixel_results(pixel_results)
    out = []
    for pkg in sorted(visio_dir.glob("*.vssx")):
        z = zipfile.ZipFile(pkg)
        rels = ET.fromstring(z.read("visio/masters/_rels/masters.xml.rels"))
        rid = {e.get("Id"): "visio/masters/" + e.get("Target") for e in rels}
        masters = ET.fromstring(z.read("visio/masters/masters.xml"))
        for m in masters.findall("v:Master", NS):
            name = m.get("NameU") or m.get("Name") or ""
            part = rid[m.find("v:Rel", NS).get(REL_NS + "id")]
            method, nshapes, ngroups, rows, grad = drawing_of(z.read(part), master_rels(z, part))
            theme = theme_of(pkg.name)
            kind = helper_kind(pkg.name, name)
            pix = pixels.get(f"{pkg.stem}|{m.get('ID')}")
            notes = []
            if kind.startswith("artifact") and pix and pix[1] == "ok" and float(pix[3]) >= 0.9:
                notes.append(f"art of {Path(pix[2]).stem} ({Path(pix[2]).parent.name})")
                if "fragment" in kind:   # an icon whose name was lost: treat it as an icon
                    kind = ""
                    notes.append("name lost in the stencil")
                else:
                    notes.append("custom fill pattern used by the Panel Left Header masters")
            row = {"stencil": pkg.stem, "master": name.strip(), "master_id": m.get("ID"),
                   "colour_theme": theme, "role": "helper" if kind else "icon",
                   "helper_kind": kind, "drawing": method, "shapes": nshapes,
                   "groups": ngroups, "geometry_rows": rows,
                   "gradient_fill": "yes" if grad else "no"}
            if kind:
                row.update(shade_by_name="", base_name="", name_match_twin="",
                           name_match_score="", name_match_confidence="n/a", svg_twin="",
                           pixel_iou="", pixel_colour_diff="", twin_confidence="n/a",
                           svg_source="not needed: layout or helper, drawn by the diagram script")
            else:
                shade = shade_of(name)
                twin, score, nconf = best_twin(svg_root, theme, name, shade)
                final, iou, cd, tconf = decide({"svg_twin": twin}, pix)
                if final and final != twin:
                    notes.append(f"pixels say {Path(final).stem} ({Path(final).parent.name})")
                row.update(shade_by_name=shade, base_name=base_name(name),
                           name_match_twin=twin, name_match_score=score,
                           name_match_confidence=nconf, svg_twin=final, pixel_iou=iou,
                           pixel_colour_diff=cd, twin_confidence=tconf,
                           svg_source=("Microsoft 365 icons download, SVG set" if final
                                       else "none found"))
            row["notes"] = "; ".join(notes)
            out.append(row)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} masters written to {out_csv}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
