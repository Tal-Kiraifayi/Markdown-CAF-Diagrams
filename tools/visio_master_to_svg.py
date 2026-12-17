"""Prototype: convert Visio stencil masters (.vssx) to SVG from ShapeSheet geometry.

Usage:
  python -I tools/visio_master_to_svg.py <stencil.vssx> <out dir> [master name ...]

With no master names, every master in the stencil is converted. Output files are
named after the master. Reads the package as a zip (data only); runs nothing from it.

Covers what Microsoft's 365 stencils use: MoveTo, LineTo, RelMoveTo, RelLineTo,
RelCubBezTo, Ellipse, EllipticalArcTo (plus ArcTo, RelQuadBezTo for safety),
group transforms (pin, angle, flips), literal and indexed colours, fill and line
transparency, NoFill/NoLine/NoShow, and the stylesheet chain for line and fill.
Not covered: NURBSTo, PolylineTo, InfiniteLine, gradients, shadows, text,
patterns other than solid, theme formulas that are not already evaluated.
"""
import math
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

V = "{http://schemas.microsoft.com/office/visio/2012/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PX_PER_IN = 96.0

# Visio's built-in colour indexes 0-23.
VISIO_COLOURS = ["#000000", "#FFFFFF", "#FF0000", "#00FF00", "#0000FF", "#FFFF00",
                 "#FF00FF", "#00FFFF", "#800000", "#008000", "#000080", "#808000",
                 "#800080", "#008080", "#C0C0C0", "#E6E6E6", "#CDCDCD", "#B3B3B3",
                 "#9A9A9A", "#808080", "#666666", "#4D4D4D", "#333333", "#1A1A1A"]
FILL_CELLS = ("FillForegnd", "FillForegndTrans", "FillPattern")
LINE_CELLS = ("LineColor", "LineColorTrans", "LinePattern", "LineWeight", "LineCap")


# ---------- affine matrices: (a, b, c, d, e, f) maps (x, y) -> (a x + c y + e, b x + d y + f)
def mat_mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D,
            a * E + c * F + e, b * E + d * F + f)


def apply(m, x, y):
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f


def local_to_parent(cells):
    """Visio: parent = T(Pin) . R(Angle) . Flip . T(-LocPin)."""
    pin_x, pin_y = num(cells, "PinX"), num(cells, "PinY")
    loc_x, loc_y = num(cells, "LocPinX"), num(cells, "LocPinY")
    ang = num(cells, "Angle")
    fx = -1.0 if num(cells, "FlipX") else 1.0
    fy = -1.0 if num(cells, "FlipY") else 1.0
    cos, sin = math.cos(ang), math.sin(ang)
    m = (1, 0, 0, 1, pin_x, pin_y)
    m = mat_mul(m, (cos, sin, -sin, cos, 0, 0))
    m = mat_mul(m, (fx, 0, 0, fy, 0, 0))
    return mat_mul(m, (1, 0, 0, 1, -loc_x, -loc_y))


# ---------- cells and styles
def cells_of(elem):
    return {c.get("N"): c.get("V") for c in elem.findall(V + "Cell")}


def num(cells, name, default=0.0):
    try:
        return float(cells.get(name, default))
    except (TypeError, ValueError):
        return default


class Styles:
    """Document stylesheets, resolved through their LineStyle/FillStyle parents."""

    def __init__(self, document_xml, colours):
        root = ET.fromstring(document_xml)
        self.sheets = {}
        for s in root.iter(V + "StyleSheet"):
            self.sheets[s.get("ID")] = (cells_of(s), s.get("LineStyle"), s.get("FillStyle"))
        self.colours = colours

    def lookup(self, style_id, name, parent_kind):
        seen = set()
        while style_id is not None and style_id in self.sheets and style_id not in seen:
            seen.add(style_id)
            cells, line_parent, fill_parent = self.sheets[style_id]
            if name in cells:
                return cells[name]
            style_id = line_parent if parent_kind == "line" else fill_parent
        return None


def colour(value, colours):
    if value is None:
        return None
    if value.startswith("#"):
        return value.lower()
    if re.fullmatch(r"\d+", value):
        i = int(value)
        if i < len(VISIO_COLOURS):
            return VISIO_COLOURS[i].lower()
        return colours.get(i, "#000000").lower()
    m = re.fullmatch(r"RGB\((\d+),\s*(\d+),\s*(\d+)\)", value)
    if m:
        return "#%02x%02x%02x" % tuple(int(g) for g in m.groups())
    return None  # unevaluated theme formula: not supported


# ---------- geometry
def ellipse_from_rows(cx, cy, a, b, c, d):
    """Visio Ellipse row: centre, a point on one axis (A,B), a point on the other (C,D)."""
    return cx, cy, (a, b), (c, d)


def elliptical_arc(p0, p1, ctl, angle, ratio):
    """Return SVG arc params for Visio EllipticalArcTo (end p1, point on arc ctl,
    major axis angle, ratio = major/minor), or None for a straight line."""
    cos, sin = math.cos(-angle), math.sin(-angle)

    def to_circle(p):
        x, y = p
        xr, yr = x * cos - y * sin, x * sin + y * cos
        return xr, yr * ratio

    a, b, c = to_circle(p0), to_circle(ctl), to_circle(p1)
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    if abs(d) < 1e-12:
        return None
    ux = ((a[0] ** 2 + a[1] ** 2) * (b[1] - c[1]) + (b[0] ** 2 + b[1] ** 2) * (c[1] - a[1])
          + (c[0] ** 2 + c[1] ** 2) * (a[1] - b[1])) / d
    uy = ((a[0] ** 2 + a[1] ** 2) * (c[0] - b[0]) + (b[0] ** 2 + b[1] ** 2) * (a[0] - c[0])
          + (c[0] ** 2 + c[1] ** 2) * (b[0] - a[0])) / d
    r = math.hypot(a[0] - ux, a[1] - uy)
    cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    sweep_ccw = cross > 0          # in y-up space
    ang = lambda p: math.atan2(p[1] - uy, p[0] - ux)
    span = (ang(c) - ang(a)) % (2 * math.pi)
    if not sweep_ccw:
        span = 2 * math.pi - span
    large = span > math.pi
    return r, r / ratio if ratio else r, angle, large, sweep_ccw


class PathBuilder:
    """Collects SVG path data in page pixels (y down) from local Visio inches (y up)."""

    def __init__(self, to_page, page_h):
        self.m, self.page_h, self.d = to_page, page_h, []
        self.scale = math.sqrt(abs(to_page[0] * to_page[3] - to_page[1] * to_page[2]))
        self.det_sign = 1 if (to_page[0] * to_page[3] - to_page[1] * to_page[2]) >= 0 else -1

    def pt(self, x, y):
        X, Y = apply(self.m, x, y)
        return X * PX_PER_IN, (self.page_h - Y) * PX_PER_IN

    def cmd(self, op, *pts):
        coords = " ".join("%.3f %.3f" % self.pt(*p) for p in pts)
        self.d.append(f"{op}{coords}")


def geometry_to_path(shape, cells, builder):
    w, h = num(cells, "Width"), num(cells, "Height")
    unsupported = set()
    drawn_sections = []
    for sec in shape.findall(V + "Section"):
        if sec.get("N") != "Geometry":
            continue
        sc = cells_of(sec)
        if num(sc, "NoShow"):
            continue
        builder.d = []
        cur = (0.0, 0.0)
        start = None
        for row in sec.findall(V + "Row"):
            if row.get("Del") == "1":
                continue
            t, rc = row.get("T"), cells_of(row)
            x, y = num(rc, "X"), num(rc, "Y")
            if t == "MoveTo":
                cur = start = (x, y); builder.cmd("M", cur)
            elif t == "RelMoveTo":
                cur = start = (x * w, y * h); builder.cmd("M", cur)
            elif t == "LineTo":
                cur = (x, y); builder.cmd("L", cur)
            elif t == "RelLineTo":
                cur = (x * w, y * h); builder.cmd("L", cur)
            elif t == "RelCubBezTo":
                c1 = (num(rc, "A") * w, num(rc, "B") * h)
                c2 = (num(rc, "C") * w, num(rc, "D") * h)
                cur = (x * w, y * h); builder.cmd("C", c1, c2, cur)
            elif t == "RelQuadBezTo":
                c1 = (num(rc, "A") * w, num(rc, "B") * h)
                cur = (x * w, y * h); builder.cmd("Q", c1, cur)
            elif t == "Ellipse":
                ctr = (x, y)
                p_a = (num(rc, "A"), num(rc, "B"))
                p_c = (num(rc, "C"), num(rc, "D"))
                # Approximate with four cubic quarter arcs through the axis points.
                k = 0.5522847498
                va = (p_a[0] - ctr[0], p_a[1] - ctr[1])
                vc = (p_c[0] - ctr[0], p_c[1] - ctr[1])
                pts = [(ctr[0] + va[0], ctr[1] + va[1]), (ctr[0] + vc[0], ctr[1] + vc[1]),
                       (ctr[0] - va[0], ctr[1] - va[1]), (ctr[0] - vc[0], ctr[1] - vc[1])]
                tang = [vc, (-va[0], -va[1]), (-vc[0], -vc[1]), va]
                builder.cmd("M", pts[0])
                for i in range(4):
                    p, q = pts[i], pts[(i + 1) % 4]
                    t1, t2 = tang[i], tang[(i + 1) % 4]
                    c1 = (p[0] + k * t1[0], p[1] + k * t1[1])
                    c2 = (q[0] - k * t2[0], q[1] - k * t2[1])
                    builder.cmd("C", c1, c2, q)
                builder.d.append("Z")
            elif t in ("EllipticalArcTo", "ArcTo"):
                end = (x, y)
                if t == "ArcTo":   # A = sagitta (bow); convert to a mid-point on the arc
                    bow = num(rc, "A")
                    mx, my = (cur[0] + x) / 2, (cur[1] + y) / 2
                    dx, dy = x - cur[0], y - cur[1]
                    ln = math.hypot(dx, dy) or 1
                    ctl, ang, ratio = (mx - dy / ln * bow, my + dx / ln * bow), 0.0, 1.0
                else:
                    ctl, ang, ratio = (num(rc, "A"), num(rc, "B")), num(rc, "C"), num(rc, "D", 1.0)
                arc = elliptical_arc(cur, end, ctl, ang, ratio or 1.0)
                if arc is None:
                    builder.cmd("L", end)
                else:
                    rx, ry, a, large, ccw = arc
                    # Map radii to page pixels (uniform scale assumed) and flip sweep for y-down.
                    sx = builder.scale * PX_PER_IN
                    sweep = (0 if ccw else 1) if builder.det_sign > 0 else (1 if ccw else 0)
                    ex, ey = builder.pt(*end)
                    builder.d.append("A%.3f %.3f %.3f %d %d %.3f %.3f" % (
                        rx * sx, ry * sx, -math.degrees(a), int(large), sweep, ex, ey))
                cur = end
            else:
                unsupported.add(t)
        drawn_sections.append((" ".join(builder.d), num(sc, "NoFill"), num(sc, "NoLine")))
    return drawn_sections, unsupported


def resolve(shape_cells, styles, shape, name):
    if name in shape_cells and shape_cells[name] not in (None, "Themed"):
        return shape_cells[name]
    kind = "fill" if name in FILL_CELLS else "line"
    style = shape.get("FillStyle" if kind == "fill" else "LineStyle")
    return styles.lookup(style, name, kind)


def shape_to_svg(shape, parent_m, page_h, styles, out, unsupported):
    cells = cells_of(shape)
    m = mat_mul(parent_m, local_to_parent(cells))
    builder = PathBuilder(m, page_h)
    sections, uns = geometry_to_path(shape, cells, builder)
    unsupported |= uns
    if sections:
        fill = colour(resolve(cells, styles, shape, "FillForegnd"), styles.colours)
        pattern = int(float(resolve(cells, styles, shape, "FillPattern") or 1))
        if pattern > 1:   # 2-40 hatches, 254+ custom pattern masters: not converted
            unsupported.add(f"FillPattern={pattern}")
        fill_on = pattern == 1 and fill
        fill_op = 1 - float(resolve(cells, styles, shape, "FillForegndTrans") or 0)
        line = colour(resolve(cells, styles, shape, "LineColor"), styles.colours)
        line_on = (float(resolve(cells, styles, shape, "LinePattern") or 1) != 0) and line
        line_op = 1 - float(resolve(cells, styles, shape, "LineColorTrans") or 0)
        weight = float(resolve(cells, styles, shape, "LineWeight") or 0.01) * PX_PER_IN
        filled = " ".join(d for d, nofill, _ in sections if not nofill and d)
        stroked = " ".join(d for d, _, noline in sections if not noline and d)
        if fill_on and filled:
            op = f' fill-opacity="{fill_op:.3g}"' if fill_op < 1 else ""
            out.append(f'<path d="{filled}" fill="{fill}"{op} fill-rule="evenodd"/>')
        if line_on and stroked:
            op = f' stroke-opacity="{line_op:.3g}"' if line_op < 1 else ""
            out.append(f'<path d="{stroked}" fill="none" stroke="{line}"{op} '
                       f'stroke-width="{weight:.3f}" stroke-linecap="round" stroke-linejoin="round"/>')
    kids = shape.find(V + "Shapes")
    if kids is not None:
        for child in kids.findall(V + "Shape"):
            shape_to_svg(child, m, page_h, styles, out, unsupported)


def master_to_svg(master_xml, page_w, page_h, styles):
    """The view box is the union of the top-level shapes' alignment boxes, as Visio
    uses when it drops a master: some masters sit far off their own page."""
    root = ET.fromstring(master_xml)
    out, unsupported, corners = [], set(), []
    for shape in root.find(V + "Shapes").findall(V + "Shape"):
        cells = cells_of(shape)
        m = local_to_parent(cells)
        w, h = num(cells, "Width"), num(cells, "Height")
        for x, y in ((0, 0), (w, 0), (0, h), (w, h)):
            X, Y = apply(m, x, y)
            corners.append((X * PX_PER_IN, (page_h - Y) * PX_PER_IN))
        shape_to_svg(shape, (1, 0, 0, 1, 0, 0), page_h, styles, out, unsupported)
    if corners:
        x0, y0 = min(c[0] for c in corners), min(c[1] for c in corners)
        x1, y1 = max(c[0] for c in corners), max(c[1] for c in corners)
    else:
        x0, y0, x1, y1 = 0, 0, page_w * PX_PER_IN, page_h * PX_PER_IN
    w, h = x1 - x0, y1 - y0
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}" height="{h:.2f}" '
           f'viewBox="{x0:.3f} {y0:.3f} {w:.3f} {h:.3f}">' + "".join(out) + "</svg>\n")
    return svg, unsupported


def load_stencil(path):
    z = zipfile.ZipFile(path)
    doc = z.read("visio/document.xml")
    droot = ET.fromstring(doc)
    colours = {int(c.get("IX")): c.get("RGB") for c in droot.iter(V + "ColorEntry")}
    styles = Styles(doc, colours)
    rels = ET.fromstring(z.read("visio/masters/_rels/masters.xml.rels"))
    rid = {e.get("Id"): "visio/masters/" + e.get("Target") for e in rels}
    masters = []
    for m in ET.fromstring(z.read("visio/masters/masters.xml")).findall(V + "Master"):
        page = cells_of(m.find(V + "PageSheet"))
        name = (m.get("NameU") or m.get("Name") or "").strip()
        part = rid[m.find(V + "Rel").get(R + "id")]
        masters.append((name, num(page, "PageWidth"), num(page, "PageHeight"), z.read(part)))
    return styles, masters


def safe_name(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", name).strip() or "unnamed"


def main(stencil, out_dir, *names):
    styles, masters = load_stencil(stencil)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, pw, ph, xml in masters:
        if names and name not in names:
            continue
        svg, uns = master_to_svg(xml, pw, ph, styles)
        (out / f"{safe_name(name)}.svg").write_text(svg, encoding="utf-8")
        note = f"  unsupported rows: {sorted(uns)}" if uns else ""
        print(f"{name}{note}")


if __name__ == "__main__":
    main(*sys.argv[1:])
