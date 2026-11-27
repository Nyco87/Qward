# Convention model

The generic naming model for test identifiers. It holds no business names: those live in the team config (`selectors-convention.yml`). Every key of the config has a default, listed at the end of this file, so the model works without a config.

Back to [SKILL.md](../SKILL.md).

## Grammar

```
[<prefix>_][<context>_]<type>[_<value>][_<marker>...]
```

`<context>` (what the element is for: `back`, `star`, `recent`, `email`) is **required by default**. Drop it only when the prefix and the type alone already name one single element without doubt: `filecell_title` (a cell has one title), `header_title`, `folder_container`. If the component or screen has two elements of that type, or may have one later (two buttons, two fields, two lists), the context is required: `header_back_button`, never `header_button`.

Four categories of elements, each with its own prefix:

| Category | Form | Examples |
| --- | --- | --- |
| **Entity component**: reusable element representing a business object (cell, thumbnail, row) | `<entity><component>` | `filecell`, `filethumbnail`, `trackcell`, `orderrow` |
| **Part of an entity component**, including parts shared by several components | `<component id>_<context>_<type>[_<state>]` | `filecell_title`, `filecell_star_button_on`, `trackcell_download_status_pending` |
| **Common component** (shared in code, not an entity: header, tab bar…) and its parts | `<component>_<context>_<type>[_<state>]` | `header_title`, `header_back_button`, `tabbar_home_tab_selected`, `close_button` |
| **Screen element** (exists on one screen or page only) | `<screen>_<context>_<type>[_<state>]` | `home_recent_section`, `login_email_field`, `queue_header_title` |

The joiner between entity and component is empty by default (`filecell`); the config can set it to `_` (`file_cell`).

## Rules

1. **The screen prefix is only for elements that are not shared components.** Entity components and common components never carry a screen prefix and keep the same identifiers wherever they appear. `header_title` is the same on every screen: its text changes, not its id. A header that exists on one screen only takes that screen's prefix (`queue_header_title`).
2. **A part placed inside an entity component always takes the component's prefix**, even when the same part is reused in other components: `filecell_offline_status`, `foldercell_offline_status`. A bare `offline_status` inside a cell is wrong.
3. **The visual type is in the identifier, last before the state**, taken from the closed vocabulary below (extendable in config). `explicit_label`, not `label_explicit`.
4. **States: `<base id>_<state>`**, no extra word (`download_button_downloading`, not `download_button_status_downloading`). Two families:
   - **Marker states** (`selected`, `checked`, `greyed`, `disabled`, `expanded`, `error`…): suffix only when active, none otherwise. `tabbar_home_tab` / `tabbar_home_tab_selected`. Never `_unselected`, `_unchecked`, `_enabled`.
   - **Value states** (`on|off`, `play|pause`, `full|empty`, `pending|downloading|downloaded`, `asc|desc`): always suffixed, because no value is "normal".
   - **A button whose action changes with its state** (play/pause, follow/unfollow) may be named by its current action, used as the context: `playingcell_play_button` / `playingcell_pause_button`, written `playingcell_(play|pause)_button` in a plan. This conforms, like two separate buttons; never flag it. The value-state form `playingcell_playback_button_(play|pause)` is valid too.
   - **Which `states.values` key applies to an id**: look up, in this order, the full base id (`filecell_offline_status`), then a part name the id ends with (`offline_status`), then its type (`status`). The first match wins.
   - **Several markers** chain in the order of `states.markers` in the config: `consent_checkbox_checked_error`.
   - `checked` for checkboxes **and** radios; `selected` for tabs, chips, segments.
5. **Values never go in identifiers** (slider position, progress, text content, counters, timers). Only states from a closed list may: declared in config, or read from a closed set in the code (an enum, a union of string literals, a boolean toggle). Only **interface states** count: what changes on the element when the user acts or the app works (toggle, selection, sort, loading, sync status). A **visual indicator** that shows a computed state with a few values (chart trend `up|down|equal`, sync or download status, level) counts too: `trackcell_chart_trend_icon_(up|down|equal)`. Descriptive data of the displayed entity (file type, category, genre) is not a state, even when it is an enum: it never goes in the id; tests read it from the label or the accessibility description. A state found in the code but not in config is used through the helper, flagged **"state not in config, QA to validate"**, and reported with the config line to add (`states.values: {folder_sort_button: [name, date]}`). Values are read from the platform value attribute; the developer makes sure it is exposed (see platforms.md).
6. **Containers** are named precisely after the screen context and what the area holds; rather macro (`home_container`, `folder_empty_container`).
7. **Sections** are named by their content (`home_recent_section`), often with a `section_title` / `section_subtitle` shared by all sections of the screen and reached through the parent section.
8. **No index, in any identifier.** Repeated elements share one id; their parts have their own ids so a test can step into the item it found. Options of a group (radio, chip, segment, tab, dropdown option) are named by **value or function**, never by position: `settings_theme_dark_radio`, not `settings_theme_radio_2`. The group has its own id (`settings_theme_radio_group`).
9. **One case only** (default `snake_case`, including on the web, so the logical name matches mobile).
10. **Never derived from displayed text.** The name describes the function, not the label: it must survive translation and copy changes. `primary` / `secondary` for the main and secondary actions of a block (empty state, dialog, banner, sheet) name a **role**, not a style: `folder_empty_primary_button`, `queue_empty_secondary_button` conform. Never rename or flag an existing id of that form. For a new id, the action name (`folder_empty_upload_button`) or the role are both valid; keep the block context (`empty`) in either case.
11. **Unique per screen** for non-repeated elements.
12. **Same logical name on every platform.** Platform-only elements are allowed and annotated in the plan (`android only`, `web only`).
13. **An element unknown to the plan and registry is not named silently**: propose a name and flag it for QA validation.
14. **The identifier goes on the real interactive element**, not on its wrapper (design-system fields, custom buttons).
15. **Identifiers with states go through a single helper** (`testId(base, value, markers)`), never through string concatenation written in each component.

## Type vocabulary

Canonical names, chosen to be understood on every platform. Official platform names are given when they differ.

### Structure
| Type | Use | Platform names |
| --- | --- | --- |
| `container` | macro area of a screen or state | |
| `section`, `section_title`, `section_subtitle` | thematic block and its titles | |
| `header`, `title`, `subtitle` | header, structural texts | Top app bar, Navigation bar |
| `footer` | bottom of a list or screen | |
| `card` | card not tied to an entity | Card |
| `drawer` | side panel | Navigation drawer, Sidebar |
| `sheet` | bottom panel | Bottom sheet, Sheet (iOS) |
| `dialog` | modal window | Dialog, Alert, Modal |

### Entity components and collections
| Type | Use | Platform names |
| --- | --- | --- |
| `cell`, `thumbnail` | entity components (list row, preview tile) | ListItem, UITableViewCell, UICollectionViewCell |
| `row` | data-grid row, used as entity component (mostly web) | Row |
| `list`, `carousel`, `grid` | containers of repeated items | LazyColumn, LazyRow, UITableView, UICollectionView |
| `datagrid` | data table | DataGrid, Table |
| `column_header` | data-grid column header (value state `asc\|desc`) | |
| `cover`, `icon`, `avatar` | visuals | |

### Actions and navigation
| Type | Use | Platform names |
| --- | --- | --- |
| `button` | action | Button, IconButton, FAB |
| `link` | navigation link (mostly web) | `<a>` |
| `context_menu` | "…" overflow menu | Overflow menu |
| `menu`, `menu_item` | action menu | Menu, DropdownMenu, UIMenu |
| `tab` | tab (marker `selected`) | Tab, NavigationBarItem, UITabBarItem |
| `breadcrumb`, `pagination`, `stepper` | navigation aids | |

### Input and selection
| Type | Use | Platform names |
| --- | --- | --- |
| `field` | text input | TextField, EditText, UITextField, `<input>`, `<textarea>` |
| `search_field` | search input | SearchBar, UISearchBar |
| `checkbox` | checkbox (marker `checked`) | Checkbox, `<input type=checkbox>`; custom on iOS |
| `radio`, `radio_group` | radio (marker `checked`, named by value) and its group | RadioButton, `<input type=radio>`; custom on iOS |
| `switch` | on/off switch (value `on\|off`) | Switch, UISwitch, Toggle (SwiftUI) |
| `slider` | slider (value read from the value attribute, rule 5) | Slider, SeekBar, UISlider, `<input type=range>` |
| `chip` | filter or choice chip (marker `selected`) | Chip; tag, pill (web) |
| `segment` | option of a segmented control (marker `selected`) | SegmentedButton, UISegmentedControl |
| `dropdown`, `option` | choice list and its options | ExposedDropdownMenu, Spinner, Picker, `<select>` |
| `date_picker` | date picker | DatePicker, UIDatePicker |
| `upload` | file picker (web) | `<input type=file>` |

### Feedback and indicators
| Type | Use | Platform names |
| --- | --- | --- |
| `status` | status icon | |
| `label`, `badge`, `dot` | indicators | Badge |
| `progress`, `spinner`, `skeleton` | loading | ProgressIndicator, UIActivityIndicatorView |
| `toast` | transient message | Snackbar, Toast |
| `banner` | informative or promotional block | Banner |
| `tooltip` | tooltip (mostly web) | Tooltip |
| `error` | error message of a field or screen | supportingText, helperText |

## Worked examples

**Settings screen with radio group and checkboxes**

| Element | Identifier (current state) |
| --- | --- |
| Frequency group | `notifications_frequency_radio_group` |
| "Daily" option, checked | `notifications_frequency_daily_radio_checked` |
| "Weekly" option | `notifications_frequency_weekly_radio` |
| E-mail channel, checked | `notifications_email_checkbox_checked` |
| Mandatory consent, checked and in error | `notifications_consent_checkbox_checked_error` |
| Error message | `notifications_consent_error` |

**Text field**: `login_email_field`, `login_email_field_error` (marker on the field), `login_email_error` (the message), `login_email_clear_button`.

**Entity component reused on two screens**: `filecell`, `filecell_title`, `filecell_star_button_on|off`, `filecell_offline_status_available|syncing`, identical on the Home list and in the Folder list.

## Config keys and defaults

| Key | Default | Meaning |
| --- | --- | --- |
| `case` | `snake_case` | identifier case |
| `separator` | `_` | between tokens |
| `entity_component_joiner` | `""` | `filecell` vs `file_cell` |
| `entities` | `[]` | business objects (`file`, `track`, `order`…) |
| `components` | `[cell, thumbnail, row]` | entity component kinds |
| `types` | the vocabulary above | extendable |
| `states.markers` | `[selected, checked, greyed, disabled, expanded, error]` | order = chaining order |
| `states.values` | `{switch: [on, off], column_header: [asc, desc]}` | key = full base id, part name or type (lookup order in rule 4) |
| `helper.name` | `testId` | reused if found in the project |
| `platforms.android.attribute` | `resource-id` | what Appium reads; set through `android:id` (Views) |
| `platforms.android.compose` | `testTag` | exposed as `resource-id` with `testTagsAsResourceId` |
| `platforms.ios.attribute` | `accessibilityIdentifier` | |
| `platforms.react_native.attribute` | `testID` | |
| `platforms.flutter.attribute` | `Semantics.identifier` | `Key` for widget tests |
| `platforms.web.attribute` | `data-testid` | or `data-test`, `data-cy` |
| `platforms.web.strategy` | `testid_everywhere` | or `role_first`: data-testid only where role + accessible name is not enough |
| `registry.common_components` | `[]` | header, tab bar… |
| `registry.shared_parts` | `[]` | parts reused across entity components |
| `registry.components` | `{}` | known components and their parts |
