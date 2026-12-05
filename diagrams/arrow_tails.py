"""Draw commutative-diagram style tails on a Graphviz SVG of diagrams/embeddings.dot.

Reads SVG on stdin, writes SVG on stdout. An edge with `class="no-reverse"` in the dot source is an
embedding for which no local embedding in the opposite direction exists; its tail gets a hook, as
on the arrow ↪ of an injective map. Graphviz cannot draw a tail shape on a double line, so the hook
is added here. An edge with `class="not-local"` is an embedding for which no local embedding in the
same direction exists; its line gets, at its middle, a short double stroke struck through by a slash.

Usage: arrow_tails.py < embeddings.svg > embeddings-with-tails.svg
"""

import math
import re
import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
HOOKED_CLASS = "no-reverse"
NOT_LOCAL_CLASS = "not-local"
MARK_HALF_LENGTH = 6.0
MARK_GAP = 2.5
SLASH_HALF_LENGTH = 7.0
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


def visible_paths(group):
    paths = [p for p in group.findall(tag("path")) if p.get("stroke") not in (None, "none", "transparent")]
    if not paths:
        sys.exit(f"edge {group.find(tag('title')).text} has no visible line; cannot place a mark")
    return paths


def middle_and_direction(path):
    points = [(float(x), float(y)) for x, y in POINT.findall(path.get("d"))]
    on_curve = points[::3]
    if len(on_curve) < 2:
        sys.exit("an edge path has fewer than two points on the curve; cannot place a mark")
    i = len(on_curve) // 2
    before, after = on_curve[i - 1], on_curve[min(i, len(on_curve) - 1)]
    if len(on_curve) % 2 == 1:
        middle = on_curve[i]
        after = on_curve[i + 1] if i + 1 < len(on_curve) else on_curve[i]
    else:
        middle = ((before[0] + after[0]) / 2, (before[1] + after[1]) / 2)
    length = math.dist(before, after)
    if length < 1e-6:
        sys.exit("an edge path has zero length at its middle; cannot place a mark")
    return middle, ((after[0] - before[0]) / length, (after[1] - before[1]) / length)


def add_not_local_mark(group):
    paths = visible_paths(group)
    stroke = paths[0].get("stroke")
    width = paths[0].get("stroke-width", "1")
    (mx, my), (ux, uy) = middle_and_direction(paths[0])
    nx, ny = -uy, ux
    ax, ay = mx - ux * MARK_HALF_LENGTH, my - uy * MARK_HALF_LENGTH
    bx, by = mx + ux * MARK_HALF_LENGTH, my + uy * MARK_HALF_LENGTH
    ET.SubElement(group, tag("line"), {
        "x1": f"{ax:g}", "y1": f"{ay:g}", "x2": f"{bx:g}", "y2": f"{by:g}", "stroke": "white", "stroke-width": "4",
    })
    for side in (-1, 1):
        ET.SubElement(group, tag("line"), {
            "x1": f"{ax + nx * side * MARK_GAP:g}", "y1": f"{ay + ny * side * MARK_GAP:g}",
            "x2": f"{bx + nx * side * MARK_GAP:g}", "y2": f"{by + ny * side * MARK_GAP:g}",
            "stroke": stroke, "stroke-width": width,
        })
    sx, sy = (nx + ux * 0.6), (ny + uy * 0.6)
    norm = math.hypot(sx, sy)
    sx, sy = sx / norm * SLASH_HALF_LENGTH, sy / norm * SLASH_HALF_LENGTH
    ET.SubElement(group, tag("line"), {
        "x1": f"{mx - sx:g}", "y1": f"{my - sy:g}", "x2": f"{mx + sx:g}", "y2": f"{my + sy:g}",
        "stroke": stroke, "stroke-width": width,
    })


def main():
    ET.register_namespace("", SVG)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    try:
        root = ET.fromstring(sys.stdin.read())
    except ET.ParseError as error:
        sys.exit(f"input is not well-formed SVG: {error}")
    for group in root.iter(tag("g")):
        classes = (group.get("class") or "").split()
        if HOOKED_CLASS in classes:
            add_hook(group)
        if NOT_LOCAL_CLASS in classes:
            add_not_local_mark(group)
    sys.stdout.write(ET.tostring(root, encoding="unicode"))


if __name__ == "__main__":
    main()
