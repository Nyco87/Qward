# Depth, charters and recommendations

Read this before writing "What to test", "Where to look" and "Recommendations".

## Intensity per overall level

| Level | Process | Intensity (minimum expected) |
| --- | --- | --- |
| Trivial | No test | no dedicated test: the build passes, existing tests stay green |
| Low | No test | same, plus the dev checks the nominal path in passing |
| Medium | Dev test | nominal path, edge cases, error cases; bounded regression on the zone touched |
| High | QA test | the above, plus targeted exploratory testing on the charters; regression of the neighboring zones |
| Critical | QA test | broad exploratory testing and broad regression; plus platforms and versions, data cases (migration, volume), rollback (flag, release rollback), cold starts |

A team can change these lines in the config (`depth`).

## Adapting to the ticket

The table is not a closed list. Rewrite each line with the words of the ticket ("bounded regression on the wishlist screen", not "bounded regression"), and add another activity when it is relevant:

performance · accessibility · compatibility (devices, browsers, OS versions) · security · internationalization · offline · interruptions (call, background, network loss) · app upgrade from a previous version.

Guard rails:

1. Each added activity is **justified by an element of the ticket or by a factor** ("performance on a very long wishlist, since sorting is done on the client").
2. The **intensity stays that of the level**. A Medium ticket does not receive a broad exploratory campaign because one more activity was added.
3. Nothing is added for Trivial and Low.
4. No effort percentage, no session duration, no number of test cases.

## Charters ("Where to look")

1 to 3 points, each drawn from an identified factor, in charter form:

> Explore *[area]* with *[condition or data]* to check *[risk]*.

- Good: "Explore reopening a book on a tablet after reading offline on a phone, to check that the last page read is kept." (factor: fragile zone, offline sync)
- Too vague: "Test the reader thoroughly."
- Not a charter: a step-by-step test case. The skill gives directions; it does not write the cases and does not run the session.

For a Dev test the charters are the points the dev should not miss. Trivial and Low get none.

## Recommendations

- **Content**: targeted unit, integration or contract tests; or non-test measures: progressive rollout, reinforced monitoring after release with a stop threshold, a flag or a plan to roll back.
- **Each one names its risk factor** and is justified: "Write unit tests on rounding per number of decimals. *Factor: calculation logic changed.*"
- **3 at the very most. 0 is a valid answer.** None for Study. A No test can receive one (unit tests on the skeleton of a module behind a flag).
- **The verdict comes first.** It is computed on the current state of the ticket and the code; a recommendation never changes it, because nothing guarantees it will be followed. You may state the potential effect: "If the E2E suite ran in CI, risk would go from Medium to Low; the process would stay Dev test."
- The skill recommends. It does not write the tests.

## Extra checks

Checks reported beside the verdict, under "To check". They are not processes and do not change the matrices. Default list (config key `extra_checks`):

| Check | Trigger |
| --- | --- |
| Design-Check | the change is purely visual (styles, spacing, colors, a new mock-up applied) |

## Accepted by

A No test is an accepted risk: it carries a name and a justification. Use the name only if the ticket or the user gives it. Otherwise write "to be filled in" (translated into the user's language). In batch mode, put "accepted by?" in the "Pending" column.
