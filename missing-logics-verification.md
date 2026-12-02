# Verification of claims about logics and automated reasoning tools

Checked 2026-11-30. Verdicts: **confirmed**, **partly correct**, **wrong**, **could not verify**. A claim is split into parts (a, b, …) where the parts got different verdicts. "Could not verify" means no page that states the point was opened. It does not mean the point is doubtful.

Summary by part: 30 confirmed, 4 partly correct, 0 wrong, 9 could not verify.

## A. Propositional satisfiability (SAT)

**1. MiniSat, CaDiCaL, Kissat are CNF SAT solvers.** Confirmed. MiniSat is "a minimalistic, open-source SAT solver" and its site also distributes a CNF preprocessor. CaDiCaL reads DIMACS (CNF) input (`cadical [ dimacs [ proof ] ]`). Kissat is "a keep it simple and clean bare metal SAT solver" and a port of CaDiCaL. Arbitrary propositional formulas reach these solvers only after conversion to CNF (e.g. Tseitin).
Sources: N. Eén, N. Sörensson, MiniSat page, http://minisat.se/ ; A. Biere, CaDiCaL README, https://github.com/arminbiere/cadical ; A. Biere, Kissat README, https://github.com/arminbiere/kissat

**2. SAT is decidable and NP-complete; there is no least model in general, unlike definite Horn clauses.** Confirmed. The Horn-satisfiability article contrasts NP-complete general SAT with Horn-SAT, and says the assignment the Horn algorithm produces is the minimal model. That definite clauses have a unique minimal model is due to van Emden and Kowalski. Counterexample for general formulas: p ∨ q has the two incomparable minimal models {p} and {q}.
Sources: Wikipedia, "Horn-satisfiability", https://en.wikipedia.org/wiki/Horn-satisfiability ; Wikipedia, "Horn clause", https://en.wikipedia.org/wiki/Horn_clause

**3. Horn-SAT is linear-time.** Confirmed (Dowling and Gallier 1984, J. Logic Programming 1(3):267–284).
Source: Wikipedia, "Horn-satisfiability", https://en.wikipedia.org/wiki/Horn-satisfiability

## B. Quantifier-free SMT

**4a. Z3 decides QF EUF, linear integer arithmetic (LIA), linear real arithmetic (LRA), bit-vectors and arrays.** Confirmed. Programming Z3 has sections on congruence closure for EUF, solving LRA, arithmetic fragments, "Deciding Arrays by Reduction to EUF", and solving bit-vectors.
Source: N. Bjørner, L. de Moura, L. Nachmanson, C. Wintersteiger, "Programming Z3", https://theory.stanford.edu/~nikolaj/programmingz3.html

**4b. The same holds for cvc5.** Could not verify. No cvc5 theory documentation was opened.

**5. String theory: decidability open or undecidable in general.** Partly correct. The status depends on which operations are included. (i) Word equations alone are decidable (Makanin 1977). (ii) For word equations with length constraints, decidability is a long-standing open problem; only solved-form fragments are known to be decidable (Ganesh et al.). (iii) Any string theory with replace-all is undecidable unless a straight-line restriction is imposed, and the straight-line fragment becomes undecidable again once length constraints are added (Chen et al., POPL 2018). The string theory that solvers actually implement includes replace-all and length, so it is undecidable. "Open" applies only to the word-equations-plus-length fragment.
Sources: T. Chen, Y. Chen, M. Hague, A. W. Lin, Z. Wu, "What Is Decidable about String Constraints with the ReplaceAll Function", https://arxiv.org/abs/1711.03363 ; V. Ganesh, M. Minnes, A. Solar-Lezama, M. Rinard, "Word Equations with Length Constraints: What's Decidable?", https://arxiv.org/abs/1306.6054 (the "open" status is stated in its body and by citing papers; the abstract says only that solved-form fragments are decidable)

**6. With quantifiers SMT solvers are incomplete, instantiate heuristically (E-matching) and may answer unknown.** Partly correct. E-matching is heuristic instantiation driven by ground terms. But quantified SMT is not incomplete across the board: model-based quantifier instantiation (MBQI) in Z3 is complete for several decidable fragments, including EPR, UFBV and the array property fragment. The accurate statement is that quantified SMT is incomplete in general (for instance with E-matching alone), but complete for specific fragments.
Source: Bjørner et al., "Programming Z3", §6.1.3–6.1.4, https://theory.stanford.edu/~nikolaj/programmingz3.html

**7. Congruence closure decides ground equational entailment in O(n log n) and is the core of the EUF solver.** Partly correct. It is the core of the EUF solver (confirmed: Programming Z3 §3.1.1). The bound is not unconditional. Nelson and Oppen (J. ACM 1980) cite Downey–Sethi–Tarjan as worst-case O(m log² m) on a graph with m edges, made O(m log m) in average case with hashing. Their own decision procedure is stated as "average time O(n log n)". So O(n log n) is the expected or average bound, not a clean worst-case bound.
Sources: G. Nelson, D. C. Oppen, "Fast Decision Procedures Based on Congruence Closure", J. ACM 27(2), 1980, https://web.eecs.umich.edu/~weimerw/2011-6610/reading/nelson-oppen-congruence.pdf ; Bjørner et al., "Programming Z3"

## C. Decidable fragments of first-order logic

**8. Bernays–Schönfinkel / EPR (∃*∀*, no function symbols) is decidable; iProver and Z3 decide it.** Confirmed. Satisfiability is NEXPTIME-complete. Korovin writes: "All known instantiation-based methods are decision procedures for the EPR fragment" (iProver is instantiation-based). Programming Z3 lists EPR among the decidable fragments that MBQI covers.
Sources: Wikipedia, "Bernays–Schönfinkel class", https://en.wikipedia.org/wiki/Bernays%E2%80%93Sch%C3%B6nfinkel_class ; K. Korovin, "Instantiation-based automated reasoning: from theory to practice", CADE 2009, https://korovin.gitlab.io/pub/cade09.pdf ; Bjørner et al., "Programming Z3"

**9a. ELK is an OWL reasoner for the EL family.** Confirmed: "The goal of ELK is to fully support the OWL 2 EL profile."
Source: Oxford KRR group, ELK page, https://www.cs.ox.ac.uk/isg/tools/ELK/

**9b. EL is polynomial-time; HermiT and Konclude are OWL reasoners.** Could not verify. The pages opened do not state these points.

**10. The guarded fragment and the two-variable fragment (FO²) are decidable.** Confirmed. FO² satisfiability and finite satisfiability are decidable (Grädel, Kolaitis, Vardi 1997, building on Mortimer). The guarded-logic article states the decidability of guarded logic; that source is weak.
Sources: Wikipedia, "Two-variable logic", https://en.wikipedia.org/wiki/Two-variable_logic ; Wikipedia, "Guarded logic", https://en.wikipedia.org/wiki/Guarded_logic

## D. Negation as failure

**11. Soufflé: stratified negation and aggregates.** Confirmed: "rules involving negation must be stratifiable"; "Aggregate functions min, max, sum, and count are available".
Sources: Soufflé docs, "Rules", https://souffle-lang.github.io/rules ; "Aggregates", https://souffle-lang.github.io/aggregates

**12. A stratified program has a unique canonical model; the semantics is non-monotone.** Confirmed. Stratification guarantees "a unique formal interpretation", computed as an iterated stratum-by-stratum least fixpoint. Non-monotonicity follows from `p :- not q.`: adding the fact `q` removes `p`. The name "perfect model" (Przymusinski) is not stated in the pages opened.
Source: Wikipedia, "Stratification (mathematics)", https://en.wikipedia.org/wiki/Stratification_(mathematics)

**13. clingo is an ASP system; a program can have several or no stable models.** Confirmed: "A program with negation may have many stable models or no stable models". `p ← not p` has none.
Sources: Potassco, clingo page, https://potassco.org/clingo/ ; Wikipedia, "Stable model semantics", https://en.wikipedia.org/wiki/Stable_model_semantics

## E. Existential rules

**14. Existential heads (TGDs, Datalog±); the chase builds a universal model and may not terminate; VLog and Vadalog are reasoners.** Confirmed. A TGD is "a Horn-like rule with existentially-quantified variables in the head". The chase "can be infinite", and chase(D, Σ) "is a universal model". Rulewerk (the front end to VLog) allows existential variables "only in the HEAD". Vadalog is based on Warded Datalog±, which "admits existential quantification".
Sources: A. Calì, G. Gottlob, M. Kifer, "Taming the Infinite Chase", JAIR 2013, https://arxiv.org/abs/1212.3357 ; Rulewerk wiki, "Rule syntax grammar", https://github.com/knowsys/rulewerk/wiki/Rule-syntax-grammar ; Vadalog handbook, https://www.vadalog.org/vadalog-handbook/latest/vadalog-language.html

## F. Type theories and higher-order provers

**15a. Lean, Coq/Rocq and Agda use dependent type theories.** Confirmed. Rocq: "The underlying formal language of the Rocq Prover is a Calculus of Inductive Constructions". Lean's core is "a dependently typed λ-calculus". Agda's documentation is organised around dependent types.
Sources: Rocq reference manual, "Typing rules", https://rocq-prover.org/doc/V9.0.0/refman/language/cic.html ; Lean language reference, "The Type System", https://lean-lang.org/doc/reference/latest/The-Type-System/ ; Agda docs, "What is Agda?", https://agda.readthedocs.io/en/latest/getting-started/what-is-agda.html

**15b. Isabelle/HOL uses simple type theory.** Could not verify. The overview page says only "higher-order logic", and the tutorial PDF could not be fetched.

**16a. Zipperposition, Leo-III and Vampire's higher-order mode target Henkin semantics.** Confirmed. Leo-III is "An Automated Theorem Prover for Classical Higher-Order Logic with Henkin Semantics". Zipperposition's λ-superposition calculus: "We use Henkin semantics, as opposed to the standard semantics". Vampire's 2024 higher-order calculus: "the completeness of the calculus with respect to Henkin semantics is an open question". So Henkin semantics is the reference semantics, but completeness has not been proved.
Sources: Leo-III repository, https://github.com/leoprover/Leo-III ; A. Bentkamp, J. Blanchette, S. Tourret, P. Vukmirović, U. Waldmann, "Superposition for Higher-Order Logic", https://arxiv.org/abs/2102.00453 ; A. Bhayat, M. Suda, "A Higher-Order Vampire", IJCAR 2024, https://arxiv.org/abs/2407.05208

**16b. TPTP THF is specified with Henkin semantics.** Could not verify. The TPTP pages tried returned 404.

**17. Under standard semantics the valid higher-order sentences are not r.e.; under Henkin semantics they are.** Confirmed. Second-order validity is "the complete Π₂-set" (Tharp), and not even Σ¹ₙ, so it is not r.e. Henkin's completeness theorem gives a recursive proof system complete for Henkin models.
Source: J. Väänänen, "Second-order and Higher-order Logic", Stanford Encyclopedia of Philosophy, https://plato.stanford.edu/entries/logic-higher-order/

## G. Other problem kinds

**18. SPIN (LTL), NuSMV (LTL, CTL) and TLC are model checkers.** Confirmed. SPIN 6 has "two different formalisms for specifying LTL formulae". The NuSMV 2.6 manual has sections "CTL Specifications" and "LTL Specifications". TLC is "A model checker and simulator for executable TLA+ specifications", checking safety and liveness.
Sources: spinroot.com, "ltl" manual page, https://spinroot.com/spin/Man/ltl.html ; FBK, NuSMV 2.6 User Manual, https://nusmv.fbk.eu/userman/v26/nusmv.pdf ; L. Lamport, TLA+ tools page, https://lamport.azurewebsites.net/tla/tools.html

**19. MONA decides WS1S and WS2S via automata.** Confirmed: "decision procedures for the Weak Second-order Theory of One or Two successors", by translation to finite-state automata.
Source: BRICS, MONA, https://www.brics.dk/mona/

**20a. MiniZinc is a constraint modelling language.** Confirmed: "a high-level constraint modelling language … to easily express and solve discrete optimisation problems". MiniZinc also handles pure satisfaction problems.
Source: MiniZinc, https://www.minizinc.org/

**20b. ILP, MaxSAT and pseudo-Boolean (PB) solving are optimisation problems.** Partly correct. PB solving has both a decision form and an optimisation form: the PB competition runs "PBS (PB Satisfaction) and PBO (PB Optimization)" tracks. MaxSAT is an optimisation problem. ILP likewise has a feasibility (decision) form and an optimisation form; no page was opened for ILP or MaxSAT.
Source: CRIL, Pseudo-Boolean Competition 2024, https://www.cril.univ-artois.fr/PB24/

**21. Viper, VeriFast, Dafny are program verifiers; Dafny and Viper use Z3; VeriFast uses separation logic.** Confirmed, with one detail. Viper's Silicon backend "uses the Z3 SMT solver". Its Carbon backend translates to Boogie, and the page does not name Boogie's solver. Dafny's verifier "is powered by Boogie" and Z3. VeriFast verifies programs annotated with "preconditions and postconditions written in separation logic", and ships Z3.
Sources: ETH Zürich PM group, Viper, https://www.pm.inf.ethz.ch/research/viper.html ; Dafny Reference Manual, https://dafny.org/latest/DafnyRef/DafnyRef ; VeriFast repository, https://github.com/verifast/verifast

**22. Gröbner bases decide ideal membership; CAD decides the theory of real closed fields.** Confirmed. Reduction by a Gröbner basis "yields 0 if and only if f is in I". Tarski proved the real closed field (RCF) theory complete and decidable via quantifier elimination, and Collins' cylindrical algebraic decomposition (CAD) is a quantifier-elimination algorithm of complexity d^{2^{O(n)}}.
Sources: Wikipedia, "Gröbner basis", https://en.wikipedia.org/wiki/Gr%C3%B6bner_basis ; Wikipedia, "Real closed field", https://en.wikipedia.org/wiki/Real_closed_field

## H. Rewriting, equational proving, induction

**23a. Successful Knuth–Bendix completion yields a convergent rewrite system and decides the word problem.** Confirmed: "When the algorithm succeeds, it effectively solves the word problem". Otherwise it may run forever or fail on an unorientable equation.
Source: Wikipedia, "Knuth–Bendix completion algorithm", https://en.wikipedia.org/wiki/Knuth%E2%80%93Bendix_completion_algorithm

**23b. The word problem for equational theories is undecidable in general.** Could not verify. The page opened does not state it.

**24a. Waldmeister and Twee are unit-equality provers in CASC UEQ.** Confirmed. Waldmeister is "a highly efficient theorem prover for unit equational logic" and won its CASC division. Twee is "an equational theorem prover based on Knuth-Bendix completion", and Twee 2.5 entered the UEQ division at CASC-J12.
Sources: MPI Informatik, Waldmeister, https://www.mpi-inf.mpg.de/departments/automation-of-logic/software/waldmeister ; N. Smallbone, Twee, https://github.com/nick8325/twee ; G. Sutcliffe, CASC-J12 entrants, https://tptp.org/CASC/J12/Entrants.html

**24b. Maude is a rewriting-logic system.** Could not verify. The Maude home page only links to "Rewriting Logic" without stating it.

**25a. ACL2 is quantifier-free first-order logic with induction.** Could not verify. The ACL2 documentation returned 403.

**25b. Vampire and cvc5 have induction modes.** Confirmed. cvc5 has the options `quant-ind` ("use all available techniques for inductive reasoning"), `conjecture-gen`, `dt-stc-ind` and `int-wf-ind`. Vampire integrates induction over inductive datatypes into saturation (Hajdu, Kovács, Rawson, Voronkov, "The Vampire Approach to Induction", PAAR 2022). Only the search result was seen for the Vampire paper, but the cvc5 part and the existence of the Vampire line of work are clear.
Sources: cvc5 options, https://cvc5.github.io/docs/latest/options.html ; M. Hajdu et al., "Getting Saturated with Induction", https://arxiv.org/abs/2402.18954 (not opened)

**26. TPTP TFF is many-sorted/polymorphic and equivalent in expressive power to unsorted FOL.** Could not verify. The TPTP documentation pages returned 404.

## I. Earlier claims

**27. Datalog: data complexity P, combined complexity EXPTIME-complete.** Confirmed. Data complexity is P-complete. Theorem 4.5 of Dantsin et al.: "Datalog is program complete for EXPTIME". Combined complexity has the same EXPTIME bound (the membership argument is grounding to an exponential propositional program).
Sources: E. Dantsin, T. Eiter, G. Gottlob, A. Voronkov, "Complexity and Expressive Power of Logic Programming", ACM Comput. Surv. 33(3), 2001, https://www.dbai.tuwien.ac.at/staff/pichler/complexity/dantsin-etal-2001.pdf ; Wikipedia, "Datalog", https://en.wikipedia.org/wiki/Datalog

**28. Definite Horn entailment with function symbols is undecidable and semi-decidable; Prolog's DFS is incomplete.** Confirmed. Horn clause logic "is equivalent in computational power to a universal Turing machine", so entailment is undecidable. SLD resolution is "sound and refutation complete for Horn clauses", which makes entailment semi-decidable. Depth-first search "is incomplete if the search space contains infinite branches".
Sources: Wikipedia, "Horn clause", https://en.wikipedia.org/wiki/Horn_clause ; Wikipedia, "SLD resolution", https://en.wikipedia.org/wiki/SLD_resolution

**29. Constrained Horn clause (CHC) satisfiability over LIA is undecidable; Spacer and Eldarica solve CHCs.** Confirmed. Spacer is enabled with `fixedpoint.engine=spacer` over linear arithmetic, arrays and bit-vectors, and "the problem is undecidable in general". Eldarica is "a model checker for Horn clauses".
Sources: A. Gurfinkel, "Spacer" slides, HCVS 2017, https://software.imdea.org/Conferences/hcvs17/slides/arie_slides.pdf ; Eldarica repository, https://github.com/uuverifiers/eldarica

**30. egg does equality saturation over e-graphs; egglog combines Datalog and equality saturation.** Confirmed: egglog "combines the power of equality saturation and Datalog". egg is "the original high-performance, flexible e-graph library".
Sources: egglog repository, https://github.com/egraphs-good/egglog ; egraphs-good, https://egraphs-good.github.io/

**31a. Vampire is a saturation-based (superposition) prover with equality.** Confirmed. The Vampire site describes its basis in the superposition calculus.
Source: Vampire, https://vprover.github.io/

**31b. E is saturation-based; both provers are refutation-complete.** Could not verify. E's page says only "full first-order logic … with equality". No source was opened that states refutational completeness.

**32. Presburger arithmetic and RCF are complete and decidable; arithmetic with multiplication is not, and its true sentences are not r.e.** Confirmed. Presburger arithmetic is complete and decidable (Presburger 1929). RCF is complete and decidable (Tarski). Peano arithmetic is undecidable (Church) and incomplete (Gödel). Th(ℕ) "is not decidable nor recursively enumerable".
Sources: Wikipedia, "Presburger arithmetic", https://en.wikipedia.org/wiki/Presburger_arithmetic ; "Real closed field", https://en.wikipedia.org/wiki/Real_closed_field ; "True arithmetic", https://en.wikipedia.org/wiki/True_arithmetic

**33. van Benthem: modal logic is the bisimulation-invariant fragment of first-order logic.** Confirmed: "modal logic is the fragment of first-order logic invariant under bisimulation" (van Benthem 1976).
Source: Wikipedia, "Bisimulation", https://en.wikipedia.org/wiki/Bisimulation

**34. Birkhoff HSP theorem.** Confirmed. A class of same-signature algebras is a variety (equationally definable) exactly when it is closed under homomorphic images, subalgebras and arbitrary products.
Source: Wikipedia, "Variety (universal algebra)", https://en.wikipedia.org/wiki/Variety_(universal_algebra)
