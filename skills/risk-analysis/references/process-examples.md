# Examples per test process

Read this when hesitating between two processes. These are generic examples; the team's own `team-examples.md` comes first when it exists. Examples calibrate the judgment: the verdict still comes from the levels, the adjustments and the matrices.

## Study

No code delivered in the app. Risk and impact are 0, there is no overall level, no depth and no recommendation.

- Investigation without code.
- Proof of concept outside the app.
- Spike or benchmark (comparison of two libraries, with a document as deliverable).
- ADR or architecture document.
- Feasibility analysis.
- Throwaway mock-up outside the repository.

A spike that merges code into the app is not a Study: analyze it as a normal ticket.

## No test

No dedicated test; the risk is accepted, with a justification and a name ("accepted by").

- Unit tests only.
- Feature branch that cannot be tested yet.
- Very small fix on a stable, covered, low-criticality feature.
- Creating a feature flag and the first bricks behind it.
- Test code only.
- Removing dead code with no caller.
- Styles only (with a Design-Check as an extra check).
- Renaming a property of an existing tracking event, with no change to when it fires (the dev still checks the build and the nominal path in passing).

## Dev test

The dev (or a peer) tests. A QA would add no value.

- Dev qualification of a change.
- Testable feature branch.
- Bounded regression.
- Technical tests.
- Localized fix with an automated non-regression test.
- Internal endpoint covered by contract tests.
- A new tracking event (when it fires, which properties it sends): risk Low, wrong tracking data is an impact Medium.
- Minor library upgrade.
- Secondary screen.
- Widening an already open feature flag, with no incident and no code change, when the **final impact** is High or Critical (typically a core journey on a High or Critical feature); otherwise the same widening is No test.

## QA test

A QA tests, mostly exploratory. The dev still checks the build and the basic cases.

- Exploratory testing of a new feature.
- Start-up tests on several platforms.
- Business-critical change.
- High regression risk.
- New or changed payment, subscription or in-app purchase flow (a localized fix in a covered zone can be Dev test).
- Core journeys (checkout, reading or main use of the app, login, onboarding).
- New OS version.
- Data migration.
- Third-party integration.
- Consent, privacy regulation.
- First opening of a feature flag when the **final impact** is Critical, or High in a fragile, legacy or new zone (and no coverage −1); otherwise Dev test.

## Pairs that look alike

| Same change… | …different verdict | Why |
| --- | --- | --- |
| Editable nickname in an existing, covered settings screen | No test | stable zone, coverage run in CI (−1), low-criticality feature (−1) |
| Editable nickname in a module released two weeks ago | Dev test | "new" zone (+1), no coverage; happy path and unit tests expected |
| Algorithm entirely behind a closed flag | QA test, High | flag bonus applies |
| Same algorithm, with a shared service extracted and used outside the flag | QA test, Critical | no flag bonus: code outside the flag is touched |
| Flag of a critical feature opened to 5 % for the first time | QA test | first exposure, full analysis |
| Same flag from 5 % to 100 %, no incident, no code change | Dev test | configuration change: risk Trivial, impact unchanged (still High or Critical) |

## Design-Check is not a process

When the change is purely visual, report a Design-Check under "To check", next to the verdict. A styles-only ticket is typically No test plus a Design-Check.
