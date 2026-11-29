# Accessibility rules

Prefix `A11Y-`. Sources: WCAG 2.2 (https://www.w3.org/TR/WCAG22/), Android Compose accessibility pages, Compose Multiplatform accessibility pages, the Android Material 3 theming page.
WCAG sizes are in CSS pixels; in Compose treat 1 CSS px as 1 dp.

## Contrast

### A11Y-01: Give text a contrast ratio of at least 4.5:1 against its background.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (contrast.py)
- Source: https://www.w3.org/TR/WCAG22/, "The visual presentation of text and images of text has a contrast ratio of at least 4.5:1."

Applies to every `Text`, including disabled-looking secondary text that still carries information. Measure the rendered colors, including alpha.

### A11Y-02: Give large text a contrast ratio of at least 3:1; large text is 18pt, or 14pt bold, and up.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://www.w3.org/TR/WCAG22/, "with at least 18 point or 14 point bold"

In Compose, 18pt is 24sp and 14pt bold is about 18.7sp bold (1pt = 1.333 CSS px). Anything smaller is normal text and needs A11Y-01.

### A11Y-03: Give icons, control boundaries and other meaningful graphics a contrast ratio of at least 3:1 against adjacent colors.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (contrast.py)
- Source: https://www.w3.org/TR/WCAG22/, "a contrast ratio of at least 3:1 against adjacent color(s)"

Covers text-field outlines, checkbox and switch tracks, slider tracks, focus indicators, icons that carry meaning. Does not apply to decorative graphics or to disabled components.

### A11Y-04: Pair each container color role with its matching on-color role.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (contrast.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Use on-primary on top of primary, and on-primary-container on top of primary-container"

Flag `containerColor = X` with `contentColor = onY` where X and Y are different roles (the page's bad example is `tertiaryContainer` with `primaryContainer`). Prefer `contentColorFor(...)`.

### A11Y-05: Do not hard-code `Color(0x...)` for text or icon tint in screens; take colors from `MaterialTheme.colorScheme`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "All Material components and dynamic theming already use the above color roles from a set of tonal palettes, selected to meet accessibility requirements."

Literal colors bypass the tonal palettes and dark theme. Allowed in the theme definition itself.

### A11Y-06: Check contrast in both light and dark themes.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (contrast.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "To support light and dark themes, use `isSystemInDarkTheme()`."

A color that passes in one theme can fail in the other, especially custom emphasis colors and alpha overlays.

### A11Y-07: Do not convey information by color alone; add text, an icon, a shape or a state description.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://www.w3.org/TR/WCAG22/, "Color is not used as the only visual means of conveying information."

Errors, selected state, status dots and chart series need a second cue. For errors also set `semantics { error("...") }` (A11Y-17).

## Touch and pointer targets

### A11Y-08: Make every touch target at least 48dp by 48dp.

- Scope: `android`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "set the minimum size to 48dp"

Flag `.clickable`, `.toggleable`, `.selectable` on a node with `.size(<48.dp)` and no `minimumInteractiveComponentSize()`.

### A11Y-09: Keep a small visual element and still reserve 48dp with `Modifier.minimumInteractiveComponentSize()`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "It reserves at least 48 dp of layout space in each dimension and centers the element in that space"

Put it before any size modifier: "a size modifier before it limits the space that it can reserve."

### A11Y-10: Do not set a custom `LocalMinimumInteractiveComponentSize` below 48.dp on touch UIs.

- Scope: `android`; window: `any`
- Level: `should`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "Material components such as `Checkbox` use this modifier internally."

Providing a smaller value shrinks every Material component below the guideline. Allowed on desktop (see A11Y-11).

### A11Y-11: Make pointer targets at least 24dp by 24dp on desktop, unless an exception applies; 48dp stays the target for touch.

- Scope: `desktop`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://www.w3.org/TR/WCAG22/, "The size of the target for pointer inputs is at least 24 by 24 CSS pixels, except when:"

Exceptions: spacing (a 24px circle around the undersized target does not touch another target), an equivalent control, inline text links, user-agent controls, essential presentation. Prefer 32dp or more so a dense layout stays usable.

### A11Y-12: Do not place two clickable areas so close that their touch areas overlap.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "To prevent possible overlap between touch areas of different composables, always use a large enough minimum size for the composable."

## Labels and semantics

### A11Y-13: Give every `Icon` and `Image` a localized `contentDescription`, or `null` when it is purely decorative.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "The `contentDescription` parameter describes a graphic element. Use a localized string, as it is visible to the user."

Use `stringResource(...)` (or `Res.string` in Compose Multiplatform), not a literal. Flag a missing argument; `contentDescription = null` is valid only with A11Y-14.

### A11Y-14: Set `contentDescription = null` on decorative graphics and on icons next to a text label that already says the same thing.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "When you set the `contentDescription` parameter to `null`, you indicate to the Android framework that this element does not have associated actions or state."

Do not repeat the label: a `Button` with `Icon` plus `Text("Like")` takes `contentDescription = null` on the icon.

### A11Y-15: Do not add a `contentDescription` to the clickable or toggleable parent when its children already describe it; put the action label in `onClickLabel`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "`clickable` and `toggleable` merge their children's semantics by default, so that the component is treated as one logical entity."

Use `clickable(onClickLabel = "Open this article")` so the screen reader says "Double tap to open this article" rather than "activate".

### A11Y-16: Use the Material or Foundation interaction modifiers (`clickable`, `toggleable`, `selectable`, `triStateToggleable`) with a `role`, instead of `pointerInput` tap detectors.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/api-defaults, "make heavy use of Foundation modifiers, as these include built-in accessibility considerations"

Flag `detectTapGestures` or `pointerInput` used as the only click handler with no `semantics { onClick(...) }`. Pass `role = Role.Button`, `Role.Checkbox`, `Role.Switch`, `Role.RadioButton`, `Role.Tab` where it applies.

### A11Y-17: Mark errors, state and dynamic changes with semantics: `error(...)`, `stateDescription`, `liveRegion`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/semantics, "Alert-like components can be marked with the `liveRegion` semantics property."

Use `LiveRegionMode.Polite` for most alerts; `Assertive` only for time-sensitive content; never on frequently updating content such as a countdown or a player position.

### A11Y-18: Mark section titles with `Modifier.semantics { heading() }`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/semantics, "indicate that your component is a `heading` by defining its semantics property"

Flag a `Text` styled `headlineX` or `titleX` that serves as a section title with no `heading()`.

### A11Y-19: Merge a logical group into one node with `Modifier.semantics(mergeDescendants = true) {}`; do not leave every child focusable alone.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/merging-clearing, "accessibility services treat the component as one entity, and all semantics properties of the descendants are merged"

Typical: avatar plus name plus subtitle in a list row. A parent cannot merge children that have their own `clickable`.

### A11Y-20: Use `clearAndSetSemantics` sparingly, and only with replacement semantics; use `hideFromAccessibility()` for purely decorative or redundant nodes.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/merging-clearing, "Because services receive no information when this API is set, it's better to use it sparingly."

An empty `clearAndSetSemantics {}` on interactive content hides it from screen readers, from testing and from automation.

### A11Y-21: Give every custom low-level composable (Canvas, `Layout`) its own semantics.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/semantics, "when you're adding custom low-level composables, you have to manually provide its semantics"

Set `role`, `contentDescription`/`text`, `stateDescription`, and `progressBarRangeInfo` for custom sliders and progress bars.

### A11Y-22: Offer a custom accessibility action as an alternative to swipe and drag gestures.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/semantics, "Custom actions can be used for more complex touchscreen gestures, like swipe to dismiss or drag and drop"

Use `semantics { customActions = listOf(CustomAccessibilityAction(label) { ...; true }) }`.

## Focus and keyboard

### A11Y-23: Make every interactive element reachable and operable with the keyboard (Tab, Shift+Tab, arrows, Enter, Space).

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://www.w3.org/TR/WCAG22/, "All functionality of the content is operable through a keyboard interface."

Desktop and tablets with a keyboard depend on this. Do not handle activation only through `pointerInput` (A11Y-16).

### A11Y-24: Do not combine `focusable()` and `clickable` on the same element.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/touch-input/focus/focus-target, "Don't use the `focusable` modifier and the `clickable` modifier at the same time. It leads to incorrect behavior because it creates two independent focus targets."

`clickable` is already a focus target. Use `focusable()` alone only for non-clickable targets.

### A11Y-25: Keep a visible focus indicator on every focus target; do not remove the default indication.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://www.w3.org/TR/WCAG22/, "Any keyboard operable user interface has a mode of operation where the keyboard focus indicator is visible."

Flag `indication = null` on a `clickable` without a replacement `.indication(interactionSource, ripple())` or a custom focus indication. The indicator itself needs 3:1 (A11Y-03).

### A11Y-26: Keep focus order matching the reading order; fix it with `focusProperties`/`FocusRequester`, and screen-reader order with `isTraversalGroup`/`traversalIndex`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://www.w3.org/TR/WCAG22/, "focusable components receive focus in an order that preserves meaning and operability."

Default is appearance order. `traversalIndex` has effect only on a focusable node or a node under `isTraversalGroup = true`.

### A11Y-27: Place initial focus on the element the user most likely uses, and restore focus after a dialog closes.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/touch-input/focus, "Logical initial focus: Place the initial focus on the element users are most likely to interact with when entering a screen."

Request focus from `LaunchedEffect(Unit)`.

### A11Y-28: Do not trap focus in multiline text fields; handle Tab through `onPreviewKeyEvent` + `moveFocus` only when the design needs it.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/touch-input/focus/focus-in-text-fields, "Pressing the Tab key inserts a tab character (`\t`) into the text buffer instead of moving focus."

Shift+Tab always moves focus backward. Single-line fields already let Tab advance.

## Text scaling

### A11Y-29: Size text in `sp`, never `dp` or `px`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/accessibility/scalable-content, "Only affects text elements. The overall layout and non-text components stay the same size."

The font scale applies to `sp` only (derived from the page: font scaling changes text). Flag `fontSize = <n>.dp`, `.toDp()` on text size, and `fontSize` in `px`. Prefer `MaterialTheme.typography` styles (sp-based).

### A11Y-30: Do not fix the height of a container that holds text; use `heightIn(min = ...)`, wrap content, and allow wrapping.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/scalable-content, "Check that your app's layouts adapt correctly without breaking, overlapping, or hiding content."

Flag `.height(<n>.dp)` or `.size(...)` on a parent of `Text`, and `maxLines = 1` without `overflow` on essential content. WCAG 1.4.4 requires text to resize "up to 200 percent" (https://www.w3.org/TR/WCAG22/).

### A11Y-31: Do not override `LocalDensity` to pin `fontScale = 1f`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/accessibility/scalable-content, "Test your UI against both in-app scaling and system-wide font or display settings."

Flag `Density(density, fontScale = 1f)` that ignores the user's value. Scaling the factor up is fine (as in the page's own examples).

### A11Y-32: Test layouts at the largest font scale and with long strings.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/accessibility/scalable-content, "Build for all scales: Test your UI against both in-app scaling and system-wide font or display settings."

## Desktop assistive technology

### A11Y-33: Provide semantics on desktop, and know the platform support: macOS full, Windows through Java Access Bridge, Linux not supported.

- Scope: `desktop`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/compose-desktop-accessibility.html, "Windows: Supported via Java Access Bridge" and "Linux: Not supported"

Because Linux has no screen reader support, keyboard operability (A11Y-23) and visible focus (A11Y-25) carry more weight there. Windows packages need `modules("jdk.accessibility")`.
