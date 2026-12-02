"""Draw commutative-diagram style tails on a Graphviz SVG of diagrams/embeddings.dot.

Reads SVG on stdin, writes SVG on stdout. An edge with `class="no-reverse"` in the dot source is an
embedding for which no local embedding in the opposite direction exists; its tail gets a hook, as
on the arrow ↪ of an injective map. Graphviz cannot draw a tail shape on a double line, so the hook
is added here.

Usage: arrow_tails.py < embeddings.svg > embeddings-with-tails.svg
"""

import math
import re
import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
HOOKED_CLASS = "no-reverse"
SETBACK = 7.0
CLEARANCE = 0.6
RADIUS = 4.5
POINT = re.compile(r"(-?[\d.]+),(-?[\d.]+)")


def tag(name):
    return f"{{{SVG}}}{name}"


def start_and_direction(path):
    points = [(float(x), float(y)) for x, y in POINT.findall(path.get("d"))]
    if len(points) < 2:
        sys.exit("an edge path has fewer than two points; cannot place a tail")
    start = points[0]
    ahead = next((p for p in points[1:] if math.dist(p, start) > 1e-6), None)
    if ahead is None:
        sys.exit("an edge path has zero length; cannot place a tail")
    length = math.dist(ahead, start)
    return start, ((ahead[0] - start[0]) / length, (ahead[1] - start[1]) / length)


def add_hook(group):
    paths = [p for p in group.findall(tag("path")) if p.get("stroke") not in (None, "none", "transparent")]
    if not paths:
        sys.exit(f"edge {group.find(tag('title')).text} has no visible line; cannot place a tail")
    starts = [start_and_direction(p) for p in paths]
    for path, ((x, y), (ux, uy)) in zip(paths, starts):
        ET.SubElement(group, tag("line"), {
            "x1": f"{x + ux * CLEARANCE:g}", "y1": f"{y + uy * CLEARANCE:g}", "x2": f"{x + ux * SETBACK:g}", "y2": f"{y + uy * SETBACK:g}",
            "stroke": "white", "stroke-width": "4",
        })
    (x, y), (ux, uy) = starts[0]
    nx, ny = -uy, ux
    if len(starts) > 1:
        (ox, oy), _ = starts[1]
        if (ox - x) * nx + (oy - y) * ny > 0:
            nx, ny = -nx, -ny
    px, py = x + ux * SETBACK, y + uy * SETBACK
    qx, qy = px + nx * 2 * RADIUS, py + ny * 2 * RADIUS
    back = 1.33 * RADIUS
    ET.SubElement(group, tag("path"), {
        "d": f"M{px:g},{py:g} C{px - ux * back:g},{py - uy * back:g} "
             f"{qx - ux * back:g},{qy - uy * back:g} {qx:g},{qy:g}",
        "fill": "none", "stroke": paths[0].get("stroke"), "stroke-width": paths[0].get("stroke-width", "1"),
    })


def main():
    ET.register_namespace("", SVG)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    try:
        root = ET.fromstring(sys.stdin.read())
    except ET.ParseError as error:
        sys.exit(f"input is not well-formed SVG: {error}")
    for group in root.iter(tag("g")):
        if HOOKED_CLASS in (group.get("class") or "").split():
            add_hook(group)
    sys.stdout.write(ET.tostring(root, encoding="unicode"))


if __name__ == "__main__":
    main()
