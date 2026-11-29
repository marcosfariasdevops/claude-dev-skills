# Adaptive layout and navigation

Sources used (all read): the developer.android.com pages for window size classes, adaptive navigation, list-detail, canonical layouts, the adaptive overview, layout and navigation patterns, the Adaptive Material codelab, app bars, navigation bar and navigation rail. The m3.material.io pages returned no body text to the fetcher, so no rule cites them.

## Window size classes

### LAYOUT-01: Take breakpoints from `WindowSizeClass`, never from hand-written dp widths.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Use window size classes to make high‑level application layout decisions"

Flag comparisons of `maxWidth`, `LocalConfiguration.screenWidthDp` or `LocalWindowInfo` sizes against literals such as `600.dp`, `840.dp`, `1200.dp`. Use `windowSizeClass.isWidthAtLeastBreakpoint(WindowSizeClass.WIDTH_DP_MEDIUM_LOWER_BOUND)` (and `_EXPANDED_`, `_LARGE_`, `_EXTRA_LARGE_` bounds) or `isHeightAtLeastBreakpoint(...)`.

### LAYOUT-02: Compute the size class with `currentWindowAdaptiveInfo().windowSizeClass`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Compute the current WindowSizeClass using the currentWindowAdaptiveInfo() top‑level function"

### LAYOUT-03: Know the width breakpoints and use only the named bounds.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Compact width | width < 600dp", "Medium width | 600dp ≤ width < 840dp", "Expanded width | 840dp ≤ width < 1200dp"

Reference only. Large is 1200dp to under 1600dp, extra-large is 1600dp and up.

### LAYOUT-04: Know the height breakpoints; treat compact height as "no two panes".

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Compact height | height < 480dp", "two pane layouts are not practical"

Reference: medium height is 480dp to under 900dp, expanded height is 900dp and up. Width alone is enough for most apps; check height for landscape phones.

### LAYOUT-05: Pass `supportLargeAndXLargeWidth = true` when the UI differs at large or extra-large width.

- Scope: `desktop`; window: `large`, `extra-large`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "To support large and extra-large breakpoints, add the supportLargeAndXLargeWidth parameter set to true"

Without it the class tops out at expanded. Desktop windows are routinely wider than 1200dp.

### LAYOUT-06: Do not branch on device type (`isTablet`, `isDesktop`) for layout.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Window size classes are not intended for isTablet‑type logic."

Decide from the window, not the platform: the window resizes at runtime on desktop and in multi-window.

### LAYOUT-07: Recompute layout when the size class changes; pass it down as state, do not cache it.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "The window size class can change throughout the lifetime of your app."

Read it once near the root and pass it (or booleans derived from it) down: "passing window size classes down as state to nested composables".

### LAYOUT-08: Replace layout components per size class instead of stretching one layout.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive, "Instead of just stretching or shrinking UI elements in response to different window sizes, adaptive apps replace layout components and show or hide content."

### LAYOUT-09: Show one pane at compact and medium width, several panes at expanded width.

- Scope: `all`; window: `compact`, `medium`, `expanded`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive, "On compact and medium window size classes, apps display a single pane"

## Canonical layouts and panes

### LAYOUT-10: Build list-detail with `ListDetailPaneScaffold` or `NavigableListDetailPaneScaffold`, not a hand-rolled Row or width check.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "ListDetailPaneScaffold is a high-level composable that simplifies the implementation of list-detail layouts. It automatically handles pane logic based on window size classes"

Needs `androidx.compose.material3.adaptive:adaptive`, `adaptive-layout` and `adaptive-navigation`.

### LAYOUT-11: Prefer `NavigableListDetailPaneScaffold` for pane navigation and back handling.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/list-detail, "It wraps ListDetailPaneScaffold and adds built-in navigation and predictive back animations."

Create the state with `rememberListDetailPaneScaffoldNavigator<T>()` (T `Parcelable` or otherwise saveable) and move with `navigator.navigateTo(ListDetailPaneScaffoldRole.Detail, item)`. Wrap pane content in `AnimatedPane`.

### LAYOUT-12: List-detail shows list and detail together at expanded width and one at a time below it.

- Scope: `all`; window: `compact`, `medium`, `expanded`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "Medium- and compact-width displays show either the list or the detail, depending on user interaction with the app."

In the single-pane case back from the detail returns to the list. Keep the default `PopUntilScaffoldValueChange` back behavior unless there is a reason: "Default and recommended in most cases".

### LAYOUT-13: List-detail keeps the selection when the size class changes.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "the list and detail are shown together, and the list indicates that the item corresponding to the content in the detail pane is selected"

A list-only compact window that widens shows "a placeholder detail pane". Hoist the selected item so it survives the change.

### LAYOUT-14: Use supporting pane only when the second pane means nothing without the main content; otherwise use list-detail.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "Secondary pane content is meaningful only in relation to the primary content"

Implement with `SupportingPaneScaffold` or `NavigableSupportingPaneScaffold` and `rememberSupportingPaneScaffoldNavigator()`.

### LAYOUT-15: Size supporting pane layouts by class: compact stacks or uses a sheet, medium splits equally, expanded gives 70% / 30%.

- Scope: `all`; window: `compact`, `medium`, `expanded`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "For expanded width, give 70% of the space to the main content, 30% to the supporting content."

Compact: "place the supporting content below the main content or inside a bottom sheet". Medium: "split the display space equally".

### LAYOUT-16: Build feeds as a grid whose column count follows the available width.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts, "GridCells.Adaptive(minSize = 180.dp) creates a grid where each column is at least 180.dp wide."

Use `LazyVerticalGrid` with `GridCells.Adaptive(minSize = ...)` instead of a fixed `GridCells.Fixed(n)` chosen per device. Full-width headers use `maxLineSpan`. The 180.dp is the docs' example, not a mandated value.

### LAYOUT-17: Separate panes with spacers or a distinct container, not gutters or ad-hoc dividers.

- Scope: `all`; window: `medium`, `expanded`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/codelabs/adaptive-material-guidance, "Spacers are similar to gutters, but separate panes."

Panes are "a grouping within the body region". `ListDetailPaneScaffold` provides the spacing through `PaneScaffoldDirective`; avoid overriding it with hand-set paddings. The codelab does not give a spacer dp value, so none is checked here.

### LAYOUT-18: Use `ThreePaneScaffoldNavigator` state, not a separate `BackHandler`, for pane back navigation when using the scaffolds.

- Scope: `android`; window: `compact`, `medium`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/list-detail, "navigator.navigateBack(backNavigationBehavior = BackNavigationBehavior.PopUntilScaffoldValueChange)"

Opt in to predictive back with `android:enableOnBackInvokedCallback="true"` below API 36.

## Navigation components

### NAV-01: Pick the primary navigation component from the window size class; do not use one bottom bar at every size.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns, "Use the right layout for the window size class. Avoid using the same bottom navigation bar across sizes."

### NAV-02: Use `NavigationSuiteScaffold` for the top-level destinations.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation, "NavigationSuiteScaffold simplifies switching between navigation UIs by displaying the appropriate navigation UI composable based on WindowSizeClass."

Dependency: `androidx.compose.material3:material3-adaptive-navigation-suite`. Define the destinations once in `navigationSuiteItems`; they are "used across navigation bars, rails, and drawers".

### NAV-03: Use a navigation bar at compact size.

- Scope: `all`; window: `compact`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation, "Navigation bar if the width or height is compact or if the device is in tabletop posture"

### NAV-04: Use a navigation rail at medium and larger sizes.

- Scope: `all`; window: `medium`, `expanded`, `large`, `extra-large`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation, "Navigation rail for everything else"

Do not show a bottom `NavigationBar` on large screens: "Don't: Use a bottom navigation bar on large screen sizes." (layout-and-nav-patterns). At medium, "can use the nav rail or horizontal navigation items".

### NAV-05: Keep a navigation bar to three to five destinations of equal importance.

- Scope: `all`; window: `compact`
- Level: `must`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/components/navigation-bar, "Three to five destinations of equal importance"

Count the `NavigationBarItem` or `item(...)` calls in a destinations list. More than five belongs in a drawer or a modal wide rail.

### NAV-06: Keep a navigation rail to three to seven top-level destinations.

- Scope: `all`; window: `medium`, `expanded`, `large`, `extra-large`
- Level: `should`
- Check: `script` (adaptive.py)
- Source: https://developer.android.com/develop/ui/compose/components/navigation-rail, "Three to seven main destinations"

Beyond four with `WideNavigationRail`: "consider using a modal expanded navigation rail".

### NAV-07: Use an expanded or permanent drawer, or a `WideNavigationRail`, at expanded width only when the content is one large pane or there are many destinations; set it through `layoutType`.

- Scope: `all`; window: `expanded`, `large`, `extra-large`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation, "if your app shows a single large pane of content for a feed, the app could use a permanent navigation drawer for expanded windows"

Override with `NavigationSuiteScaffold(layoutType = ...)`, falling back to `NavigationSuiteScaffoldDefaults.calculateFromAdaptiveInfo(adaptiveInfo)`. `WideNavigationRail` and `ModalWideNavigationRail` (collapsed and expanded states) are the Material 3 Expressive rail; its menu button "must announce the expanded or collapsed state of the rail for accessibility" (navigation-rail page).

### NAV-08: Use `ModalNavigationDrawer` for the many-destination case at compact size, not a permanent drawer.

- Scope: `all`; window: `compact`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns, "The navigation bar and modal navigation drawer are used as primary navigation patterns"

Also: "Although the navigation drawer can hold more than five navigation destinations, the pattern isn't as ideal as the navigation bar."

### NAV-09: Put a FAB for the main action in the rail at larger sizes and pin it with `Scaffold`.

- Scope: `all`; window: `medium`, `expanded`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns, "Provide only one action at a time at this level."

The codelab lists "moving a FAB to the nav rail" as a repositioning example when the bar becomes a rail.

## Top app bars

### NAV-10: Choose the top app bar type by how much navigation and actions the screen has.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/app-bars, "Small: For screens that don't require a lot of navigation or actions."

Medium is "a moderate amount", large is "a lot". Prefer the flexible variants: "The medium flexible and large flexible app bars are recommended over the medium and large app bars."

### NAV-11: Pass app bars to `Scaffold` and wire `scrollBehavior` with `nestedScroll`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/app-bars, "App bars are generally passed to the Scaffold composable, which has specific parameters to receive them."

Pair `Modifier.nestedScroll(scrollBehavior.nestedScrollConnection)` on the `Scaffold` with `scrollBehavior = scrollBehavior`. Use `exitUntilCollapsedScrollBehavior` for medium and large bars, `pinnedScrollBehavior` for a fixed bar.

### NAV-12: Make the top app bar's presence a function of the size class, not of the platform.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes, "Decide whether to show the top app bar based on window size class."

The docs example hides it with `windowSizeClass.isHeightAtLeastBreakpoint(WindowSizeClass.HEIGHT_DP_MEDIUM_LOWER_BOUND)` false, that is at compact height.
