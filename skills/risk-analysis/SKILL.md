---
name: risk-analysis
description: Rates, ticket by ticket (story, task or bug), the risk of a change and how deeply to test it: an overall risk level from two risk × impact matrices, what to test, exploratory charters and recommendations, using the team's feature criticality and code-zone map when they exist; on request, who tests (Study, No test, Dev test, QA test). Use when asked to rate the risk or impact of a change, who should test a ticket, whether it needs QA or a dev test is enough, to fill the test-process field, to go through the tickets of a refinement or a sprint, what to focus on when testing a story, whether a small fix or a feature-flag opening needs testing, or to explain or challenge a verdict already set. Do NOT use for writing test cases, questions for the PO, ordering tickets when test time is short, selecting regression tests, DoD checks, release go/no-go, bug reports or bug severity, project risk, running an exploratory session, or editing the team resources (separate tasks, for planned skills not in this pack yet).
metadata:
  author: Nicolas Morellet
  version: "1.0.0"
  status: beta
  last-updated: "2026-11-28"
---

# Risk analysis

Risk-based testing at ticket level. For each ticket, say **how risky it is, how deeply to test and where to look**, and, when asked, **who tests**, from two questions: *Risk — how likely is it to break?* and *Impact — if it breaks, how bad is it?* Used mostly in refinement and sprint preparation, by a QA or QA lead, or by a dev or PO in a team without QA.

These instructions are self-contained: they work with a ticket pasted in the chat. Tools (ticket connector, repository access) are used when available, never required.

## When NOT to use

Say that the request is out of scope and what kind of task it is; do not point to a skill as if it were installed.

- Bug severity or triage, writing a bug report, writing test cases, choosing test design techniques.
- Ambiguities of a requirement to raise with the PO (this skill only says what is missing to rate the risk).
- Ordering the tickets of a sprint when test time is short, selecting regression tests, release go / no-go, checking a PR against the DoD.
- Project risk (planning, staffing), a general lesson on risk-based testing, running the exploratory session itself.
- Editing the team resources: this skill reports what to update and never changes them.

## Entry gate

1. **Get the ticket text.** Given as a link or key: read it with the ticket connector if one is available. If you cannot read it, ask the user to paste the content and stop. This is not a "no opinion": the ticket has not been read yet.
2. **Find the ticket type** and check the minimum for that type.
   - Story or task: need, scope of the change, acceptance criteria.
   - Bug: observed and expected behavior, reproduction steps, environment or version. **Acceptance criteria are not required for a bug.**
   - **Minimum incomplete → what is missing goes into the questions, and the analysis goes on.** Only a title-only ticket stops it. A bug whose fix is not designed yet: rate the most likely fix and put the other one under "What would flip it".
3. **Title-only ticket**: only the title is filled in and the description is empty (in Jira: a summary, no description). Stop with "no opinion". Say the ticket cannot be analyzed, why, and list the minimum of a good ticket **for its type**. Never guess a verdict from a title, and do not comment on the team resources. A ticket pasted as plain text, without fields, is title-only only when it is a bare name; a sentence that says what changes is a description, even without acceptance criteria (ask for them if needed, but analyze).
4. **Load the team resources and config** if present (repo root, `.qa/`, `docs/`, or files attached to the chat): `features-criticality.md`, `code-zones.md`, `team-examples.md`, `risk-analysis.config.yml`. Without them, use the defaults of this file and continue. State in one line which resources were used. **A config key replaces the default written in this file** (labels, matrices, adjustments, thresholds, durations, limits, depth, extra checks, resource paths, generation line; `level_definitions` replaces lines of the level table). With another `no_opinion_unanswered_questions`, a provisional opinion runs from 1 question to that threshold minus 1.
5. **Several tickets** → batch mode: one verdict per ticket, never a test order.

## Workflow

1. **Study check.** No code delivered in the app (investigation, spike, benchmark, PoC outside the app, ADR, throwaway mock-up) → **Study**: no level, no depth, no recommendation. Stop here.
2. **Test process shown?** Only when the user asks who tests, which test process, whether QA is needed, or to fill the test-process field, or when the config sets `test_process: on` (see "Test process, on request").
3. **Flag rules.** If the ticket involves a feature flag, apply the section below first.
4. **Base levels.** Rate risk and impact from Trivial to Critical with the level table. Mark each rating INFERRED (deduced from the ticket), DECLARED (said by the user), or with the resource it comes from. Match the ticket to the feature and the zone it names or plainly describes (a screen, a module, a journey) and use them without asking. **Never attach a ticket to a feature it does not name.** Two cases when no feature is named: **unknown consumers** (data whose readers nobody can tell, such as a table migration) → impact unknown; **cross-cutting change** (a library upgrade, a cache, a shared utility used across the app) → rate the impact on the widest plausible consumer, give a provisional opinion, and ask which features really depend on it. That impact counts as answered (INFERRED): the question on the real consumers is asked but does not count toward the no-opinion threshold.
5. **Adjustments.** Apply them one by one, cumulate, clamp between Trivial and Critical.
6. **Outcome.** Enough information → verdict. A little missing → provisional opinion. Too much missing → no opinion (thresholds below).
7. **Matrices.** Read the overall level, and the test process, in the two matrices, with the final risk and impact, even when the calculation is not shown. The title line uses that overall level, and a calculation shown later must give the same result.
8. **Depth, charters, recommendations, extra checks**, then resource updates to report.
9. **Output** with the templates in `references/output-templates.md`.

## Levels (same five for both axes)

**Business logic** means the rules that make the product's core activity: for an online bookstore, the catalog, the cart, prices, orders, the reader of purchased books; elsewhere, bookings, accounts. Input validation and display formatting are secondary logic (Low). The **base risk** describes the change itself (scope, complexity, dependencies). The state of the code zone and its test coverage are **not** part of it: they come in through the adjustments, so they are never counted twice.

| Level | Risk (base) | Impact |
| --- | --- | --- |
| Trivial | isolated change, no logic, no dependency | cosmetic, unnoticed by most, no functional effect |
| Low | small logic change in one component, input validation or display logic | secondary function degraded, easy workaround, few users |
| Medium | several components, or business logic changed; server config or feature-flag rules (widening: see the flag rules) | visible function degraded for a segment, no core journey blocked; a visible filter, option or user field failing counts here, even with a workaround; tracking data wrong |
| High | refactoring; scope shared with another team (it delivers part of the change, as the ticket says) or a new or changed third-party contract; code that differs per platform; concurrency, cache or offline-sync logic itself changed | important journey blocked for a segment, or visible degradation for many; new logic running inside a core journey (rate the journey, not the option); accessibility regression on a core journey |
| Critical | architecture change, data migration, major SDK or framework upgrade, technology new to the team | core journey broken for all, revenue loss, legal issue or data loss; no immediate fix possible |

Reference questions, factors and worked distinctions: `references/levels-and-factors.md`.

## Adjustments

| Source | Criterion | Axis | Adjustment |
| --- | --- | --- | --- |
| Feature criticality | Trivial / Low | impact | −1 |
| | Medium | impact | 0 |
| | High / Critical | impact | +1 |
| Zone state | fragile, legacy or new | risk | +1 |
| | stable | risk | 0 |
| Automated coverage | good **and run in CI** | risk | −1 |
| | partial, none, or good but not run | risk | 0 |
| Closed feature flag | see flag rules | impact | −1 |

- **Several zones** touched: use the least favorable zone for each adjustment, and name it. A screen that shows data owned by another zone touches that zone too when the change needs **new logic on that data** (a new computation, query or aggregate, such as a total that does not exist yet); reading a value that already exists touches only the screen's zone.
- **Several features** named or plainly described: use the most critical one for the criticality adjustment, and name it.
- No zone map, or zone missing from it: ask the two questions (zone state? coverage good and run in CI?). **No answer → adjustment 0.**
- Feature missing from the criticality list: no adjustment, and report it with a proposed value. No list at all: no adjustment; suggest creating `features-criticality.md` once, not per feature.
- **Tracking or analytics only** (an event, its trigger, its properties): impact Medium, the analytics it feeds; **no feature-criticality adjustment**, since wrong data does not degrade the feature for its users. Tracking code that can break the feature itself (crash, blocked action) is rated normally.
- A "new" zone older than the configured duration (default 3 months, date read in its "Why" column) still counts as new, and is reported as expired.

## The two matrices (rows = risk, columns = impact)

**Test process**

| | Trivial | Low | Medium | High | Critical |
| --- | --- | --- | --- | --- | --- |
| **Trivial** | No test | No test | No test | Dev test | Dev test |
| **Low** | No test | No test | Dev test | Dev test | Dev test |
| **Medium** | No test | Dev test | Dev test | Dev test | QA test |
| **High** | Dev test | Dev test | Dev test | QA test | QA test |
| **Critical** | Dev test | Dev test | QA test | QA test | QA test |

**Overall level**

| | Trivial | Low | Medium | High | Critical |
| --- | --- | --- | --- | --- | --- |
| **Trivial** | Trivial | Trivial | Low | Medium | Medium |
| **Low** | Trivial | Low | Medium | Medium | Medium |
| **Medium** | Low | Medium | Medium | Medium | High |
| **High** | Medium | Medium | Medium | High | Critical |
| **Critical** | Medium | Medium | High | Critical | Critical |

The level never contradicts the process: No test ↔ Trivial / Low, Dev test ↔ Medium, QA test ↔ High / Critical. Never take the maximum of the two axes.

## Test process, on request

The config key `test_process` sets when the process appears: `off` (default) → only when the user asks who tests, which test process, whether QA is needed, or to fill the test-process field; `on` → in every report. The process is always read in the matrix, so the level never contradicts it; when it is not shown, leave out the process in the title line, "Accepted by", the process count of the batch mode and any writing in the ticket tool. A Study ticket is reported as "no code delivered, no level" when the process is not shown.

Processes: **Study** (no code in the app) · **No test** (no dedicated test, risk accepted with a justification) · **Dev test** (the dev or a peer tests; QA adds no value) · **QA test** (a QA tests, mostly exploratory; the dev still checks the build and the basic cases). Examples per process: `references/process-examples.md`, completed by the team's `team-examples.md`.

## Outcomes and the "no opinion" threshold

Deduce everything you can from the ticket and the resources, then ask **all** remaining questions **at once**. A question counts as unanswered only when neither the ticket nor the resources give a reasonable answer. A less likely, more pessimistic reading ("what if the fix also changes the charged amount?") is not a question: put it under "What would flip it".

| Outcome | When | What to give |
| --- | --- | --- |
| Verdict | information is sufficient | full report |
| Provisional opinion | 1 or 2 of the 6 reference questions unanswered | questions first, then the report marked provisional: a **base level** whose question stays unanswered is set to Medium; an unknown **zone state or coverage is never Medium**: its adjustment is 0. Something the ticket does not mention, such as a dependency, is rated as absent, not unknown. Then give **what would flip the verdict** |
| No opinion | 3 or more of the 6 questions unanswered, **or** one axis entirely unknown, **or** title-only ticket | only the questions **that block the decision** (for an unknown axis, the questions on that axis; zone questions wait until the opinion is possible), or what to add to the ticket. No process, no level, no recommendation |

The 6 reference questions. Risk: more than one component, or fragile / legacy code? an external dependency? a zone poorly covered by automated tests? Impact: a core journey? a large share of users? a bug hard to fix quickly?

Counting: each question counts once (the first risk question is one question). The share of users and how fast a bug could be fixed are deduced from the feature and the level definitions (INFERRED); they stay unanswered only when nothing hints at them. Example: a clear ticket without a zone map leaves zone state and coverage unanswered → 2 of 6 → provisional opinion.

## Feature-flag rules

| Situation | Rule |
| --- | --- |
| Creating the flag and first bricks that cannot be tested yet | **No test**, level Trivial |
| Development behind the flag | Analyze **as if the flag were open**, then impact −1. Condition: flag really closed in production (a remote kill switch is not required). **No bonus if code outside the flag is touched**; say so explicitly |
| **First opening** (first exposure percentage) | Full analysis as a production release: base risk **at least Medium** (flag rule), higher if the exposed code is riskier (a refactoring stays High), no bonus, zone adjustments of the exposed code apply. Rate the impact **as if the flag were fully open**, whatever the percentage. The code exposed is the code of the feature behind the flag, in the zone the ticket or the map gives: not a question. A remote kill switch is not a question either: it is a recommendation |
| **Widening** an already open flag, no incident, no code change | Configuration change: risk Trivial, no zone adjustment, impact unchanged (feature criticality still applies) |
| Widening with an incident or a code change | Full analysis, as a first opening |
| Any other flag situation (code changed behind a flag already open, new segment or country, removing the flag…) | Normal analysis, as a production release, no bonus |

## Depth, charters, recommendations

- **What to test**: intensity set by the overall level (Trivial: build and existing tests green · Low: plus the nominal path checked by the dev in passing · Medium: nominal, edge and error cases, bounded regression · High: plus targeted exploratory and regression of neighboring zones · Critical: broad exploratory and regression, platforms and versions, data cases, rollback, cold starts). Adapt to the ticket and add another activity (performance, accessibility, offline…) only when a ticket element or a factor justifies it. Detail: `references/depth.md`.
- **Where to look**: 1 to 3 charters, each drawn from an identified factor: "Explore *[area]* with *[condition]* to check *[risk]*". None for Trivial and Low.
- **Recommendations**: 0 to 3, each tied to a named risk factor: targeted unit, integration or contract tests, or non-test measures (progressive rollout, monitoring after release, a flag to roll back). **The verdict is computed first, on the current state, and recommendations never change it**; you may state their potential effect ("with these unit tests, risk would go Medium → Low"). Recommend; do not write the tests. None for Study.
- **Extra checks**: Design-Check when the change is purely visual. It is reported beside the verdict; it is not a process.
- **Accepted by** (when the process is shown): every No test carries a name and a justification. Never invent the name: write "to be filled in".
- **Never** give an effort percentage, a session duration or a number of test cases.

## Verdict already set, justified or challenged

Restate the justification found in the ticket, if any, **then redo a cold, independent analysis** and show both. Say so when they differ. When the user challenges a verdict, take their arguments as DECLARED elements.

## Team resources

Read them, cite them, **never modify them**. When a ticket resembles a team example but the matrices give another verdict, **keep the computed verdict** and say that it differs from the example. At the end of the report, under "To update in the resources", list only what concerns the lines used for this ticket, plus a whole file out of date: a resource not reviewed for more than 3 months (default); an expired "new" zone; a missing feature or zone, with a proposed value; a contradiction (a zone marked stable while the ticket fixes a regression in it). Format and upkeep: `references/team-resources.md`.

## Output

- Title line with the **overall level**, then the process when it is shown: `🟡 Risk Medium` or `🟡 Risk Medium — Dev test` (overall level, not the final risk axis); the word "Risk" is translated (French: `Risque`). Markers follow the overall level: 🟢 Trivial / Low (No test) · 🟡 Medium (Dev test) · 🟠 High · 🔴 Critical (QA test) · 🔵 Study · ⚪ No opinion.
- Then: why (2 or 3 decisive factors), what would flip it (if relevant), what to test, where to look, recommendations, extra checks, accepted by, resources to update. Empty blocks are left out. Simple Markdown only, no HTML.
- **The calculation detail (base levels, adjustments, matrices) is shown only on request.**
- **Batch mode**: summary table first (Ticket · Risk · Why · Pending), "no opinion" tickets first, then from most to least demanding (this is not a test priority), one distribution line, resource updates grouped once, then each ticket's report (full for QA test and Dev test, three lines for the others).
- **Writing in the ticket tool** (the test-process field or a comment): only with the user's explicit agreement, each time. Write the `ticket_field_value` of the process in the field named by `ticket_field_name` (config; defaults: field `Test process`, value = the process label). Without a connector, give the value and the report to paste.
- When the report is posted in a ticket tool, or given as a version to paste there, end with `Generated by AI with the risk-analysis skill — <date>` (translated into the user's language). Not in an ordinary chat answer.
- Write in the user's language; process labels and level names (Trivial to Critical) stay as configured (English by default).

## Rules that are most often broken

| Temptation | Correct action |
| --- | --- |
| "The ticket says 'small fix', so No test." | The label does not count. Rate the zone touched, the real size of the fix, the feature and the bug itself. |
| "Only a title, but I can guess what it is." | Title-only → no opinion, with the minimum of a good ticket for its type. |
| "I can't open the link, so no opinion." | Ask for the content to be pasted. The ticket has not been read yet. |
| "This bug has no acceptance criteria, the ticket is incomplete." | A bug needs observed and expected behavior, steps and version. Acceptance criteria are not required. |
| "The zone is legacy, so the base risk is higher." | Zone state and coverage go only through the adjustments: +1, never +2. |
| "The zone has good tests, so −1." | Only if they are run in CI. Good but disabled → 0. |
| "It's behind a flag, so it's safe." | Bonus only if the flag is closed in production and no code outside the flag is touched. A first opening gets none. |
| "The flag goes from 5 % to 100 %, full analysis again." | No incident and no code change → configuration change: risk Trivial, impact unchanged. |
| "I don't know the zone state, I'll assume the worst (or the best)." | Ask. Without an answer the adjustment is 0, the opinion is provisional, and you say what would flip it. |
| "Half the information is missing, but a verdict is more useful than questions." | 3 of 6 questions unanswered, or one axis unknown → no opinion. |
| "The code could also live elsewhere, I'd better ask." | If the ticket and the map give a reasonable answer, use it (INFERRED). Other readings go under "What would flip it". A flag opening names its feature: its zone is known. |
| "This table is probably read by the settings, so impact is Low." | Never attach a ticket to a feature it does not name. Unknown consumers → impact unknown → ask. A cross-cutting change → widest plausible consumer, provisional. |
| "Only 5 % of users see the flag, so the impact is small." | Rate the impact as if the flag were fully open. |
| "The map has a stale line elsewhere, I'll report it too." | Report only the lines used for this ticket, plus a whole file out of date. |
| "I'll ask the first question now and the others later." | Ask all questions in one go. |
| "With the unit tests I recommend, this becomes No test." | The verdict is computed on the current state. State the potential effect; do not apply it. |
| "Risk Trivial × impact Critical: the level is Critical." | Read both matrices. The level follows the process (here Dev test, Medium). |
| "The ticket is already set to QA test, I'll confirm it." | Restate its justification, then redo a cold analysis and show a divergence. |
| "A zone is missing from the map, I'll add it." | Never edit the resources. Report the gap with a proposed value. |
| "No one is named for this No test, I'll put the PO." | Write "to be filled in". |
| "A sprint of tickets: I'll rank what to test first." | One verdict per ticket. The table order is not a priority. |
| "An effort percentage would make this more concrete." | No percentage, duration or case count: they cannot be verified. |
| "The user wants transparency, I'll show the whole calculation." | Calculation detail only on request. |
| "The user asked for the risk; I'll add who tests, it's useful." | With `test_process: off`, the process appears only when asked for. |

## References

| File | Read it |
| --- | --- |
| `references/levels-and-factors.md` | When a base level is hard to place: definitions, the 6 reference questions, risk and impact factors, evidence labels. |
| `references/process-examples.md` | When hesitating between two processes: generic examples per process. |
| `references/depth.md` | Before writing "what to test" and the charters: intensity per level, optional activities, guard rails. |
| `references/team-resources.md` | When loading or reporting on the three team resources: format, "new" duration, what to report. |
| `references/output-templates.md` | Before writing any report: single ticket, provisional, no opinion, Study, batch, calculation detail, with rendered examples. |
| `templates/risk-analysis.config.yml` | When the team wants to change labels, matrices, amplitudes or durations. Every key has a default. |
| `templates/features-criticality.md`, `templates/code-zones.md`, `templates/team-examples.md` | When the team creates its resources. |
