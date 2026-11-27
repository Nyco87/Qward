# Platforms

How to set identifiers on each platform, what automation tools see, and the traps that make an identifier invisible or wrong. Read the section of each platform in scope before setting anything.

Back to [SKILL.md](../SKILL.md).

| Platform | Attribute | Seen by |
| --- | --- | --- |
| Android Views | `android:id` → `resource-id` | Appium UiAutomator2, Espresso |
| Jetpack Compose | `Modifier.testTag` → `resource-id` (with `testTagsAsResourceId`) | Appium UiAutomator2, Compose test APIs |
| iOS UIKit / SwiftUI | `accessibilityIdentifier` | XCUITest, Appium XCUITest (`name`, `accessibility id`) |
| React Native | `testID` | Detox, Appium |
| Flutter | `Key` (widget tests), `Semantics(identifier:)` (Appium) | Flutter driver, Appium |
| Web | `data-testid` (configurable: `data-test`, `data-cy`) | Playwright `getByTestId`, Testing Library, Cypress |

## Android Views

- Set `android:id="@+id/<id>"` in the layout XML; the resource-id seen by Appium is `<package>:id/<id>`. Compare names without the package prefix.
- Views created in code: give them an id from `ids.xml` (`<item name="<id>" type="id"/>`) and `view.id = R.id.<id>`.
- Identifiers with states cannot change a static resource id. For a stateful view, expose the state through `isChecked` / `isSelected` and keep the base id; report the deviation from rule 4 to the QA.
- RecyclerView items share the same ids (rule 8). Never generate ids from the adapter position.

## Jetpack Compose

- `Modifier.testTag("<id>")` on the element itself, and `testId()` from the helper for stateful ids.
- **Root flag**: `testTag` is exposed as `resource-id` to UiAutomator / Appium only under `Modifier.semantics { testTagsAsResourceId = true }`. Set it once, high in the hierarchy (activity content root or app scaffold). Without it, tags exist for Compose tests but Appium sees nothing. `Dialog`, `ModalBottomSheet`, `Popup` and `DropdownMenu` open in a separate window that does not inherit the root semantics: set `Modifier.semantics { testTagsAsResourceId = true }` again on their content root. The API is still experimental: annotate the enclosing function with `@OptIn(ExperimentalComposeUiApi::class)` (import `androidx.compose.ui.ExperimentalComposeUiApi`), or the build fails.
  ```kotlin
  @OptIn(ExperimentalComposeUiApi::class)
  override fun onCreate(savedInstanceState: Bundle?) {
      super.onCreate(savedInstanceState)
      setContent { Box(Modifier.semantics { testTagsAsResourceId = true }) { FilesApp() } }
  }
  ```
- **Merged semantics**: some Material 3 components merge or clear the semantics of their children (`NavigationBarItem`, some `ListItem` and button contents). Put the tag on the component's own `modifier` parameter, and ask the QA to confirm in Appium Inspector. Report it as INFERRED until checked on a device.
- `Modifier` order: the `testTag` must be on the node that receives clicks for interactive elements. When a component takes a `modifier` parameter, chain the tag inside the component (`modifier.testTag(...)`) so the caller cannot drop it.
- `LazyColumn` / `LazyRow` items: same id for every item, set in the item composable; never `"cell_$index"`.
- Never put an id in `contentDescription` / `semantics { contentDescription = … }`: TalkBack reads it aloud.
- Values (rule 5): standard `Slider` / `LinearProgressIndicator` expose range info. A custom component sets `semantics { stateDescription = …; progressBarRangeInfo = … }`. Check with the QA which attribute Appium returns.

## iOS (UIKit and SwiftUI)

- UIKit: `view.accessibilityIdentifier = "<id>"`. SwiftUI: `.accessibilityIdentifier("<id>")` on the element.
- **Never `accessibilityLabel`**: VoiceOver reads it. Appium's `name` attribute holds the identifier if set, otherwise the label, so a missing identifier silently falls back to translated text.
- SwiftUI containers: an `.accessibilityIdentifier` set on a container (`VStack`, `HStack`, `List` row…) propagates to its children and overrides their own identifiers. On a container, always add `.accessibilityElement(children: .contain)` **before** `.accessibilityIdentifier`, so the container gets its id and the children keep theirs. Report it INFERRED until checked in Appium Inspector or the Xcode accessibility inspector.
- No native checkbox or radio on iOS: custom controls also need `.accessibilityAddTraits(.isSelected)` when checked, and `.isButton` when tappable.
- Values: `UISlider` exposes `value` (a percentage string). Custom controls set `accessibilityValue`.
- Builds need macOS + Xcode. On another OS, tag all findings STATIC and say the build was not run.

## React Native

- `testID="<id>"` on core components (`View`, `Pressable`, `Text`, `TextInput`). It maps to the accessibility identifier on iOS and to the resource-id on Android in current versions; on older versions or with some wrappers it may surface as a view tag. Check one element in Appium Inspector on each platform.
- Custom components must forward `testID` to a core component.
- Never use `accessibilityLabel` as an identifier.

## Flutter

- Widget tests: `Key('<id>')` (`ValueKey`) on the widget.
- Appium / platform accessibility: `Semantics(identifier: '<id>', child: …)` (Flutter 3.19+). Older versions have no identifier: report it.
- Lists: keys must be unique among siblings, so repeated items cannot share a `Key`. Put the shared test id in `Semantics(identifier:)` and keep `ValueKey(item.id)` for Flutter's own diffing only, never as the test id.

## Web

- `data-testid="<id>"` (attribute name from config) on the element itself.
- **Design systems** (MUI, Ant Design, Vuetify, Chakra, in-house): props passed to a component often land on the wrapper `div`. Forward the attribute to the real element: `inputProps` (MUI v5) / `slotProps.htmlInput` (MUI v6+; `slotProps.input` targets the input wrapper, not the `<input>`), `inputProps` in many in-house kits, or the component's documented test-id prop. Verify in the rendered DOM.
- Custom components must spread or forward the attribute.
- `strategy: role_first` in config: add `data-testid` only where `getByRole(role, { name })` is not stable (icons without text, repeated items, layout containers). Default `testid_everywhere` sets it on everything in the inventory.
- **Virtualized lists and data grids**: rows outside the viewport are not in the DOM; ids still follow rule 8 (no row index).
- **Production builds**: check that no build plugin strips `data-testid` (e.g. `babel-plugin-react-remove-properties`) if tests run against production.
- Never use `aria-label` as an identifier: screen readers read it.
- Values: native inputs expose `value`; custom sliders set `aria-valuenow`, `aria-valuemin`, `aria-valuemax`.

## Verification commands

| Platform | Command | Tag |
| --- | --- | --- |
| Android | `./gradlew :app:compileDebugKotlin` (or `assembleDebug`) | EXECUTED |
| iOS | `xcodebuild -scheme <scheme> -destination 'generic/platform=iOS Simulator' build` | EXECUTED (macOS only) |
| Web / React Native | `npm run build` or `npx tsc --noEmit` | EXECUTED |
| Flutter | `flutter analyze` | EXECUTED |
| Any | search of the changed files for the forbidden patterns of SKILL.md step 7 | STATIC |
