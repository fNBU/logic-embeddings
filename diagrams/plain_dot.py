"""Derive the coverage-free, narrow variant of diagrams/embeddings.dot.

Reads the dot source on stdin and writes dot on stdout:
- node tables lose their coverage rows; a "guarantee:" line in such a row moves under the description;
- the legend loses its "Colour = where" block;
- edge labels lose the line that is a Lean identifier;
- coverage colours on borders, edges and text become one neutral colour;
- node text is wrapped, the wide same-rank groups are dropped, and the equational chain is ranked above the
  Horn-with-function-symbols node instead of beside it, so the drawing is narrower.

Usage: plain_dot.py < embeddings.dot > embeddings-plain.dot
"""

import re
import sys
import textwrap

NEUTRAL = "#333333"
COVERAGE_COLOURS = ("#00795A", "#0072B2", "#767676")
WRAP_COLUMNS = 34
EDGE_LABEL_COLUMNS = 26
LEFT_BREAK = '<br align="left"/>'
NODE = re.compile(r'(?P<head>\n  \w+ \[label=<<table [^>]*>)(?P<rows>.*?)(?P<tail></table>>\];)', re.S)
COVERAGE_ROW = re.compile(r'\n    <tr><td bgcolor="[^"]*" align="left">(?P<cell>.*?)</td></tr>', re.S)
TITLE_ROW = re.compile(r'<tr><td><font point-size="12"><b>(?P<title>.*?)</b></font>(?P<rest>.*?)</td></tr>', re.S)
LEGEND_WHERE_BLOCK = re.compile(
    r'\n      <tr><td colspan="3" align="left"><b>Colour = where:</b>.*?(?=\n      <tr><td colspan="3")', re.S)
IDENTIFIER_LABEL_LINE = re.compile(r'label="   [A-Za-z_][A-Za-z0-9_.]*\\l')
EDGE_LABEL = re.compile(r'label="(?P<text>   [^"<]*)"')
WIDE_RANK_GROUPS = ("  { rank=same; HORN; PS; }\n", "  { rank=same; PS; EQ; CHC; }\n", "  { rank=same; DL; GE; }\n")
LEGEND_RANK = "  { rank=same; FHORN; LEG; }\n"
NARROW_LEGEND_RANK = "  PS -> GE [style=invis];\n  HORN -> LEG [style=invis];\n"
LEGEND_COLUMNS = 34
LEGEND_CELL = re.compile(r'(?P<open><td colspan="\d" align="left">(?:<b>)?)(?P<text>[^<]*(?:<br align="left"/>[^<]*)*)(?P<close>(?:</b>)?(?:<br align="left"/>)?</td>)')


def wrap(line, columns=WRAP_COLUMNS):
    clauses = [clause.strip() for clause in re.split(r"(?<=;) ", line)]
    return [
        piece
        for clause in clauses
        for piece in textwrap.wrap(clause, columns, break_long_words=False, break_on_hyphens=False) or [clause]
    ]


def wrap_edge_label(match):
    lines = [line.strip() for line in match.group("text").split("\\l") if line.strip()]
    pieces = [piece for line in lines for piece in wrap(line, EDGE_LABEL_COLUMNS)]
    return 'label="' + "".join(f"   {piece}\\l" for piece in pieces) + '"'


def plain_node(match):
    rows = match.group("rows")
    guarantees = [
        line
        for cell in COVERAGE_ROW.finditer(rows)
        for line in cell.group("cell").split(LEFT_BREAK)
        if line.strip().startswith("guarantee:")
    ]
    rows = COVERAGE_ROW.sub("", rows)
    title_row = TITLE_ROW.search(rows)
    if title_row is None:
        sys.exit(f"node without a title row: {match.group('head').strip()[:40]}")
    description = [line for line in title_row.group("rest").split("<br/>") if line.strip()]
    body = [piece for line in description + guarantees for piece in wrap(line.strip())]
    title = "<br/>".join(wrap(title_row.group("title")))
    cell = f'<tr><td><font point-size="12"><b>{title}</b></font>' + "".join(f"<br/>{line}" for line in body) + "</td></tr>"
    return match.group("head") + rows[: title_row.start()] + cell + rows[title_row.end():] + match.group("tail")


def wrap_legend_cell(match):
    text = " ".join(part.strip() for part in match.group("text").split(LEFT_BREAK) if part.strip())
    if not text:
        return match.group(0)
    pieces = textwrap.wrap(text, LEGEND_COLUMNS, break_long_words=False, break_on_hyphens=False)
    close = match.group("close").replace(LEFT_BREAK, "")
    bold_end = "</b>" if close.startswith("</b>") else ""
    return match.group("open") + "".join(piece + LEFT_BREAK for piece in pieces) + bold_end + "</td>"


def main():
    source = sys.stdin.read()
    if "cluster_legend" not in source:
        sys.exit("input has no legend cluster; is this embeddings.dot?")
    legend_at = source.index("subgraph cluster_legend")
    nodes, legend = source[:legend_at], source[legend_at:]
    nodes = NODE.sub(plain_node, nodes)
    nodes = IDENTIFIER_LABEL_LINE.sub('label="', nodes)
    nodes = nodes.replace('label=""', 'label=" "')
    nodes = EDGE_LABEL.sub(wrap_edge_label, nodes)
    for group in WIDE_RANK_GROUPS:
        nodes = nodes.replace(group, "")
    nodes = nodes.replace(LEGEND_RANK, NARROW_LEGEND_RANK)
    nodes = nodes.replace("nodesep=0.4;", "nodesep=0.25;")
    legend, removed = LEGEND_WHERE_BLOCK.subn("", legend)
    if removed != 1:
        sys.exit("legend has no 'Colour = where' block")
    legend = LEGEND_CELL.sub(wrap_legend_cell, legend)
    result = nodes + legend
    for colour in COVERAGE_COLOURS:
        result = result.replace(colour, NEUTRAL)
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
