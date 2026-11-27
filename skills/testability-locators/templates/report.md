# Test identifiers report

Write this report in the user's language. Keep sections that have content; drop empty ones.

---

**Convention**: `<path>` (or defaults) · **Platform(s)**: <…> · **Mode**: <A set | B check>
**Scope**: <n> files from <branch diff | this conversation | user request>
**Shared components touched**: <list, or none> — these changes also affect: <screens>

## Identifiers set

| Identifier | Element | File:line | Source |
| --- | --- | --- | --- |
| `home_recent_list` | Recent files list | `HomeScreen.kt:66` | plan |
| `filecell_star_button_(on\|off)` | Star button | `FileCell.kt:49` | convention |
| `home_filter_chip` | Filter chip | `HomeScreen.kt:40` | **not in plan, QA to validate** |
| `folder_sort_button_(name\|date)` | Sort toggle | `FolderScreen.kt:60` | **state not in config, QA to validate** — add `folder_sort_button: [name, date]` to `states.values` |

Source: `plan` (given selector plan), `registry` (config), `convention` (built from the grammar), `existing` (already conform, unchanged).

## Identifiers added

On a fix or conformity request, the elements of the scope that had no identifier and received one. Registry parts absent from the code are listed here as "absent".

| Identifier | Element | File:line |
| --- | --- | --- |

## Renamed identifiers

Existing tests and page objects may use the old names. Search them with `git grep -n "<old>"` in the test repository.

| Old | New | Reason (rule) |
| --- | --- | --- |
| `btnStar` | `filecell_star_button_(on\|off)` | case, component prefix, value state (2, 4, 9) |

## Deviations (mode B only)

In mode B, this section replaces *Identifiers set*, *Identifiers added* and *Renamed identifiers*: nothing is changed. One row per identifier that breaks the convention.

| Identifier | Where (file:line or plan) | Rule | Suggested name | Tag |
| --- | --- | --- | --- | --- |
| `btnStar` | `FileCell.kt:49` | 2, 9 | `filecell_star_button_(on\|off)` | STATIC |

## Plan deviations

Names taken from the plan that break the convention. Used as given; QA to decide.

| Plan name | Rule | Suggested |
| --- | --- | --- |

## Findings

Tag each finding EXECUTED (build or run), STATIC (read from code) or INFERRED (read from an image or guessed).

- EXECUTED — `./gradlew :app:compileDebugKotlin` passed.
- STATIC — `testTagsAsResourceId` added at the activity root (`MainActivity.kt:21`).
- INFERRED — Material 3 `NavigationBarItem` may merge semantics: check the tab ids in Appium Inspector.

## Out of scope

Elements noticed outside the announced scope that lack identifiers. Not changed.

## Next step

<one line: e.g. "Add the CLAUDE.md snippet so new screens get their identifiers automatically", or "Ask QA to validate the 2 names not in the plan".>
