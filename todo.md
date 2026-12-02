# To do

## Where things are

- The Lean work is in the submodule `cslib/`, branch `logic-embeddings` of `github.com/fNBU/cslib` (a fork of `leanprover/cslib`).
- Commands (`just` lists them): `just all` renders the diagrams and `arrows.html`; `just lean-build`, `just lean-lint`; `just lean-check` also fails on any `sorry`, which is expected to fail while the holes listed below exist.
- Lean conventions: code wraps at 120 to 128 columns, comments and docstrings are not hard-wrapped, and the long-line linter is off in `cslib/lakefile.toml`. Run build tools under `nice -n19`.
- Working method: the main session writes definitions and statements (with `sorry`), Sonnet agents fill the proofs in parallel, one file per agent, and the main session then runs the full build, `lake lint`, and `#print axioms` on the results before committing. Agents have several times found a statement to be false; a reported counterexample is an acceptable outcome and the statement is then corrected.
- Framework files: `Cslib/Foundations/Logic/EntailmentSystem.lean` (`EntailmentSystem`, `ConservativeTranslation`, `Isomorphism`, `Agrees`), `Phrase.lean` and `LocalEmbedding.lean` (syntax signatures, templates, `LocalEmbedding`). One directory per logic under `Cslib/Logics/`: `Propositional/Horn`, `FunctionFreeHorn`, `FirstOrderHorn`, `Equational`, `HornEquality`, `ConstrainedHorn`, `FirstOrder` (plain and `Modulo`), `HigherOrder`.
- Documents: `arrows.md` (the educational post, rendered to `arrows.html`), `diagrams/embeddings.dot` (the diagram; `plain_dot.py`, `boundary_line.py` and `arrow_tails.py` are its pipeline), `lean-definitions-review.md` (the adversarial review), `missing-logics-verification.md` (source check of the claims in the post), `README.md` (what exists).

## Review findings still to fix

`lean-definitions-review.md` has 36 numbered findings; the numbers below are its. Each corrected definition gets its citation in its docstring. A definition change breaks the proofs that depend on it; the previous proofs are in git and usually adapt.

### Constrained Horn clauses (24, 25, 27, 28, 29)

- A clause head must be allowed to be a constraint formula, including `false` (query or goal clauses; Bjørner, Gurfinkel, McMillan, Rybalchenko, Definition 1).
- Satisfiability of a clause set (existence of an interpretation of the predicates) must be defined, and related to the present entailment of a closed atom.
- The background structure must be nonempty in `ConstrainedHorn.entailmentSystem` (it already is in `toModulo`).
- Predicates get a fixed arity, as function-free Horn has (`arity : Pred → ℕ`, `WellFormed`, `language arity Const` with `Relations n := {p // arity p = n}`); `predicateLanguage` changes accordingly.
- Queries should be able to name arbitrary elements of the background structure, not only those denoted by closed terms.
- Function-free Horn → constrained Horn clauses still assumes a constant. With a nonempty background required, either keep that hypothesis or use the background `Option Const`.

### First-order logic modulo theories (26, 31, 32, 33)

- The logic must be many-sorted (SMT-LIB 2.6, section 5.1, Definitions 1 and 6): several sorts, each a nonempty domain, with function and predicate symbols typed over them. Mathlib has no many-sorted first-order logic, so syntax, structures and satisfaction have to be written from scratch. This is the largest remaining item.
- The class of background structures must be closed under isomorphism (SMT-LIB Definitions 11 and 12).
- Constrained Horn clauses then move to the many-sorted setting, and first-order logic embeds as the one-sorted case.
- The docstring should state the universe in which structures are taken.

### Higher-order logic (34, 35, 36)

- Add a description operator as a primitive term constructor whose interpretation is fixed (it maps a singleton set to its element), as in Andrews's system (Stanford Encyclopedia, "Church's Type Theory", section 1.4.1).
- State in the docstring that entailment depends on the universe of domains, and that truth values are Lean propositions, which is a two-element type only with classical axioms.

### Queries, names and attributions (3, 4, 5, 10, 15, 30)

- In the Horn family a query is one atom. Queries should be goals: conjunctions of atoms, with variables where the logic has them (answered existentially). This changes the query translation of every embedding out of those logics.
- `exists_program_iff` in `Propositional/Horn/Closure.lean` attributes the intersection-closure characterisation to McKinsey 1943 and Horn 1951; neither paper was checked. Remove or verify.
- `Horn.Program` allows infinitely many clauses; say in its docstring that this generalises the usual finite notion.
- The docstring of `firstOrderEntailmentSystem` should state that structures are taken in one universe and why that is harmless.

### Sources to obtain

The reviewer could not open these, and the docstrings cite weaker sources in their place: Lloyd, *Foundations of Logic Programming* (currently Wikipedia, for the Herbrand universe); Abiteboul, Hull and Vianu, *Foundations of Databases*, chapter 12 (currently Krötzsch's lecture notes, for Datalog safety and input predicates); McKinsey (Journal of Symbolic Logic 1943) and Horn (Journal of Symbolic Logic 1951); Andrews, *An Introduction to Mathematical Logic and Type Theory*, section 5.4.

## After the review fixes

- **Diagram and post.** Node texts in `diagrams/embeddings.dot` and the wording of `arrows.md` should be checked against the corrected definitions once the stages above are done (the nodes for function-free Horn and Horn with equality were updated; the others were not).
- **egglog as its own node.** Its semantics (a fixpoint over a database of partial functions with merges and fresh identifiers; Zhang et al., PLDI 2023, sections 3.2 and 4.2) is not defined in Lean, and the diagram has no node for it.
- **Guarantee theorems.** `Program.mem_eval_iff` and the semi-naive results are stated for the older total-assignment definitions (`Program.Derives`); restate them for `FunctionFreeHorn.entailmentSystem` through `entails_iff_derives`.

## Local embeddings

A `ConservativeTranslation` may translate a theory by any function, so one exists between almost any two logics and "no translation exists" is false for most pairs. The restriction adopted is Felleisen-style: each constructor of the source syntax becomes a fixed template of the target syntax, and a theory is translated one sentence at a time (`Cslib.Logic.LocalEmbedding`).

Worked pattern, done once for ground equations → equational theories in `Cslib/Logics/Equational/Local.lean`: (1) present the logic as a `SyntacticLogic`; (2) prove the presentation isomorphic to the existing entailment system of the node; (3) give the `LocalEmbedding`; (4) prove that it agrees with the existing translation through the isomorphisms.

Still to do, in `Cslib/Logics/LocalEmbeddings.lean`:

- Write the presentations of the other logics (propositional Horn is written; seven are `sorry`), each with its isomorphism to the existing entailment system. They must follow the corrected definitions from the review fixes.
- Prove the nine arrows stated there as local embeddings.
- Prove the four non-existence statements stated there: function-free Horn → propositional Horn (grounding is not local), Horn with equality → Horn with function symbols, first-order logic → Horn with function symbols, higher-order logic → first-order logic. Their hypotheses on the languages are in the docstrings and not yet in the statements.
- State and prove that no local embedding goes from equational theories to ground equations, for a language with two distinct closed terms and enough variables. That would give the first hooked arrow in the diagram.

Design holes:

- `Translation.Uniform` is `sorry`: how to say that constructors differing only in a symbol (a predicate, a variable name) are translated alike. Without it a translation can hide arbitrary information in its choice per symbol.
- Equational logic uses one sort for sentences and queries, and Horn with equality uses rules and atoms. A translation maps a sort to one sort, so equational theories → Horn with equality is not a local embedding as the logics are shaped. Candidate fix: queries of Horn with equality are rules with no body.
- First-order logic must be presented over open formulas (free variables read as universally quantified) for the Horn-to-first-order translations to be local.
- The sort type of a presented logic is only definitionally equal to its inductive type, and the theory and query types of an entailment system do not unfold for elaboration; `rw` and `Set.image_image` fail and membership needs type ascriptions. Reducible projections or `simp` lemmas per presentation would fix this.

Diagram notation: a double line marks an arrow proved to be a local embedding; a hooked tail (`class="no-reverse"` on the edge in the dot file) marks one for which it is also proved that no local embedding goes back.

## Other restrictions of translation, not started

- **Computable translations on finite theories.** The notion under which "the tool for A cannot answer B's questions" is a theorem: no computable translation goes from an undecidable node to a decidable one. It needs a decidability or undecidability statement per node.
- **Translations that also relate models** (institution comorphisms). The notion that separates first-order logic from the Horn nodes: a Horn theory has a least model and a first-order theory need not.

## Missing arrows and nodes

- Natural translations not yet stated: propositional Horn → Horn with function symbols (atoms as relations with no arguments; propositional Horn has no outgoing arrow); Horn with function symbols → constrained Horn clauses (the background is the algebra of closed terms); first-order logic modulo theories → higher-order logic, for background classes that higher-order logic can axiomatize.
- No translation, provable by counting even with the unrestricted notion: propositional Horn → finite propositional Horn.
- Logics used by real tools that the diagram lacks, in the order suggested: full propositional logic (SAT solvers; it has no canonical model yet is decidable, so the boundary line does not coincide with termination); the quantifier-free fragments of SMT, starting with uninterpreted functions, into which ground equations embed; Datalog with stratified negation (non-monotone); then decidable fragments of first-order logic, answer set programming, existential rules, dependent type theory, and the problems of a different shape (model checking, optimisation). `missing-logics-verification.md` has the checked claims.

## Decisions to review

- **Canonical models are not constructed for the equational nodes and for Horn with equality.** Their entailment ranges over all nonempty structures. "Has a canonical (initial) model" is true of these logics but is not a Lean theorem, and the boundary line in the diagram rests on it. Alternative: define entailment by the initial model (the term algebra modulo the generated congruence) and prove it equal to truth in all structures, as `entails_iff_derives` does for the Horn nodes without equality.
- **Higher-order variables are untyped names.** In `HigherOrder.Term` a variable is a natural number usable at every type. Alternative: typed contexts, which make closed terms a syntactic notion; the embedding of first-order logic was easier with names, because Mathlib's bound variable `i` maps to the name `i`.
- **The Herbrand universe always has an extra constant.** The usual definition adds one only when the language has none; `entails_iff_forall_mem_closedModels` proves the two agree when a closed term exists.
- **The older function-free Horn definitions are kept.** `Program.models` and `Program.Derives` (total assignments) remain beside `Program.matchModels` and `Program.MatchDerives`, because evaluation, the coalgebra results and the automata results are stated for them; they agree when a constant exists.
