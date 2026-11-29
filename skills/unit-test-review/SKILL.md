---
name: unit-test-review
description: "Reviews the unit tests, component tests included, that a PR or diff adds, changes or deletes: always-green or weak tests, weakened checks, tests that copy the code or only check mocks, missing error and edge cases, coherence with code and ticket, simulated mutation of changed lines; then missing cases in plain words, each with its ISTQB technique. Labels findings STATIC, EXECUTED or INFERRED; later runs check fixes and bypasses. Use when asked to review the unit tests of a PR or diff, whether green tests test something, whether AI-generated tests can be kept, whether a change weakened tests, whether a changed expected value is justified, which unit test cases are missing, whether a PR covers a ticket with unit tests, whether mocks make sense, whether tests are well named, or re-check after fixes. Do NOT use for writing or fixing tests, failing or flaky tests, general code review, UI or end-to-end tests, rating a ticket's risk (risk-analysis), designing test cases, setting up a tool, or explaining concepts."
metadata:
  author: Nicolas Morellet
  version: "1.0.0"
  status: beta
  last-updated: "2026-11-29"
---

# Unit test review

Coverage says a line ran, not that a test would catch a regression. This skill reads the unit tests of a pull request (added, changed, deleted) and says **what they fail to protect**: tests that cannot fail, checks weakened to get green, tests that copy the implementation, missing error and boundary cases, and gaps against the changed code and the ticket. It ends with the missing cases written as plain sentences, never as code.

Two modes, same rules:

- **Local**: a dev before opening a PR, or a QA reviewing one, asks in the chat. The answer is the same comment, in the chat. The skill uses what the session already has: a ticket connector (Atlassian MCP, for example), an installed mutation tool.
- **CI**: called on each PR by a workflow the team sets up (example to adapt: `templates/ci/`), with no one to answer questions. The workflow script prepares the inputs, then decides the check status and posts the comment. The skill never decides blocking.

Answer in the language of the `language` key (default `en`); in local mode with no config, in the user's language. The title `Unit Test Review - run #<n>`, the ids `UTR-xx` and the command `bypass-utr` stay in English.

## When NOT to use

Say that the request is out of scope and what kind of task it is; do not point to a skill as if it were installed.

- Writing new tests, fixing a failing test, raising coverage to a target: this skill reviews, it never writes test code.
- Investigating a failing or flaky test, setting up a mutation or coverage tool, explaining a testing concept.
- General code review of production code: only the tests and their coherence with the changed code are reviewed. When asked to "review this PR, mostly the tests", do it and say in one line that production code is not reviewed.
- UI and end-to-end tests (see "Scope"). Rating a ticket's risk or who tests it (`risk-analysis`). Designing functional test cases from a story.

## Entry gate

Check in this order. In CI, never ask: write the short comment and stop; every stop still writes `utr-comment.md` and `utr-findings.json` (with `"findings": []`), or the workflow reports an invalid output. In local mode, ask once for what is missing.

1. **Get the change.** A PR link, a diff, changed files or a pasted test. In CI, the workflow gives `pr.diff`, `pr.md` (title, branch, description, commits), the checked-out head, and on later runs the previous comment and `previous-findings.json`. No diff and no test: ask for it (local) or stop with "Nothing to review: no diff." (CI).
2. **Find the tests in the change.** Test files added, changed or deleted, plus test and coverage configuration (runner config, retries, ignore patterns, thresholds).
   - No test touched **and** no production code changed: one line, "No unit test in this change." ✅, stop.
   - No test touched but production code changed: go on; the review is about the missing tests of that code.
3. **Sort the test files** by scope (next section). Only UI or end-to-end tests: one line saying they are out of scope, ✅, stop.
4. **Recognize the stack.** TS/JS (Jest, Vitest, Testing Library in jsdom), Python (pytest, unittest), Java/Kotlin (JUnit 4/5, Mockito, MockK, AssertK, Truth). Another language: apply the generic grid only and say so in one line ("Swift: generic grid only, no stack reference").
5. **Read the config** (`.github/unit-test-review.config.yml`, the only place, the same as the CI example). Missing file or key: the defaults of `templates/unit-test-review.config.yml`.

## Scope: what counts as a unit test

- **In scope**: tests of a function, class or component in isolation, including component tests run in jsdom (Testing Library) and instrumented tests that check an isolated component without driving the UI (Room DAO, `Worker`, `ContentProvider`, a class that needs a real `Context`; on iOS, XCTest unit tests).
- **Out of scope**: tests that drive the UI or a browser (Compose rule `createComposeRule`, Espresso, UiAutomator, `XCUIApplication`, Playwright, Cypress, Appium, WebdriverIO). The presence of one of these in the file is enough. List such files in one line as not reviewed.
- A test that touches the network, a real database or the file system is reviewed, but it is not a component test: say so (🟢 `slow-test`, or 🟠 `environment-dependent` if it makes the result depend on the environment).

## Run #1, step by step

1. **Read the context**: PR title and description, commit messages, branch name, and the links in the description. Find the ticket (`references/ticket-comparison.md`). A link you cannot open (no connector, no token): say it in the comment, and keep the findings that depend on it INFERRED.
2. **Classify each changed test line** by comparing the oracle strength before and after (W1 to W5, S1 to S3, `references/anti-patterns.md`):
   - **equal-strength rewrite** (same check, other syntax): not a new line; do not re-apply the grid to it and do not report old weaknesses on it. This covers changed inputs and interactions too (another query value, Enter instead of a button click, `fireEvent` → `userEvent`) when the oracle stays as strong, and an input changed to match what the test name says, which is a fix. A path no longer exercised after such a change goes in the suggestions, never in the findings;
   - **weaker**: delta rules (weakened, removed, disabled, changed expected value);
   - **really new**: full grid.
   A PR that is mostly an equal-strength migration gets one line that says so.
3. **Apply the delta rules** to weaker or deleted lines and to the test configuration: deleted or disabled test, weakened assertion, removed business check, removed expected exception, expected value changed, code and test changed in the same direction, retries or timeouts added, files excluded, threshold lowered, tolerance widened. Before raising a 🔴 for a changed expectation, **look for the justification** in the PR description, commits and ticket. Found: no finding, or a lower level, and cite the source. Not found: 🔴 INFERRED, worded as a question to the author.
4. **Apply the grid** to really new test lines: `references/anti-patterns.md`, then the stack file (`references/stack-ts-js.md`, `references/stack-python.md`, `references/stack-java-kotlin.md`). Always-green tests come first.
5. **Check the changed production code against the tests**: each new or changed public symbol, branch, `throw`, `catch`, error return and validation, and each return value that changed code branches on or passes to the UI. A changed branch with an observable effect that no test reaches is always a 🟠 finding, never only a suggestion. Label a missing test with the rules of "Evidence labels". Error paths follow the cross-cutting rule below. A production line that only follows a dependency upgrade (renamed prop or option, migrated call, same behaviour) is never a finding: at most a suggestion.
6. **Simulate mutation** on the changed production lines: 3 to 5 mutants, and for each, read whether an existing test would fail (`references/mutation.md`). A surviving mutant becomes an INFERRED finding worded as a question, or feeds a suggestion. If `mutation.tool` is set and the tool ran on the changed lines, its results replace the simulation and are EXECUTED.
7. **Compare with the ticket** when there is one (`references/ticket-comparison.md`): justification of changed expectations, unit tests recommended by a `risk-analysis` report, acceptance criteria sorted first (`references/acceptance-criteria.md`), bug fixed without a test that reproduces it.
8. **Write the suggestions**: missing cases as plain sentences, each with the technique that produces it (`references/istqb-techniques.md`). Error cases first. Black-box techniques first, then white-box for what is still not reached. Suggestions hold only: more cases for a gap already reported, paths of code this PR did not change, paths left by an equal-strength rewrite or a dependency upgrade, surviving mutants that are not findings, ticket criteria and figures. A gap that a finding rule covers is never moved to the suggestions.
9. **Group, cap and write** the comment (`templates/pr-comment.md`) and, in CI, the JSON (`templates/findings.schema.json`).

## Error cases: the cross-cutting rule

Error cases are what tests, and AI-generated tests most of all, forget most often.

- Changed function tested on the nominal path only, while it has invalid inputs or business refusals: 🟠.
- New error path in the diff (`throw`, `catch`, error return, failure code, rejecting validation) with no test that reaches it: 🟠, label per "Evidence labels". It stays 🟠 when the error is only logged or swallowed on purpose: what the caller sees after the failure is a behaviour to test.
- Expected exception too broad (`assertThrows(Exception.class)`, `toThrow()` with no type or message, `pytest.raises(Exception)`): 🟠.
- Expected exception or refusal case removed without justification: 🔴.
- Error swallowed in the code under test (empty `catch`, `except: pass`) with a test that still passes: 🟠.

In the suggestions, error cases come first: invalid partitions and out-of-range values; the error-guessing list of `references/istqb-techniques.md`; collaborator that throws, returns null or times out; state after the error (nothing written or sent, object still consistent); hostile inputs when a validation or sanitizing function changed.

## Later runs (run #2 and after)

Read `references/later-runs.md`. In short:

1. Find the previous comment (title `Unit Test Review - run #<n>`) and `previous-findings.json`; this run is `n + 1`.
2. For **each previous finding**, give a status: ✅ fixed, ❌ not fixed, 🟦 bypassed by @x with the reason, or partial for a group ("✅ 3/5 fixed, `c` and `d` left"). A bypass ignored (author of the PR, no reason, not allowed) is shown as not fixed, with the reason it was ignored.
3. Apply the grid **only to what was added or changed since the previous run**. No new finding on code that did not move. A weakening slipped into a fix is caught by the delta rules.
4. A new test with the same fault as an earlier group is a **new finding** with a new id, not attached to the group (a bypass on the group does not cover it).
5. Do not repeat earlier 🟡, 🟢 or suggestions as new.

**Bypasses.** In CI, read them from `bypasses.json`, written by the workflow script: it already decided which are valid. Never re-judge them. In local mode, apply the same rules yourself: a comment that starts with `bypass-utr`, one line `- <id> / <reason>` per finding; ignored when the line has no reason, when posted by the PR author (unless `allow_self_bypass: true`), or by someone outside `bypass.allowed` when that list is set.

## Evidence labels

Every finding has one label. In French: STATIQUE, EXÉCUTÉ, INFÉRÉ.

- **STATIC**: proved by reading. For a faulty test, the finding cites **the exact line and a pattern of the catalogue** (`expect(true).toBe(true)` at `cart.test.ts:41`). For a missing test, the new symbol is **reached by no test**: no test file references it **and** no code exercised by the tests calls it; a search proves both. A symbol that tests reach indirectly (a helper called by a tested method, a hook fired by a tested update) is never STATIC: its untested branch is INFERRED.
- **EXECUTED**: a tool ran during this review and its output shows it (coverage, mutation tool, test run). Never claim a run that did not happen.
- **INFERRED**: deduced, not proved: a branch or `catch` that does not seem reached by tests that call the symbol, a surviving simulated mutant, a missing justification, a suspected order dependency. Worded with hedging or as a question.

**INFERRED never blocks**, whatever its level. A finding that would be STATIC but cannot cite the line and the pattern is INFERRED.

## Levels

- 🔴 **critical**: the test cannot catch a regression, or a check was weakened or removed: always-green tests, deleted or disabled tests, weakened assertions, unjustified changed expectations, test-only branches added to production code, configuration that weakens the run.
- 🟠 **high**: real gaps: nominal path only, missing boundaries, untested error path, uncovered branch **with an observable effect** (state change, side effect, error or refusal, business rule), mock misuse, hidden dependency, broad expected exception.
- 🟡 **moderate**: readability and intent: names, meaningless data, logic in tests, uncovered branch with no visible effect (optimization early return, log, technical default).
- 🟢 **debt**: duplication, slow tests, coverage-driven tests.
- ❓ **question**: no level; something to confirm with the author about the scope or intent of the PR (a title that does not match the content, for example), when no rule of the catalogue applies. A changed production function whose change no test checks gets its gap rule and level, even when it also raises a scope question.

The levels of each pattern are in `references/anti-patterns.md`.

## Icon and check

- ✅ no open 🔴 or 🟠 · ⚠️ open 🔴 or 🟠, no blocking · ⛔ blocked. 🟡, 🟢 and ❓ never change the icon.
- Blocking: `fail_on: critical` blocks on open 🔴 STATIC or EXECUTED findings; `fail_on: high` on open 🔴 or 🟠 STATIC or EXECUTED; `none` (default) never. A group stays open while one of its tests is neither fixed nor validly bypassed.
- GitHub check: success for ✅, neutral for ⚠️, failure for ⛔.
- In CI, write the title with ✅ or ⚠️ by these rules; **the workflow script recomputes the icon and the check from the JSON** and its result wins. In local mode, never show ⛔; say "would block with `fail_on: critical`" when it applies.

## Output

One comment, updated at each run, following `templates/pr-comment.md`:

1. Title `## Unit Test Review - run #<n> <icon>`.
2. Previous findings (from run #2): table Id · Finding · Status.
3. New findings: one line each, `<level> **UTR-xx · <LABEL>** · <test or location> · <what is wrong and why it matters>`; 🟡 and 🟢 folded in a `<details>` with their count.
4. Suggestions: plain cases, no code, each with its technique, error cases first; grouped by function or technique when there are many.
5. Ticket criteria outside unit level: one folded line, when there are any.
6. How to bypass, in one line.

Rules:

- **Cap**: at most `max_findings` (default 10) findings shown, 🔴 then 🟠 first; say how many were left out.
- **Group** the same rule on several tests into one finding with one id ("5 tests with a constant assertion: a, b, c, d, e"); the JSON keeps each test with its own status.
- **Ids** `UTR-01`, `UTR-02`… numbered in the order the findings are shown (🔴, 🟠, ❓, then 🟡 and 🟢), never reused; a new finding on a later run takes the next free number.
- **Clean PR**: at most 3 lines under the title: "No finding." and one sentence on why (equal-strength rewrite, justification found). Out-of-scope files go in the same sentence or a folded line. No list of what was checked, no remarks on old weaknesses. No "strengths" section, ever.
- **Only the comment**: in local mode, the answer starts with the title line and ends with the bypass line (a clean PR: with its sentence, no bypass line). No progress note ("I am reading the diff…"), no preamble, no remarks after it; what could not be read or run goes in the one-line note under the title.
- **Fixed wording**: headings, bypass line, labels and technique names come word for word from `templates/pr-comment.md` and `references/istqb-techniques.md`, in the output language.
- **Line comments** (CI): only for 🔴 and 🟠, from the `file` and `line` of the JSON; the script posts them.
- **CI files**: write the comment to `utr-comment.md` and the JSON to `utr-findings.json`, valid against `templates/findings.schema.json`.

## Configuration

Works with no config. All keys, their defaults and their meaning: `templates/unit-test-review.config.yml`. The keys that change the review itself: `language`, `max_findings`, `istqb.*` (coverage criterion, MC/DC threshold, cyclomatic threshold, boundary values), `mutation.tool`, `ticket.*`. `fail_on`, `bypass.allowed` and `allow_self_bypass` are applied by the workflow script; the skill only reports them.

## Rationalizations

| Tempting shortcut | Correct action |
| --- | --- |
| "Coverage went up, so the tests are fine." | Judge the oracle of each new test (W1 to W5, S1 to S3). Coverage proves nothing. |
| "This line is surely always green, label it STATIC." | STATIC needs the exact line and a catalogue pattern, or a search that proves no test references the symbol. Otherwise INFERRED. |
| "The expected value changed: 🔴." | Look for the reason in the description, commits and ticket first. Justified: no finding, cite the source. |
| "A mock was removed: weakening." | Check what replaced it. A real dependency (in-memory store, fake) usually makes the test stronger. |
| "Shared state between tests." | Check the setup and teardown first (reset, flush, fresh instance) before reporting it. |
| "This rewritten line still uses a weak assertion, flag it." | An equal-strength rewrite is not new. Old weaknesses are not this PR's findings. |
| "List every weak test one by one." | Group by rule, cap at `max_findings`, fold 🟡 and 🟢. |
| "Show the fixed test code." | Suggestions are plain cases with their technique. Never write test code. |
| "Also mention what is good." | No strengths section. A clean PR gets a short comment. |
| "On run #2, re-review the whole PR." | Only what changed since the previous run, plus the status of each previous finding. |
| "The author bypassed it with a good reason, accept it." | In CI, `bypasses.json` decides. Locally, the author cannot bypass unless `allow_self_bypass: true`. |
| "The ticket link does not open, skip it." | Say that it could not be read, and keep the dependent findings INFERRED. |
| "An empty `catch` in the test setup is a swallowed error." | Test infrastructure is not a test. At most 🟡. |
| "Comment on the old code next to the change." | Only lines the PR added or changed. Unchanged lines get no finding. |
| "These Playwright tests are tests too." | UI and end-to-end tests are out of scope: list them in one line. |
| "This acceptance criterion has no test: 🟠." | An uncovered criterion is a suggestion, unless it is a unit test recommended by a `risk-analysis` report. |

## References

| File | Read it when |
| --- | --- |
| `references/anti-patterns.md` | at every run: catalogue with levels, default labels, oracle strength, delta rules |
| `references/stack-ts-js.md` | a test file is TS/JS (Jest, Vitest, Testing Library) |
| `references/stack-python.md` | a test file is Python (pytest, unittest) |
| `references/stack-java-kotlin.md` | a test file is Java or Kotlin (JUnit, Mockito, MockK, AssertK, Android) |
| `references/istqb-techniques.md` | writing suggestions, or a decision is complex (MC/DC, decision table, cyclomatic complexity) |
| `references/mutation.md` | simulating mutants on the changed production lines, or reading a mutation tool report |
| `references/ticket-comparison.md` | the PR names a ticket or links an issue |
| `references/acceptance-criteria.md` | the ticket has acceptance criteria |
| `references/later-runs.md` | a previous comment exists (run #2 and after), or bypasses are present |
| `templates/pr-comment.md` | writing the comment |
| `templates/findings.schema.json` | writing the JSON in CI |
| `templates/unit-test-review.config.yml` | reading the team config, or asked which keys exist |
| `templates/ci/README.md` (then `templates/ci/unit-test-review.yml`, `templates/ci/utr_gate.py`) | asked how to set up the review in CI |
