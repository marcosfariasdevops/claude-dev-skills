# Components: controls and containers

Prefixes `BUTTON-`, `CHECK-`, `RADIO-`, `SWITCHW-`, `DROP-`, `MENU-`, `OVERLAY-`, `SLIDER-`, `SPINB-`, `ENTRY-`, `LIST-`, `POPOVER-`. Sources: https://developer.gnome.org/hig/patterns/controls/ (buttons, checkboxes, drop-downs, menus, overlaid, radio-buttons, sliders, spin-buttons, switches, text-fields), https://developer.gnome.org/hig/patterns/containers/ (boxed-lists, grid-views, list-column-views, popovers), the libadwaita pages boxed-lists, style-classes (button styles), class.ActionRow, class.EntryRow, class.SwitchRow, class.ComboRow, class.SpinRow, class.ButtonContent, class.SplitButton, class.ButtonRow, class.ExpanderRow, class.PasswordEntryRow and class.ToggleGroup.
Not found in a readable source and therefore not turned into rules: a context-menu section (the HIG menus page covers primary and secondary menus only); where a widget's API page only describes the widget (`AdwActionRow`, `AdwComboRow`, `AdwExpanderRow`, CSS nodes) nothing was turned into a rule. Rules on header bar buttons live in the header-bar file.

## Buttons

### BUTTON-01: Outside header bars, give a button an icon or a label, not both.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "buttons should contain either an icon or a label, and not both"

A button that needs both uses `AdwButtonContent` (BUTTON-14).

### BUTTON-02: Use no more than one or two button widths in a window, and give adjacent buttons the same width.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Do not use more than one or two different widths of button in the same window"

### BUTTON-03: Do not bind an action to double-clicking or right-clicking a button.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Do not assign actions to double-clicking or right-clicking a button."

### BUTTON-04: Make an invalid button insensitive instead of showing an error when it is clicked.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Make invalid buttons insensitive, rather than showing an error message when the user clicks them."

`sensitive: false` / `gtk_widget_set_sensitive()`.

### BUTTON-05: Label buttons with imperative verbs in header capitalization, for example Save or Update.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Button labels should use imperative verbs"

### BUTTON-06: Keep button labels short, and allow for them growing when translated.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Button labels should be short, in order to keep the button width narrow."

### BUTTON-07: Use toggle buttons for modes or settings with an obvious binary nature when space is limited; otherwise use a switch.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Toggle buttons are an appropriate choice for modes or settings which have an obvious binary nature."

`GtkToggleButton`.

### BUTTON-08: Use linked toggle buttons to pick one of several non-binary options that have short labels and little space.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "This approach is appropriate when the available options are not binary in nature and the options available can be expressed with short labels."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ToggleGroup.html, "presents a set of exclusive toggles"

`AdwToggleGroup` (libadwaita 1.7); when space is not limited, radio buttons are better (RADIO-04).

### BUTTON-09: Show only one button with the suggested or destructive style in a view.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Each view should only ever include a single button using either the suggested or destructive styles."

`.suggested-action`, `.destructive-action`.

### BUTTON-10: Use `.suggested-action` to mark the affirmative action or next step, not for ordinary buttons.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "highlights a button for affirmative action"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It can be used to denote important buttons, for example, the affirmative button in an action dialog."

### BUTTON-11: Use `.destructive-action` for a button whose use can damage data, as a warning.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "draws attention to the potentially damaging consequences of using a button"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This style acts as a warning to the user."

### BUTTON-12: Use `.pill` only for a text button in open space that is the primary action of the view.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/buttons.html, "Pill can be used when a text button is situated in open space, and is a primary action for the view."

### BUTTON-13: Use `.circular` only on buttons holding an icon or a label of one or two characters.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It can be used with buttons containing icons or short labels (1-2 characters)."

### BUTTON-14: Give a button that needs both an icon and a label an `AdwButtonContent` child.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ButtonContent.html, "when they need to have both an icon and a label"

Also works in `GtkMenuButton` and `AdwSplitButton`; it connects the mnemonic to the button.

### BUTTON-15: Use only `.suggested-action`, `.destructive-action`, `.flat` and `.raised` on an `AdwSplitButton`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.SplitButton.html, "Other style classes, like .pill, cannot be used."

### BUTTON-16: Give a `.linked` box no spacing, and do not link buttons that are `.flat`, `.suggested-action` or `.opaque`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The box must have no spacing."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "Linked styles will not work correctly for buttons with the following style classes"

### BUTTON-17: Use `.raised` only inside toolbars, where buttons are flat by default.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This style class is only useful inside toolbars and similar widgets."

### BUTTON-18: Make a button raised or flat with the style class, not with `GtkButton:has-frame` set to `TRUE`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It also cannot be set to TRUE to make a button raised, the style class should be used directly instead."

## Checkboxes

### CHECK-01: Write checkbox labels in sentence capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "Use sentence capitalization for checkbox labels."

### CHECK-02: Label a checkbox so it states the effect of both its checked and unchecked state.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "Label checkboxes to clearly indicate the effects of both their checked and unchecked states."

If two states cannot be labelled clearly, use two radio buttons (RADIO-03).

### CHECK-03: Word checkbox labels positively, not negatively.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "Avoid negative checkbox labels, as this can be confusing and hard to understand."

### CHECK-04: Do not let a checkbox change the value of another control; it may change only sensitivity or visibility.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "Clicking a checkbox should not affect the values of other controls."

### CHECK-05: Place a checkbox immediately above the controls whose sensitivity it changes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "place the checkbox immediately above the controls that it affects"

### CHECK-06: Show a checkbox in its mixed state when a setting is on for some selected items and off for others.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "show the checkbox in its mixed state"

`GtkCheckButton:inconsistent`.

### CHECK-07: Cycle a mixed checkbox through checked (set for all), unchecked (unset for all), then back to mixed (original values).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/checkboxes.html, "return the box to its mixed state, restoring each selected object’s original value for that setting"

## Radio buttons

### RADIO-01: Keep one radio button of a set selected at all times, except in the mixed state for multiple items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/radio-buttons.html, "One button in the set should be selected at all times"

### RADIO-02: Write radio button labels in sentence capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/radio-buttons.html, "Use sentence capitalization for radio button labels."

### RADIO-03: Use radio buttons when each option needs its own label, including options that are not mutually exclusive.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/radio-buttons.html, "Radio buttons allow each option to be individually labelled"

`GtkCheckButton` with `group` set.

### RADIO-04: Use radio buttons for small sets of options and a drop-down for longer sets.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/radio-buttons.html, "Since radio buttons display all options without the need for disclosure, they are most appropriate for small sets of options."

## Switches

### SWITCHW-01: Use a switch only for options with a clear on/off nature.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "Only use a switch to control options that have a clear binary nature."

`GtkSwitch`, `AdwSwitchRow`.

### SWITCHW-02: Prefer a switch to a checkbox for features and settings with on/off logic.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "On the whole, switches are preferred to check boxes"

### SWITCHW-03: Label a switch with a noun in header capitalization, for example Automatic Location.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "Label switches with nouns using header capitalization."

### SWITCHW-04: Give a switch label an access key so the keyboard can focus the control.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "Give the label an access key to allow users to focus the control using a keyboard."

### SWITCHW-05: Make a switch insensitive when its feature is disabled or unavailable.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "If a feature has been disabled or is unavailable, it is better to make the switch insensitive"

### SWITCHW-06: When a switched-on service takes time to start, show that with the switch state, independent of its position.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/switches.html, "this can be changed independently of the actual switch position"

`GtkSwitch:state` differs from `GtkSwitch:active`.

## Drop-downs

### DROP-01: Use a drop-down for a long list, options obvious from the selected item, or little space; otherwise radio buttons.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/drop-downs.html, "If these factors don't apply, a radio button might be a better choice"

### DROP-02: Do not use a drop-down with fewer than three items; use radio or toggle buttons for two options.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/drop-downs.html, "Do not use drop-down lists with fewer than three items."

`GtkDropDown`, `AdwComboRow`.

### DROP-03: Label a drop-down in sentence capitalization with an access key that focuses it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/drop-downs.html, "Provide an access key in the label that allows the user to focus the drop-down list."

### DROP-04: Write drop-down items in sentence capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/drop-downs.html, "Use sentence capitalization for drop-down list items."

### DROP-05: Give every drop-down item an access key that is unique within the window or dialog.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/drop-downs.html, "Ensure each access key is unique within the enclosing window or dialog, not just within the menu."

## Menus

### MENU-01: Label menu items with verbs for commands and adjectives for settings, in header capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Label menu items with verbs for commands and adjectives for settings"

### MENU-02: Merge two linked actions into one item (Play/Pause) only when they are obvious opposites, never for settings.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "only use this type of item when actions are logical opposites which are obvious to users"

For a setting use a check or radio item.

### MENU-03: Give every menu item an access key, with no duplicates on the same menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Provide an access key for every menu item."

### MENU-04: Keep a menu to three to twelve items and a submenu to three to six.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Menus should contain between three and twelve items, and submenus should contain between three and six items."

### MENU-05: Order menu items by importance, task order or expected frequency, and keep the key spots for important ones.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Order items logically, either by importance, task order, or expected frequency of use."

### MENU-06: Group similar menu items, and put single-item groups at the top or bottom or together.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Organize similar menu items into groups"

### MENU-07: Do not mix actions, checkbox items and radio items in one menu group.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Do not mix different types of menu item within each group"

### MENU-08: Do not nest submenus.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Don't nest submenus, since nesting can be difficult to use ergonomically"

### MENU-09: Give the primary menu button the `open-menu-symbolic` icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "The button for primary menus should use the open-menu-symbolic icon."

`GtkMenuButton:icon-name`.

### MENU-10: Place the primary menu at the end of the header bar, or above the sidebar list when the window has a sidebar.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Primary menus are typically placed at the end"

### MENU-11: With hierarchical navigation, show the primary menu only on the top-level view.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "the primary menu should only be visible while on the top level view"

### MENU-12: Call the primary menu 'Main Menu' in its tooltip and accessibility label.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "The menu button tooltip and accessibility label should refer to the menu as ‘Main Menu’."

`tooltip-text` and `GTK_ACCESSIBLE_PROPERTY_LABEL`.

### MENU-13: Put the standard primary menu items (Preferences, Keyboard Shortcuts, Help, About App) in a group at the end of the menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "should be placed in a group at the end of the menu"

### MENU-14: Give every primary menu an About item that names the app, such as About Photos.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Every primary menu should include this item."

### MENU-15: Do not put Close or Quit in the primary menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "Primary menus shouldn’t include menu items for Close or Quit"

### MENU-16: Use a secondary menu only for actions and settings of the current view or content item, and only if enough exist.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "are optional and only need to be used if there are enough actions or options to require a menu"

### MENU-17: Do not repeat primary menu items such as Preferences and About in a secondary menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/menus.html, "generally shouldn't reproduce menu items that are included in primary menus"

## Overlaid controls

### OVERLAY-01: Overlay controls only when they do not hide the content they act on.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/overlaid.html, "Overlaid controls may be inappropriate if they obscure relevant parts of the content they are placed above."

### OVERLAY-02: Follow the established layout for the kind of overlaid control, such as browse buttons in image viewers.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/overlaid.html, "Follow established conventions for this type of control"

### OVERLAY-03: Show overlaid controls when the pointer moves over the content or on a tap.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/overlaid.html, "Controls should be displayed when the pointer is moved over the content, or when it is tapped with a touch device."

### OVERLAY-04: Build overlaid controls with `GtkOverlay` and the `.osd` style class.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/overlaid.html, "Libadwaita .osd style class"

## Sliders

### SLIDER-01: Use a slider only for a fixed, ordered range with many values where relative adjustment matters.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/sliders.html, "the range of values is fixed and ordered"

`GtkScale`; without a fixed minimum or maximum, use a spin button.

### SLIDER-02: Give real-time feedback while the slider moves.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/sliders.html, "Ensure that real-time feedback is provided as the slider position is changed"

### SLIDER-03: Follow placement conventions for a slider, and otherwise label it with text or an icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/sliders.html, "In cases without such conventions, use a text label or icon to identify the slider."

### SLIDER-04: Mark significant values on a slider with text or tick marks.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/sliders.html, "it is helpful to mark significant values along the length of the slider with text or tick marks"

### SLIDER-05: Link a text field or spin button to the slider when exact values are sometimes needed.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/sliders.html, "that is linked to the slider’s value can be added"

## Spin buttons

### SPINB-01: Use a spin button only when the exact numeric value is meaningful.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/spin-buttons.html, "Only use a spin button when the exact numeric value is meaningful or useful."

`GtkSpinButton`, `AdwSpinRow`.

### SPINB-02: Label a spin button in sentence capitalization with an access key that focuses it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/spin-buttons.html, "Provide an access key in the label that allows the user to give focus directly to the spin box."

### SPINB-03: Right-justify spin button content unless the locale demands otherwise.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/spin-buttons.html, "Right-justify the content of spin boxes"

### SPINB-04: Link a spin button to a slider only for approximate plus exact control, immediate feedback and rate control.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/spin-buttons.html, "A spin button can be linked with a slider. However, this should only be done when"

## Text fields

### ENTRY-01: Give every text field placeholder text or a label.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "Text fields should have placeholder text or a label."

`GtkEntry:placeholder-text`; keep a label when the purpose is unclear while it holds text.

### ENTRY-02: Write text field labels in header capitalization with an access key.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "have an access key assigned to the label, to allow people to focus the control using a keyboard"

### ENTRY-03: Phrase an action placeholder as an instruction ending in an ellipsis, for example Search for a city…

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "they can be phrased as an instruction, followed by ellipses"

### ENTRY-04: Size a text field to the likely size of its content.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "Size text fields according to the likely size of the content they will contain."

### ENTRY-05: Apply a text field's property or setting when Return is pressed or the field loses focus.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "apply any changes when Return is pressed or when the field loses focus"

### ENTRY-06: Use symbolic icons for buttons and icons embedded in a text field.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "Embedded buttons and icons should use the symbolic style."

### ENTRY-07: Validate with positive feedback when the content is valid, not negative feedback while it is invalid.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "it is generally better to show positive feedback when the content is valid"

### ENTRY-08: Show validation feedback while the field is edited, not only on focus loss.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "It is often better to show feedback in real time as the field is edited"

### ENTRY-09: Use a password entry for passwords and other sensitive text.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "can be used for any potentially sensitive text"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.PasswordEntryRow.html, "does not show its contents in clear text"

`GtkPasswordEntry`, `AdwPasswordEntryRow`.

### ENTRY-10: Suggest completions as the user types when previous or likely values exist.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "It is often helpful to suggest potential text to be entered as the user types into a text field."

`GtkEntry` completion.

### ENTRY-11: Prefer an entry row to a bare text field in forms and preferences.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/controls/text-fields.html, "an entry row will often be preferable"

`AdwEntryRow`; its title doubles as placeholder text.

### ENTRY-12: Set `show-apply-button` on an `AdwEntryRow` whose change triggers an expensive operation.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.EntryRow.html, "This can be useful if changing its contents can result in an expensive operation"

## Boxed lists and rows

### LIST-01: Use a boxed list only for small static lists; use a list view for large or dynamic ones.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "The boxed list pattern is appropriate for relatively small static lists."

### LIST-02: Build a boxed list from a `GtkListBox` with selection mode none and `.boxed-list` or `.boxed-list-separate`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "Boxed lists are composed of a GtkListBox with the GtkListBox:selection-mode set to GTK_SELECTION_NONE"

`GtkListView` cannot be used as a boxed list.

### LIST-03: Organize list rows semantically, in sections with a heading if needed, as for menus.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Organize lists semantically"

### LIST-04: End a row that opens another view with a `go-next-symbolic` arrow.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "rows which do this should have a go-next-symbolic arrow placed at the end"

### LIST-05: Give a row one control, two at most.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Rows that include controls should generally just have one, and should have a maximum of two."

### LIST-06: Make a row's control activate on clicking the row, and keep the controls focusable but not the row.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "The controls should be focusable, but the list row should not be"

Row `focusable: false`, control `focusable: true`.

### LIST-07: Differentiate several text elements in a row by size, weight and colour.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "differentiate them using text size, weight and color"

### LIST-08: Use symbolic icons in list rows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "they should typically have the symbolic style"

### LIST-09: Give a list a minimum and maximum width for adaptive scaling.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Lists should have a minimum and maximum width, in order to support adaptive scaling."

`AdwClamp`.

### LIST-10: Use `AdwSwitchRow` for a two-state setting in a list.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "It’s used to represent two states"
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Switch rows include a title, subtitle, and a switch"

### LIST-11: Use `AdwComboRow` for a choice from a drop-down inside a list.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "is a row with an embedded drop down menu"

### LIST-12: Use `AdwSpinRow` for a number edited by plus and minus buttons.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "is a `AdwActionRow` with an embedded"
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "include a number which can be edited or adjusted using plus and minus buttons"

### LIST-13: Use `AdwEntryRow` for text entry in a list, and `AdwPasswordEntryRow` for secrets.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "is a row with an embedded entry"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "is a variant of"

### LIST-14: Use `AdwExpanderRow` for rows that reveal further rows.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "can expand to show"

### LIST-15: Show a read-only property in a row with the `.property` style class, which emphasizes the subtitle.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "which is useful for displaying read-only properties"

### LIST-16: Use `AdwPreferencesGroup` for a boxed list with its own title and description.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/boxed-lists.html, "provides a boxed list along with a title and a description"

### LIST-17: Add items to an editable list with a button above the list or an add button row at its end.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Rows can be added using an add button that is shown at the top of the list"

### LIST-18: Put a remove button at the end of each row of an editable list.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Place a remove button at the end of each row."

### LIST-19: In a reorderable list, put drag handles at the start of rows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Include drag handles at the beginning of the rows"

### LIST-20: In a reorderable list, use a row menu with move up, move down and remove instead of a remove button.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "menu items for move actions are required for accessibility purposes"

### LIST-21: Use a pill button for a single action that needs attention, and button rows for other list actions.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "Pill buttons are used when there is a single action which requires attention or delineation from the content above."

### LIST-22: Word a button row like a button, and replace the ellipsis with a trailing rightwards arrow if it opens a view.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/boxed-lists.html, "if the row opens a new view, then the ellipsis should be replaced by a trailing rightwards arrow"

`AdwButtonRow`.

### LIST-23: Use `.suggested-action` on an `AdwButtonRow` very sparingly.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ButtonRow.html, "It should be used very sparingly to denote important buttons."

## Grid views, list views and column views

### LIST-24: Give each grid item its own thumbnail where possible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/grid-views.html, "each grid item should have a unique thumbnail"

### LIST-25: Order grid items by usefulness to users, often most recently added first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/grid-views.html, "Order the items in the grid according to what will be most useful to users."

### LIST-26: Style a grid to keep the content in focus, and outline cells only for irregular images.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/grid-views.html, "the goal should be to minimize visual distractions and allow the content itself to shine"

### LIST-27: Offer a list view of the same content when metadata such as dates or authors is useful.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/grid-views.html, "A list view option can be offered"

### LIST-28: Test a grid at the expected window sizes, and give it a maximum width.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/grid-views.html, "grid views should be given a maximum width, in order to prevent uncomfortably long rows"

### LIST-29: Keep list rows simple, with one or two elements each.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "Most should only contain one or two elements each."

### LIST-30: In a list view, differentiate several text elements by font size and weight.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "adjust the font size and weight to differentiate each element"

### LIST-31: Use symbolic icons in list views.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "they should use the symbolic style"

### LIST-32: Default a list to the order most useful to users.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "By default, use a list order that will be most useful to users."

### LIST-33: Give list and column views a minimum and maximum width.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "List views and column views should have a minimum and maximum width"

### LIST-34: Show an up or down arrow in the header of the column that sorts a column view.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "Indicate which column is sorting the view by showing an upward or downward facing arrow in its header"

### LIST-35: Sort an unsorted column in natural order on header click, shown by a down arrow.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "Clicking an unsorted column header sorts the column in natural order"

Natural order is alphabetical, smallest number or earliest date first.

### LIST-36: Re-sort a column in reverse order on a second header click, shown by an up arrow.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/list-column-views.html, "re-sorts it in reverse order, indicated by showing an up arrow in its header"

## Popovers

### POPOVER-01: Do not mix many control types in one popover, and group controls of one type.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/popovers.html, "Don’t mix too many different types of control within the same popover"

### POPOVER-02: Give a popover a heading when its purpose is unclear.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/popovers.html, "If the purpose of a popover’s content is ambiguous, the popover can be given a heading."

### POPOVER-03: Do not add Close or Done buttons to a popover.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/popovers.html, "Close or Done buttons are not usually required in a popover."

### POPOVER-04: Keep a popover small and simple, no more than a third of its parent window.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/popovers.html, "they should not cover more than a third of their parent window"

### POPOVER-05: Close an open popover with Esc.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/popovers.html, "Ensure that the Esc key closes the popover when it is open."
