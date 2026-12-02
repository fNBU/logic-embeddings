# Design rules for node-link diagrams

Each rule is imperative and checkable against a rendered diagram. "Check" says how to verify it; "Graphviz" says how to realise it in `dot`. Rules tagged **[inference]** are the author's own reasoning, not taken from a source.

## Sources

- [P97] Helen C. Purchase, "Which aesthetic has the greatest effect on human understanding?", Graph Drawing 1997, LNCS 1353. https://link.springer.com/doi/10.1007/3-540-63938-1_67
- [PCJ95] Helen C. Purchase, Robert F. Cohen, Murray James, "Validating graph drawing aesthetics", Graph Drawing 1995, LNCS 1027. https://link.springer.com/chapter/10.1007/BFb0021827
- [W02] Colin Ware, Helen Purchase, Linda Colpoys, Matthew McGill, "Cognitive measurements of graph aesthetics", Information Visualization 1(2), 2002, 103–110. https://ccom.unh.edu/publications/cognitive-measurements-graph-aesthetics
- [Wong11] Bang Wong, "Points of view: Color blindness", Nature Methods 8, 441 (2011). https://www.nature.com/articles/nmeth.1618
- [WCAG] World Wide Web Consortium (W3C), "Web Content Accessibility Guidelines (WCAG) 2.1", success criteria 1.4.1, 1.4.3, 1.4.11. https://www.w3.org/TR/WCAG21/
- [GV-splines] Graphviz documentation, "splines" attribute. https://graphviz.org/docs/attrs/splines/
- [GV-group] Graphviz documentation, "group" attribute. https://graphviz.org/docs/attrs/group/
- [GV-attrs] Graphviz documentation, attribute reference (`constraint`, `rank`, `xlabel`, `minlen`, `weight`, `headport`/`tailport`). https://graphviz.org/doc/info/attrs.html

## 1. Layout and edge routing

**R1. Minimise edge crossings; treat crossings as the highest-priority layout defect.** Crossing count had by far the largest effect on comprehension of the aesthetics tested [P97], [PCJ95].
- Check: count edge–edge crossings in the PNG. Also count edges passing through a node box or a label (treat as crossings).
- Graphviz: let `dot` order ranks (avoid `constraint=false` unless needed; such edges are routed after ranking and are the usual cause of long crossing curves). Reorder node declarations, use `{rank=same; …}` only where the semantics requires alignment, and try `ordering=out`. Re-render and recount after each change.

**R2. Minimise bends per edge.** Bends had a measurable but smaller effect than crossings [P97], [PCJ95].
- Check: no edge changes direction more than once; no S-curves that wrap around other nodes.
- Graphviz: `group=<name>` on two nodes keeps the edge between them straight [GV-group]; raise `weight` on important edges to shorten and straighten them [GV-attrs]. `splines=ortho` gives axis-aligned segments but does not support ports or, in `dot`, edge labels [GV-splines], so it is unusable for labelled edges.

**R3. Keep paths continuous: a multi-edge path should run in roughly one direction through each intermediate node.** After path length, continuity and crossings were the most important factors for path-finding [W02].
- Check: for every chain A→B→C, the angle between the incoming and outgoing edges at B is under about 45° from straight **[inference: threshold]**.
- Graphviz: in a `rankdir=BT` layout, keep all edges of a chain in the rank direction (each edge goes up exactly one or more ranks); avoid `constraint=false` on chain edges.

**R4. Make edge direction consistent: all edges of one relation point the same way on the page.** **[inference, from R3 and [W02]]**
- Check: every embedding arrow points upward (for `rankdir=BT`); none point down or sideways.
- Graphviz: keep `constraint=true` (default) on these edges; if a cross-rank edge must not affect ranks, use `minlen` or invisible edges rather than `constraint=false` [GV-attrs].

**R5. Keep edges short; place connected nodes near each other.** Path length was the top factor in [W02].
- Check: no edge is longer than about twice the median edge length unless it skips ranks by meaning **[inference: threshold]**.
- Graphviz: `weight` on edges; avoid rank=same constraints that pull unrelated nodes apart; set `ranksep`/`nodesep` no larger than needed for labels.

**R6. Do not route an edge through or under another node, label or cluster.** **[inference, generalising R1]**
- Check: every edge segment lies in empty space except at its endpoints.
- Graphviz: avoid `constraint=false`; with `splines=true` (default) `dot` routes around nodes; check legend cluster placement (put it in its own rank with invisible edges, or render it as a separate graph).

## 2. Labels

**R7. Place each edge label unambiguously next to its own edge, closer to it than to any other edge.** **[inference]**
- Check: for each label, the nearest edge in the PNG is the one it describes; no label overlaps an edge, node or other label.
- Graphviz: `label` participates in layout (dot inserts a virtual node) and is safer than `xlabel`, which is placed after layout and may be moved or dropped [GV-attrs]. Use the same `fontcolor` as the edge colour so the pairing is also coded by colour (redundantly, see R10).

**R8. Keep edge labels short (name plus at most one short clause); move explanations into nodes or the legend.** **[inference]**
- Check: each edge label is at most two lines.

**R9. Use one text alignment per box region.** **[inference]**
- Check: within a table cell, all lines share one alignment (all left or all centred). In Graphviz HTML labels, `<br align="left"/>` aligns the line *before* it; a cell with `align="left"` whose last line lacks a trailing `<br align="left"/>` centres that line.

## 3. Colour and line style

**R10. Never encode information by colour alone; pair every colour distinction with a second channel (line style, border width, text, shape).** [WCAG] 1.4.1, [Wong11].
- Check: convert the PNG to greyscale (`magick in.png -colorspace Gray out.png`) and confirm every category in the legend is still distinguishable.
- Graphviz: combine `color` with `style=solid|dashed|dotted`, `penwidth`, and a textual coverage word in the node row.

**R11. Choose hues that remain distinct under red–green colour blindness; vary lightness and saturation as well as hue.** [Wong11]. Wong's palette: orange #E69F00, sky blue #56B4E9, bluish green #009E73, yellow #F0E442, blue #0072B2, vermillion #D55E00, reddish purple #CC79A7, black.
- Check: do not use red and green as a contrasting pair (e.g. a red edge among green edges); simulate deuteranopia (e.g. with a colour-blindness simulator) and confirm categories remain distinct.

**R12. Text must have contrast ratio ≥ 4.5:1 against its background (≥ 3:1 for large text).** [WCAG] 1.4.3.
- Check: compute the WCAG ratio for every `fontcolor`/`bgcolor` pair, including coloured edge-label text on white.

**R13. Graphical elements needed to understand content (edges, node borders, fills that carry meaning) need contrast ≥ 3:1 against adjacent colours.** [WCAG] 1.4.11.
- Check: light fills such as #eeeeee or #dbe8ff on white fall below 3:1; if such a fill carries meaning, also give it a border, text label or darker tint.

**R14. Use a small fixed number of colour categories, each listed in the legend, and use each colour for one meaning only.** **[inference]**
- Check: every distinct colour in the PNG appears in the legend with one meaning; no colour is reused for an unrelated meaning (e.g. green both for "local coverage" fill and for "formalized edge" if these mean different things).

## 4. Legend

**R15. The legend must explain every visual encoding used: each line style, line colour, border style/width and fill.** **[inference]**
- Check: enumerate the distinct (colour, style, width) combinations of edges and nodes in the PNG; each appears in the legend.
- Graphviz: draw legend entries with real sample edges/nodes (small invisible-ranked subgraph) rather than words only, so the sample matches the rendering exactly.

**R16. Separate the legend from the diagram so no diagram edge passes near it and it does not occupy a position that suggests it is a node.** **[inference]**
- Check: legend box is at a page edge with clear whitespace around it.

## 5. Typography and density

**R17. Use one font family for all text; distinguish hierarchy by weight and size only.** **[inference]**
- Check: all text in the PNG uses the same family. Graphviz: set `fontname` on graph, node and edge; avoid per-element `<font face=…>` unless a glyph is missing (then use that face globally).

**R18. Every glyph must render: no tofu boxes or substituted symbols.** **[inference]**
- Check: inspect symbols (⊧, ⟺, ↦, ∀, τ, Γ) in both PNG and SVG; choose a `fontname` covering them (e.g. DejaVu Sans).

**R19. Render at a size where the smallest text is legible without zoom on the target display.** **[inference]**
- Check: smallest text at least about 9 pt equivalent at 100 % zoom. Graphviz: `dpi` for PNG; keep `fontsize` ≥ 10.

## Notes on applying these to embeddings.dot

Observed in the current embeddings.png (descriptive, for the restyling agent to verify):
- R1/R6: `toFirstOrder` (DL→FOL, `constraint=false`) and `FirstOrderHorn.toFirstOrder` curve long distances and cross the dashed CHC→SMT edge; the `toFirstOrder` label sits on that dashed edge.
- R4: `toHorn` and `toFirstOrderHorn` leave the top of DL and curve back; `toHorn` crosses `finEmbedding` region labels.
- R11: the red `HEF→FOL` edge contrasts with green edges by hue alone besides dash style.
- R13: grey #eeeeee and light blue #dbe8ff fills are under 3:1 against white.
- R9: some description lines in left-aligned cells are centred (missing trailing `<br align="left"/>`).
