# ISTQB techniques: what to check and what to suggest

Read when writing suggestions, or when a changed decision is complex. Sources: ISTQB CTFL v4.0 (Foundation) and CTAL-TTA v4.0 (Technical Test Analyst). The skill applies **only** the notions below, each with its trigger in the code. Every suggestion names the technique that produced it, in the output language, **always with the exact name of the table below** (never a paraphrase, never English in a French comment). For another language, use the ISTQB glossary term of that language and keep it the same throughout the comment.

| Technique | English | Français |
| --- | --- | --- |
| Equivalence partitioning | Equivalence partitioning | Partitions d'équivalence |
| Boundary value analysis | Boundary value analysis | Analyse des valeurs limites |
| Decision table | Decision table testing | Table de décision |
| State transition | State transition testing | Test de transition d'états |
| Error guessing | Error guessing | Estimation d'erreur |
| Statement coverage | Statement coverage | Couverture des instructions |
| Decision coverage | Decision coverage | Couverture des décisions |
| MC/DC | MC/DC | MC/DC |
| Multiple condition coverage | Multiple condition coverage | Couverture des conditions multiples |
| Basis path | Basis path testing | Test des chemins de base |
| API testing | API testing | Test d'API |
| Property-based testing | Property-based testing | Test par propriétés |
| Hostile inputs (component security) | Hostile inputs | Entrées hostiles |

## Order of application

Black-box first, from the rule (partitions, boundaries, decision table, states), then white-box to fill what is still not reached (decisions, MC/DC), with a coverage level chosen by risk (CTAL-TTA). Reason on the **changed lines** only: there, aiming at 100 % of the chosen criterion stays realistic.

## Black-box techniques (CTFL)

| Technique | Trigger in the diff | Check or suggest |
| --- | --- | --- |
| Equivalence partitioning | input with categories (customer types, statuses, formats) | one test per valid partition and per invalid partition |
| Boundary value analysis | comparison, range, length, collection size | each boundary and its neighbours: `istqb.boundary_values: 3` (boundary − 1, boundary, boundary + 1, default) or `2` (boundary, and the first value on the other side) |
| Decision table | several conditions combined that change the business result | the combinations that change the result are covered |
| State transition | status enum, state machine, life cycle | every valid transition, and at least one invalid transition refused |
| Error guessing | always, on the changed lines | fixed list: null, empty, zero, negative, overflow, off-by-one, duplicate, invalid format, encoding and accents, time zone, concurrency |

## White-box techniques (CTFL and CTAL-TTA)

| Technique | Trigger | Check or suggest |
| --- | --- | --- |
| Statement coverage | any new line | the minimum: a line never reached is reported |
| Decision (branch) coverage | any new decision | **default criterion** (`istqb.coverage_criterion: decision`): each outcome (true, false, each `case`) reached by a test |
| MC/DC | changed decision with `istqb.mcdc_min_conditions` conditions or more (default 3), or a zone rated high risk by a `risk-analysis` report | each condition shows its independent effect on the result (n + 1 tests for n conditions instead of 2ⁿ); list the missing pairs |
| Multiple condition coverage | decision of 2 conditions at most, on a critical rule | all combinations, while they stay few |
| Basis path (cyclomatic complexity) | changed function of high complexity | fewer tests than its cyclomatic complexity: 🟡 INFERRED; above `istqb.cyclomatic_threshold` (default 10), suggest splitting the function rather than adding tests |
| API testing | changed public function or method (contract, parameters, error codes) | invalid parameters, defaults, returned errors, contract compatibility |

`istqb.coverage_criterion` accepts `statement`, `decision` (default) or `mcdc` (MC/DC on every changed decision of 2 conditions or more).

## CTAL-TTA notions used as rules

- **Expectations come from a source outside the code structure** (specification, requirement, ticket): the basis of `copies-implementation`.
- **Fault tolerance** (reliability): every new error path is tested (SKILL.md, "Error cases").
- **Component-level security**: when a validation or input sanitizing function changes, suggest hostile inputs (special characters, injection strings, very long strings, encodings). Suggestion only.
- **Static control-flow analysis**: unreachable code added, function never called. Report only when obvious on reading; the rest belongs to static analyzers.
- **Fault seeding tools**: the family of mutation testing (`references/mutation.md`).

## Other notions

- **Test oracle**: judge its strength first (W1 to W5, S1 to S3, `references/anti-patterns.md`).
- **Confirmation and regression testing**: run #2 and after confirm the fixes; the delta rules protect regression.
- **Test level**: a test that touches network, database or files is not a component test.

## Out of scope

Dynamic analysis (memory leaks, wild pointers, profiling), performance, portability and compatibility testing, data-flow analysis (definition-use pairs): other levels or other tools. Do not suggest them.

## Principles

The seven CTFL principles ground the rules (testing shows the presence of defects; exhaustive testing is impossible; early testing; defects cluster; tests wear out; testing depends on context; absence-of-defects fallacy). Never recite them in the comment.

## Writing a suggestion

One line per case, literal values, no code, the technique in bold first, then `<case> → <expected result>`:

- **Boundary value analysis** on `applyDiscount`: amount 0, the cap, the cap + 1 → no discount, full discount, discount capped.
- **Error guessing**: the payment gateway times out → the order stays `PENDING` and no email is sent.
- **State transition**: cancelling a `SHIPPED` order → refused, the order stays `SHIPPED`.

Error cases first. When gaps are many, group them by function or by technique ("`parseIsbn`: empty, 9 digits, 14 digits, letters, hyphens") rather than one line each.
