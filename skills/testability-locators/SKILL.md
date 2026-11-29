---
name: testability-locators
description: Adds, fixes and audits test identifiers in app code (Compose testTag / Android resource-id, iOS accessibilityIdentifier, React Native testID, Flutter keys, web data-testid) following the team naming convention, so UI automation gets stable selectors. Use when asked to add, fix, rename or name test ids or selectors, make a screen testable, apply a selector plan, check a plan or code against the convention, explain a convention rule, or derive the convention from existing ids, including a bare "add the selectors" at the end of a coding session. Do NOT use for writing UI tests (test-automation-writer), repairing broken selectors inside test code (selector-repair), or accessibility labels and audits (accessibility-audit).
metadata:
  author: Nicolas Morellet
  version: "1.0.0"
  status: beta
  last-updated: "2026-11-28"
---

# Testability locators

Give every element that UI automation needs a stable, predictable identifier, named by one convention shared by all platforms, and set in the app code where the developer works. The developer is the main user: they call this skill while or right after coding a screen. The QA team owns the convention file.

## When NOT to use

- Writing or generating UI tests (Appium, Espresso, XCUITest, Playwright) → `test-automation-writer`.
- A test fails because a selector no longer matches → `selector-repair`. This skill changes the app, not the tests.
- Accessibility labels (`contentDescription`, `accessibilityLabel`, `aria-label`) or an accessibility audit → `accessibility-audit`. Never use those labels as test identifiers.
- General naming questions unrelated to test identifiers (CSS classes, variables, files).

## Entry gate

Do these four checks before changing anything. Stop and ask when one cannot be resolved.

1. **Load the convention.** Look for `selectors-convention.yml` at the repo root, then in `.qa/`, `docs/`, `config/`. Print a block:
   ```
   Convention loaded: <path or "defaults (no config found)">
   Case: snake_case · Attribute(s): <per platform> · Registry: <n> components
   ```
   No file → use the defaults in `references/convention-model.md`, say so, and offer to create the file at the end (mode C).
   **Mode D exception**: load the convention silently (no block, no offer to create the file) and skip checks 3 and 4.
2. **Pick the mode** (table below). If the request mixes modes, run them in the order C → B → A.
3. **Find the platform(s)** from the files in scope: `.kt`/`.xml` (Android), `.swift` (iOS), `.tsx`/`.jsx`/`.vue`/`.html` (web or React Native: check for `react-native` in `package.json`), `.dart` (Flutter). Read the matching section of `references/platforms.md`.
4. **Set the scope** (mode A and B on code). Run each git command on its own (no shell-specific syntax: the same steps must work in bash, zsh and PowerShell).
   1. **Named screens or files** → use them.
   2. **The whole app** ("the app", "all screens", "audit the repo", "bring the app into conformity") → every UI file of the app: all screens and the components they use.
   3. **Otherwise, the branch diff**, uncommitted changes included. Find the default branch: `git symbolic-ref refs/remotes/origin/HEAD`; if it fails, try `main`, then `master`. Then `git merge-base HEAD <default>`, `git diff --name-only <merge-base>` and `git status --porcelain`. Keep the UI files.
   4. **No git, no diff** → the files changed earlier in this conversation.
   5. **Still nothing**, or a request too vague to tell → ask which screens to work on, and stop until the user answers.

   Announce the file list before editing. List separately any **shared component** in scope (used by other screens): changing it changes those screens too.

## Modes

| Mode | Trigger examples | Output |
| --- | --- | --- |
| **A. Set identifiers in code** | "add the selectors", "add data-testid to the checkout form", "make this screen testable", "apply this selector plan", "fix the test ids of FileCell" | Code changes + report |
| **B. Check against the convention** | "does this Figma plan follow our convention?" (image), "audit the test ids in this repo" | Report only, no code change |
| **C. Derive the convention** | "generate our convention file from the existing ids" | `selectors-convention.yml` draft + deviations table |
| **D. Answer a naming question** | "which id for the autoplay switch on the Queue screen?", "why is the state in the id?" | Identifier(s) with states, the rule numbers that justify them |

## Mode A workflow

Copy this checklist into your answer and tick it as you go. If a step fails, go back to the step that caused it (for the build, see step 7: twice at most).

```
- [ ] 1. Convention loaded, platform(s) and scope announced
- [ ] 2. Plan read (if provided) and listed as the source of truth
- [ ] 3. Elements inventoried and classified
- [ ] 4. Names built and checked against the registry
- [ ] 5. Helper found or created
- [ ] 6. Identifiers set, existing ones fixed
- [ ] 7. Verified (build + forbidden patterns)
- [ ] 8. Report delivered
```

**2. Plan.** A selector plan (Figma export, screenshot with boxes and names, list) wins over your own naming. Read every name. If a plan name breaks the convention, do not silently "fix" it: use it, and list it under *Plan deviations* in the report for the QA to decide.

**3. Inventory.** In each file in scope, list the elements automation needs: every interactive element (buttons, fields, switches, checkboxes, radios, sliders, tabs, chips, menu items, links), every container a test scopes into (screen root, sections, lists, carousels, dialogs, sheets), every entity component (cell, thumbnail, row) and its parts, every text or indicator whose content a test checks: screen, section and cell titles and subtitles, empty-state messages, errors, badges and counters, statuses. Do not tag the label of an element that already has its own id (a button's text is read on the button) nor decorative text. Skip pure layout wrappers and decorative elements. Classify each element:
- **entity component** (represents a business object, reused): `<entity><component>`, e.g. `filecell`;
- **part of an entity component**: `<component id>_<context>_<type>`;
- **common component** (shared in code, not an entity: header, tab bar) and its parts: `<component>_<context>_<type>`;
- **screen element** (exists on one screen only): `<screen>_<context>_<type>`.

**4. Names.** Build each name with the grammar in `references/convention-model.md`. Check the registry in the config first: an entity component or a shared part already named keeps its name. An element the plan and registry do not cover gets a proposed name and the flag **"not in plan, QA to validate"**. For elements with states, decide marker states (suffix only when active) vs value states (always suffixed), as defined in the config. When the code shows a closed set of **interface** states (enum, union of literals, boolean toggle: toggle, selection, sort, loading, sync, or a visual indicator such as a trend arrow) that the config does not declare — not descriptive data of the entity such as a file type — use it as a value state anyway and flag it **"state not in config, QA to validate"** with the config line to add.

**5. Helper.** Search the project for an existing helper (`testId(`, `testTag(` wrapper, `TestIds`, `testIds.ts`). Reuse it. Otherwise create the one in `references/helpers.md` for the platform, once, at the location that file defines (the project's shared utilities folder, else the default path; never a test source set). Announce the path before creating it. Every identifier with a state goes through the helper.

**6. Set.** Follow `references/platforms.md` for the attribute, the real interactive element, and the root flags (Compose `testTagsAsResourceId`). Identifiers inside an entity component are set **in the component**, once, never by each screen that uses it. A shared part (status icon used by two cells) receives its full base id from the parent as a parameter. The same goes for any sub-component reused inside a screen (a section header used by two sections): the caller passes the context (`home_recent_see_all_button`); the sub-component never falls back to a generic word such as `section`.
Existing identifiers in scope that already conform stay untouched. Non-conforming ones are renamed; record each rename `old → new`.
Every inventoried element without an identifier gets one, **also on "fix" or "bring into conformity" requests**: conformity means a fully testable scope, not only renamed ids. For each entity or common component in scope, every part listed in the registry is set, or reported as absent from the code. List them under *Identifiers added* in the report.

**7. Verify.**
- Build or type-check if a command is available (`./gradlew :app:compileDebugKotlin`, `npm run build` / `tsc --noEmit`, `xcodebuild … build`), with a time limit (about 10 minutes). Tag the result EXECUTED. No build possible (e.g. iOS on Windows) → say so and tag findings STATIC.
- Build errors in files you changed → fix them and rebuild, **twice at most**; then report the remaining errors. Any other failure (missing SDK or toolchain, dependency download, timeout, error in a file you did not touch) is an environment problem: do not retry, write "Build: NOT RUN (<reason>)", tag findings STATIC, and **still deliver the report**.
- Search the changed files for forbidden patterns: an index or position in an id; an id built from displayed text; an id concatenated by hand instead of the helper; an id placed in `contentDescription`, `accessibilityLabel` or `aria-label`; an id on a wrapper instead of the input; missing `testTagsAsResourceId` in Compose, at the root and on the content of each dialog, sheet, popup or dropdown menu.

**8. Report.** Use `templates/report.md`. Always include the **renamed identifiers** table: existing tests and page objects may use the old names, so the QA needs the mapping. Suggest `git grep -n "<old id>"` in the test repository.

## Mode B: check

Same inventory and naming steps as mode A, without editing. For a plan image, read every name in the image and check it against the grammar and the registry. Ask, without counting it as a deviation, when a context word is also a common button label (`clear`, `ok`, `next`, `more`…): function or displayed text (rule 10)? Report each deviation with the rule it breaks and the corrected name, in the *Deviations (mode B only)* section of `templates/report.md`. Tag findings: STATIC (read from code), INFERRED (read from an image or guessed from context).

## Mode C: derive the convention

Follow `references/deriving-convention.md`. Never rename anything in this mode: produce the config draft and the deviations table, and let the QA decide.

## Mode D: naming question

The developer wants a name to type, not a lesson. Answer in **10 lines at most**, with this shape and nothing else:

```
<id>_<state1> / <id>_<state2>          (or <id> / <id>_<marker>)
(<one line: value state always suffixed, or marker suffixed only when active>)

<platform in context>: <helper call, e.g. Modifier.testTag(testId("queue_autoplay_switch", value = if (on) "on" else "off"))>
<other platforms on one line, only if no platform is known: iOS accessibilityIdentifier · web data-testid>

Rules: <numbers with 2–3 words each, e.g. 1 (screen prefix), 4 (states), 10 (function, not label)>.
<"Not in plan: QA to validate." when no plan or registry covers it>
```

Do not explain each rule; the developer can ask "why?" and then you explain.

## Rules that are most often broken

| Temptation | Correct action |
| --- | --- |
| "I'll add the index to make each row unique." | Never. Repeated elements share one id; tests scope by parent or content. Options in a group are named by value (`theme_dark_radio`). |
| "`primary_button` names a style, I'll rename it after its action." | `primary` / `secondary` are roles in a block (empty state, dialog): they conform. Never rename or flag them. |
| "The button text makes a good id." | Name by function. Displayed text changes with copy and language. |
| "contentDescription / accessibilityLabel / aria-label works with Appium." | It is read by screen readers and breaks accessibility. Use the test identifier attribute. |
| "I'll put data-testid on the design-system component, it's simpler." | Check where it lands. It must reach the real `<input>` / interactive element (`inputProps`, `slotProps`…). |
| "I'll concatenate the state, it's one line." | Use the helper: it orders states and removes marker suffixes when inactive. |
| "This shared header is on the Home screen, so `home_header_title`." | Shared components never carry a screen prefix. |
| "`_unselected` makes the state explicit." | Marker states have no suffix when inactive. Only value states are always suffixed. |
| "The slider id can carry its value." | Values never go in ids. Expose them through the platform value attribute. |
| "The user said 'fix', so I only rename the existing ids." | Conformity includes the missing ids of the scope: add them and list them as added. |
| "A naming question deserves the full reasoning." | Mode D: the name, the states, the helper call, rule numbers. 10 lines at most. |
| "The build hangs, I'll keep trying until it passes." | Twice at most for errors in your files; an environment failure is NOT RUN. The report is always delivered. |
| "While I'm here I'll tag the whole app." | Stay in the announced scope. List out-of-scope gaps in the report instead. |
| "This state is not in the config, so I leave it out of the id." | If the code has a closed set (enum, literal union, toggle), use it through the helper, flag "state not in config, QA to validate", give the config line. |
| "I don't know this element, I'll invent a name." | Propose it and flag "not in plan, QA to validate". |
| "The plan name is wrong, I'll correct it." | Use the plan name, report the deviation. |

## CLAUDE.md snippet

At the end of a mode A run, if the repo has a `CLAUDE.md` without a section on test identifiers and the convention file exists, offer to add the snippet in `templates/claude-md-snippet.md` so that every new screen gets its identifiers without being asked.

## Output language

Write the report and answers in the user's language. Identifiers, code and config keys stay in English.

## References

| File | Read it |
| --- | --- |
| `references/convention-model.md` | Always in modes A–D: grammar, rules 1–15, type vocabulary, states, defaults. |
| `references/platforms.md` | In modes A and B, the section of each platform in scope, before setting any identifier. |
| `references/helpers.md` | In mode A, step 5, when no helper exists in the project. |
| `references/deriving-convention.md` | In mode C only. |
| `templates/selectors-convention.yml` | When creating or completing the team config. |
| `templates/report.md` | At the end of modes A and B. |
| `templates/claude-md-snippet.md` | At the end of mode A, when the repo's `CLAUDE.md` has no section on test identifiers. |
