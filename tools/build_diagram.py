"""Build a diagram SVG from its TOML description.

Usage: python tools/build_diagram.py diagrams/<name>/diagram.toml
Writes diagram.svg beside the TOML (any file name works, for example diagram.toml.txt).
Fails without writing anything when an icon path is not listed in icons/manifest.csv. Standard library only (Python 3.11+).

Icons are embedded as data: URIs holding the original file bytes, base64-encoded (an encoding,
not compression), so each icon stays byte-identical and isolated from the others' internal ids.
The look follows Microsoft Learn's Azure Architecture Center diagrams (measured from the
hub-spoke reference diagram): Segoe UI text, dashed blue virtual network boxes, a solid blue
boundary, dotted black flow arrows and grey dotted diagnostic arrows.
Kinds added later for non-network diagrams (service, internet, group, subscription,
resource_group boxes; solid flow and dashed api lines; boxed notes) are not measured from Learn.
"""

from __future__ import annotations

import base64
import csv
import sys
import tomllib
from html import escape
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "icons" / "manifest.csv"

FONT = "'Segoe UI', 'Segoe UI Web (West European)', -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', Arial, sans-serif"

# Style sheet. Values measured from the Learn hub-spoke diagram unless noted.
STYLE = {
    "text": "#000000",
    "text_muted": "#3F3F3F",          # annotations on lines
    "text_meta": "#605E5C",           # version and date line (not in the Learn diagram)
    "vnet_stroke": "#1490DF",         # dashed 3,3 at 1px
    "region_stroke": "#4672C4",       # solid 1.5px (the Learn diagram's outer boundary)
    "onprem_stroke": "#7F7F7F",       # dashed grey; Learn uses blue here, grey keeps it distinct
    "traffic_stroke": "#000000",      # dotted 1.5px, round caps
    "diagnostic_stroke": "#A5A5A5",   # dotted 1px
    "step_fill": "#000000",
    "step_text": "#FFFFFF",
    "legend_stroke": "#C8C6C4",
    # Added for the home lab diagram (not measured from a Learn diagram).
    "service_stroke": "#7F7F7F",      # solid 1px: a host machine or a hosted service
    "internet_stroke": "#7F7F7F",     # long dashes 8,4: the internet / SaaS boundary
    "group_fill": "#F3F2F1",          # grey fill, no border: a group of related parts
    "subscription_stroke": "#4672C4", # solid 1px blue: an Azure subscription
    "rg_stroke": "#4672C4",           # dashed 6,3 blue: a resource group
    "flow_stroke": "#000000",         # solid 1.25px: a work flow
    "api_stroke": "#000000",          # dashed 6,4: calls to an API
    # Added for the network boundaries (not measured from a Learn diagram).
    "firewall_stroke": "#A4262C",     # solid 1px dark red: a firewall or router point on a boundary
    "firewall_fill": "#FDE7E9",       # light red fill for the firewall box
    "tunnel_stroke": "#4672C4",       # solid 3px blue, no arrowhead: a site-to-site VPN tunnel
    "peering_stroke": "#A5A5A5",      # solid 3px grey, no arrowhead: virtual network peering
}

# Border attributes and fill for each container kind, shared by containers and the legend.
CONTAINER_STYLES = {
    "region": (f'stroke="{STYLE["region_stroke"]}" stroke-width="1.5"', "#FFFFFF"),
    "onprem": (f'stroke="{STYLE["onprem_stroke"]}" stroke-width="1" stroke-dasharray="3 3"', "#FFFFFF"),
    "vnet": (f'stroke="{STYLE["vnet_stroke"]}" stroke-width="1" stroke-dasharray="3 3"', "#FFFFFF"),
    "subnet": (f'stroke="{STYLE["vnet_stroke"]}" stroke-width="1" stroke-dasharray="3 3"', "#FFFFFF"),
    "service": (f'stroke="{STYLE["service_stroke"]}" stroke-width="1"', "#FFFFFF"),
    "internet": (f'stroke="{STYLE["internet_stroke"]}" stroke-width="1" stroke-dasharray="8 4"', "#FFFFFF"),
    "group": ('stroke="none"', STYLE["group_fill"]),
    "subscription": (f'stroke="{STYLE["subscription_stroke"]}" stroke-width="1"', "#FFFFFF"),
    "resource_group": (f'stroke="{STYLE["rg_stroke"]}" stroke-width="1" stroke-dasharray="6 3"', "#FFFFFF"),
    "firewall": (f'stroke="{STYLE["firewall_stroke"]}" stroke-width="1"', STYLE["firewall_fill"]),
}

# Line attributes for each connection kind, shared by connections and the legend.
LINE_STYLES = {
    "traffic": (f'stroke="{STYLE["traffic_stroke"]}" stroke-width="1.5" stroke-dasharray="0 4.5" '
                f'stroke-linecap="round" marker-end="url(#arrow-traffic)"'),
    "diagnostic": (f'stroke="{STYLE["diagnostic_stroke"]}" stroke-width="1.25" stroke-dasharray="0 3.5" '
                   f'stroke-linecap="round" marker-end="url(#arrow-diagnostic)"'),
    "flow": f'stroke="{STYLE["flow_stroke"]}" stroke-width="1.25" marker-end="url(#arrow-traffic)"',
    "api": f'stroke="{STYLE["api_stroke"]}" stroke-width="1.25" stroke-dasharray="6 4" marker-end="url(#arrow-traffic)"',
    "tunnel": f'stroke="{STYLE["tunnel_stroke"]}" stroke-width="3"',
    "peering": f'stroke="{STYLE["peering_stroke"]}" stroke-width="3"',
}

ICON_SIZE = 40
CORNER_ICON_SIZE = 24
LABEL_SIZE = 12
LABEL_LINE = 14
CONTAINER_LABEL_SIZE = 12
ANNOTATION_SIZE = 10
STEP_RADIUS = 9


class SpecError(ValueError):
    """A mistake in a diagram.toml, reported as one line instead of a traceback."""


def icon_problems(spec: dict) -> list[str]:
    """Icon paths not listed in icons/manifest.csv, and icon keys used but not declared in [icons].

    Catches made-up icon names (for example from an AI assistant) before any file is read.
    """
    with MANIFEST.open(newline="", encoding="utf-8") as fh:
        known = {row["file"] for row in csv.DictReader(fh)}
    declared = spec.get("icons", {})
    problems = [f"[icons] {key} = {path!r} is not in icons/manifest.csv (see docs/adoption/icon-index.csv)"
                for key, path in declared.items() if path not in known]
    used = [(f"node {n.get('id', '?')}", n.get("icon")) for n in spec.get("nodes", [])]
    used += [(f"container {c.get('id', '?')}", c["icon"]) for c in spec.get("containers", []) if "icon" in c]
    problems += [f"{where} uses icon {key!r}, which [icons] does not declare"
                 for where, key in used if key not in declared]
    return problems


def load_icon_uri(repo_path: str) -> str:
    data = (REPO_ROOT / repo_path).read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode("ascii")


def text_block(x: float, y: float, lines: list[str], size: int, fill: str, anchor: str = "middle",
               weight: str = "normal", line_height: float | None = None) -> str:
    """Multi-line text whose first baseline is at y."""
    lh = line_height or size * 1.2
    spans = "".join(
        f'<tspan x="{x:g}" dy="{0 if i == 0 else lh:g}">{escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{spans}</text>')


def image(uri: str, cx: float, cy: float, size: float) -> str:
    return (f'<image x="{cx - size / 2:g}" y="{cy - size / 2:g}" width="{size:g}" height="{size:g}" '
            f'preserveAspectRatio="xMidYMid meet" href="{uri}"/>')


class Builder:
    def __init__(self, spec: dict):
        self.spec = spec
        self.icon_paths: dict[str, str] = spec["icons"]
        self.icon_uris: dict[str, str] = {}
        self.nodes = {n["id"]: n for n in spec.get("nodes", [])}
        self.containers = {c["id"]: c for c in spec.get("containers", []) if "id" in c}
        self.parts: list[str] = []

    def icon(self, key: str) -> str:
        if key not in self.icon_uris:
            self.icon_uris[key] = load_icon_uri(self.icon_paths[key])
        return self.icon_uris[key]

    # ------------------------------------------------------------------ containers
    def container(self, c: dict) -> None:
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        kind = c["kind"]
        if kind not in CONTAINER_STYLES:
            raise ValueError(f"unknown container kind {kind!r} in {c['id']}")
        stroke, fill = CONTAINER_STYLES[kind]
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {stroke}/>')

        corner_xy = None
        if "icon" in c:
            corner = c.get("icon_corner", "tl")
            cx = x if corner[1] == "l" else x + w
            cy = y if corner[0] == "t" else y + h
            corner_xy = (cx, cy)
            self.parts.append(image(self.icon(c["icon"]), cx, cy, CORNER_ICON_SIZE))

        if not c.get("label"):
            return  # an unlabelled box, such as a firewall stripe named by a node beside it
        label = c["label"].split("\n")
        pos = c.get("label_pos", "top-center")
        size = CONTAINER_LABEL_SIZE
        if pos == "above":
            self.parts.append(text_block(x + w / 2, y - 8 - (len(label) - 1) * size * 1.2, label, size, STYLE["text"]))
        elif pos == "top-left":
            self.parts.append(text_block(x + 10, y + 18, label, size, STYLE["text"], anchor="start"))
        elif pos == "top-center":
            self.parts.append(text_block(x + w / 2, y + 16, label, size, STYLE["text"]))
        elif pos == "icon-right":
            if corner_xy is None:
                raise ValueError(f"label_pos icon-right needs an icon in {c['id']}")
            self.parts.append(text_block(corner_xy[0] + CORNER_ICON_SIZE / 2 + 6, corner_xy[1] + 16, label, size,
                                         STYLE["text"], anchor="start"))
        else:
            raise ValueError(f"unknown label_pos {pos!r} in {c['id']}")

    # ------------------------------------------------------------------ nodes
    def node(self, n: dict) -> None:
        size = n.get("size", ICON_SIZE)
        self.parts.append(image(self.icon(n["icon"]), n["x"], n["y"], size))
        lines = n["label"].split("\n")
        self.parts.append(text_block(n["x"], n["y"] + size / 2 + LABEL_SIZE + 2, lines, LABEL_SIZE, STYLE["text"],
                                     line_height=LABEL_LINE))

    def anchor(self, node_id: str, side: str, gap: float = 6) -> tuple[float, float]:
        if node_id not in self.nodes and node_id in self.containers:
            return self.box_anchor(self.containers[node_id], side)
        if node_id not in self.nodes:
            raise SpecError(f"connection end {node_id!r} is not a node or container id")
        n = self.nodes[node_id]
        half = n.get("size", ICON_SIZE) / 2
        x, y = n["x"], n["y"]
        if side == "l":
            return x - half - gap, y
        if side == "r":
            return x + half + gap, y
        if side == "t":
            return x, y - half - gap
        if side == "b":
            label_lines = len(n["label"].split("\n"))
            return x, y + half + 4 + label_lines * LABEL_LINE + gap
        raise ValueError(f"unknown side {side!r}")

    @staticmethod
    def box_anchor(c: dict, side: str) -> tuple[float, float]:
        """The midpoint of one side of a container, so a line can join two boxes (for example a peering)."""
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        points = {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}
        if side not in points:
            raise SpecError(f"unknown side {side!r} on container {c.get('id', '?')}")
        return points[side]

    # ------------------------------------------------------------------ connections
    def connection(self, c: dict) -> None:
        if "start" in c:
            start = tuple(c["start"])
        else:
            start = self.anchor(c["from"], c.get("from_side", "r"))
        if "end" in c:
            end = tuple(c["end"])
        else:
            end = self.anchor(c["to"], c.get("to_side", "l"))
        points = [start, *[tuple(p) for p in c.get("via", [])], end]
        kind = c["kind"]
        if kind not in LINE_STYLES:
            raise ValueError(f"unknown connection kind {kind!r}")
        style = LINE_STYLES[kind]
        pts = " ".join(f"{px:g},{py:g}" for px, py in points)
        self.parts.append(f'<polyline points="{pts}" fill="none" stroke-linejoin="round" {style}/>')
        if "label" in c:
            lx, ly = c["label_at"]
            self.parts.append(self.annotation(lx, ly, c["label"]))

    @staticmethod
    def annotation(x: float, y: float, label: str) -> str:
        lines = label.split("\n")
        block = text_block(x, y, lines, ANNOTATION_SIZE, STYLE["text_muted"])
        # A white halo keeps the text readable where it sits on a line or border.
        return block.replace("<text ", '<text stroke="#FFFFFF" stroke-width="4" stroke-linejoin="round" paint-order="stroke" ', 1)

    # ------------------------------------------------------------------ notes
    def note(self, nt: dict) -> None:
        lines = nt["text"].split("\n")
        x, y, w = nt["x"], nt["y"], nt["w"]
        h = 12 + len(lines) * LABEL_LINE
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="#FFFFFF" '
                          f'stroke="{STYLE["legend_stroke"]}" stroke-width="1"/>')
        self.parts.append(text_block(x + 8, y + 17, lines, 11, STYLE["text"], anchor="start", line_height=LABEL_LINE))

    # ------------------------------------------------------------------ steps
    @staticmethod
    def step(cx: float, cy: float, number: int) -> str:
        return (f'<g><circle cx="{cx:g}" cy="{cy:g}" r="{STEP_RADIUS}" fill="{STYLE["step_fill"]}" stroke="#FFFFFF" stroke-width="1.5"/>'
                f'<text x="{cx:g}" y="{cy + 3.8:g}" font-size="11" font-weight="600" fill="{STYLE["step_text"]}" '
                f'text-anchor="middle">{number}</text></g>')

    # ------------------------------------------------------------------ legend
    def legend(self, lg: dict) -> None:
        items = lg["items"]
        x, y, w = lg["x"], lg["y"], lg["w"]
        row = 24
        h = 34 + row * len(items)
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="#FFFFFF" '
                          f'stroke="{STYLE["legend_stroke"]}" stroke-width="1"/>')
        self.parts.append(text_block(x + 12, y + 20, [lg.get("title", "Legend")], 12, STYLE["text"], anchor="start",
                                     weight="600"))
        for i, item in enumerate(items):
            cy = y + 40 + i * row
            sx, ex = x + 14, x + 58
            kind = item["kind"]
            if kind in LINE_STYLES:
                self.parts.append(f'<polyline points="{sx},{cy} {ex},{cy}" fill="none" {LINE_STYLES[kind]}/>')
            elif kind == "step":
                self.parts.append(self.step((sx + ex) / 2, cy, 1))
            elif kind in CONTAINER_STYLES:
                stroke, fill = CONTAINER_STYLES[kind]
                self.parts.append(f'<rect x="{sx}" y="{cy - 7}" width="{ex - sx}" height="14" fill="{fill}" {stroke}/>')
            else:
                raise ValueError(f"unknown legend kind {kind!r}")
            self.parts.append(text_block(ex + 14, cy + 4, [item["label"]], 11, STYLE["text"], anchor="start"))

    # ------------------------------------------------------------------ document
    def build(self) -> str:
        d = self.spec["diagram"]
        width, height = d["width"], d["height"]
        self.parts.append(text_block(24, 36, [d["title"]], 18, STYLE["text"], anchor="start", weight="600"))
        self.parts.append(text_block(24, 56, [f'Version {d["version"]} · {d["date"]}'], 11, STYLE["text_meta"],
                                     anchor="start"))
        for c in self.spec.get("containers", []):
            self.container(c)
        for c in self.spec.get("connections", []):
            self.connection(c)
        for n in self.nodes.values():
            self.node(n)
        for nt in self.spec.get("notes", []):
            self.note(nt)
        for a in self.spec.get("annotations", []):
            self.parts.append(self.annotation(a["at"][0], a["at"][1], a["text"]))
        for s in self.spec.get("steps", []):
            self.parts.append(self.step(s["at"][0], s["at"][1], s["number"]))
        if "legend" in self.spec:
            self.legend(self.spec["legend"])

        defs = (
            "<defs>"
            f'<marker id="arrow-traffic" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{STYLE["traffic_stroke"]}"/></marker>'
            f'<marker id="arrow-diagnostic" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{STYLE["diagnostic_stroke"]}"/></marker>'
            "</defs>"
        )
        body = "\n".join(self.parts)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'font-family="{escape(FONT)}" role="img" aria-labelledby="diagram-title diagram-desc">\n'
            f'<title id="diagram-title">{escape(d["title"])}</title>\n'
            f'<desc id="diagram-desc">{escape(d["description"])} Version {escape(d["version"])}, {escape(d["date"])}.</desc>\n'
            f"{defs}\n"
            f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>\n'
            f"{body}\n"
            "</svg>\n"
        )


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    toml_path = Path(argv[1]).resolve()
    spec = tomllib.loads(toml_path.read_text(encoding="utf-8"))
    problems = icon_problems(spec)
    if problems:
        for p in problems:
            print(f"FAIL {p}", file=sys.stderr)
        print(f"FAIL {len(problems)} unknown icon(s); diagram.svg not written", file=sys.stderr)
        return 1
    try:
        svg = Builder(spec).build()
    except (SpecError, KeyError, ValueError) as exc:
        print(f"FAIL {toml_path.name}: {exc if isinstance(exc, SpecError) else repr(exc)}; diagram.svg not written",
              file=sys.stderr)
        return 1
    out = toml_path.with_name("diagram.svg")
    out.write_bytes(svg.encode("utf-8"))
    print(f"wrote {out.relative_to(REPO_ROOT).as_posix()} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
