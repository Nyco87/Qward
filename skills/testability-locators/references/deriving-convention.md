# Deriving the convention (mode C)

Build a `selectors-convention.yml` draft from the identifiers that already exist, and list every deviation. Never rename anything in this mode: the QA decides.

Back to [SKILL.md](../SKILL.md).

## 1. Collect

Gather identifiers from every source available, and keep where each one comes from.

| Source | How |
| --- | --- |
| Compose | `git grep -nE 'testTag\(' -- '*.kt'` |
| Android XML | `git grep -nE 'android:id="@\+id/' -- '*.xml'` |
| iOS | `git grep -nE 'accessibilityIdentifier' -- '*.swift'` |
| React Native | `git grep -nE 'testID=' -- '*.tsx' '*.jsx'` |
| Web | `git grep -nE 'data-testid' -- '*.tsx' '*.jsx' '*.vue' '*.html'` |
| Flutter | `git grep -nE "Key\('|identifier:" -- '*.dart'` |
| Test code | page objects and locators in the test repository, if available |
| Plans | selector plans given as images or lists (tag INFERRED) |

Expand simple dynamic ids by reading the code around them (`"tab_" + name`). Keep the ones you cannot expand in a separate list.

## 2. Infer

From the collected ids, infer and give the share of ids that follow each choice:

- case (`snake_case`, `camelCase`, `kebab-case`) and separator;
- entity components: tokens followed by `cell`, `thumbnail`, `row`, `card`; joiner (`trackcell` vs `track_cell`);
- screen prefixes: first tokens shared by ids of one screen file;
- common components: ids that appear in several screens with the same prefix (`header_`, `tabbar_`);
- type vocabulary: last token (or last two: `context_menu`, `section_title`) of each id; map synonyms (`btn` → `button`, `toggle` → `switch`, `input` → `field`, `img` → `cover` or `icon`);
- states: trailing tokens that vary for the same base (`_on/_off`, `_selected`); split marker vs value states;
- the order of tokens: is the type last?

When two choices compete, pick the majority and list the minority as deviations. Below 70 % agreement, do not decide: ask the QA.

## 3. Output

1. **Config draft** following `templates/selectors-convention.yml`, with the registry filled: common components, entity components and their parts, shared parts.
2. **Deviations table**, one line per id:

| Identifier | Where | Rule | Suggested name | Confidence |
| --- | --- | --- | --- | --- |
| `download_status_pending` (inside a cell) | plan Cells | 2: part without component prefix | `trackcell_download_status_pending` | INFERRED |
| `label_explicit` | plan Cells | 3: type not last | `trackcell_explicit_label` | INFERRED |
| `filecell_3` | `FolderScreen.kt:77` | 8: index | `filecell` | STATIC |

3. **Questions for the QA**: competing choices, ambiguous elements (common component or oversight?), and the unexpanded dynamic ids.

Typical ambiguity worth a question rather than a guess: an id without screen prefix on a screen-specific element (`clear_button` on one screen). It is either a common component (rule 1, fine) or an oversight; only the code or the QA can tell.

Second question to ask, never to count as a deviation: a context word that is also a common button label (`clear`, `ok`, `cancel`, `next`, `more`, `done`, `save`…). Ask whether it names the function or copies the displayed text (rule 10): `clear_button` is fine if the button empties the queue, wrong if it only mirrors the "Clear" label (e.g. `queue_empty_queue_button`). The same question applies in mode B.
