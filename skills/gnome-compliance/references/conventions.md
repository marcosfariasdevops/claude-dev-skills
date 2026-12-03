# Libadwaita, GTK and programming conventions

Prefixes `ADW-` (libadwaita and GTK widgets and APIs, application and action setup), `CODE-` (GNOME programming guidelines an app reviewer can apply: namespacing, C coding style, memory management). Sources: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/initialization.html, the libadwaita `class.*` pages for `Application`, `ApplicationWindow`, `Window`, `Dialog`, `AlertDialog`, `Banner`, `PreferencesDialog` and the deprecated classes, the GTK 4 class pages for the deprecated widgets and their replacements (https://docs.gtk.org/gtk4/), https://developer.gnome.org/documentation/tutorials/application.html, https://developer.gnome.org/documentation/tutorials/actions.html, https://developer.gnome.org/documentation/tutorials/menus.html and https://developer.gnome.org/documentation/guidelines/programming/. The `CODE-` rules are written for C; for other languages follow that language's own style and apply the memory rules where they have meaning.
Not found in a readable source and therefore not turned into rules: the libhandy migration guide (its page is no longer published under `doc/main`, so nothing from it can be quoted from a public URL); the libhandy to libadwaita porting steps that only matter while porting (container API removal, per-widget property renames, `HdyKeypad`, `HdyValueObject`); the light and dark colour-scheme guidance on the migration page (covered by STYLE-01 in style.md); the primary versus local instance background of `GtkApplication`; the book list, introspection, parallel installability, optimizing and API stability guides (aimed at library authors, not apps).

## Deprecated widgets and libadwaita setup

### ADW-01: Do not use GTK widgets deprecated in GTK 4 (`GtkDialog`, `GtkMessageDialog`, `GtkInfoBar`, `GtkStatusbar`, `GtkTreeView`, `GtkIconView`, `GtkComboBox`, `GtkComboBoxText`, `GtkEntryCompletion`, the chooser dialogs, `GtkAssistant`, `GtkLockButton`, `GtkStyleContext`, `GtkShortcutsWindow`); use their replacements.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://docs.gtk.org/gtk4/class.Dialog.html, "Deprecated since: 4.10 Use `GtkWindow` instead."
- Source: https://docs.gtk.org/gtk4/class.MessageDialog.html, "Deprecated since: 4.10 Use `GtkAlertDialog` instead."
- Source: https://docs.gtk.org/gtk4/class.InfoBar.html, "Deprecated since: 4.10 There is no replacement in GTK for an “info bar” widget"
- Source: https://docs.gtk.org/gtk4/class.Statusbar.html, "Deprecated since: 4.10 This widget will be removed in GTK 5."
- Source: https://docs.gtk.org/gtk4/class.TreeView.html, "Deprecated since: 4.10 Use `GtkListView` for lists, and `GtkColumnView` for tabular lists."
- Source: https://docs.gtk.org/gtk4/class.IconView.html, "Deprecated since: 4.10 Use `GtkGridView` instead."
- Source: https://docs.gtk.org/gtk4/class.ComboBox.html, "Deprecated since: 4.10 Use `GtkDropDown` instead."
- Source: https://docs.gtk.org/gtk4/class.ComboBoxText.html, "Deprecated since: 4.10 Use `GtkDropDown` with a `GtkStringList` instead."
- Source: https://docs.gtk.org/gtk4/class.EntryCompletion.html, "Deprecated since: 4.10 Please do not use it in newly written code."
- Source: https://docs.gtk.org/gtk4/class.FileChooserDialog.html, "Deprecated since: 4.10 Use `GtkFileDialog` instead."
- Source: https://docs.gtk.org/gtk4/class.ColorChooserDialog.html, "Deprecated since: 4.10 Use `GtkColorDialog` instead."
- Source: https://docs.gtk.org/gtk4/class.FontChooserDialog.html, "Deprecated since: 4.10 Use `GtkFontDialog` instead."
- Source: https://docs.gtk.org/gtk4/class.AppChooserDialog.html, "Deprecated since: 4.10 The application selection widgets should be implemented according to the design of each platform"
- Source: https://docs.gtk.org/gtk4/class.Assistant.html, "Deprecated since: 4.10 This widget will be removed in GTK 5."
- Source: https://docs.gtk.org/gtk4/class.LockButton.html, "Deprecated since: 4.10 This widget will be removed in GTK 5."
- Source: https://docs.gtk.org/gtk4/class.StyleContext.html, "Deprecated since: 4.10 The relevant API has been moved to `GtkWidget` where applicable"
- Source: https://docs.gtk.org/gtk4/class.ShortcutsWindow.html, "Deprecated since: 4.18 This widget will be removed in GTK 5."

Replacements: `AdwDialog` and `AdwAlertDialog` (or `GtkAlertDialog` without libadwaita) for dialogs and messages, `AdwBanner` for an info bar (or a `GtkRevealer`), `GtkListView` and `GtkColumnView` for tree and list views, `GtkGridView` for icon views, `GtkDropDown` (or `AdwComboRow`) for combo boxes, `GtkFileDialog`, `GtkColorDialog` and `GtkFontDialog` for the chooser dialogs, `AdwShortcutsDialog` for the shortcuts window. Lay a multi-step flow out as pages of an `AdwNavigationView` instead of a `GtkAssistant`.

### ADW-02: Do not use deprecated libadwaita widgets (`AdwLeaflet`, `AdwFlap`, `AdwSqueezer`, `AdwViewSwitcherTitle`, `AdwMessageDialog`, `AdwPreferencesWindow`, `AdwAboutWindow`); use their replacements.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Leaflet.html, "Deprecated since: 1.4 See the migration guide."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Flap.html, "Deprecated since: 1.4 See the migration guide."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Squeezer.html, "Deprecated since: 1.4 See the migration guide."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ViewSwitcherTitle.html, "Deprecated since: 1.4 See the migration guide."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.MessageDialog.html, "Deprecated since: 1.6 Use `AdwAlertDialog`."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.PreferencesWindow.html, "Deprecated since: 1.6 Use `AdwPreferencesDialog`."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutWindow.html, "Deprecated since: 1.6 Use `AdwAboutDialog`."

Replacements: `AdwNavigationSplitView` and `AdwNavigationView` for `AdwLeaflet`, `AdwOverlaySplitView` for `AdwFlap`, an `AdwBreakpoint` for `AdwSqueezer`, `AdwViewSwitcher` with `AdwViewSwitcherBar` and breakpoints for `AdwViewSwitcherTitle` (the migration guides migrating-to-breakpoints and migrating-to-adaptive-dialogs), `AdwAlertDialog`, `AdwPreferencesDialog` and `AdwAboutDialog` for the three window classes.

### ADW-03: Use `AdwApplication` (or call `adw_init()`) so libadwaita and its stylesheet are set up.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/initialization.html, "`AdwApplication` automatically initializes Libadwaita if used instead of `GtkApplication`."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Application.html, "`AdwApplication` handles library initialization by calling `adw_init()`"

### ADW-04: Do not use the libadwaita stylesheet variants `style-dark.css`, `style-hc.css` and `style-hc-dark.css`; use media queries in `style.css`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Application.html, "Use `style.css` with the following media queries instead:"

`prefers-color-scheme: dark` for dark-only styles, `prefers-contrast: more` for high contrast.

### ADW-05: Show messages with `GtkAlertDialog` in an app that does not use libadwaita.

- Scope: `all`; toolkit: `gtk`
- Level: `should`
- Check: `review`
- Source: https://docs.gtk.org/gtk4/class.MessageDialog.html, "Use `GtkAlertDialog` instead."
- Source: https://docs.gtk.org/gtk4/class.AlertDialog.html, "Collects the arguments that are needed to present a message to the user."

## Replacement widgets

### ADW-06: Use `GtkFileDialog` (`gtk_file_dialog_open()`, `gtk_file_dialog_save()`) to let the user pick files, not `GtkFileChooserDialog`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.gtk.org/gtk4/class.FileDialog.html, "Asynchronous API to present a file chooser dialog."

### ADW-07: Use `GtkColumnView` for tabular data with column headers and `GtkListView` for a plain list, both on a `GListModel` with item factories.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.gtk.org/gtk4/class.ListView.html, "If you need multiple columns with headers, see `GtkColumnView`."
- Source: https://docs.gtk.org/gtk4/class.ColumnView.html, "Presents a large dynamic list of items using multiple columns with headers."

### ADW-08: Give a `GtkDropDown` whose model is not a `GtkStringList` an expression (`gtk_drop_down_set_expression()`) to obtain the displayed strings.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://docs.gtk.org/gtk4/class.DropDown.html, "for other models, you have to provide an expression to find the strings"

### ADW-09: Show an `AdwDialog` with `adw_dialog_present()` on an `AdwWindow`, an `AdwApplicationWindow` or a widget inside one.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Dialog.html, "It can be used with `AdwWindow` and `AdwApplicationWindow`, use `adw_dialog_present()` to show it."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Window.html, "Use `adw_dialog_present()` with the window or a widget within a window to show a dialog."

### ADW-10: Present an application's preferences in an `AdwPreferencesDialog` of pages and groups.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.PreferencesDialog.html, "presents an application’s preferences gathered into pages and groups."

### ADW-11: Use an `AdwBanner` for contextual information that stays visible until dismissed; it is hidden by default, show it with `AdwBanner:revealed`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Banner.html, "Banners are hidden by default, use `AdwBanner:revealed` to show them."

## Application and windows

### ADW-12: Chain up the `startup` handler of an `AdwApplication` subclass before using any Adwaita or GTK API.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Application.html, "should always chain up its `startup` handler before using any Adwaita or GTK API."

### ADW-13: When `AdwApplication` cannot be used, call `adw_init()` instead of `gtk_init()`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/initialization.html, "If using `AdwApplication` is not possible, use `adw_init()` instead. It can be called instead of `gtk_init()`."

### ADW-14: Put application CSS in a `style.css` resource in the application's resource base path, where `AdwApplication` loads it.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Application.html, "If there’s a resource located at `style.css`, `AdwApplication` will load styles from it."

### ADW-15: Define the shortcuts dialog in a `shortcuts-dialog.ui` resource with the ID `shortcuts_dialog`, so `AdwApplication` wires up the `app.shortcuts` action and Ctrl+?.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Application.html, "`AdwApplication` will set up an `app.shortcuts` action that creates and presents this dialog"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, "The recommended way to use `AdwShortcutsDialog` is via `AdwApplication`‘s automatic resource loading."

### ADW-16: Use `AdwApplicationWindow` or `AdwWindow` and set its `content` property; do not set `GtkWindow:child` or `GtkWindow:titlebar`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Window.html, "Using `GtkWindow:titlebar` or `GtkWindow:child` is not supported and will result in a crash. Use `AdwWindow:content` instead."

### ADW-17: Build the window's top bar with `AdwToolbarView` and `AdwHeaderBar`, since `AdwWindow` has no titlebar area.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Window.html, "has no titlebar area. Instead, `AdwToolbarView` can be used together with"

### ADW-18: Do not set `GtkApplication:menubar` on an app that uses `AdwApplicationWindow`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ApplicationWindow.html, "Using `GtkApplication:menubar` is not supported and may result in visual glitches."

### ADW-19: Make the window's minimum size larger than its smallest breakpoint UI state: set `width-request` and `height-request` when the 360x200 px default is too small.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Window.html, "When breakpoints are used, the minimum size must be larger than the smallest UI state."

## Application life cycle and actions

### ADW-20: Do all startup initialisation in the `startup` handler, not in `main` or `activate`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "All startup initialisation should be done in startup."

### ADW-21: Keep `main` to creating the application, connecting its signal handlers and calling `g_application_run()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "should only create a `GtkApplication` instance, set up the signal handlers, and then call"

### ADW-22: Use the default command-line handling (files arrive through `open`, no arguments through `activate`) for new applications.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "It is recommended that new applications make use of this default handling of command line arguments."

### ADW-23: Register extra command-line options with `g_application_add_main_option_entries()` and handle them in `handle-local-options`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "`GApplication` supports parsing of additional commandline options if they are specified using"

### ADW-24: Do not set `G_APPLICATION_HANDLES_COMMAND_LINE` unless the primary instance has to talk back to the remote one.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "If in doubt, you should not use `G_APPLICATION_HANDLES_COMMAND_LINE`."

### ADW-25: Do not use `GOptionEntry` callback options with `GApplication`.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application.html, "this type of option entries is not allowed when using `GApplication` to parse the command line arguments"

### ADW-26: Expose application functionality as `GAction`s on the `app` or `win` scope; name them in lowercase untranslated English.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "usually all-lowercase, untranslated English string"

### ADW-27: Scope an action that affects one window (fullscreen, close, save) to `win` and one that affects the whole app (about, preferences) to `app`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "Actions scoped to windows should be the actions that specifically impact that window."
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "Actions that impact the application as a whole rather than one specific window are scoped to the application."

### ADW-28: Model a choice among values as one stateful action whose parameter type equals its state type, not one action per value.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "By convention, these types of actions have a parameter type equal to their state type"

### ADW-29: Give a toggle action a boolean state and no parameter type.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "By convention, toggle actions have no parameter type for activation"

### ADW-30: Register several actions at once with a `GActionEntry` array and `g_action_map_add_action_entries()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "it is typically faster and easier to use `GActionEntry`."

### ADW-31: Call `g_simple_action_set_state()` from a `change-state` handler when the state should change.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "You therefore need to be sure to call `g_simple_action_set_state()` from your handler if you actually want the state to change."

### ADW-32: Refer to an action by its bare name on a `GActionMap` and with its `app.` or `win.` prefix only from menus and `GtkActionable` widgets.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/actions.html, "only used when referring to actions from places like a `GMenu` or `GtkActionable` widget"

## Menus

### ADW-33: Describe menus as a `GMenu` model (in code or a UI definition) with every item bound to a `GAction`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/menus.html, "each menu item is bound to a"

### ADW-34: Open the primary menu from a `GtkMenuButton` (`primary` set) so F10 opens it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/menus.html, "A common pattern in modern user interfaces is to place a button, often with a gears icon"
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Opens the primary or secondary menu."

### ADW-35: Set a menu item's icon with the `icon` attribute holding a themed icon name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/menus.html, "In order to add an icon to a menu item, you must specify the"

## Namespacing

### CODE-01: Name functions in `lower_case_with_underscores`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/namespacing.html, "Functions should use `lower_case_with_underscores`"

### CODE-02: Name structures, types and objects in `CamelCaseWithoutUnderscores`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/namespacing.html, "Structures, types and objects should use `CamelCaseWithoutUnderscores`."

### CODE-03: Name macros and constants in `UPPER_CASE_WITH_UNDERSCORES`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/namespacing.html, "Macros and constants should use `UPPER_CASE_WITH_UNDERSCORES`."

### CODE-04: Prefix every symbol and file with a short, unique namespace of 2 to 4 characters.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/namespacing.html, "All symbols should be prefixed with a short (2–4 characters) version of the namespace."

### CODE-05: Prefix every method of a class with the class name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/namespacing.html, "All methods of a class should also be prefixed with the class name."

## Coding style (C)

### CODE-06: Match the style of the surrounding code before applying any other style rule.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "check the surrounding code and try to imitate it"

### CODE-07: Keep code lines between 80 and 120 characters and restructure code that nests too deeply.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Try to use lines of code between 80 and 120 characters long."

### CODE-08: Do not change the size of tabs: leave them at 8 spaces.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Do not ever change the size of tabs in your editor"

### CODE-09: Do not put curly braces around single-statement blocks.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Curly braces should not be used for single statement blocks:"

### CODE-10: Do not compare a boolean to `TRUE` or `FALSE`; use an implicit comparison.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Do not check boolean values for equality."

### CODE-11: Compare pointers, numbers and strings explicitly (`== NULL`, `== 0`, `!= '\0'`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Other variable types are not logical expressions by themselves, so an explicit comparison is better"

### CODE-12: Put the return type on its own line before the function name in a function definition.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Functions should be declared by placing the returned value on a separate line from the function name:"

### CODE-13: Break the argument list of a function definition onto one line per argument, with names aligned.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "The argument list must be broken into a new line for each argument"

### CODE-14: Put a space before an opening parenthesis, never after.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Always put a space before an opening parenthesis but never after:"

### CODE-15: Do not start or end a file with empty lines.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Never use empty lines at the beginning or at the end of a file."

### CODE-16: Give a `switch` over an enumerated type a `case` for every member, aliasing unhandled ones to `default`.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "a `case` statement must exist for every member of the enumerated type"

### CODE-17: Declare object types with `G_DECLARE_FINAL_TYPE()` or `G_DECLARE_DERIVABLE_TYPE()` and define them with the `G_DEFINE_TYPE` macros.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Instance structures should be declared using the `G_DECLARE_FINAL_TYPE()`"
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Always use the `G_DEFINE_TYPE()`"

### CODE-18: Allocate heap data with `g_new()` (or `g_new0()` for zeroed structs).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "When dynamically allocating data on the heap use `g_new()`."

### CODE-19: Avoid private macros; prefer inline functions and `#undef` any macro after use.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Try to avoid private macros unless strictly necessary."

### CODE-20: Declare functions used in one source file `static`, and avoid global variables.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Non-exported functions that are only needed in one source file should be declared `static` to that file."
- Source: https://developer.gnome.org/documentation/guidelines/programming/coding-style.html, "Also, beware global variables in general."

## Memory management

### CODE-21: Give every allocation exactly one owner, and never change a variable between owned and unowned at run time.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "Each allocation has exactly one owner"
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "variables must never change from owned to unowned (or vice-versa) at runtime"

### CODE-22: Initialise owned variables to `NULL` so freeing them needs no checks.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "owned variables should always be initialized so that freeing them is more convenient"

### CODE-23: Use `g_clear_object()` and `g_clear_pointer()` to free owned pointers.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "it's recommended to use `g_clear_pointer()` to avoid use-after-free issues."
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "is a version of `g_object_unref()` which unrefs a GObject and then clears the pointer to it to `NULL`."

### CODE-24: Prefer reference counting to copying where a type supports both.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "Reference counting should always be used in preference"

### CODE-25: Free lists with `g_list_free_full()` / `g_slist_free_full()` and create hash tables with `g_hash_table_new_full()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "It is much more convenient than iterating through the list to free all the elements’ data"
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "allows setting functions to destroy each key and value in the hash table"

### CODE-26: Keep all elements of a container either all owned or all unowned.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "ensure that all elements in a container have the same ownership"

### CODE-27: Annotate ownership transfer of every parameter and return value with `(transfer)`, including non-public functions.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "Include this in the API documentation comment for each function parameter and return type."

### CODE-28: In complex functions free everything on a single cleanup path (`goto done`) or with `g_autoptr`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "A useful design pattern for more complex functions is to have a single control path which cleans up"

### CODE-29: Run the code through a static analyzer and runtime leak checking (Valgrind or the address sanitizer), and fix every definite leak.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "It is recommended that code be put through a static analyzer"
- Source: https://developer.gnome.org/documentation/guidelines/programming/memory-management.html, "Any leak it detects as ‘definitely losing memory’ should be fixed."
