# Component rules

Rules for Material 3 components in Compose Multiplatform (Android and desktop). Format: `FORMAT.md`.
Source shorthands used in the URLs below are full URLs; "KDoc" pages are the Compose Material 3 API reference (`.md.txt` form), "MDC" pages are the material-components-android docs, which restate the M3 guidance.
Numeric values marked "(source: Menu.kt)" etc. come from the androidx Material3 Kotlin source, not from the m3.material.io spec (which renders empty without JavaScript).

## Menus

### MENU-01: Use `DropdownMenu` for a list of choices opened from a button, icon or other control, and anchor it to that control.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/DropdownMenu.composable.md.txt, "Menus display a list of choices on a temporary surface. They appear when users interact with a button, action, or other control."

Put `DropdownMenu` in the same `Box` as its trigger, with `expanded` and `onDismissRequest`.

### MENU-02: Use `ExposedDropdownMenuBox` with `ExposedDropdownMenu` when the menu belongs to a text field (select, combo box, autocomplete), not `DropdownMenu`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ExposedDropdownMenuBox.composable.md.txt, "display the currently selected item in a text field to which the menu is anchored"

Pass `Modifier.menuAnchor(...)` to the text field. A read-only field is a select; an editable field may implement autocomplete.

### MENU-03: Prefer a menu over a set of radio buttons when space is tight; do not use a menu for one or two always-visible choices.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Menu.md, "They are less prominent and take up less space than selection controls, such as a set of radio buttons."

### MENU-04: Build menu content from `DropdownMenuItem`; do not use a `LazyColumn` or other scrollable as the menu root.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (platform.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/DropdownMenu.composable.md.txt, "the `)` is placed inside a scrollable `)`, so using a `)` as the root layout inside `)` is unsupported."

The menu scrolls by itself when items exceed the available height ("`DropdownMenu` is scrollable by default", developer.android.com/develop/ui/compose/components/menu).

### MENU-05: Separate groups of related menu items with `HorizontalDivider`, or use `DropdownMenuGroup` (M3 Expressive) for segmented menus.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/menu, "Segmented menus group related actions into distinct visual sections separated by gaps or dividers."

Use `DropdownMenuPopup`, `DropdownMenuGroup`, `CheckableDropdownMenuItem` for the Expressive variant.

### MENU-06: Keep menu item height at 48.dp on touch and size menus between 112.dp and 280.dp wide; do not override with fixed widths outside that range.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/Menu.kt, "DropdownMenuItemDefaultMinWidth get() = 112.dp" and "DropdownMenuItemDefaultMaxWidth get() = 280.dp"

Source constants: `MenuListItemContainerHeight = 48.dp`, `DropdownMenuVerticalPadding = 8.dp`, `MenuHorizontalMargin = 8.dp`.

### MENU-07: On desktop and other precise-pointer input, let the library apply its denser pointer sizing; do not hard-code touch-size menu item dimensions.

- Scope: `desktop`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/Menu.kt, "if (shouldUsePrecisionPointerComponentSizing.value) 12.dp else 8.dp"

Menu icon-to-text padding and dialog/button paddings branch on `shouldUsePrecisionPointerComponentSizing`; custom `Modifier.height(48.dp)` on items defeats it.

### MENU-08: Give an overflow ("more") icon button that opens a menu a content description and a tooltip.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (platform.py)
- Source: https://developer.android.com/develop/ui/compose/components/menu, "Icon button should have a tooltip associated with it for a11y."

## Dialogs

### DIALOG-01: Use a dialog sparingly, only for alerts, quick selection or confirmation that must interrupt the user.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Dialog.md, "Dialogs are purposefully interruptive, so they should be used sparingly."

Prefer a snackbar (SNACK-) for non-blocking feedback.

### DIALOG-02: Use `AlertDialog` for confirm/dismiss dialogs; use `BasicAlertDialog` or `Dialog` only for custom content.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/dialog, "If you only need to display a two-button dialog as in this example, you should use `AlertDialog` and its more convenient API."

### DIALOG-03: Put actions in `confirmButton` and `dismissButton` as `TextButton`s; the dialog has one confirm and at most one dismiss slot.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/AlertDialog.composable.md.txt, "The dialog will position its buttons, typically `TextButton`s, based on the available space."

I did not find an explicit M3 maximum button count on a page I could read; the API exposes exactly two slots.

### DIALOG-04: Make the confirm button name the action ("Delete", "Save"), not a generic label.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/AlertDialog.composable.md.txt, "button which is meant to confirm a proposed action, thus resolving what triggered the dialog."

### DIALOG-05: Provide a title that states the purpose, or omit it only when the text alone is sufficient.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/AlertDialog.composable.md.txt, "title which should specify the purpose of the dialog. The title is not mandatory, because there may be sufficient information inside the `text`."

### DIALOG-06: Keep dialog width within 280.dp to 560.dp; do not set a wider fixed width on desktop.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/AlertDialog.kt, "DialogMinWidth get() = 280.dp" and "DialogMaxWidth get() = 560.dp"

KDoc: "By default, the displayed dialog has the minimum height and width that the Material Design spec defines."

### DIALOG-07: Handle `onDismissRequest` (outside click, Back, Escape) by closing the dialog; it is not called when the dismiss button is clicked.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/AlertDialog.composable.md.txt, "called when the user tries to dismiss the Dialog by clicking outside or pressing the back button. This is not called when the dismiss button is clicked."

### DIALOG-08: For a custom `Dialog`, supply the container yourself with the dialog shape and surface color.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/dialog, "Unlike the example of `AlertDialog` in the preceding section, you need to manually specify the size and shape of `Dialog`."

Use `MaterialTheme.shapes.extraLarge` and `surfaceContainerHigh`, actions end-aligned 8.dp apart (same page).

## Sheets

### SHEET-01: Use `ModalBottomSheet` as a mobile alternative to inline menus or simple dialogs, for long action lists or items with descriptions and icons.

- Scope: `android`; window: `compact`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ModalBottomSheet.composable.md.txt, "Modal bottom sheets are used as an alternative to inline menus or simple dialogs on mobile"

On desktop and wide windows prefer `DropdownMenu`, a dialog or a side sheet (SHEET-04).

### SHEET-02: Use `BottomSheetScaffold` (standard sheet) when the sheet content must stay usable beside the main content.

- Scope: `android`; window: `compact`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/BottomSheetScaffold.composable.md.txt, "Standard bottom sheets co-exist with the screen's main UI region and allow for simultaneously viewing and interacting with both regions."

### SHEET-03: Remove `ModalBottomSheet` from composition after `sheetState.hide()` completes, and drive visibility from state.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/bottom-sheets, "Make sure to remove the `ModalBottomSheet` from composition upon hiding the bottom sheet."

### SHEET-04: Use a side sheet (not a bottom sheet) for secondary content on wide windows; standard side sheets sit beside the main region, modal ones over a scrim.

- Scope: `all`; window: `medium`, `expanded`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/SideSheet.md, "Standard side sheets co-exist with the screen's main UI region and allow for simultaneously viewing and interacting with both regions."

Compose Material3 has no stock side-sheet composable in the pages I read; build it with `Row`/`Scaffold` for standard, or a `Dialog`/`Popup` with a scrim for modal.

### SHEET-05: Cap bottom sheet width on large windows (default `sheetMaxWidth`, 640.dp in MDC); do not stretch it edge to edge on desktop.

- Scope: `all`; window: `medium`, `expanded`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/BottomSheet.md, "**Max width**  | `android:maxWidth` ... | `640dp`"

KDoc `sheetMaxWidth`: "Pass in `Dp.Unspecified` for a sheet that spans the entire screen width."

## Floating action buttons

### FAB-01: Use a FAB only for the single primary or most common action of a screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/FloatingActionButton.md, "A FAB performs the primary or the most common action on a screen."

Consequence: at most one FAB per screen. KDoc: "The FAB represents the most important action on a screen."

### FAB-02: Pass the FAB through `Scaffold(floatingActionButton = ...)` so it is placed and insets are handled; do not hand-position it.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://developer.android.com/develop/ui/compose/components/snackbar, "floatingActionButton = { ExtendedFloatingActionButton("

FAB is "typically found anchored to the bottom right of the screen" (https://developer.android.com/develop/ui/compose/components/fab).

### FAB-03: Use `ExtendedFloatingActionButton` when the action needs a text label; use `FloatingActionButton` when an icon alone is unambiguous.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/FloatingActionButton.composable.md.txt, "FAB typically contains an icon, for a FAB with text and an icon, see `ExtendedFloatingActionButton`."

### FAB-04: Collapse an extended FAB to its icon when the main content scrolls, using `expanded`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ExtendedFloatingActionButton.composable.md.txt, "In a collapsed state, the FAB will show only the `icon`."

### FAB-05: Prefer the medium FAB in compact and medium windows; use small and large sizes deliberately.

- Scope: `all`; window: `compact`, `medium`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/components/fab, "The medium FAB is recommended for most situations, and works best in compact and medium windows."

`MediumFloatingActionButton`; other sizes: `SmallFloatingActionButton`, `LargeFloatingActionButton`.

### FAB-06: Give an icon-only FAB a content description (and a tooltip on hover/long-press).

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (platform.py)
- Source: https://developer.android.com/develop/ui/compose/components/fab, `Icon(painter = rememberVectorPainter(AppIcons.Add), "Floating action button.")`

FAB KDoc samples wrap the FAB in `TooltipBox`.

## App bars

### BAR-01: Use `TopAppBar` (small) for the default top bar; use `CenterAlignedTopAppBar`, `MediumTopAppBar` or `LargeTopAppBar` only when a bigger or centered title fits the screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/MediumTopAppBar.composable.md.txt, "In its default expanded state, the title is displayed in a second row under the navigation and actions."

Medium and large bars collapse to the small height on scroll; pair them with `TopAppBarDefaults.exitUntilCollapsedScrollBehavior()`.

### BAR-02: Hold only a title, a navigation icon and actions in a top app bar; use a `Scaffold` `topBar` slot.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/CenterAlignedTopAppBar.composable.md.txt, "This CenterAlignedTopAppBar has slots for a title, navigation icon, and actions."

### BAR-03: Show contextual actions for selected items in an app bar that replaces the regular one while selection is active.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/TopAppBar.md, "Contextual action bars provide actions for selected items."

### BAR-04: Do not build a new bottom app bar for desktop or large windows; prefer the docked toolbar / `FlexibleBottomAppBar` where a bottom bar is needed.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/BottomAppBar.md, "The bottom app bar is being deprecated and should be replaced with the docked toolbar"

### BAR-05: Put at most four actions, including the FAB, in a bottom app bar.

- Scope: `android`; window: `compact`
- Level: `must`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/BottomAppBar.md, "Bottom app bars provide access to up to four actions, including the floating action button (FAB)."

## Buttons

### BUTTON-01: Choose button emphasis by importance: higher emphasis for more important actions.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/TextButton.composable.md.txt, "Choose the best button for an action based on the amount of emphasis it needs. The more important an action is, the higher emphasis its button should be."

### BUTTON-02: Use `Button` (filled) for the important final action of a flow, and keep one such button per group of actions.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Button.composable.md.txt, "should be used for important, final actions that complete a flow, like \"Save\", \"Join now\", or \"Confirm\"."

### BUTTON-03: Pair an `OutlinedButton` with a `Button` for an alternative, secondary action.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/OutlinedButton.composable.md.txt, "Outlined buttons pair well with `Button`s to indicate an alternative, secondary action."

### BUTTON-04: Use `TextButton` for the lowest-priority actions, in dialogs and cards.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/TextButton.composable.md.txt, "Text buttons are typically used for less-pronounced actions, including those located in dialogs and cards."

### BUTTON-05: Use `FilledTonalButton` for a medium-emphasis action such as "Next"; use `ElevatedButton` only when it must stand off a patterned container.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ElevatedButton.composable.md.txt, "To prevent shadow creep, only use them when absolutely necessary"

### BUTTON-06: Use `IconButton` for compact supplementary actions in toolbars or image lists, and give it a content description.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/IconButton.composable.md.txt, "They're used when a compact button is required, such as in a toolbar or image list."

### BUTTON-07: Do not put a high-emphasis button above the FAB in visual weight on the same screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Button.composable.md.txt, "Filled buttons have the most visual impact after the `FloatingActionButton`"

## Chips

### CHIP-01: Choose the chip by role: `AssistChip` for contextual smart actions, `FilterChip` for toggled filters, `InputChip` for user-entered items, `SuggestionChip` for generated suggestions.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/AssistChip.composable.md.txt, "Assist chips represent smart or automated actions that can span multiple apps"

### CHIP-02: Use `FilterChip` (with selected state) instead of toggle buttons or checkboxes when filtering content with tags or words.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/FilterChip.composable.md.txt, "Filter chips use tags or descriptive words to filter content. They can be a good alternative to toggle buttons or checkboxes."

Give a selected filter chip a leading checkmark icon: "A selection state `leadingIcon` can be provided (e.g. a checkmark)".

### CHIP-03: Use `InputChip` for discrete user-entered items (contacts, tags) with a trailing remove icon.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/InputChip.composable.md.txt, "Input chips represent discrete pieces of information entered by a user."

### CHIP-04: Keep chip container height at 32.dp with a 48.dp minimum touch target; on desktop the visual may stay 32.dp.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Chip.md, "**Min height** ... `32dp`" and "**Min touch target** ... `48dp`"

### CHIP-05: Do not use chips for primary actions or navigation; they are compact elements for input, attributes or actions.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Chip.md, "Chips are compact elements that represent an input, attribute, or action."

## Tooltips

### TIP-01: Wrap an icon-only control in `TooltipBox` with a `PlainTooltip` to name it.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/TooltipBox.composable.md.txt, "Tooltips provide a descriptive message for an anchor."

Use `rememberTooltipState()` and `TooltipDefaults.rememberTooltipPositionProvider(TooltipAnchorPosition.Above)`.

### TIP-02: Keep `enableUserInput = true` so the tooltip opens on long press (touch), mouse hover and keyboard focus.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (platform.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/TooltipBox.composable.md.txt, "will handle long press and, mouse hover, and keyboard focus to trigger the tooltip"

Touch: long-press; desktop: hover and focus. Do not add a separate hover handler.

### TIP-03: Use `PlainTooltip` for a short label; use `RichTooltip` (title, text, action) only when more explanation or an action is needed.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/RichTooltip.composable.md.txt, "Rich text tooltip that allows the user to pass in a title, text, and action."

### TIP-04: Keep plain tooltips within 200.dp width and rich tooltips within 320.dp.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/Tooltip.kt, "plainTooltipMaxWidth: Dp = 200.dp" and "richTooltipMaxWidth: Dp = 320.dp"

## Lists

### LIST-01: Use `ListItem` for list rows and pick one-, two- or three-line templates consistently across a list.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ListItem.composable.md.txt, "One-line list items have a singular line of headline content. Two-line list items additionally have either supporting or overline content."

### LIST-02: Keep list items short, ordered logically and consistent in icon, text and action placement.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/List.md, "Order list items in logical ways (like alphabetical or numerical)" and "Show icons, text, and actions in a consistent format"

### LIST-03: Use the interactive `ListItem` overloads (click, selectable) for clickable rows rather than wrapping a non-interactive `ListItem` in a custom clickable.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/ListItem.composable.md.txt, "This overload of `ListItem` does not handle any interaction events. See other overloads for handling general click actions, single-selection, or multi-selection interactions."

## Snackbars

### SNACK-01: Show transient feedback through `SnackbarHostState.showSnackbar` in a `SnackbarHost`; do not block the user.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Snackbar.composable.md.txt, "They shouldn't interrupt the user experience, and they don't require user input to disappear."

### SNACK-02: Show one snackbar at a time and queue the rest.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Snackbar.md, "Only one snackbar will be shown at a time."

`SnackbarHostState` queues `showSnackbar` calls.

### SNACK-03: Offer at most one action, for undo or retry.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Snackbar.md, "Snackbars can also offer the ability to perform an action, such as undoing an action that was just taken, or retrying an action that had failed."

`showSnackbar(actionLabel = ...)` takes a single `actionLabel`; handle `SnackbarResult.ActionPerformed`.

### SNACK-04: Do not let a snackbar with an action time out on its own; use `SnackbarDuration.Indefinite` and add a dismiss action.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Snackbar.composable.md.txt, "Snackbars with an action should not timeout or self-dismiss until the user performs another action."

KDoc: with `Indefinite` "it's recommended to display an additional close affordance action" (`withDismissAction = true`). Desktop keyboard focus movement is not an action.

### SNACK-05: Keep the message short and cap the container at 600.dp wide.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/androidx/androidx/blob/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/Snackbar.kt, "ContainerMaxWidth get() = 600.dp"

KDoc: "Snackbars provide brief messages about app processes at the bottom of the screen."

### SEARCH-01: Use `SearchBar` with `ExpandedFullScreenSearchBar` on compact windows, and `DockedSearchBar` / `ExpandedDockedSearchBar` on large windows and desktop.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/SearchBar.composable.md.txt, "If this expansion behavior is undesirable, for example on large tablet screens, `DockedSearchBar` can be used instead."

### SEARCH-02: Pair a collapsed `SearchBar` with an expanded search view that shows suggestions or results.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/SearchBar.composable.md.txt, "It should be used in conjunction with an `ExpandedFullScreenSearchBar` or `ExpandedDockedSearchBar` to display search results when expanded."

### SEARCH-03: Keep the search bar persistent and prominent at the top of the screen; the search view is a full-screen modal opened from it or a search icon.

- Scope: `all`; window: `compact`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Search.md, "Search bar** is a persistent and prominent search field at the top of the screen and **search view** is a full-screen modal typically opened by selecting a search icon."

## Tabs

### TAB-01: Use `PrimaryTabRow` for the main content destinations under a top app bar.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (platform.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/PrimaryTabRow.composable.md.txt, "Primary tabs are placed at the top of the content pane under a top app bar. They display the main content destinations."

### TAB-02: Use `SecondaryTabRow` inside a content area to separate related content one level down, not for top-level destinations.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/SecondaryTabRow.composable.md.txt, "Secondary tabs are used within a content area to further separate related content and establish hierarchy."

### TAB-03: Use fixed tabs (`PrimaryTabRow`/`SecondaryTabRow`) for a small related set; use scrollable tab rows only when tabs do not fit.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/PrimaryTabRow.composable.md.txt, "Fixed tabs display all tabs in a set simultaneously. They are best for switching between related content quickly"

### TAB-04: Keep tab height at 48.dp for text-only tabs and 72.dp for tabs with both text and icon.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/components/Tabs.md, "**Height** ... `48dp` (inline text) or `72dp` (non-inline text and icon)"

Compose source: `LargeTabHeight get() = 72.dp`.

### TAB-05: Allow switching by swipe on touch; on desktop keep tabs clickable and keyboard reachable.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/SecondaryTabRow.composable.md.txt, "To navigate between fixed tabs, tap an individual tab, or swipe left or right in the content area."
