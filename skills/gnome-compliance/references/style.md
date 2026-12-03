# Styling and colour

Prefixes `STYLE-` (style classes, light/dark, custom styling), `COLOR-` (colour variables and palette). Sources: https://developer.gnome.org/hig/guidelines/ui-styling.html, https://developer.gnome.org/hig/reference/palette.html, https://developer.gnome.org/hig/reference/backgrounds.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.StyleManager.html.
Not found in a readable source and therefore not turned into rules: the wallpaper guidelines on the backgrounds page (image size, cropping, lock screen blur, light and dark wallpaper XML) apply to distributions, not to apps; the individual colour values in the palette table and the CSS variable tables (reference data, not requirements); the typography and button style classes (in text.md and the button rules elsewhere); the `StyleManager` API list (no requirement beyond what the Styles & Appearance page states).

## Light, dark and high contrast

### STYLE-01: Follow the system light or dark setting (`AdwStyleManager`) unless the app is mainly rich visual content; do not hard-code a style without a reason.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Apps that use the light UI by default style are encouraged to follow the system style setting"

### STYLE-02: Default to the light UI style, or to dark only for apps that display rich visual content such as images or video.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Most apps should use the standard light UI style by default."

### STYLE-03: Offer a per-app style preference only for text editing or long-use apps, and give it three options: light, dark, follow system.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "three options should typically be included: light, dark, and follow system preference"

Map to `ADW_COLOR_SCHEME_FORCE_LIGHT`, `ADW_COLOR_SCHEME_FORCE_DARK` and `ADW_COLOR_SCHEME_PREFER_LIGHT` (system).

### STYLE-04: To ask for a dark UI use `ADW_COLOR_SCHEME_PREFER_DARK`, not `FORCE_DARK`, so the system preference is still honored.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "An application wants to use dark UI. Use the `ADW_COLOR_SCHEME_PREFER_DARK`"

### STYLE-05: Hide or disable the "system" option of a style switcher when `AdwStyleManager:system-supports-color-schemes` is false.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "may want to hide or disable the system value"

### STYLE-06: Test the app with high contrast mode enabled.

- Scope: `all`; toolkit: `all`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "it is important to test it with high contrast mode enabled"

Use the system setting or GTK Inspector.

### STYLE-07: Do not try to disable high contrast; libadwaita supports it automatically and custom styles must support it too.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "applications cannot disable it"

Use `.dimmed` instead of manual opacity, the helper variables (`--border-color`, `--dim-opacity`, `--disabled-opacity`) instead of hard-coded opacities, and `@media (prefers-contrast: more)` for high-contrast-only styles.

### STYLE-08: Load dark-only or high-contrast-only styles with `prefers-color-scheme: dark` / `prefers-contrast: more` media queries or the `style-dark.css`, `style-hc.css`, `style-hc-dark.css` resources.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "Alternatively, `AdwApplication` allows loading additional styles for dark"

### STYLE-09: Load app CSS from the `style.css` resource of `AdwApplication`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "AdwApplication` provides a simple way to load additional styles from a"

### STYLE-10: For custom drawing, read colors from the style context (`gtk_style_context_get_color()`) and use `AdwStyleManager:dark` only when that is impossible.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "use `gtk_style_context_get_color()` to get the"

### STYLE-11: Do not hard-code blue as the accent color in custom drawing; use `AdwStyleManager:accent-color-rgba` or the accent variables and `.accent`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "ensure that they use the actual accent"

## Style classes and custom styling

### STYLE-12: Do not use deprecated style classes (`.content`, `.sidebar`, `.app-notification`, `.large-title`, `.flat` on header bars, `.opaque`, `.dim-label`); use their replacements.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The following style classes are deprecated and remain there for compatibility."

Replacements: `.boxed-list`, `.navigation-sidebar` (plus a `GtkSeparator`), `AdwToastOverlay`, `.title-1`, `AdwToolbarView`, `.suggested-action` with overridden accent variables, `.dimmed`.

### STYLE-13: Use `.boxed-list` (not `.content`) on a `GtkListBox` for a boxed list, with `selection-mode` set to `GTK_SELECTION_NONE`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The list box should have"

### STYLE-14: Use `.boxed-list-separate` when each row should be its own card.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "presents each row as a separate card"

### STYLE-15: Use `.navigation-sidebar` on the list of a sidebar, not `.sidebar`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It can be replaced by using the `.navigation-sidebar` style class"

### STYLE-16: Use `AdwToastOverlay`, not an `.app-notification` overlay and revealer, for in-app notifications.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "`AdwToastOverlay` can be used to replace it."

### STYLE-17: Use `AdwToolbarView`, not the `.flat` class on a header bar.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "Use `AdwToolbarView` instead."

### STYLE-18: Use `.suggested-action` with an overridden accent color, not `.opaque`, for buttons with custom colors.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "Use `.suggested-action` instead, and override the accent"

### STYLE-19: Use `.dimmed` instead of `.dim-label` to make a widget partially transparent.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "should be used instead."

### STYLE-20: Keep custom styling to a minimum.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "it is better to keep the amount of this custom styling to a minimum"

It reduces maintenance and bugs and keeps accessibility and internationalization features working.

### STYLE-21: Use existing style classes in custom styling, and only for their intended uses.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Be careful not to use classes and variables outside of their intended uses"

### STYLE-22: Use `.accent`, `.success`, `.warning` and `.error` to color widgets, and `.error`/`.warning` on `GtkEntry` for validation state.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "They can also be applied to"

### STYLE-23: Apply `.linked` only to a `GtkBox` without spacing, and not to buttons with `.flat`, `.suggested-action` or `.opaque`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The box must have no spacing."

### STYLE-24: Use `.spacer` on a `GtkSeparator` to separate widget groups in a toolbar.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This can be useful with toolbars and"

### STYLE-25: Use `.raised` to un-flatten a button in a toolbar instead of setting `GtkButton:has-frame` to true.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "the style class should be used directly instead"

### STYLE-26: Use `.card` for card-like surfaces; add `.activatable` only for a card that responds to activation.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The `.card` style class can be applied to any other widget to give it a similar appearance."

### STYLE-27: Use `.circular` only on buttons containing icons or labels of one or two characters.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It can be used with buttons"

### STYLE-28: Use `.pill` for important standalone buttons, for example inside an `AdwStatusPage`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It’s often used for important standalone buttons"

### STYLE-29: Use `.osd` for overlay controls on content: overlay buttons, floating toolbars (`.toolbar` + `.osd`) and thin overlay progress bars.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "has a number of loosely related purposes"

### STYLE-30: Use `.compact` on an `AdwStatusPage` in sidebars and popovers.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This is usually used with sidebars or popovers."

### STYLE-31: Add `.devel` to the window of nightly or unstable builds.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This style class is typically used to indicate unstable or nightly applications."

### STYLE-32: Use `.property` on `AdwActionRow` for read-only property rows (title de-emphasized, subtitle emphasized).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "which is useful for displaying read-only properties"

### STYLE-33: Use `.selection-mode` on a `GtkCheckButton` only for selecting items from a list or grid.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "These check buttons are intended to be"

### STYLE-34: Use `.background`, `.view` and `.frame` (or their CSS variables) for default surfaces and borders instead of re-declaring them.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This can be useful when a widget needs an opaque background."

### STYLE-35: Use `.menu` on a `GtkPopover` containing a `GtkListBox` or `GtkListView` for a menu look.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "to give it a menu-like appearance"

### STYLE-36: Do not use `.inline` on `GtkSourceView`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "The `.inline` style class cannot be used with `GtkSourceView`."

### STYLE-37: Do not use color as the only means to distinguish items of information; add shape, position or text.

- Scope: `all`; toolkit: `all`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Using color as the only means to distinguish items of information."

### STYLE-38: Do not use flashing or blinking elements.

- Scope: `all`; toolkit: `all`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "The use of flashing or blinking elements"

### STYLE-39: Test custom UI thoroughly, including the accessibility tests.

- Scope: `all`; toolkit: `all`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Thorough testing of custom UI is essential."

## Colour

### COLOR-01: Use libadwaita CSS variables (`var(--accent-bg-color)`) in app CSS, not literal colours, so light, dark and high-contrast styles work.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (css.py)
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "it is recommended to use existing style classes and color variables as much as possible"

Literal colours do not adjust to the dark and high-contrast styles.

### COLOR-02: Use CSS variables, not the GTK named colours (`@accent_bg_color`, `@define-color`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (css.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "use the older GTK-specific syntax for named colors rather than CSS variables"

Compatibility colours (`@theme_bg_color`, `@borders`, …) do not pick up overridden colours; the page recommends avoiding them entirely.

### COLOR-03: Use background and foreground colors of a pair together (`--accent-bg-color` with `--accent-fg-color`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "These colors are always meant to be used together"

### COLOR-04: Use the standalone color (`--accent-color`) for colored text or icons on a neutral background, not the background color.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "provide better contrast when used as foreground colors on top of a"

### COLOR-05: When overriding a background color for one widget, override its standalone color as well (`oklab(from var(--accent-bg-color) var(--standalone-color-oklab))`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "the standalone colors must be overridden too"

### COLOR-06: Set an app-wide accent by re-declaring `--accent-bg-color` in `:root` (for example `var(--accent-green)`); the standalone color follows automatically.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "Applications can override these colors by re-declaring them"

### COLOR-07: Use a dark foreground (`--accent-fg-color`) when a custom accent color is too bright for white text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/styles-and-appearance.html, "If the custom accent color is too bright"

### COLOR-08: Do not use the accent color on large surfaces or on too many items in one view.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "Try to avoid using it on large surfaces"

### COLOR-09: Use `--destructive-*` colors only for dangerous actions, `--success-*` for success, `--warning-*` for warnings and `--error-*` for errors.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "The destructive color indicates a dangerous action"

### COLOR-10: Use the family variables for their widgets (window, view, headerbar, sidebar, card, dialog, popover) and do not repurpose them.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-styling.html, "Be careful not to use classes and variables outside of their intended uses"

### COLOR-11: When overriding header bar or sidebar colors, also set the matching `--headerbar-backdrop-color` or `--sidebar-backdrop-color`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "make sure to set it to a value matching your"

### COLOR-12: Keep `--*-shade-color` and `--*-border-color` variables partially transparent black when overriding them.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "This color should always be partially transparent black"

### COLOR-13: Use the font variables in pairs (`--monospace-font-family` with `--monospace-font-size`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "Most of the time, they should be used together"

### COLOR-14: Do not override the helper variables (`--border-opacity`, `--dim-opacity`, `--disabled-opacity`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "should not be overridden"

### COLOR-15: Use `--border-color` for borders so they follow the foreground and high contrast.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "It should be used to support the high contrast mode automatically."

### COLOR-16: Use the GNOME palette (`--blue-3`, `--red-4`, …) variables when a fixed palette color is needed in CSS.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html, "The stylesheet provides the full"

### COLOR-17: Use the GNOME color palette for app icons and illustrations.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/palette.html, "The GNOME color palette is intended for use in app icons and illustrations."

