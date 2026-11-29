# Mutation on the changed lines

Read when simulating mutants, or when a mutation tool report is given.

## Simulated mutation (default, INFERRED)

On the **production lines changed by the PR**, imagine 3 to 5 mutants, the ones most likely to reveal a gap, and for each one read the tests that call the code: would one of them fail?

| Operator | Example |
| --- | --- |
| Boundary | `>` → `>=`, `<` → `<=` |
| Negated condition | `if (isEligible)` → `if (!isEligible)`, condition removed (`if (x && y)` → `if (y)`) |
| Constant return | `return total` → `return 0`, `return true`, `return null`, empty list |
| Removed call | the side effect is deleted: `cache.invalidate(key)`, `repo.save(order)`, `emit(event)` |
| Arithmetic | `+` → `-`, `* rate` → `* 1` |
| Removed guard | early `return` or `throw` deleted |

Choose the mutants that hit the business rule or the side effect of the change, not trivial ones.

A **surviving mutant** (no test seems to fail):

- becomes an INFERRED finding worded as a question when the mutated line carries a business rule, a side effect or an error path of the change: "If `>` becomes `>=` in `isEligible`, no test seems to fail: is age 18 covered?";
- feeds a suggestion otherwise: a line that only follows a dependency API change (a renamed prop, a migrated call), a technical default, or a gap already reported (do not report it twice);
- never blocks, and counts in the `max_findings` cap.

A killed mutant is not reported. Do not list the mutants tried.

## Tooled mutation (optional, EXECUTED)

`mutation.tool` (default `none`): `stryker` (TS/JS), `mutmut` (Python), `pit` (Java/Kotlin), always **on the changed lines only**.

- **Locally**: when the tool is installed in the project and the session can run commands, ask once before running it (it can take minutes), then run it on the changed lines only. Not installed, refused or not allowed: use the simulation and say so in the note line.
- **In CI**: the workflow must run the tool and give its report; the example of `templates/ci/` does not (see its README).

When a report is present:

- its results **replace** the simulation;
- each surviving mutant on a changed line is an EXECUTED finding, 🟠 when the mutated line has an observable effect, 🟡 otherwise;
- a mutant that the tool could not run (timeout, compile error) is not a finding.

Never claim a tool ran when no report is present: use the simulation and say nothing about the tool.
