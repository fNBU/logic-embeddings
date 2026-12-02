# Adversarial review of the logic definitions in cslib

Scope: the files listed in the review request, read-only. Each section gives the sourced definition, then the findings. Severity is one of: wrong, restrictive, more general, unconventional, edge case, naming. A finding is labelled **unsourced** when no opened source states the definition it rests on; such findings rest on my own reasoning or memory and need checking.

Sources opened (cited below by short name):

- **[Jeřábek]** Emil Jeřábek, "The ubiquity of conservative translations", Review of Symbolic Logic 5(4), 2012. Preprint: https://users.math.cas.cz/~jerabek/papers/transl.pdf. Definitions 2.1, 2.2, Theorem 2.4.
- **[Krötzsch]** Markus Krötzsch, Knowledge Graphs lecture 7 (Datalog), TU Dresden, 25 Nov 2025. https://iccl.inf.tu-dresden.de/w/images/a/ae/KG2025-Lecture-07-print.pdf. Definitions 7.1 to 7.9 and the terminology slide. (Lecture notes, not a textbook; Abiteboul–Hull–Vianu chapter 12 could not be fetched.)
- **[Wiki-Herbrand]** Wikipedia, "Herbrand structure", section "Herbrand universe". https://en.wikipedia.org/wiki/Herbrand_structure. Secondary; its only general reference is Ebbinghaus, Flum, Thomas, *Mathematical Logic*.
- **[B&S]** Stanley Burris, H. P. Sankappanavar, *A Course in Universal Algebra*, Millennium edition (2012). https://www.math.uwaterloo.ca/~snburris/htdocs/UALG/univ-algebra2012.pdf. Chapter II Definitions 1.1, 1.2, 1.3, 11.1, 14.11.
- **[egglog]** Yihong Zhang, Yisu Remy Wang, Oliver Flatt, David Cao, Philip Zucker, Eli Rosenthal, Zachary Tatlock, Max Willsey, "Better Together: Unifying Datalog and Equality Saturation", PLDI 2023. https://arxiv.org/html/2304.04332v4. Sections 3.2–3.4, 4.1, 4.2, 7.
- **[BGMR]** Nikolaj Bjørner, Arie Gurfinkel, Ken McMillan, Andrey Rybalchenko, "Horn Clause Solvers for Program Verification", Fields of Logic and Computation II (2015). https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/nbjorner-yurifest.pdf. Section 2, Definition 1.
- **[SMT-LIB]** Clark Barrett, Pascal Fontaine, Cesare Tinelli, *The SMT-LIB Standard, Version 2.6* (2021-05-12). https://smt-lib.org/papers/smt-lib-reference-v2.6-r2021-05-12.pdf. Sections 5.1–5.4, Definitions 1, 6, 11, 12, 13.
- **[SEP-classical]** Stewart Shapiro, Teresa Kouri Kissel, "Classical Logic", Stanford Encyclopedia of Philosophy. https://plato.stanford.edu/entries/logic-classical/. Sections 2.1, 4.
- **[SEP-Church]** Peter Andrews, "Church's Type Theory", Stanford Encyclopedia of Philosophy. https://plato.stanford.edu/entries/type-theory-church/. Sections 1.2.1, 1.4.1, 2.
- **[Mathlib]** `FirstOrder.Language.Theory.ModelsBoundedFormula` and `ModelType` in the Mathlib copy under `cslib/.lake` (read locally), used to establish what `⊨ᵇ` means.

Two local paper libraries were searched; they contain no logic or logic-programming texts relevant here.

## 0. Consequence systems and embeddings (`Cslib/Foundations/Logic/ConsequenceSystem.lean`)

Sourced definition. [Jeřábek] Def. 2.1: a deductive system is a set of formulas `F` with a relation `⊢ ⊆ P(F) × F` satisfying reflexivity, monotonicity and cut. Def. 2.2: a translation is a function `f : F₀ → F₁` with `Γ ⊢₀ φ ⇒ f(Γ) ⊢₁ f(φ)`; it is conservative if this is an equivalence. Theorem 2.4: every finitary deductive system over a countable set of formulas has a conservative translation into classical propositional logic.

Findings:

1. **naming** — `ConsequenceSystem`. [Jeřábek] Def. 2.1. The structure is an arbitrary relation `Theory → Query → Prop` between two unrelated types; it has none of reflexivity, monotonicity or cut, and theories are not sets of queries, so it is not a consequence relation in the Tarski sense. "Entailment relation" or "satisfaction-like relation" would describe it; the docstring should say that no structural laws hold.
2. **more general / naming** — `ConsequenceSystem.Embedding`. [Jeřábek] Def. 2.2, Thm 2.4. `Embedding` is a conservative translation, but `onTheory` acts on whole theories, not as the image `f(Γ)` of a formula translation, and no injectivity or compositionality is required. By Thm 2.4 conservative translations exist between almost any pair of logics, so the existence of an `Embedding` carries little information; the name suggests more than it requires. State in the docstring that it is a conservative translation in the sense of Feitosa–D'Ottaviano, generalised to theory-level maps.

## 1. Propositional definite Horn programs (`Propositional/Horn/Closure.lean`, `NaiveEvaluation.lean` `FinProgram`, `Consequence.lean`)

Sourced definition. A definite clause is `h ← b₁, …, bₘ` with one head atom ([Krötzsch] Def. 7.1, propositional case: all predicates 0-ary). A program is a finite set of rules ([Krötzsch] Def. 7.2). Semantic consequence: true in every interpretation satisfying all premises ([SEP-classical] §4). The least model equals the fixpoint of the immediate-consequence operator ([Krötzsch] Def. 7.5, 7.7).

Findings:

3. **restrictive** — `Horn.consequenceSystem`, `finConsequenceSystem` (`Query := Atom`). [Krötzsch] Def. 7.2, 7.6. A query is one atom. The output of a program is a set of facts over output predicates, and goal clauses `← b₁, …, bₙ` (conjunctive queries) are not expressible. Harmless for single facts, but the query type should be documented as "one atom".
4. **more general** — `Horn.Program` (`clauses : Set _`). [Krötzsch] Def. 7.2 (P finite). Programs may have infinitely many clauses; the finite case is `FinProgram`. The name `Program` for the infinite case departs from the convention; consistent internally.
5. **naming, unsourced** — `exists_program_iff` docstring attributes the intersection-closure characterisation to McKinsey 1943 and Horn 1951. Horn 1951 is about direct products of algebras, not intersections of propositional models; I did not open either paper. Check the attribution.

No discrepancy found in `DefiniteClause.Holds`, `Program.models`, `Program.Derives`, `FinProgram.step` (inflationary operator, matches [Krötzsch] Def. 7.5 `D ∪ T_P(D)`).

## 2. Function-free Horn programs / Datalog (`FunctionFreeHorn/Basic.lean`, `LeastModel.lean`, `Consequence.lean`, `FirstOrder.lean`)

Sourced definition. [Krötzsch]: terms are variables or constants; predicates have an arity; a rule is `H ← B₁, …, Bₘ` (Def. 7.1). A program is `⟨P, P_in, P_out⟩` with `P` finite, input (EDB) predicates not occurring in rule heads (Def. 7.2). A match is a ground substitution "defined exactly on the variables in ρ" (Def. 7.4). A Herbrand model of `P` and database `D` contains `D` and is closed under matches (Def. 7.7). The output is the least model restricted to output predicates (Def. 7.6). First-order semantics: models have non-empty domains ([SEP-classical] §4).

Findings:

6. **wrong (edge case)** — `Program.Derives`, `Program.models` (`σ : Var → Const` total). [Krötzsch] Def. 7.4. A match is defined only on the variables of the rule. With `Const` empty and `Var` nonempty there is no total `σ`, so no rule fires, including variable-free rules over 0-ary predicates: `p ← q` with `X = {q}` does not derive `p`. The `ofFinHorn` docstring works around this with `[Nonempty Const]`; quantify over substitutions of `r.vars` only.
7. **more general** — `Program` (safety is not part of the definition; `Program.Safe` is a separate hypothesis). [Krötzsch] Def. 7.1 imposes no safety, but its remark "only a finite number of ground facts can ever be derived" presupposes it; textbook Datalog (Abiteboul–Hull–Vianu ch. 12, not opened, **unsourced**) requires range restriction. Unsafe programs are admitted and their entailment depends on the whole type `Const` (finding 11).
8. **unconventional** — `Atom`, `GroundAtom` (`args : List`), `language` ("every predicate is a relation symbol of every arity"). [Krötzsch] terminology slide ("predicates … have an arity"). Predicates carry no arity; `p(a)` and `p(a, b)` are both well formed and unrelated. Equivalent to a signature with one predicate per (name, arity) pair, but differs from the stated syntax.
9. **more general** — `consequenceSystem` (`Theory := Program × Finset GroundAtom`). [Krötzsch] Def. 7.2. No EDB/IDB split: input facts may use head predicates, and there are no declared input or output predicates.
10. **restrictive** — `consequenceSystem` (`Query := GroundAtom`). [Krötzsch] Def. 7.6. A query is a single ground fact rather than the output relation(s) of the program.
11. **edge case** — `Program.models`, `consequenceSystem`. [Krötzsch] Def. 7.7. The Herbrand universe is the type `Const`, not the constants of the program and the input. For safe programs the two agree on ground-atom entailment; for unsafe programs entailment changes with the choice of `Const` (e.g. `p(x) ←` entails `p(c)` for every `c : Const`).
12. **edge case** — `Program.models_toSentence_iff_derives` (needs `[Nonempty Const]`), `language`, `Program.theory`. [SEP-classical] §4. First-order models are nonempty; the theorem is not stated for empty `Const`, where by finding 6 the Datalog side also degenerates. `Pred`, `Var`, `Const` are forced into one universe `u`; harmless but restrictive. The translation itself (fact ↦ atomic sentence, rule ↦ universal closure of `⋀ body → head`, closure written `¬∃¬`) is the standard one; no discrepancy there.

## 3. Definite Horn programs with function symbols / pure Prolog (`FirstOrderHorn/Basic.lean`, `FirstOrder.lean`)

Sourced definition. Herbrand universe: all ground terms of the language; if the language has no constants, an arbitrary new constant is added ([Wiki-Herbrand], secondary). Lloyd, *Foundations of Logic Programming*, could not be opened (see "Sources requested").

Findings:

13. **wrong (edge case)** — `Program.models`, `Program.Derives` (`σ : Var → L.Term Empty`). [Wiki-Herbrand]. If `L` has no closed terms the Herbrand universe is empty instead of being extended by a constant, and if additionally `Var` is nonempty, no rule fires, not even a variable-free fact `p ←` over a 0-ary relation. `toFirstOrder` assumes `[Nonempty (L.Term Empty)]`, so `consequenceSystem` itself is degenerate in this case.
14. **more general, unsourced** — `Program` (`rules : Set _`). Programs in Lloyd are finite sets of clauses; here any set.
15. **restrictive, unsourced** — `consequenceSystem` (`Query := GroundAtom L`). A logic-programming query is a goal `← A₁, …, Aₙ` with variables, answered by substitutions (Lloyd ch. 1–2); only ground atomic queries are expressible.
16. **naming, unsourced** — module docstring "the logic of pure Prolog programs". Prolog's operational semantics (SLD resolution with depth-first search, no occurs check) is incomplete relative to least-Herbrand-model entailment; the file defines the declarative semantics of definite programs, not Prolog's.

No discrepancy found in the translation `Rule.toSentence` / `Atom.toFormula` beyond the shared closure construction.

## 4. Equational logic and ground equations (`Equational/Basic.lean`)

Sourced definition. [B&S] II Def. 1.1–1.3: an algebra of type `F` is a nonempty set with operations; a type is a set of function symbols only. Def. 11.1: `A ⊨ p ≈ q` if equality holds for every choice of elements. Def. 14.11: `Σ ⊨ p ≈ q` if every algebra satisfying `Σ` satisfies `p ≈ q`.

Findings:

17. **more general** — `Equation`, `consequenceSystem` (any `Language`). [B&S] II Def. 1.2. The language may contain relation symbols; they are ignored by equations and by entailment, so the relation equals that of the functional reduct.
18. **edge case** — `consequenceSystem` (`M : Type (max u v)` without `[Nonempty M]`). [B&S] II Def. 1.1 requires nonempty universes. The empty structure (possible only when `L` has no constants) satisfies every equation with at least one variable and has no ground terms to evaluate, so in my reasoning the consequence relation is unchanged; this argument is **unsourced**. It is inconsistent with `HornEquality.consequenceSystem`, which requires `[Nonempty M]`.
19. **edge case, unsourced** — `consequenceSystem` (models restricted to `Type (max u v)` while `Var : Type w`). Each equation uses finitely many variables, so countermodels can be taken as free algebras on finitely many generators in `Type (max u v)`; I expect no change in the relation, but this is not stated in any opened source.

`ofGround` (ground equations as `Var = Empty`) matches Def. 11.1/14.11 with `X = ∅`; no discrepancy.

## 5. Horn clauses with equality, "egglog-style" (`HornEquality/Basic.lean`, `FirstOrder.lean`)

Sourced definition. [egglog] §3.2, §4.1–4.2: an egglog database stores partial functions with a functional dependency from inputs to output; core rules have one head atom `f(p₁,…,pₖ) ↦ o` and body atoms; instances are `(DB, ≡)` with `≡` an equivalence on uninterpreted ids; conflicting outputs are resolved by `merge` (least id, or lattice join for interpreted sorts); the meaning is the inductive fixpoint `F_P^∞(I_⊥)` of the inflationary operator composed with rebuilding, starting from the empty database. Fresh ids are created during evaluation (compared to labelled nulls). §7 relates only a subset (union as the only merge) to the chase's model semantics.

Findings:

20. **naming** — module docstring "the logic of egglog rules", `consequenceSystem`. [egglog] §4.2, §7. The file defines universal Horn logic with equality under first-order consequence over all nonempty structures. egglog's semantics is a constructive fixpoint over a database of partial functions with merge and lattice values, not first-order consequence; they agree at most on the fragment §7 mentions. The docstring should say "universal Horn logic with equality" and drop the egglog claim or qualify it.
21. **unconventional** — `Atom`, `Rule.Holds` (`L.Structure`, total functions). [egglog] §3.2. egglog functions are partial and have a functional dependency enforced by `merge`; here functions are total and there is no merge or lattice structure.
22. **restrictive** — `consequenceSystem` (`Query := Atom L Var`, a single atom read universally). [egglog] §3.2–3.4. egglog queries are conjunctive patterns matched against the database, and extraction returns terms; a single universally-closed atom cannot express "some e-class matches the pattern".
23. **edge case** — `consequenceSystem` (`[Nonempty M]`). [SEP-classical] §4. Standard for first-order logic, but inconsistent with `Equational.consequenceSystem` (finding 18), which allows empty structures.

`toFirstOrder` (rule ↦ universal closure of `⋀ body → head`, query ↦ universal closure) is the standard translation; no discrepancy.

## 6. Constrained Horn clauses (`ConstrainedHorn/Basic.lean`, `Modulo.lean`)

Sourced definition. [BGMR] §2, Def. 1: a CHC is `∀var. body → head`, with `body ::= ⊤ | pred | body ∧ body | ∃var. body`, `head ::= pred`, `pred ::= upred | φ` where `upred` is an uninterpreted predicate applied to terms and `φ` a formula of the assertion language `A`. A clause whose head is a formula `φ` is a query or goal clause. Predicates have various arities. Constraints are interpreted by a theory (e.g. ⟨ℤ, +, ≤⟩), and the assertion language is an SMT-LIB logic. The problem solved is satisfiability of the conjunction `Π` (abstract, §1.2).

Findings:

24. **restrictive** — `Clause` (`head : Atom`). [BGMR] Def. 1. The head must be an uninterpreted atom; query/goal clauses with a constraint head (including `false`) are not expressible. These are the clauses that encode safety properties in verification.
25. **unconventional** — `consequenceSystem` (`Entails T q := q ∈ every satisfying interpretation`). [BGMR] abstract and §1.2. The CHC problem is satisfiability of a clause set (existence of an interpretation of the predicates). The Lean relation is entailment of a closed atom; combined with finding 24, CHC satisfiability is not expressible in this consequence system.
26. **restrictive** — `Clause`, `Atom.eval` (single background structure `D`, single sort). [BGMR] §2 (assertion language = SMT-LIB logic), [SMT-LIB] §5.1, Def. 1, 6. Background theories are many-sorted (e.g. integers, booleans, arrays together) and predicates take arguments of several sorts; here everything ranges over one carrier `D`.
27. **unconventional** — `Atom` (`args : List`), `predicateLanguage` (every predicate at every arity). [BGMR] §2 ("predicate symbols of various arities"). Predicates carry no fixed arity.
28. **restrictive** — `consequenceSystem` (`Query := Atom L Pred Empty`). [BGMR] proof of Prop. 3 (initial model over constants of `I(A)`). Only elements denoted by closed `L`-terms can be queried; in a structure without constants (or e.g. reals with only `0, 1, +`) most elements cannot be named.
29. **edge case** — `consequenceSystem` (no `[Nonempty D]`) vs `toModulo` (`[Nonempty D]`, `D : Type (max u v w)`). [SMT-LIB] Def. 6 (sort domains non-empty). `Basic` admits an empty background; the embedding into SMT requires nonempty `D` in a specific universe.

`toModulo` (clause ↦ universal closure of `constraint ∧ body → head`, background class = structures isomorphic to `D`) matches [SMT-LIB] Def. 12's use of isomorphism; no further discrepancy. The body in Lean has no `∃var` (Def. 1 allows it), which is equivalent after prenexing into the clause's universal prefix.

## 7. First-order logic with equality (`FirstOrder/Consequence.lean`)

Sourced definition. [SEP-classical] §2.1: identity `=` is a logical symbol. §4: an interpretation has a non-empty domain; `Γ ⊨ θ` if every interpretation satisfying `Γ` satisfies `θ`. [Mathlib]: `T ⊨ᵇ φ` quantifies over `ModelType` with `Nonempty` carrier in universe `max u v` (for sentences).

Findings:

30. **edge case, unsourced** — `firstOrderConsequenceSystem` (`⊨ᵇ` quantifies over models in `Type (max u v)` only). By downward Löwenheim–Skolem a countermodel exists of cardinality at most `|L| + ℵ₀`, which fits in `Type (max u v)`, so the relation is the standard one; no opened source states this.

Otherwise no discrepancy found: theories are sets of sentences, queries are sentences, equality is built in, domains are nonempty.

## 8. First-order logic modulo theories / SMT (`FirstOrder/Modulo.lean`)

Sourced definition. [SMT-LIB] §5.1, 5.3: many-sorted first-order logic with equality; each sort denotes a non-empty set (Def. 6). Def. 11: a Σ-theory is a class of Σ-structures. Def. 12: a combination consists of structures whose reducts are isomorphic to models of the components. Def. 13: `Γ ⊨_T φ` iff every model of `T` satisfying `Γ` satisfies `φ`; satisfiability in `T` means satisfied by some model of `T`.

Findings:

31. **restrictive** — `moduloConsequenceSystem`. [SMT-LIB] §5.1, Def. 1, 6. One-sorted: the free symbols of `L'` range over the same carrier as the background structure. SMT-LIB's `Bool` sort, multiple theory sorts, and uninterpreted sorts declared by `declare-sort` have no counterpart.
32. **edge case** — `moduloConsequenceSystem` (`K` an arbitrary predicate on types). [SMT-LIB] Def. 11, 12. `K` need not be closed under isomorphism, so the relation can distinguish isomorphic structures; SMT-LIB theory combination works up to isomorphism.
33. **edge case** — `moduloConsequenceSystem` (`M : Type (max u v u' v')`). [SMT-LIB] Def. 11 (any class). A theory whose intended models live only in a larger universe cannot be given as `K`; for first-order axiomatised theories Löwenheim–Skolem makes this harmless (**unsourced**).

Def. 13 entailment otherwise matches `Entails`; `ofFirstOrder` (empty background, `K = True`) is the standard reduction; no discrepancy.

## 9. Higher-order logic with standard semantics (`HigherOrder/Basic.lean`, `FirstOrder.lean`)

Sourced definition. [SEP-Church] §1.2.1: base types `ι` (individuals) and `o` (truth values), function types. §1.4.1: the primitive logical constants of Andrews's Q₀ are equality `Q_{(oα)α}` at every type and a description operator `ι_{ι(oι)}`; other connectives and `Π` are defined. §2: a frame has nonempty domains, `D_o = {T, F}`; a standard model has `D_{αβ}` = all functions; a wff is valid in a model if true under every assignment; a model for a set `H` makes every member valid. Standard validity is not captured by the axioms (Gödel).

Findings:

34. **restrictive** — `Term` (no description operator). [SEP-Church] §1.4.1. Q₀ has `ι_{ι(oι)}` as a primitive whose interpretation is fixed (maps a singleton set to its element). It can only be added here as a signature constant with an arbitrary interpretation, plus an axiom in the theory.
35. **edge case, unsourced** — `consequenceSystem` (`D : Type w` for a fixed universe parameter `w`). Under standard semantics HOL sentences can state properties of the full powerset hierarchy over `D`, and entailment is not invariant under changing which sets are available; the relation is parametrised by `w` and may differ between universes. [SEP-Church] §2 notes incompleteness but not this; the claim is my reasoning.
36. **unconventional** — `Ty.Sem` (`prop ↦ ULift Prop`). [SEP-Church] §2 (`D_o = {T, F}`). Truth values are Lean propositions; with `propext` and classical logic this is a two-element type up to equality, so the semantics agrees, but the definition relies on Lean's classical axioms to do so.

The entailment ("every formula of `T` true in every environment ⇒ `φ` true in every environment") matches [SEP-Church] §2's "model for `H`" and validity. Nonempty `D`, all-functions function spaces, equality at every type: no discrepancy. `ofFormula` (quantifier at depth `n` binds the variable named `n`, i.e. de Bruijn levels) and `FirstOrderConstant` (n-ary symbols as curried constants) are the standard embedding of first-order into simple type theory; no discrepancy found.

## Sources requested

- J. W. Lloyd, *Foundations of Logic Programming*, 2nd ed., Springer 1987: definitions of Herbrand universe (no-constants case), program (finite?), goal and correct answer. Findings 13–16 depend on it.
- S. Abiteboul, R. Hull, V. Vianu, *Foundations of Databases*, Addison-Wesley 1995, chapter 12 (Datalog): definition of rule, range restriction, edb/idb, semantics. Finding 7; would strengthen 6, 8–11. The publisher's site (webdam.inria.fr) failed TLS verification.
- J. C. C. McKinsey, "The decision problem for some classes of sentences without quantifiers", JSL 8 (1943); A. Horn, "On sentences which are true of direct unions of algebras", JSL 16 (1951): finding 5.
- P. B. Andrews, *An Introduction to Mathematical Logic and Type Theory*, 2nd ed., Kluwer 2002, §5.4 (standard models, consequence): to confirm finding 35 and the consequence relation directly from the textbook rather than the SEP entry.
