"""Draw the canonical-model boundary on a Graphviz SVG of diagrams/embeddings.dot.

Reads SVG on stdin, writes SVG on stdout. The nodes named in WITHOUT_CANONICAL_MODEL have no
canonical model; every other node (the legend excepted) has one. The script draws one horizontal
line just below the first group, labelled on both sides, and fails if the layout does not put the first
group entirely above the second.

Usage: boundary_line.py < embeddings.svg > embeddings-with-boundary.svg
"""

import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
WITHOUT_CANONICAL_MODEL = {"FOL", "SMT", "HOL"}
NOT_A_LOGIC = {"LEG"}
COLOUR = "#AD4500"
LABEL_ABOVE = "no canonical model: a tool searches for a proof or a countermodel"
LABEL_BELOW = "canonical model: a tool constructs it"
FONT_SIZE = 11
MARGIN = 8
GAP_BELOW_UPPER_GROUP = FONT_SIZE + 9


def tag(name):
    return f"{{{SVG}}}{name}"


def vertical_extent(group):
    ys = [
        float(point.split(",")[1])
        for polygon in group.findall(tag("polygon"))
        for point in polygon.get("points").split()
    ]
    if not ys:
        sys.exit(f"node {group.find(tag('title')).text} has no outline; cannot place the boundary")
    return min(ys), max(ys)


def main():
    ET.register_namespace("", SVG)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    try:
        root = ET.fromstring(sys.stdin.read())
    except ET.ParseError as error:
        sys.exit(f"input is not well-formed SVG: {error}")
    graph = root.find(tag("g"))
    if graph is None:
        sys.exit("input has no graph group; is this a Graphviz SVG?")
    extents = {
        group.find(tag("title")).text: vertical_extent(group)
        for group in graph.findall(tag("g"))
        if group.get("class") == "node" and group.find(tag("title")).text not in NOT_A_LOGIC
    }
    missing = WITHOUT_CANONICAL_MODEL - extents.keys()
    if missing:
        sys.exit(f"nodes not found: {sorted(missing)}")
    lowest_upper = max(bottom for name, (_, bottom) in extents.items() if name in WITHOUT_CANONICAL_MODEL)
    highest_lower = min(top for name, (top, _) in extents.items() if name not in WITHOUT_CANONICAL_MODEL)
    y = lowest_upper + GAP_BELOW_UPPER_GROUP
    if highest_lower - y < FONT_SIZE + 6:
        sys.exit(
            f"no room for the boundary: upper group ends at y={lowest_upper}, lower group starts at y={highest_lower}"
        )
    _, _, width, _ = (float(value) for value in root.get("viewBox").split())
    shift = float(graph.get("transform").split("translate(")[1].split()[0])
    left, right = -shift + MARGIN, width - shift - MARGIN
    ET.SubElement(graph, tag("line"), {
        "x1": f"{left:g}", "x2": f"{right:g}", "y1": f"{y:g}", "y2": f"{y:g}",
        "stroke": COLOUR, "stroke-width": "1.5", "stroke-dasharray": "8,4",
    })
    for text, baseline in ((LABEL_ABOVE, y - 5), (LABEL_BELOW, y + FONT_SIZE + 2)):
        position = {
            "x": f"{right:g}", "y": f"{baseline:g}", "text-anchor": "end",
            "font-family": "DejaVu Sans", "font-size": str(FONT_SIZE), "font-style": "italic",
        }
        halo = ET.SubElement(graph, tag("text"), {
            **position, "fill": "white", "stroke": "white", "stroke-width": "4", "stroke-linejoin": "round",
        })
        halo.text = text
        label = ET.SubElement(graph, tag("text"), {**position, "fill": COLOUR})
        label.text = text
    sys.stdout.write(ET.tostring(root, encoding="unicode"))


if __name__ == "__main__":
    main()
