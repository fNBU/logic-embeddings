# Logic embeddings: working notes

What exists. What is left to do is in `todo.md`.

## Goal

Know when to reach for each automated-reasoning tool (Datalog engines, Prolog, egg, egglog, SMT solvers, Vampire, proof assistants): state the problem each one solves as a logic, and prove statements of the form "a problem stated in logic A has an encoding with the same answer in logic B". A tool's guarantee (termination, a canonical model, completeness) belongs to its logic and does not transfer along such an encoding, so the rule of thumb is to pick the lowest logic that can state the problem.

## Layout

- `arrows.md`, styled by `arrows.css` and rendered to `arrows.html`: an educational post. For each logic: what it states, what it is for, what an algorithm for it guarantees. For each arrow A → B: what B can state or compute that A cannot. It does not track what is proved.
- `diagrams/embeddings.dot`: the diagram of logics and arrows, with coverage rows saying where each node is formalized. `diagrams/embeddings-plain.svg` is the version without coverage rows, used in the post. `diagrams/design-advice.md` holds layout and colour rules for the diagram.
- `cslib/`: git submodule (the Lean library), with the formalization under `Cslib/Foundations/Logic/` and `Cslib/Logics/`. It tracks branch `logic-embeddings` of `github.com/fNBU/cslib`, a fork of `leanprover/cslib`.
- `lean-definitions-review.md`: adversarial review of the Lean definitions against sources. `missing-logics-verification.md`: source check of the factual claims in the post.
- `todo.md`: remaining work, open design questions, and the working method.
- `justfile`: `just` lists the recipes.

## Diagram

- Node: a logic, as theories, queries and entailment. Arrow A → B: a translation τ of theories and queries with Γ ⊨ φ in A ⟺ τ(Γ) ⊨ τ(φ) in B.
- Single solid arrow: the translation is proved in Lean. Double line: it is also proved to be a local embedding. Hooked tail, as on ↪: it is also proved that no local embedding goes back (set `class="no-reverse"` on the edge). Dashed: not formalized.
- An arrow that is a proved composition of two drawn arrows is not drawn.
- The dashed horizontal line separates logics with a canonical model (below) from those without (first-order logic, first-order logic modulo theories, higher-order logic). Edges crossing it have `minlen=2` to leave room.
- Colour of a coverage row: grey nowhere, light blue Mathlib in part, blue Mathlib or upstream cslib, green the `logic-embeddings` branch of the cslib fork.
- Pipeline: `just diagrams` runs dot → `boundary_line.py` (the horizontal line) → `arrow_tails.py` (hooked tails) → SVG, and rasterises the PNG from that SVG. `just plain` first runs `plain_dot.py`, which drops coverage rows, Lean names on arrows and the colour legend, and re-lays the diagram out narrower.
- Naming: no "Datalog" in file, module or namespace names (possible trademark); "e.g. Datalog" in docstrings and node titles is fine.

## Lean framework (`Cslib/Foundations/Logic/`)

- `EntailmentSystem.lean`: an `EntailmentSystem` is a type of theories, a type of queries and a relation `Entails`, with no structural laws required. A `ConservativeTranslation A B` is a pair of maps with `B.Entails (onTheory T) (onQuery q) ↔ A.Entails T q`, with `refl` and `trans`. `Agrees` says two translations give theories with the same consequences and queries with the same entailing theories; it is the sense in which a triangle of arrows commutes. `Isomorphism` is a pair of bijections preserving and reflecting entailment.
- A `ConservativeTranslation` may translate a theory by any function, so one exists between almost any two logics (Jeřábek, "The ubiquity of conservative translations"). Proving that none exists needs a restricted notion.
- `Phrase.lean` and `LocalEmbedding.lean`: the restricted notion, after Felleisen's macro-expressibility. A `Signature` has sorts and constructors with argument positions. A `Translation` maps each sort to a sort and each constructor to a template (a phrase of the target with one hole per argument). A `SyntacticLogic` is a signature with a sentence sort, a query sort, the sets of sentences that are theories, and entailment. A `LocalEmbedding` is a translation that sends sentences, queries and theories to the same and preserves and reflects entailment, theories being translated one sentence at a time. Proved: translations and local embeddings compose; translation commutes with evaluation in algebras; monotonicity and compactness transfer backwards; if what B adds to A can be eliminated by a local embedding back, phrases that no context of A separates are not separated by any context of B.

## Logics in Lean (`Cslib/Logics/`)

Entailment is semantic (truth in all models of the appropriate kind) in every logic; `entails_iff_derives` theorems give the operational characterisation where there is one.

- `Propositional/Horn/`: definite Horn programs over atoms. `Closure.lean` (models, least model as a closure operator, derivability), `NaiveEvaluation.lean` (finite programs, evaluation terminates and computes the least model), `Consequence.lean` (`Horn.entailmentSystem`, `Horn.finEntailmentSystem`, `finEmbedding`, `mapEmbedding` for renaming atoms).
- `FunctionFreeHorn/`: rules over predicates applied to variables and constants. `Match.lean` defines matches under partial assignments and the Herbrand models closed under them. `Consequence.lean` defines `Theory` (a safe program with input facts whose predicates are not rule heads) and `entailmentSystem`. `Basic.lean`, `LeastModel.lean`, `SemiNaive.lean` and `Automata.lean` use instances under total assignments, which agree with matches when a constant exists; they contain evaluation by grounding, semi-naive evaluation and the encoding of finite automata.
- `FirstOrderHorn/`: definite Horn programs over a Mathlib first-order language. The Herbrand universe is the closed terms together with one additional constant, so it is never empty.
- `Equational/`: sets of equations between terms, entailment over nonempty structures. Ground equations are the case with no variables. `Local.lean` presents the logic as a `SyntacticLogic` and proves the presentation isomorphic to `Equational.entailmentSystem`.
- `HornEquality/`: universal Horn logic with equality (atoms are relation atoms or equations). It is not egglog's semantics.
- `ConstrainedHorn/`: Horn clauses with a constraint formula evaluated in a fixed background structure.
- `FirstOrder/Consequence.lean`: first-order logic with equality, by Mathlib's `⊨ᵇ`. `FirstOrder/Modulo.lean`: first-order logic where the structures of a background language are restricted to a class.
- `HigherOrder/`: simple type theory with variables named by numbers and standard semantics.

Translations proved (each is an arrow of the diagram): finite propositional Horn → function-free Horn; function-free Horn → propositional Horn, by taking all matches; function-free Horn → Horn with function symbols, → constrained Horn clauses (needs a constant), → first-order logic; Horn with function symbols → universal Horn with equality, → first-order logic; ground equations → equational theories (also as a local embedding) → universal Horn with equality → first-order logic; constrained Horn clauses → first-order logic modulo theories; first-order logic → first-order logic modulo theories, → higher-order logic.

Triangles proved to commute: function-free Horn → Horn with function symbols → first-order logic with the direct arrow; Horn with function symbols → universal Horn with equality → first-order logic with the direct arrow; finite propositional Horn → propositional Horn (after renaming atoms) with the route through function-free Horn.

`Cslib/Logics/LocalEmbeddings.lean` states, with `sorry`, the presentations of the other logics as syntactic logics, the arrows expected to be local embeddings, and four expected non-existence results.

## Sources cited in docstrings

- Jeřábek, "The ubiquity of conservative translations", Review of Symbolic Logic 5(4), 2012: deductive systems and conservative translations.
- Krötzsch, Knowledge Graphs lecture 7, TU Dresden, 2025: Datalog rules, matches, Herbrand models.
- Burris and Sankappanavar, *A Course in Universal Algebra*: equations and their consequence.
- Zhang et al., "Better Together: Unifying Datalog and Equality Saturation", PLDI 2023: egglog.
- Wikipedia, "Herbrand structure": the constant added to an empty Herbrand universe.
