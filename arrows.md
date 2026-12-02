---
title: Which logic does your problem live in?
subtitle: A map of the logics behind Datalog engines, Prolog, egg, SMT solvers and first-order provers, with what each one is for, what it guarantees, and what each step up buys and costs.
lang: en
---

Automated reasoning tools look interchangeable from a distance. Each one takes some facts and rules and answers questions about them. Up close they differ in one decisive way: what the tool promises about its own behaviour. A Datalog engine always stops. Prolog may run forever on a question that has an answer. A first-order prover finds a proof if there is one and otherwise may never return.

Those promises are not accidents of implementation. Each tool decides a problem in a particular logic, and the logic fixes which promises are possible at all. This post is a map of those logics. For each one it says what the logic can state, what it is used for, and what an algorithm for it can guarantee. For each arrow between two logics it says what the upper logic can compute that the lower one cannot.

![The logics and the embeddings between them. An arrow from $A$ to $B$ means every question in $A$ can be translated into a question in $B$ with the same answer. Logics below the horizontal line have a canonical model; logics above it do not.](diagrams/embeddings-plain.svg)

The facts about tools, complexity and decidability below were checked against sources; the verdicts, including the few that could not be confirmed, are in `missing-logics-verification.md`.

# How to read the map

## Nodes are problems

Every node has the same three ingredients. A **theory** is what you write down: a program, a set of rules, a set of axioms. A **query** is what you ask. **Entailment** is the relation "the theory forces the query to be true", written $T \models q$.

In every node entailment is defined the same way: $q$ holds in every model of $T$. What changes from node to node is what a theory may say, and therefore how many models it has and how hard it is to find out what they share.

## Arrows are embeddings

An arrow $A \to B$ is a pair of translations, one for theories and one for queries, such that

$$T \models_A q \quad\Longleftrightarrow\quad \tau(T) \models_B \tau(q).$$

So anything you can ask in $A$ you can also ask in $B$ and get the same answer. In that sense the logics get stronger as you go up the diagram. Embeddings compose, so a path of arrows is itself an embedding; the map draws only the single steps.

## The rule of thumb

If stronger logics can answer everything weaker ones can, why not always use the strongest? Because **guarantees do not travel along arrows**. Translating a Datalog program into first-order logic preserves its answers and loses the promise that the computation stops.

::: guarantee
**Pick the lowest node that can state your problem.** Lower means stronger guarantees: termination, a canonical model, predictable cost.
:::

## What "cannot" means

Saying that $A$ cannot answer a question of $B$ needs care, because there are two different senses and they disagree in the middle of the diagram.

**Cannot state it.** $A$ has no syntax for the thing. A Horn program has no way to write "$p$ or $q$, I do not say which".

**Cannot compute it.** No algorithm translates $B$'s questions into $A$'s. This is the sense that matters for choosing a tool, and it is settled by decidability: if entailment in $A$ is decidable and entailment in $B$ is not, no computable translation from $B$ to $A$ exists.

The two senses come apart from Horn clauses with function symbols upwards. Those logics are all undecidable and all semi-decidable, and each one can encode a theorem prover for the others. So Prolog *can* answer first-order questions, by running a prover written in Prolog. What it cannot do is state them.

Each step below says which sense applies.

# The Horn family

A Horn rule says "if all of these hold, then that holds". There is exactly one conclusion and no negation. This restriction has one large consequence: every Horn program has a **least model**, the set of facts that are forced and nothing else. "Entailed" then means "in the least model", and a tool can simply build that model.

## Finite propositional Horn programs

```prolog
wet :- rain.
slippery :- wet, cold.
rain.
cold.
```

Atoms are indivisible names and a program is a finite list of rules. The question is whether an atom follows.

### What it is for

Dependency resolution (what must be rebuilt, what must be installed), simple rule engines, and the unit-propagation step inside every Boolean satisfiability (SAT) solver.

::: guarantee
**Guarantees.** Forward chaining adds one atom per step and stops when nothing new follows, after at most as many rounds as there are rule heads. It computes exactly the entailed atoms. With the right bookkeeping it runs in time linear in the size of the program.
:::

## Propositional Horn programs

The same rules, but a program may have infinitely many of them. No tool takes an infinite program as input, so this node is not a tool's logic. It is on the map because it is where grounding lands: replacing every rule with variables by all of its instances.

::: step
**Step up from finite programs: infinitely many rules.** On the map this is the two-step route through Datalog; arrows that are compositions of two others are not drawn. The program $\{p_0\} \cup \{p_i \to p_{i+1} \mid i \in \mathbb{N}\}$ entails every $p_n$. A finite program entails at most as many atoms as it has rule heads, so no finite program does this. This is a "cannot compute" in the strongest form: no translation of any kind exists, computable or not.
:::

## Function-free Horn programs (Datalog)

```prolog
path(X, Y) :- edge(X, Y).
path(X, Z) :- edge(X, Y), path(Y, Z).
```

Atoms now have arguments, which are variables or constants. A rule with variables stands for all of its instances. The program is separate from the data: the two rules above compute reachability for any set of `edge` facts.

### What it is for

Recursive database queries, static program analysis (which pointer can point where, which call can reach which function), access-control policies, and knowledge-graph reasoning. Wherever the question is "what follows from these facts under these rules" and the set of objects is fixed in advance.

::: guarantee
**Guarantees.** There are no function symbols, so the only objects are the constants already present. That makes the set of possible facts finite, and evaluation must stop. The result is the unique least model, independent of the order in which rules fire. Cost is polynomial in the amount of data for a fixed program.
:::

::: step
**Step up from finite propositional programs: variables.** One program now serves every input. A propositional program names fixed atoms, so a new graph needs a new program. For a fixed finite set of constants the propositional program does exist, by grounding, with up to $(\text{number of constants})^{(\text{number of variables})}$ instances per rule. So this is a "cannot state it uniformly" rather than a "cannot compute".
:::

::: step
**Step down to propositional programs: grounding.** The arrow from function-free programs to (infinite) propositional programs replaces each rule by all its instances. It is the semantics of Datalog, not a way to replace a Datalog engine with a propositional one.
:::

## Horn programs with function symbols (Prolog)

```prolog
nat(zero).
nat(succ(X)) :- nat(X).

append(nil, Ys, Ys).
append(cons(X, Xs), Ys, cons(X, Zs)) :- append(Xs, Ys, Zs).
```

Arguments may now be built with function symbols, so terms can nest without bound: `succ(succ(zero))`, `cons(a, cons(b, nil))`.

### What it is for

Computing with data structures inside a logic: parsers, interpreters, type checkers, symbolic manipulation, search problems. Pure Prolog is this logic plus a fixed search strategy.

::: guarantee
**Guarantees.** There is still a least model, so "entailed" still has one canonical meaning. Every entailed fact has a finite derivation, so a fair search finds it eventually. Nothing more is promised: the least model can be infinite and entailment is undecidable. Prolog's depth-first search is not fair, so it can loop on a query that has a derivation.
:::

::: step
**Step up from Datalog: unbounded data.** `nat` above entails $\mathrm{nat}(\mathrm{succ}^n(\mathrm{zero}))$ for every $n$. Lists, trees and numbers all need function symbols. This is a "cannot compute": Datalog is decidable, and Horn clauses with function symbols can simulate a Turing machine.

This is also where Skolemization leads. Replacing "for every $x$ there is a $y$" by a function $f(x)$ removes the existential quantifier and introduces a function symbol. A problem that looked function-free stops being so.
:::

## Constrained Horn clauses

```prolog
inv(X) :- X = 0.
inv(X + 1) :- inv(X), X < 10.
false :- inv(X), X > 10.
```

Horn rules whose bodies may contain constraints over a background theory such as integer arithmetic. The unknowns are the predicates (`inv` above); the question is whether some interpretation of them satisfies all the rules.

### What it is for

Software verification. A loop invariant is an unknown predicate; the rules say it holds initially, is preserved by the loop body, and excludes the error. Solvers such as Spacer (in Z3) and Eldarica take this format.

::: guarantee
**Guarantees.** None in general: over integer arithmetic the problem is undecidable. When a solver does answer, the answer comes with evidence, either an invariant or a counterexample trace.
:::

::: step
**Step up from Datalog: interpreted operations.** Datalog constants are bare names; there is no $+$ or $<$. This is a "cannot compute", again by decidability.
:::

# The equational family

Here the only relation is equality, and the question is always "are these two terms equal, given these equations".

## Ground equations

From $f(a) = b$ and $a = c$, conclude $f(c) = b$. The equations mention specific terms and have no variables.

### What it is for

The equality reasoning inside SMT solvers and inside proof-assistant tactics such as `congr` and `cc`. Any time a tool must track which expressions are known to be equal.

::: guarantee
**Guarantees.** Decidable, and fast: the congruence-closure algorithm runs in roughly $n \log n$ time on average for $n$ subterms (the proved worst case is $n \log^2 n$).
:::

## Equational theories

From $x + 0 = x$ and $x + s(y) = s(x + y)$, conclude $s(0) + s(0) = s(s(0))$. Equations now have variables, read as "for all".

### What it is for

Algebra, and rewriting expressions into better ones: compiler optimisation, simplifying queries, floating-point repair. This is what egg does. It stores all equivalent forms of an expression compactly (an e-graph), applies the equations until nothing new appears, and extracts the cheapest form.

::: guarantee
**Guarantees.** Semi-decidable: if two terms are equal, applying equations finds it eventually. Saturation may never finish, because an equation like associativity keeps producing new terms. When it does finish, the answer is complete. If the equations can be oriented into a terminating, confluent rewrite system, equality becomes decidable by normalising both sides.
:::

::: step
**Step up from ground equations: variables.** One equation covers infinitely many instances. This is a "cannot compute": ground entailment is decidable, and the general problem (the word problem) is not.
:::

# Where the families meet

## Horn clauses with equality and functions

```prolog
path(X, Z) :- edge(X, Y), path(Y, Z).
X = Y :- parent(X, Z), parent(Y, Z), unique_parent(Z).
```

Rules whose conclusions may be equations. Two terms that were distinct can be forced to denote the same object, after which everything known about one holds of the other.

### What it is for

This logic is the nearest classical description of what egglog does. egglog merges a Datalog engine with an e-graph, and suits program analyses that need both relations and equivalences, for example points-to analysis that also learns that two expressions are the same value. Its actual semantics is different in kind, though: an egglog program denotes the fixpoint of an operator on a database of partial functions, where conflicting results are merged and fresh identifiers are created, and its queries are patterns matched against that database. The two agree only on a fragment.

::: guarantee
**Guarantees.** There is still one canonical model (the initial model: the least facts, with exactly the forced equalities). Finding what holds in it is semi-decidable. Saturation may not terminate.
:::

::: step
**Step up from Prolog: built-in equality.** Without it, distinct terms are distinct objects. This is only a "cannot state it conveniently": the equality axioms (reflexivity, symmetry, transitivity, one congruence rule per symbol) are themselves Horn rules, so Prolog can state them. The cost is efficiency. The axioms enumerate every equal pair, where an e-graph stores equivalence classes.
:::

::: step
**Step up from equational theories: conditions.** Cancellation, $x \cdot z = y \cdot z \to x = y$, is an equation that holds only under a hypothesis. An equational theory can only assert unconditional equations. This is a "cannot state".
:::

## First-order logic with equality

$$\forall x.\ \bigl(\mathrm{human}(x) \to \exists y.\ \mathrm{parent}(y, x)\bigr) \qquad \lnot \exists x.\ \mathrm{parent}(x, x)$$

All the connectives and both quantifiers. A theory can say that something is false, that one of two things holds, or that something exists without naming it.

### What it is for

Mathematics-style reasoning from axioms. Provers such as Vampire and E are also the engines behind the "hammer" tactics of proof assistants, which translate a goal to first-order logic and ask a prover for a proof.

::: guarantee
**Guarantees.** Completeness: if the query follows from the axioms, a prover will find a proof, given enough time. If it does not follow, the prover may run forever. There is no canonical model any more.
:::

::: step
**Step up from the Horn family: negation, disjunction, existence.** The theory $\{p \lor q\}$ entails $p \lor q$ and neither $p$ nor $q$. A Horn program cannot do this: in its least model anything undetermined is false.

This is the horizontal line on the map, and the most important boundary on it. Below it, a tool answers by **constructing the one model that matters**. Above it there are many models, and a tool must **search for a proof or a countermodel**.

It is a "cannot state", not a "cannot compute": Horn clauses with function symbols are already undecidable and can encode a first-order prover.
:::

# Above first-order logic

## First-order logic modulo theories

$$x > 0 \;\land\; y = x + 1 \;\land\; a[y] \neq a[x + 1]$$

First-order formulas in which some symbols have a fixed meaning: $+$ is integer addition, $a[i]$ is array lookup. The question is usually satisfiability: are there values making the formula true.

### What it is for

Verification conditions from programs, bounded model checking, symbolic execution, test generation, scheduling and configuration. Z3 and cvc5 are Satisfiability Modulo Theories (SMT) solvers.

::: guarantee
**Guarantees.** For formulas without quantifiers, over the standard theories, the problem is decidable and the solver returns either a model (concrete values, a counterexample you can read) or "unsatisfiable". With quantifiers the solver is incomplete in general: it instantiates heuristically and may answer "unknown", although some solvers are complete on particular decidable fragments.

This is a guarantee first-order logic does not have. A first-order prover treats $+$ as an arbitrary function satisfying whatever axioms you supply.
:::

::: step
**Step up from first-order logic: fixed meanings.** First-order entailment ranges over all models of the axioms, including non-standard ones. Some sentences about the integers with $+$ and $\times$ are true and not provable from any computable set of first-order axioms (Gödel). For theories with a complete axiomatization, such as linear integer arithmetic, the step is only one of efficiency.
:::

::: step
**Step up from constrained Horn clauses: arbitrary Boolean structure.** A constrained Horn clause has at most one unknown predicate in its conclusion; a general formula may have `p(x) ∨ q(x)`. The least solution is lost.
:::

## Higher-order logic

$$\forall P.\ \bigl(P(0) \land \forall n.\ (P(n) \to P(n + 1))\bigr) \to \forall n.\ P(n)$$

Quantification over predicates and functions, not only over individuals.

### What it is for

Stating mathematics and specifications as they are actually written. Isabelle/HOL is built on this logic. Lean, Coq and Agda are built on dependent type theories, which are stronger still and are not on this map.

::: guarantee
**Guarantees.** Checking a given proof is decidable. Finding one is not automated in general; these systems are interactive, with automation for fragments.
:::

::: step
**Step up from first-order logic: quantifying over properties.** Induction as a single sentence, "the domain is finite", "$R^*$ is the transitive closure of $R$", "$R$ is well-founded". None of these can be captured by a first-order theory. Under the standard semantics this is a "cannot compute": validity is not even semi-decidable.
:::

# Choosing a tool

| Your problem | Logic | Tool | What you can rely on |
|---|---|---|---|
| What follows from these facts under these rules, over a fixed set of objects | Function-free Horn | Datalog engine (Soufflé) | Always terminates |
| The same, but building new structured values | Horn with function symbols | Prolog | A canonical answer set; search may not terminate |
| Are these two expressions equal under these rewrite rules; find the best equivalent form | Equational theories | egg | Complete if saturation finishes |
| Rules and equalities together | Horn with equality (approximately; egglog computes a database fixpoint) | egglog | Saturation may not finish |
| Is there an invariant for this loop or recursion | Constrained Horn clauses | Spacer, Eldarica | Evidence with every answer; may not terminate |
| Is this constraint over numbers, arrays, bit-vectors satisfiable | First-order logic modulo theories | Z3, cvc5 | Decides the quantifier-free case; gives models |
| Does this statement follow from these axioms | First-order logic with equality | Vampire, E | Finds a proof if one exists |
| Anything else | Higher-order logic, or a dependent type theory | Isabelle/HOL; Lean, Coq | Proof checking |
