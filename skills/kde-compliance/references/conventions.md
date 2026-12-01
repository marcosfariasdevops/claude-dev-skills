# QML conventions

Prefix `QML-`, `KIRI-`. Sources: Qt documentation (QML Coding Conventions, QML Documents, Best Practices, qmllint, Performance Considerations, QML import syntax) and the Kirigami and Kirigami Addons tutorials on develop.kde.org.
Looked for and did not find a readable source for: a Qt rule on `Loader` with `asynchronous: true` (the performance page states the general rule; QML-26 and QML-27 use it for images and event loops only); a Qt page of qmllint warning categories with fix advice (the warnings page is only an index, so QML-24 cites the qmllint page).

## Imports and files

### QML-01: Qt 6 imports carry no version number (`import QtQuick`, not `import QtQuick 2.15`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (conventions.py)
- Source: https://doc.qt.io/qt-6/qtqml-syntax-imports.html, "It can be omitted, in which case the latest version of the module is imported."

Versionless imports are the Qt 6 form; a pinned version hides newer types.

### QML-02: `id` is the first attribute of an object.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (conventions.py)
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "id on the first line makes it easy to find an object"

Order: `id`, property declarations, signals, functions, object properties, child objects (QML-05).

### QML-03: Delegates declare the model roles they use as `required property`, not `model.role`, `modelData` or unqualified context access.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (conventions.py)
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "These are preferable to unqualified lookups because they are more performant and allow for both users and tooling to reason about an external property's type."
- Source: https://doc.qt.io/qt-6/qtqml-documents-structure.html, "model data can only be passed via required properties in this case."

`delegate: ItemDelegate { required property string name; text: name }`. See QML-12.

### QML-04: Import Kirigami and QtQuick.Controls with the KDE aliases: `import org.kde.kirigami as Kirigami`, `import QtQuick.Controls as QQC2`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (conventions.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "Putting the QtQuick Controls and Kirigami imports into separate namespaces using the `as` keyword is a best practice that ensures no components with the same name can conflict."

The tutorial names the Controls alias `Controls` and notes `QQC2` is common in KDE code; the check expects `QQC2`. Use one alias per project.

### QML-05: Order the attributes of an object: `id`, property declarations, signal declarations, JavaScript functions, object properties, child objects.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "QML object attributes are always structured in the following order"

Separate the groups with an empty line.

### QML-06: A QML file has a single root object, and a component file name starts with an uppercase letter.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtqml-documents-structure.html, "A QML file must only contain a single root object definition."
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-separatefiles/, "This is why our new QML files need to start with an uppercase letter."

### QML-07: Split a growing `Main.qml` into one file per component (page, dialog, delegate).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-separatefiles/, "If we keep adding things to `Main.qml`, it's going to quickly become hard to tell what does what"

Instantiate the file as `AddDialog {}`. Keep the files in one QML module per folder when the project grows.

### QML-08: Ship QML files and images through the Qt resource system (`qt_add_qml_module` or `ecm_add_qml_module`), not by loose paths on disk.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Qt offers its own resource system that is built into the application binary, enabling access to the application's resources regardless of the target OS."

Keep the QML files in the same directory as the `CMakeLists.txt` that declares the module.

## Properties and bindings

### QML-09: Reference properties of a parent component through its `id`, never by an unqualified name.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "In order to improve readability and performance always reference properties of parent components by their id explicitly"

`width: root.rectangleWidth`. qmllint reports the `unqualified` category.

### QML-10: Declare properties with their real type, not `var`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Instead, always use the actual type where possible"

`property string name`, `property int size`, `property MyMenu optionsMenu`.

### QML-11: Prefer declarative bindings to assigning properties in `Component.onCompleted`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "It overwrites any declarative binding that was in place."

`Rectangle { color: "red" }` instead of `Component.onCompleted: color = "red"`.

### QML-12: Add `pragma ComponentBehavior: Bound` to files whose inline delegates use ids or data from the enclosing component.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtqml-documents-structure.html, "If a component is bound to its context, you can safely use IDs from outer components in the same file within the component."

Bound delegates get model data only through required properties (QML-03).

### QML-13: Write one property binding per line, and give a multi-line binding a block.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "we generally declare each property on a separate line, even for simple expressions."

### QML-14: Use group notation (`font { bold: true; italic: true }`) when setting several properties of one group.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "If using multiple properties from a group of properties, consider using group notation instead of dot notation if it improves readability."

### QML-15: Keep binding expressions simple; move longer logic into a function with type annotations.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "If the script is more than a couple of lines long or can be used by different objects, we recommend creating a function"
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "is recommended to add type annotations to your function"

`function calculateWidth(object : Item) : double`.

### QML-16: Name the parameters of a signal handler by writing it as a function: `onClicked: event => { ... }`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-codingconventions.html, "When handling parameters in signal handlers use functions which name them explicitly"

### QML-17: React to the interaction signal (`moved`, `toggled`, `activated`) rather than the `valueChanged`-style signal when a control also changes by itself.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Prefer using the explicit interaction signals over the value changed signals to avoid subtle bugs."

A `Slider` emits `valueChanged` on clamping or rounding; `moved` fires only when the user acts.

### QML-18: Keep state in the model, not in a delegate.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Don't store a state in a delegate."

Delegates are created and destroyed as the view scrolls.

## Layout

### QML-19: Do not anchor an item that is an immediate child of a layout; use `Layout.*` attached properties.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Do not use anchors on an item that is an immediate child of a layout."

`Layout.fillWidth`, `Layout.preferredWidth`, `Layout.minimumWidth`.

### QML-20: Do not set preferred sizes on layout children that already provide `implicitWidth` and `implicitHeight`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Do not define preferred sizes for items that provide implicitWidth and implicitHeight, unless their implicit sizes are not satisfactory."

### QML-21: Size items with anchors or layouts, not with explicit `width` and `height`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Do not specify explicit width and height for a visual item."

Fixed sizes that must exist are multiples of `Kirigami.Units.gridUnit` (SPACE-02).

### QML-22: Avoid layouts and anchors inside list and table delegates when plain `x`, `y`, `width`, `height` bindings are enough.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Avoid using them (especially in list and table delegates, and styles for controls) when simple bindings to x, y, width, and height properties are enough."

### QML-23: Use the Qt Quick Controls that exist before writing a custom control.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "It is recommended to browse this list of UI controls before creating your own custom UI control."

For KDE apps that means Kirigami and `QQC2` first (the `org.kde.desktop` style).

## Tooling and responsiveness

### QML-24: Keep every QML file free of `qmllint` warnings; fix the cause instead of silencing it.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtqml-tooling-qmllint.html, "It also warns about some QML anti-patterns."

Run `qmllint` on every QML file (`all_qmllint` with `qt_add_qml_module`). Covers unqualified access, unused imports, deprecated types, missing required properties.

### QML-25: A required suppression names its category (`// qmllint disable unqualified`) and ends with `// qmllint enable`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtqml-tooling-qmllint.html, "it is preferable to explicitly specify the warning or a list of warnings you want to disable instead of disabling all warnings."

### QML-26: Load large local images with `asynchronous: true` unless a late image would hurt the layout.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-performance.html, "Set the "asynchronous" property of the QML Image element to true to enable asynchronous loading of images from the local file system"

### QML-27: Never start a nested event loop (`QEventLoop`, `processEvents()`) from a binding or handler to wait for backend work.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-performance.html, "A pattern which is tempting, but should never be used, is creating your own QEventLoop or calling QCoreApplication::processEvents()"

Return from the call and report the result through a signal or property instead.

### QML-28: Keep business logic in the backend language and UI in QML; hand data over through required properties or singletons.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "Strongly typed languages, such as C++, are best suited for an application's business logic, the backend."
- Source: https://doc.qt.io/qt-6/qtquick-bestpractices.html, "This can be done by using required properties and setting them via QQmlApplicationEngine::setInitialProperties."

The same split applies to a Rust backend exposed through CXX-Qt.

## Window and pages

### KIRI-01: Use `Kirigami.ApplicationWindow` as the root of the application window.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "our base element, Kirigami.ApplicationWindow, which provides some basic features needed for all Kirigami applications."

### KIRI-02: Organise the UI as pages in `pageStack`, one page per task, not as one large item.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/setup-cpp/, "Most Kirigami applications are organised as a stack of pages, each page containing related components suited to a specific task."

Set the first page with `pageStack.initialPage`; push others with `pageStack.push()` or `pageStack.layers.push()`.

### KIRI-03: Define each page in its own QML file and load it with `pageStack.initialPage: Qt.resolvedUrl("StartPage.qml")` or a component.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-pages/, "You could also choose to define your page within its own QML document."
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-pages/, "to make things easier you can create different QML files for each page."

### KIRI-04: Set `title` on every page; the toolbar shows it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-pages/, "Kirigami pages also feature neat titles placed within the toolbar, quickly indicating to the user which page they are on."

Wrap the string in `i18nc("@title", ...)` (I18N-01).

### KIRI-05: Use `Kirigami.ScrollablePage` for content that can exceed the window height; use plain `Kirigami.Page` only for fixed-size content.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-pages/, "it has a fixed vertical size, so instead we can use a Kirigami.ScrollablePage, which already comes with its own built-in scrollbar."

### KIRI-06: Do not put a `ScrollView` inside a `Kirigami.ScrollablePage`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "Do not put a ScrollView inside of a Kirigami.ScrollablePage"

The direct children are already inside a `ScrollView`; a `ListView` goes straight in.

### KIRI-07: Put a non-visual helper or a centred placeholder inside the `ListView`; put search bars in the page header or footer.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "For other items, it might make sense to move them to the header or footer"

A `Kirigami.SearchField` can replace the page `titleDelegate`.

### KIRI-08: Show a `Kirigami.PlaceholderMessage` when a list is empty.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "It is possible to add a Kirigami.PlaceholderMessage with some instructions in case the list view is empty."

`visible: listView.count === 0`; use `helpfulAction` for the next step.

## Actions

### KIRI-09: Declare user actions as `Kirigami.Action` (`text`, `icon.name`, `onTriggered`) and share them between toolbar, drawer and menus.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-actions/, "A Kirigami.Action encapsulates a user interface action."

An action keeps text, icon and shortcut in one object.

### KIRI-10: Attach page actions to the page `actions` property so Kirigami places them (header on desktop, bottom on mobile).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-actions/, "the place where you put Kirigami Actions is relevant"

`actions: [ Kirigami.Action { ... } ]`.

### KIRI-11: Put global navigation and application-wide actions in a `Kirigami.GlobalDrawer`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/introduction-actions/, "Global drawers are useful for global navigation and actions."

`isMenu: true` shows it as a plain application menu.

## Forms and settings

### KIRI-12: Build a settings or input page with `Kirigami.FormLayout`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Use Kirigami.FormLayout to build your configuration pages."
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-formlayouts/, "They are optimal for settings dialogs and for large groups of controls and input fields that are related to each other."

### KIRI-13: Label each control of a form with `Kirigami.FormData.label`, not with a separate `Label` and manual alignment.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-formlayouts/, "This property lets you set the label that will be provided for the child component in question."

### KIRI-14: Start a new form section with `Kirigami.Separator` and `Kirigami.FormData.isSection: true`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-formlayouts/, "Kirigami.Separator components are best suited for starting new sections."

### KIRI-15: With Kirigami Addons, group related settings in a `FormCard.FormCard`, one card per section.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/addons-introduction/, "You can have multiple FormCards in your application to indicate different sections."

`import org.kde.kirigamiaddons.formcard as FormCard`. Needs the localization context (APP-04).

### KIRI-16: Make a `FormCard` a direct child of a `ColumnLayout`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/addons-introduction/, "Your FormCard is also expected to be a direct child of a ColumnLayout."

### KIRI-17: Do not use anchors, positioners or `Layout.*` properties on the children of a `FormCard`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/addons-introduction/, "you are expected not to use anchors or positioners"

The card lays its delegates out in source order (`FormCard.FormButtonDelegate`, `FormCard.FormSwitchDelegate`, ...).
