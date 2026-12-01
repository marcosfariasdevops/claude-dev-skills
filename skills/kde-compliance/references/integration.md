# Platform integration

Prefix `APP-`. Sources: Kirigami tutorial pages (main.cpp, About page, Kirigami Addons About, setup, platforms), the desktop file, Flatpak and KDE Review pages on develop.kde.org, and the HIG pages Simple by default and Icons.
Looked for and did not find a readable guidance statement for: `KDBusService` / single instance and `KCrash` (the pages only list KCrash as a feature, with no guidance), and a develop.kde.org page on metainfo content (APP-02 cites the tutorial and the KDE Review checklist).

## Desktop file and metadata

### APP-01: Ship a `.desktop` file named after the reverse-DNS app id.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "It must follow a reverse-DNS naming scheme followed by the `.desktop` extension such as `org.kde.tutorial.desktop`"

`org.example.MyApp.desktop`. The metainfo file uses the same id (APP-02).

### APP-02: Ship an AppStream metainfo file (`<app-id>.metainfo.xml`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/docs/getting-started/rust/rust-app/, "To show your application on software stores like Plasma Discover, GNOME Software or Flathub, your application will need to provide an AppStream metainfo file"
- Source: https://develop.kde.org/docs/getting-started/add-project/review/, "A metainfo.xml file (previously appdata.xml) following the AppStream Guidelines"

### APP-03: Provide an About page from `KAboutData` (`Kirigami.AboutPage` or Kirigami Addons `FormCard.AboutPage`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/advanced-add_about_page/, "allows you to have a page that shows the copyright notice of the application together with the list of contributors and some information of which platform it's running on."
- Source: https://develop.kde.org/docs/getting-started/kirigami/addons-about/, "For a simple about page that uses the data set in by `KAboutData::setApplicationData(aboutData);` in `main.cpp` add the following to your `Main.qml`"

Reach it from the global drawer action, push it with `pageStack.layers.push()`. Fill at least `displayName`, `version`, `description`, `homepage`, `copyrightStatement` and `authors`.

### APP-04: QML that calls `i18n()` needs a localization context (`KLocalizedContext`/`KLocalizedQmlContext` or `KLocalization`) and a translation domain set (`KLocalizedString::setApplicationDomain`).

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/addons-introduction/, "set its context to use KDE's KLocalizedContext, used to integrate translated strings"
- Source: https://develop.kde.org/docs/getting-started/rust/rust-bindings/, "one for setting the name of the application domain after the QApplication is created (required to identify which application the translation belongs to)"

The Kirigami Addons components need the context too (KIRI-15).

### APP-05: Fall back to the `org.kde.desktop` Qt Quick Controls style when `QT_QUICK_CONTROLS_STYLE` is unset.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/platforms-windows/, "In C++, where it needs to be conditional:"
- Source: https://develop.kde.org/docs/getting-started/kirigami/platforms-windows/, "to set the Qt Quick Controls style to `org.kde.desktop`"

`if (qEnvironmentVariableIsEmpty("QT_QUICK_CONTROLS_STYLE")) QQuickStyle::setStyle("org.kde.desktop");` so a user override still wins.

### APP-06: Call `KIconTheme::initTheme()` before creating the application so icons work outside Plasma.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/hig/icons/, "call `KIconTheme::initTheme` before creating the `QApplication`"
- Source: https://develop.kde.org/docs/getting-started/kirigami/advanced-maincpp/, "The call to KIconTheme::initTheme() needs to be done before creating the QApplication"

### APP-07: Remember the window size (and position on X11) across launches.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (integration.py)
- Source: https://develop.kde.org/hig/simple_by_default/, "Always remember the window size and position (on X11) when your app is re-opened."

Store the size in the app config on close and restore it at startup.

### APP-08: Fill the `Name`, `Type` and `Exec` keys of the desktop entry, and set `Terminal=false` for a GUI app.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/docs/features/additional-features/desktop-file/, "The `Name`, `Type`, and `Exec` fields are essential."

### APP-09: Give the desktop entry a `Categories` list so the app appears in the right launcher group.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/features/additional-features/desktop-file/, "It's important to pick a good set of `Categories` to make your application discoverable."

Categories such as `Qt;KDE;Utility;`.

### APP-10: Write the desktop entry `Icon` as an icon name without a file extension.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/rust/rust-app/, "Note that the icon name should not include its file extension."

### APP-11: Install the `.desktop` file where the session finds it, so Wayland shows the window icon.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "Window and taskbar icons will work in a Wayland session only if apps' desktop files are placed in `~/.local/share/applications` or `/usr/share/applications`."
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "they are required to tell the compositor"

The compositor needs the desktop file to tell which icon goes with the window.

### APP-12: Install the metainfo file to `share/metainfo` and the app icon to `share/icons/hicolor/scalable/apps`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/rust/rust-app/, "When a distribution installs these files, they will go to `/usr/share/applications`, `/usr/share/metainfo` and `/usr/share/icons/hicolor/scalable/apps`, respectively."

### APP-13: On KDE infrastructure, leave the `.desktop` text translation to the translation bot; do not add `Name[xx]` keys by hand.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/features/additional-features/desktop-file/, "you should **not** translate your `.desktop` file yourself"

Applies to repositories hosted on invent.kde.org.

## Application startup

### APP-14: Set the organisation, domain and application name on the application object, and call `KAboutData::setApplicationData()` with the app's `KAboutData`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/advanced-maincpp/, "We also set some metadata relating to the application. These include the organisation that created the application, the organisation's website, and the name of the application."
- Source: https://develop.kde.org/docs/getting-started/kirigami/advanced-add_about_page/, "After all the required information has been set, we call KAboutData::setApplicationData() to initialize the properties of the QApplication object."

### APP-15: Outside Plasma (Windows, macOS, GNOME), set the Breeze `QStyle` as well as the `org.kde.desktop` Controls style.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/platforms-windows/, "The two modifications that should be done to ensure the Breeze style is used is to set the QStyle to `breeze` and to set the Qt Quick Controls style to `org.kde.desktop`."

The Controls style derives from the `QStyle`, which is why the app uses `QApplication`.

### APP-16: Use `KStandardActions` for standard actions (Open, Save, Quit, Copy, ...) so they get the standard text, shortcut and icon.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "For standard actions, use KStandardActions so that it gets a standard icon, too."

## Session and history

### APP-17: Closing the last window quits the app; do not keep running in the background as a System Tray icon.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Don't keep running in the background as a System Tray icon when closed."

See NOTIFY-01 for the narrow cases where a tray icon is acceptable.

### APP-18: Remember the active view, open files and scroll positions in project-based and file-based apps.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "In many apps, it also makes sense to remember the active view, set of open files, and scroll positions within documents."

### APP-19: In small utility apps, do not restore state or open files; show recent files from `KRecentDocument` instead.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Don't remember state and open files in small utility apps or apps where the user is likely to open a different one every time they use it"
- Source: https://develop.kde.org/hig/simple_by_default/, "instead show the user a list or grid of recently-opened files generated using KRecentDocument"

Add files opened by other routes than the Open dialog to the list manually.

## Flatpak

### APP-20: Give a Flatpak the permissions it needs and no more: `--share=ipc`, `--socket=wayland`, `--socket=fallback-x11`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/packaging/flatpak/manifest/, "meaning that the app won't have unnecessary X11 permissions while on a Wayland session."

Build against `org.kde.Platform` / `org.kde.Sdk`. Add other `finish-args` only for a feature that needs them.

### APP-21: Reach files and devices outside the Flatpak sandbox through portals.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/packaging/flatpak/integration/, "Portals allow a sandboxed application to interact with the rest of the system in a way that is explicitly approved and directed by the user."
