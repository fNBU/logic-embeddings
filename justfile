# List the recipes.
default:
    @just --list

# Render everything: diagrams, the coverage-free diagram, and arrows.html.
all: diagrams plain arrows

# diagrams/embeddings.dot → .svg (with the canonical-model boundary line and hooked arrow tails) and .png (rasterised from that SVG)
diagrams:
    dot -Tsvg diagrams/embeddings.dot | uv run --no-project python diagrams/boundary_line.py | uv run --no-project python diagrams/arrow_tails.py > diagrams/embeddings.svg
    uv run --no-project --with cairosvg==2.8.2 python -c "import cairosvg; cairosvg.svg2png(url='diagrams/embeddings.svg', write_to='diagrams/embeddings.png', background_color='white', scale=2)"

# diagrams/NAME.dot → diagrams/NAME-plain.svg: no coverage rows, no "Colour = where" legend block, no Lean names on arrows, narrower layout.
plain name="embeddings":
    uv run --no-project python diagrams/plain_dot.py < diagrams/{{name}}.dot | dot -Tsvg | uv run --no-project python diagrams/boundary_line.py | uv run --no-project python diagrams/arrow_tails.py > diagrams/{{name}}-plain.svg

# arrows.md + arrows.css → arrows.html: one self-contained file, light and dark themes, mathematics as MathML (no network access).
arrows: plain
    uv run --no-project --with pypandoc-binary==1.15 python -c "import pypandoc; pypandoc.convert_file('arrows.md', 'html5', format='markdown', outputfile='arrows.html', extra_args=['--standalone', '--mathml', '--embed-resources', '--toc', '--toc-depth=2', '--no-highlight', '--css=arrows.css', '--metadata=document-css:false'])"

# Build the Lean library in cslib/.
lean-build:
    cd cslib && nice -n19 lake build Cslib

# Check that Cslib.lean imports every module, then run the Lean linters.
lean-lint:
    cd cslib && nice -n19 lake exe mk_all --check && nice -n19 lake lint

# Build and lint the Lean library, and fail if any `sorry` remains under Cslib/Logics or Cslib/Foundations/Logic.
lean-check: lean-build lean-lint
    ! grep -rnw sorry cslib/Cslib/Logics cslib/Cslib/Foundations/Logic --include='*.lean'

# Show the state of this repository and of the cslib submodule.
status:
    git status --short --branch
    git -C cslib status --short --branch

# Delete the rendered files.
clean:
    rm -f arrows.html diagrams/*.svg diagrams/*.png
