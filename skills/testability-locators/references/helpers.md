# testId helper

One small function per project builds every identifier that has a state. It keeps the state order fixed, drops marker suffixes when inactive, and stops each developer from writing their own concatenation (rule 15).

Back to [SKILL.md](../SKILL.md).

Before creating one, search the project: `testId(`, `TestIds`, `testIds.ts`, a wrapper around `testTag`. Reuse what exists if it follows the same contract.

## Where to create it

The helper is production code: components call it and the ids ship in the build. Never put it in a test source set (`src/test`, `androidTest`, `test/`, `__tests__`), or the app no longer compiles. Pick the location in this order, and announce the path before creating the file:

1. The project's existing shared utilities folder (`utils/`, `common/`, `core/ui/`, a design-system module…), next to the other helpers.
2. Otherwise the default path below, which follows each language's file naming convention.

| Platform | Default path |
| --- | --- |
| Android (Kotlin) | `<base package>/testing/TestIds.kt`; in a multi-module app, the shared UI module (`core/ui`, design system) |
| Web, React Native (TypeScript) | `src/testing/testId.ts` |
| iOS (Swift) | `<App>/Testing/TestIds.swift` (the `enum TestIds` below) |
| Flutter (Dart) | `lib/testing/test_id.dart` |

## Contract

One contract for every platform; each section below implements it in its language, with real call examples.

- Input `base`: the stable id, e.g. `filecell_star_button`.
- Input `value` (optional): a value state, always appended (`on`, `off`, `name`, `date`…).
- Input `markers` (optional): marker states with their boolean; only active ones are appended, in the order of `states.markers` from the config.
- Output: the full identifier.

| base | value | markers | Output |
| --- | --- | --- | --- |
| `filecell_star_button` | `on` | — | `filecell_star_button_on` |
| `tabbar_home_tab` | — | `selected` inactive | `tabbar_home_tab` |
| `consent_checkbox` | — | `error` active, `checked` active | `consent_checkbox_checked_error` |

Copy `MARKER_ORDER` from the config's `states.markers`.

## Kotlin (Android, Compose)

```kotlin
package <app>.testing

private val MARKER_ORDER = listOf("selected", "checked", "greyed", "disabled", "expanded", "error")

fun testId(base: String, value: String? = null, vararg markers: Pair<String, Boolean>): String {
    val active = markers
        .filter { it.second }
        .map { it.first }
        .sortedBy { MARKER_ORDER.indexOf(it).let { i -> if (i < 0) Int.MAX_VALUE else i } }
    return buildString {
        append(base)
        value?.let { append('_').append(it) }
        active.forEach { append('_').append(it) }
    }
}
```

```kotlin
IconButton(
    onClick = onStarToggle,
    modifier = Modifier.testTag(testId("filecell_star_button", value = if (starred) "on" else "off")),
) { … }

NavigationBarItem(
    selected = tab == selected,
    modifier = Modifier.testTag(testId(tab.testIdBase, null, "selected" to (tab == selected))),
    …
)
```

## Swift (iOS)

```swift
enum TestIds {
    private static let markerOrder = ["selected", "checked", "greyed", "disabled", "expanded", "error"]

    static func testId(_ base: String, value: String? = nil, markers: [String: Bool] = [:]) -> String {
        let active = markers.filter { $0.value }.map { $0.key }
            .sorted { (markerOrder.firstIndex(of: $0) ?? .max) < (markerOrder.firstIndex(of: $1) ?? .max) }
        return ([base] + (value.map { [$0] } ?? []) + active).joined(separator: "_")
    }
}
```

```swift
Button(action: toggleStar) { StarIcon(filled: starred) }
    .accessibilityIdentifier(TestIds.testId("filecell_star_button", value: starred ? "on" : "off"))
```

## TypeScript (web, React Native)

```ts
const MARKER_ORDER = ["selected", "checked", "greyed", "disabled", "expanded", "error"];

const rank = (marker: string) => {
  const index = MARKER_ORDER.indexOf(marker);
  return index < 0 ? Number.MAX_SAFE_INTEGER : index;
};

export function testId(base: string, options: { value?: string; markers?: Record<string, boolean> } = {}): string {
  const active = Object.entries(options.markers ?? {})
    .filter(([, on]) => on)
    .map(([marker]) => marker)
    .sort((a, b) => rank(a) - rank(b));
  return [base, options.value, ...active].filter(Boolean).join("_");
}
```

```tsx
<button data-testid={testId("filecell_star_button", { value: starred ? "on" : "off" })} … />
<Pressable testID={testId("tabbar_home_tab", { markers: { selected: isHome } })} … />
```

## Dart (Flutter)

```dart
const _markerOrder = ['selected', 'checked', 'greyed', 'disabled', 'expanded', 'error'];

String testId(String base, {String? value, Map<String, bool> markers = const {}}) {
  int rank(String m) => _markerOrder.contains(m) ? _markerOrder.indexOf(m) : 1 << 30;
  final active = markers.entries.where((e) => e.value).map((e) => e.key).toList()
    ..sort((a, b) => rank(a).compareTo(rank(b)));
  return [base, if (value != null) value, ...active].join('_');
}
```

## Passing a base id to a shared part

A part reused by several entity components receives its full base id from the parent (rule 2):

```kotlin
@Composable
fun OfflineStatusIcon(state: OfflineState, testIdBase: String, modifier: Modifier = Modifier) {
    Icon(…, modifier = modifier.testTag(testId(testIdBase, value = state.name.lowercase())))
}

// in FileCell:   OfflineStatusIcon(it, testIdBase = "filecell_offline_status")
// in FolderCell: OfflineStatusIcon(it, testIdBase = "foldercell_offline_status")
```
