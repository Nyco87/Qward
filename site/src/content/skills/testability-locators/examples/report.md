# Test identifiers report

**Convention**: `selectors-convention.yml` · **Platform(s)**: Android (Compose) · **Mode**: A set
**Scope**: 2 files from branch diff (`feature/notifications`)
**Shared components touched**: `ui/common/Header.kt` — these changes also affect: Home, Library, Settings

## Identifiers set

| Identifier | Element | File:line | Source |
| --- | --- | --- | --- |
| `notifications_container` | Screen root | `NotificationsScreen.kt:28` | plan |
| `notifications_frequency_radio_group` | Frequency radio group | `NotificationsScreen.kt:41` | plan |
| `notifications_frequency_(daily\|weekly\|never)_radio[_checked]` | Frequency options | `NotificationsScreen.kt:47` | plan |
| `notifications_push_checkbox[_checked]` | Push channel | `NotificationsScreen.kt:63` | plan |
| `notifications_email_checkbox[_checked]` | Email channel | `NotificationsScreen.kt:70` | plan |
| `notifications_consent_checkbox[_checked][_error]` | Mandatory consent | `NotificationsScreen.kt:84` | plan |
| `notifications_consent_error` | Consent error message | `NotificationsScreen.kt:92` | convention |
| `notifications_quiet_hours_switch_(on\|off)` | Quiet hours switch | `NotificationsScreen.kt:101` | plan |
| `notifications_save_button` | Save button | `NotificationsScreen.kt:118` | plan |
| `notifications_preview_card` | Preview of a notification | `NotificationsScreen.kt:110` | **not in plan, QA to validate** |
| `header_back_button` | Back button of the shared header | `Header.kt:34` | registry |

Source: `plan` (given selector plan), `registry` (config), `convention` (built from the grammar), `existing` (already conform, unchanged).

## Renamed identifiers

Existing tests and page objects may use the old names. Search them with `git grep -n "<old>"` in the test repository.

| Old | New | Reason (rule) |
| --- | --- | --- |
| `notif_freq_2` | `notifications_frequency_weekly_radio` | index in the id, option named by value (8) |
| `btnSave` | `notifications_save_button` | case, screen prefix, type last (grammar, 3, 9) |

## Findings

- EXECUTED — `./gradlew :app:compileDebugKotlin` passed.
- STATIC — the existing `testId` helper (`ui/common/TestId.kt`) is reused for every id with a state; no concatenation by hand.
- STATIC — `testTagsAsResourceId` was already set at the activity root (`MainActivity.kt:21`); without it, Appium sees no testTag.
- INFERRED — the quiet hours switch is a design-system component: check in Appium Inspector that the id lands on the switch, not on its row.

## Out of scope

- `SettingsScreen.kt`: the "Notifications" row that opens this screen has no identifier. Not changed.

## Next step

Ask QA to validate `notifications_preview_card`, then add the CLAUDE.md snippet so new screens get their identifiers automatically.
