# Platform integration and metainfo

Prefixes `APP-` (application ID, desktop file, icons installed, About dialog, gettext, window state, GSettings, shortcuts dialog), `META-` (AppStream metainfo quality). Sources: https://developer.gnome.org/documentation/tutorials/application-id.html, https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, https://developer.gnome.org/documentation/tutorials/save-state.html, https://developer.gnome.org/documentation/tutorials/themed-icons.html, https://developer.gnome.org/documentation/guidelines/localization/practices.html, https://developer.gnome.org/documentation/tutorials/application.html, https://developer.gnome.org/hig/guidelines/app-icons.html, https://developer.gnome.org/hig/guidelines/app-naming.html, https://developer.gnome.org/hig/reference/keyboard.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines. Rules on drawing the icon artwork (metaphor, perspective, lighting) are left out; only the files an app installs and how they are named are covered.
Not found in a readable source and therefore not turned into rules: the AppStream `<launchable>`, `<developer>`, `<url>` and `<content_rating>` elements are not described on any of the pages above (the Flathub quality page points to its separate MetaInfo guidelines for age ratings), so META-03, META-05, META-07 and META-08 are `should` and quote the nearest sentence the pages do contain; the other Flathub requirements the page states as a bare heading (Flathub verification, trademark policy) are kept as one-line rules. The Flathub icon, name, summary, description and screenshot guidelines are turned into `META-` rules as they apply to the metainfo and its images; the standard keyboard shortcut table is covered by the input rules.

## Application ID

### APP-01: Ship a desktop file named after the app ID (`<app-id>.desktop`).

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "create a desktop file using the same application identifier you chose for your application and the"
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "as the name of the `.desktop` file for your application."

### APP-02: Ship AppStream metainfo (`<app-id>.metainfo.xml`).

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/tutorials/beginners/getting_started.html, "used by app stores and application distributors."

The id of the file is the app ID; installed under `share/metainfo/`.

### APP-03: Use a reverse-DNS application ID, and the same ID for the desktop file, the metainfo `<id>`, the icons and the `GApplication`.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "GNOME technologies make extensive use of “reverse DNS” style identifiers for"
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "as the name of the `.desktop` file for your application."
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "by `GtkApplication` (or `GApplication`) as a method of identifying your application to the system"

### APP-04: Install a full-colour scalable app icon as `hicolor/scalable/apps/<app-id>.svg`.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "a full color scalable icon using the SVG format"
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "This icon should be named to match the application name"

A full-colour 256x256 PNG in `hicolor/256x256/apps/` is the accepted alternative; the SVG is the recommended form.

### APP-05: Install a symbolic app icon as `hicolor/symbolic/apps/<app-id>-symbolic.svg`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "You should also, optionally, provide a symbolic icon using the SVG format."
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Each app should have an additional symbolic version of its app icon"
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "Applications are also encouraged to install a symbolic version of the application icon into the hicolor theme"

### APP-06: Provide an About dialog (`AdwAboutDialog`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "A dialog showing information about the application."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutWindow.html, "Deprecated since: 1.6 Use `AdwAboutDialog`."

### APP-07: Set up gettext (`bindtextdomain`/`textdomain`, the i18n module in Meson) when the UI has translatable strings.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/guidelines/localization.html, "from the technical details on how to enable"
- Source: https://developer.gnome.org/documentation/guidelines/localization.html, "you as a developer only have to enable localization in the software"

### APP-08: Save and restore the window size and state (GSettings).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "Saving and restoring the window state across sessions is a useful feature for some applications."
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "It is generally preferred, everything being equal, to use GSettings over a custom file."

### APP-09: Provide a keyboard shortcuts dialog (`AdwShortcutsDialog`, Ctrl+?).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, "A dialog that displays application’s keyboard shortcuts."
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Opens the keyboard shortcuts dialog."

### APP-10: Compose the application ID of two or more elements separated by periods.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "the application ID must be composed of two or more elements separated by a"

### APP-11: Do not begin an application ID element with a digit.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "must not start with a digit"

### APP-12: Do not start or end an application ID with a period or use two periods in a row.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "your application ID may not start or end with a period"

### APP-13: Keep the application ID under 255 characters.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "the entire ID must be less than 255 characters in length"

### APP-14: Do not use hyphens in the application ID; replace them with underscores.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "as they are not supported by all components that might use the ID, like D-Bus."

### APP-15: Base the application ID on a DNS name the project owns (`org.gnome.MyApp` for apps hosted in the GNOME group), so it is globally unique.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "it is very strongly recommended to choose a name based on the global public DNS system."
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "applications which are hosted in the GNOME group on gitlab.gnome.org should use names like"

### APP-16: Give development builds an application ID with a `.Devel` suffix so they install beside the stable build.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "The recommended way is to suffix your application ID with `.Devel`,"

### APP-17: Name GSettings schemas and their paths after the application ID.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/application-id.html, "as the base name of any GSettings schemas that your application may install."

## Desktop file and activation

### APP-18: Make the desktop file valid and check it in the test suite with `desktop-file-validate`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "You should ensure that your desktop file is valid as part of your project's test suite."

### APP-19: Install the desktop file in an `applications` directory of `XDG_DATA_DIRS` (`share/applications`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "Your desktop file should be installed under one of the `applications` directories"

### APP-20: Set the desktop file's `Name`, `Comment`, `Icon` (the app ID), `Exec` and `Keywords` keys.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "associate the name, description, and icon of the application"

### APP-21: Localize the `Name`, `Comment`, `GenericName` and `Keywords` desktop file keys.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "By localizing your desktop file you allow users from different parts of the world to find your"

### APP-22: Make the application D-Bus activatable: install a D-Bus service file that runs it with `--gapplication-service` and set `DBusActivatable=true` in the desktop file.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "launching an application in GNOME is preferably done by sending a"
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "being D-Bus activatable is a prerequisite for using persistent notifications."

### APP-23: List the MIME types the app can open in the desktop file's `MimeType` key.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "you need to let the desktop know in the desktop file."

### APP-24: Add `%F` or `%f` (files) or `%u` or `%U` (URIs) to `Exec` when the app opens files or URIs.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "You will also need to add `%F` as argument to your `Exec` line"

### APP-25: Register a new MIME type in `share/mime/packages/<app-id>.xml`, named after the application ID.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "you should use your application's ID as the basename for the file"

### APP-26: Describe a new MIME type with a `glob` rule rather than a `magic` rule.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "the `glob` rule is preferable."

### APP-27: Declare handled URI schemes as `x-scheme-handler/<scheme>` MIME types in the desktop file.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "you need to let the desktop know in the desktop file. For example, if your application can accept mailto: URIs,"

## Icons

### APP-28: Do not put the application icon in a GResource; install it in the icon theme.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "application icons cannot be added to a GResource, as they are referenced by the desktop file and loaded by the desktop."

### APP-29: Ship app-specific icons as GResources laid out like the hicolor theme, and register the resource path with `gtk_icon_theme_add_resource_path()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "resources (recommended)"
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "To use resources, place your icons in a directory structure that matches the hicolor icon theme:"

### APP-30: Name symbolic icons with a `-symbolic` suffix and load them by icon name so GTK recolors them.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "By convention, symbolic icons are named with a `-symbolic` suffix."
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "Only symbolic icons loaded via their icon name through `GtkIconTheme` will"

### APP-31: Follow the icon naming specification for private icons too.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "It is recommended to follow the principles of the"

### APP-32: Give each app its own icon; do not reuse an existing icon as the app identity.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Reusing existing icons for app identities is strongly discouraged."

### APP-33: Use a distinct app icon for nightly or beta builds.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "it is recommended to create a specific version of the app icon for it"

### APP-34: Ship a 256x256 icon when installing a raster app icon; it is the size the application grid uses.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "a 256×256 icon is the default size used by GNOME in its"
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "a full color, 256×256 pixels raster icon using the PNG format"

## App name

### APP-35: Keep the app name under 15 characters.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Be short (less than 15 characters)."
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The name should ideally, be no longer than 15 characters"

### APP-36: Make the app name one or two simple nouns related to the app's domain.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Consist of one or two simple nouns."
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Be related to the app’s domain"

### APP-37: Write the app name in header capitalization (Icon Preview, not Icon preview).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "(for example: Icon Preview instead of Icon preview)"

### APP-38: Do not use another project's trademark or name in the app name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Using trademarks or names of other projects"

### APP-39: Do not give the app name a `G` prefix.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Having a “G” prefix (for example: GMusic)."

### APP-40: Do not use non-standard punctuation or whitespace in the app name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Non-standard punctuation or whitespace (for example: SuperWriter)."

### APP-41: Avoid puns, inside jokes, made-up words and overly complicated names or acronyms in the app name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Puns and inside jokes."
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Made-up words or word combinations."
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Overly complicated names and/or acronyms."

## Window state and GSettings

### APP-42: Save the window size, and whether it is maximized or fullscreen when the window supports it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "There are few window states that should generally be saved:"
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "whether the window is maximized, if the window supports it"

### APP-43: Leave the window position to the window manager.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "The position of the window is best left to the window manager."

### APP-44: Track the window size through `default-width` and `default-height` (and `maximized`, `fullscreened`), for example with `g_settings_bind()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "The window geometry should be updated by getting notifications from the"

### APP-45: Define every GSettings key with a type and a default value in an installed schema.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/save-state.html, "to define the keys, the type of the values, and default value for each key"

## Localization

### APP-46: Write messages in American English.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Messages should be written using American English."

### APP-47: Use clear, simple language: no slang and no abbreviations.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Specifically, never use slang, and avoid using abbreviations."

### APP-48: Use the same term and spelling everywhere, following the GNOME word list.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Avoid using different terminology or different spellings in different places in your software."

### APP-49: Do not leave trailing spaces or newlines in translatable messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "try to avoid trailing spaces and newlines if possible."

### APP-50: Do not put white space before colons, question marks and exclamation marks in messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "don't use white space before colons,"

### APP-51: Do not use tabs inside messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Please replace tabs with spaces inside messages"

### APP-52: Standardize capitalization of messages following the HIG.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Standardize capitalization in your messages."

### APP-53: Use well-known acronyms (PNG, IRC) rather than their expanded names in messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "avoid using the fully expanded names in your"

### APP-54: Prefix translator comments with `Translators:` in code, UI files and schemas.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "To distinguish developer-related comments from translator-related comments,"

### APP-55: Keep translatable messages in 7-bit ASCII or UTF-8.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Try to always keep messages marked for translation in the plain 7-bit ASCII or"

### APP-56: Do not mark empty strings for translation.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "marking empty strings for translation will not work as expected"

### APP-57: Do not hard-code line breaks in translatable messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Do not hard-code line breaks"

## About dialog

### APP-58: Open the About dialog from an `About …` item in the primary menu.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "typically opened when the user activates the"

### APP-59: Set the About dialog's application name, icon, developer name and version.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "prominently displays the application’s icon, name, developer name and version."

### APP-60: Set `copyright` as a short one or two line string and the license with `license-type`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "should be a short string of one or two lines"
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "Licensing information can be quickly set from a list of known licenses with the"

### APP-61: Give the About dialog an issue URL (and a support URL where one exists).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "Report an Issue, set with the `AdwAboutDialog:issue-url` property."

### APP-62: Set the About dialog's `translator-credits` to the translatable string `translator-credits`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "and mark them as translatable."

### APP-63: Show the release notes of the current version in the About dialog (`release-notes`), written like AppStream descriptions.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "`AdwAboutDialog` provides a way for applications to display their release notes"

## Keyboard shortcuts dialog

### APP-64: Group the shortcuts dialog's items into titled sections that follow menu bar conventions.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "In the keyboard shortcuts dialog, shortcuts should be categorized into sections."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, "Shortcuts are grouped into sections, represented by `AdwShortcutsSection`"

### APP-65: Give each shortcuts dialog item its action name or accelerator and a translatable title.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, "Each section has one or more items, represented by"

## Metainfo: required content

### META-01: Include at least one screenshot.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Apps should have at least one screenshot in English."

### META-02: Set light and dark brand colours (`<branding>`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Apps should set two primary brand colors, `light` and `dark`."

### META-03: Include an OARS `<content_rating>`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Please see the MetaInfo guidelines on how to generate proper age ratings."

Not a must here: the quality page treats age ratings as a recommendation and does not state the element.

### META-04: List releases (`<releases>` with at least one `<release>`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Make sure all your releases have release notes,"

### META-05: Name the developer (`<developer>` with a `<name>`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "prominently displays the application’s icon, name, developer name and version."

Not a must here: no source describes the element; the nearest sentence is the About dialog's use of the developer name.

### META-06: Keep the summary short, without a trailing period, and without repeating the app name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "no longer than 35 characters"
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "It shouldn't end with a full stop."
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The summary is usually shown next to the app name, so repeating the name looks bad."

Ideally 10 to 25 characters.

### META-07: Point `<launchable type="desktop-id">` at the desktop file.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://developer.gnome.org/documentation/guidelines/maintainer/integrating.html, "create a desktop file using the same application identifier you chose for your application and the"

Not a must here: no source describes the element; the nearest sentence is the desktop file naming rule.

### META-08: Give a homepage URL and other links (`<url type="homepage">`, `bugtracker`, `vcs-browser`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (metainfo.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "To set the application website, use `AdwAboutDialog:website`."
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AboutDialog.html, "Report an Issue, set with the `AdwAboutDialog:issue-url` property."

Not described as metainfo on any page; the nearest sentences are the About dialog's website and issue links.

### META-09: Target a runtime that is not end-of-life.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Your app must target a runtime that is not end-of-life (EOL)."

### META-10: Do not violate trademarks in the app name or icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "No trademark violations"

### META-11: Use Flathub verification to show that the author manages the app.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Use Flathub verification to indicate that you are the author of the app"

## Metainfo: brand colours

### META-12: Make the dark brand colour differ from the light one, and not a light colour.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Do not use the same color for the dark and light variants."
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Avoid using light colors for the dark variant, or the same color for both dark and light."

### META-13: Choose colourful brand colours: avoid white, light grey, black and dark grey.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Brand colors should be colorful."

### META-14: Keep brand colours distinct enough from the app icon for good contrast.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "make sure the colors are not too similar to the app icon in order to"

## Metainfo: icon

### META-15: Provide the icon as an SVG, or a PNG of at least 256x256 pixels, and make it square.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon should be SVG, or a PNG with a size greater or equal to"
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "It has to be square."

### META-16: Make the icon fill a reasonable part of the canvas: not edge to edge, not tiny.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon shouldn't fill too much or too little of the canvas."

### META-17: Give the icon good contrast on dark and light backgrounds; avoid single-colour glyphs.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon should have good contrast on dark and light backgrounds."

### META-18: Keep the icon recognizable at small sizes: not too many details, not too simple.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon should be recognizable in small sizes."

### META-19: Do not bake shadows or glows into the icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon should not have any baked-in shadows or glows."

### META-20: Keep the icon in line with contemporary icon styles (GNOME, KDE).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The icon should be somewhat in line with the contemporary icon styles"

## Metainfo: name, summary and description

### META-21: Use just the app name, without what the app does or other additions.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The name should be just a short name, without any additional"

### META-22: Keep the app name shorter than 20 characters.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "must be shorter than 20 characters"

### META-23: Avoid nonstandard formatting in the app name: all-lowercase, all-uppercase, camel case, dashes, periods.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "App names should avoid nonstandard formatting and punctuation."

### META-24: Write a summary a non-technical person understands: no toolkit, language, licence or generic nouns such as app or tool.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The summary should be understandable by a non-technical person, and not"

### META-25: Write the summary in sentence case.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "It should use sentence case, rather than title case."

### META-26: Do not start the summary with an article; phrase it in the imperative where possible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Starting summaries with an article is almost always unnecessary."

### META-27: Make the description more than a rephrased summary.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "should not just repeat or rephrase the summary."

### META-28: Make the description substantially longer than the summary (3 to 6 lines for most apps).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "The description should be substantially longer than the summary."

### META-29: Keep feature lists in the description to 10 items or fewer.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Avoid feature lists with more than 10 items"

## Metainfo: screenshots

### META-30: Tag each screenshot with its language (`xml:lang`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Screenshots should be tagged with the language"

### META-31: Show just the app window: no wallpaper, desktop, edits, text or promotional graphics.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Do not include the wallpaper behind the app or even the entire desktop."

### META-32: Take screenshots on Linux, not another platform.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Do not use screenshots taken on other platforms"

### META-33: Use the platform default settings (fonts, large text, contrast, dark style, accent colour) for screenshots.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Use the platform default configuration for all settings that affect"

### META-34: Include the native window decoration, shadow and rounded corners in screenshots; do not maximize the window.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Screenshots must include the native decoration such as any title bar,"

### META-35: Keep screenshot window sizes at 1000x700 pixels or smaller (2000x1400 for HiDPI).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "the window size should be 1000x700 pixels or smaller"

### META-36: Give every screenshot a one-sentence caption without a final full stop.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Every screenshot should have a caption"
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Captions should only be one sentence and not end with a full stop."

### META-37: Show good content in screenshots, not empty states.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "should not show empty states or ugly content"

### META-38: Keep screenshots current with the app's interface.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Screenshots should reflect the current state of the app's interface"

### META-39: Put the best screenshot first and keep to about 3 to 6 for a medium app.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Your best screenshot should be in the first position because it will be"
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "For medium-complexity apps, 3-6 is a good range"

## Metainfo: releases and age ratings

### META-40: Give every release release notes, even minor ones.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Make sure all your releases have release notes,"

### META-41: Keep release notes short and written from the user's perspective (2 to 3 sentences for a medium release).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Release notes should not be too long, and focus on briefly explaining"

### META-42: Do not write generic release notes such as bug fixes and performance improvements.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "Release notes should include some actual information about what changed rather than just a generic boilerplate."

### META-43: Rate content a reader or store app reaches without searching as if it contained that content.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines/quality-guidelines, "If content of a certain type can be arrived at without searching or typing in URLs, the app should be tagged as containing it."
