---
activity: automation
type: skill
version: 0.2.0
audience: For developers · maintained by the Quality team
platforms: [Android, iOS, React Native, Flutter, Web]
tagline: Stable, consistent test identifiers, set while the screen is being coded
templates:
  - file: selectors-convention.yml
    summary: the naming convention
    who: Written once by the Quality team, at the root of the app repository
  - file: report.md
    summary: the report delivered after each run
    who: Produced by the skill on each run, to attach to the pull request
  - file: claude-md-snippet.md
    summary: the block to paste into CLAUDE.md
    who: Pasted once into the CLAUDE.md of the app repository
---

## The problem

Nobody plans the selectors upfront. When developers do add some, they match neither the rest of the app nor the existing ids, and the Quality team finds out when it starts automating: brittle XPaths, ids copied from the displayed text, and tests that break the first time a label changes.

## When to use it

### Triggers on

- "Add the testTags to the Notifications screen following our convention"
- "Make the Profile screen testable for Appium, there is no resource-id"
- "Here is the selector plan for the Player screen, apply it in the code"
- "Audit the test IDs in this repo and list the ones that break our naming convention"
- "Generate our convention file from the identifiers already in the app"
- "Which id do I put on the autoplay switch of the Queue screen?"
- A plain "add the selectors" at the end of a session, on the screen just coded

### Not for

- Writing the automated tests themselves
- Repairing a broken selector in test code: the skill changes the app, not the tests
- Accessibility labels (`contentDescription`, `accessibilityLabel`, `aria-label`) or an accessibility audit: it never uses them as identifiers

## What it does

- **It sets the identifiers in the code**: from the convention, and the selector plan when there is one, it finds the elements tests need, sets their identifiers (states included, through a `testId` helper), checks the build and delivers a report. Names missing from the plan are flagged for the Quality team to validate.
- **It checks a plan or code**: on a branch, a repository or a screenshot of a Figma plan, it lists every identifier that breaks the convention, with the rule and the suggested name, without changing anything.
- **It derives your convention**: no written convention yet? It rebuilds one from the existing identifiers, drafts the file and lists the inconsistencies, without renaming anything.
- **It answers naming questions**: "How do I name this button?" gets the name, its states, the helper call and the rule numbers, in ten lines at most.

## Example

A developer has just coded the Notifications screen of an Android app in Compose and asks "add the selectors". The skill loads `selectors-convention.yml` and the screen's Figma plan, announces the files in scope, reuses the project's `testId` helper and sets identifiers of the form `screen_context_type[_state]`: never an index, never the displayed text.

| Element | Identifier |
| --- | --- |
| Frequency radio group | `notifications_frequency_radio_group` |
| "Daily" option, checked | `notifications_frequency_daily_radio_checked` |
| "Email" checkbox | `notifications_email_checkbox` |
| Consent checkbox, checked and in error | `notifications_consent_checkbox_checked_error` |
| Consent error message | `notifications_consent_error` |

Two existing identifiers are renamed (`notif_freq_2` carried an index) and listed as old → new so page objects can be updated. The preview card, missing from the plan, gets a proposed name for the Quality team to validate. The full report is in the `report.md` tab of the templates, above.
