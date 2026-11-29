# Later runs, groups and bypasses

Read when a previous comment exists (run #2 and after), or when `bypass-utr` comments are present.

## Inputs

- **CI**: the workflow gives the previous comment (`previous-comment.md`), the previous JSON (`previous-findings.json`), `bypasses.json`, and the diff since the previous reviewed commit (`run.diff`) besides the whole PR diff. No `run.diff` on a later run (the previous commit is gone after a force-push or a rebase): review the whole PR and say so in one line.
- **Local**: find the previous comment in the PR (title `Unit Test Review - run #<n>`) or in the conversation. No previous JSON: rebuild the list of findings from the comment. No way to know what changed since: review the whole PR and say so in one line.

## Status of each previous finding

| Status | When |
| --- | --- |
| ✅ fixed | every test of the finding now passes the rule |
| ❌ not fixed | at least one test still breaks the rule, and no valid bypass |
| 🟦 bypassed by @x: "reason" | a valid bypass covers the id |
| ✅ k/n fixed, `a` and `b` left | group partly fixed: name the tests left |
| ❌ not fixed (bypass by the PR author ignored) | bypass posted by the author, `allow_self_bypass: false` |
| ❌ not fixed (bypass without a reason ignored) | the bypass line has no reason |
| ❌ not fixed (bypass by @x ignored: not allowed) | author outside `bypass.allowed` |
| ❌ not fixed (bypass by @x ignored: team membership could not be checked) | `bypass.allowed` lists a team that could not be read |
| ignored bypass: unknown id | the id is not a finding of this PR; say it once under the table |
| ignored bypass: unreadable line | a line of a `bypass-utr` comment that is not `- <id> / <reason>`; say it once under the table |
| ❌ no answer | a ❓ question still unanswered |

A finding whose test was deleted is ✅ only if the deletion is itself not a weakening (delta rules apply to the deletion).

## Groups

- One id per group; the JSON follows each test with its own status.
- A bypass on the id covers the whole group, as it was at the time of the bypass.
- The group stays open (and blocking when `fail_on` targets it) while one of its tests is neither fixed nor validly bypassed.
- A new test with the same fault, appearing on a later run, is a **new finding** with a new id. It is not attached to the group, even if the group was bypassed.

## What gets reviewed again

- Only lines added or changed since the previous run. No new finding on code that did not move.
- A fix that weakens another check is caught by the delta rules, like any change.
- Do not repeat earlier 🟡, 🟢, ❓ or suggestions as new; keep them in the JSON with their status.

## Bypass syntax and rules

A PR comment that starts with `bypass-utr`, then one line per finding:

```text
bypass-utr
- UTR-07 / known flaky, ticket BOOK-412
- UTR-04 / business rule changed, see BOOK-398
```

- The header and the ids are read in any case (`Bypass-UTR`, `utr-4`), and `:` works as well as `/`. Any other list line is unreadable: ignored, and said.
- A line without a reason (`- UTR-04`) is ignored.
- A comment by the PR author is ignored, unless `allow_self_bypass: true` (useful for a solo dev, otherwise blocking can never be lifted).
- When `bypass.allowed` is set (users or `org/team` slugs), a comment by anyone else is ignored. Default: anyone except the author.
- An unknown id is ignored.
- Several comments on the same id: the latest valid one wins.
- Every ignored bypass is **said** in the comment, with its reason.

In CI, `bypasses.json` already applies these rules (deterministic script): read the `valid` and `ignored` lists and never re-judge them. Locally, apply them yourself.

## Title and bypass line

Keep the title `## Unit Test Review - run #<n> <icon>` with `n` = previous run + 1. From run #2, the bypass reminder adds "(not by the PR author)" when `allow_self_bypass` is false.
