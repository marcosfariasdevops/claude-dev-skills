import unittest

from helpers import project, run

import platform as checks  # noqa: the skill's platform.py, first on sys.path


class PlatformTest(unittest.TestCase):
    def out(self, files):
        return run(checks, [project(files)])[1]

    def test_components(self):
        out = self.out({"src/commonMain/kotlin/A.kt": """
            @Composable fun A() {
                DropdownMenu(open, close, Modifier.width(400.dp)) { LazyColumn { } }
                AlertDialog(close, Modifier.width(700.dp), confirmButton = { })
                ModalBottomSheet(close, sheetMaxWidth = Dp.Unspecified) { }
                TabRow(0) { }
                PrimaryTabRow(0) { }
                TooltipBox(p, { PlainTooltip { } }, s, enableUserInput = false) { IconButton(f) { } }
                IconButton(g) { }
                ExtendedFloatingActionButton(onClick = f) { Text("x") }
                FloatingActionButton(f, Modifier.align(Alignment.BottomEnd)) { Icon(i, d) }
                scope.launch { host.showSnackbar("m", actionLabel = "Undo", duration = SnackbarDuration.Short) }
                Box(Modifier.onPointerEvent(Enter) { })
            }
        """})
        for rule, n in [("MENU-04", 1), ("MENU-06", 1), ("DIALOG-06", 1), ("SHEET-05", 1), ("TAB-01", 1),
                        ("TIP-02", 1), ("TIP-01", 2), ("FAB-02", 1), ("SNACK-04", 1), ("DESK-13", 1)]:
            self.assertEqual(out.count(rule), n, rule + "\n" + out)

    def test_component_sizes_follow_tokens(self):
        out = self.out({"src/commonMain/kotlin/A.kt": """
            @Composable fun A() {
                Tip("a") { FilledIconButton(f, Modifier.size(48.dp)) { } }
                Tip("b") { IconButton(f, Modifier.size(40.dp)) { } }
                FloatingActionButton(f, Modifier.size(64.dp)) { Text("x") }
                LargeFloatingActionButton(f, Modifier.size(96.dp)) { Text("y") }
            }
            @Composable fun Tip(label: String, content: @Composable () -> Unit) { TooltipBox(p, { }, s) { content() } }
        """})
        self.assertEqual(out.count("SIZE-02"), 1, out)
        self.assertEqual(out.count("SIZE-01"), 1, out)

    def test_tip_01_skips_a_button_beside_its_visible_label(self):
        out = self.out({"src/commonMain/kotlin/A.kt": """
            @Composable fun A() {
                Row { Text("Rename"); IconButton(f) { Icon(i, null) } }
                IconButton(f) { Icon(i, null); Text("Add") }
                Row { IconButton(g) { Icon(i, d) } }
                Row { Column { Text("far") }; IconButton(h) { Icon(i, d) } }
            }
        """})
        self.assertEqual(out.count("TIP-01"), 2, out)

    def test_tooltip_wrapper_counts(self):
        self.assertEqual(self.out({"src/commonMain/kotlin/A.kt": """
            @Composable fun Tip(label: String, content: @Composable () -> Unit) {
                TooltipBox(p, { PlainTooltip { Text(label) } }, rememberTooltipState()) { content() }
            }
            @Composable fun B() { Tip("x") { IconButton(f) { } } }
        """}), "")

    def test_desktop_project_level_checks(self):
        out = self.out({"src/desktopMain/kotlin/Main.kt": """
            fun main() = application {
                Tray(icon, menu = { })
                Window(onCloseRequest = ::exitApplication) { App() }
            }
        """})
        for rule in ("DESK-01", "DESK-14", "DESK-22", "DESK-23", "DESK-26"):
            self.assertIn(rule, out)
        self.assertEqual(self.out({"src/desktopMain/kotlin/Main.kt": """
            fun main() = application {
                if (isTraySupported) Tray(icon, menu = { })
                Window(onCloseRequest = ::exitApplication, state = rememberWindowState()) {
                    window.minimumSize = Dimension(360, 480)
                    MenuBar { Menu("File") { } }
                    ContextMenuArea(items = { listOf() }) { }
                    VerticalScrollbar(adapter)
                }
            }
        """}), "")

    def test_desktop_project_level_findings_have_no_file(self):
        for files in ({"src/jvmMain/kotlin/Image.jvm.kt": "val x = 1\n"},
                      {"src/commonMain/kotlin/A.kt": "@Composable fun A() { Box(Modifier.pointerHoverIcon(PointerIcon.Hand)) }\n"}):
            out = self.out(files)
            self.assertIn("DESK-01", out)
            self.assertNotRegex(out, r"\.kt:1\b", out)
            self.assertIn("(project)", out)

    def test_android_only_project_is_not_a_desktop_target(self):
        self.assertEqual(self.out({"src/androidMain/kotlin/A.kt": "@Composable fun A() { LazyColumn { } }\n"}), "")

    def test_context_menu_alternatives_satisfy_desk_01(self):
        out = self.out({"src/commonMain/kotlin/A.kt": """
            @Composable fun A() { Box(Modifier.onClick(matcher = PointerMatcher.mouse(PointerButton.Secondary)) { menu = true }) }
            @Composable fun B() { VerticalScrollbar(adapter); Box(Modifier.pointerHoverIcon(PointerIcon.Hand)) }
        """})
        self.assertNotIn("DESK-01", out)
        self.assertNotIn("DESK-14", out)

    def test_desk_14_flags_a_list_without_a_scrollbar_once_the_project_has_one(self):
        out = self.out({
            "src/commonMain/kotlin/A.kt": "@Composable fun A() { Box { LazyColumn(state) { }; VerticalScrollbar(adapter) } }\n",
            "src/commonMain/kotlin/B.kt": "@Composable fun B() { Box(Modifier.pointerHoverIcon(PointerIcon.Hand)) { LazyColumn { }; Column(Modifier.verticalScroll(s)) { } } }\n",
            "src/commonMain/kotlin/C.kt": "@Composable fun C() { LazyColumn { } }\n@Composable fun Frame() { VerticalScrollbar(a) }\n",
        })
        self.assertEqual(out.count("DESK-14"), 1, out)
        self.assertIn("B.kt:1", out)

    def test_desk_14_counts_a_project_scrollbar_wrapper(self):
        out = self.out({
            "src/commonMain/kotlin/A.kt": "@Composable fun ScrollFrame(c: @Composable () -> Unit) { Box { c(); VerticalScrollbar(a) } }\n",
            "src/commonMain/kotlin/B.kt": "@Composable fun B() { ScrollFrame { LazyColumn { } } }\n",
        })
        self.assertNotIn("DESK-14", out)

    def test_desk_11_custom_click_surface_needs_a_pointer_icon(self):
        out = self.out({"src/desktopMain/kotlin/A.kt": """
            @Composable fun A() {
                Box(Modifier.pointerInput(Unit) { detectTapGestures { f() } })
                Box(Modifier.pointerHoverIcon(PointerIcon.Hand).pointerInput(Unit) { detectTapGestures { f() } })
                Box(Modifier.clickable { f() })
                Box(Modifier.pointerInput(Unit) { detectDragGestures { _, _ -> } })
            }
        """})
        self.assertEqual(out.count("DESK-11"), 1, out)

    def test_desk_20_window_without_menu_bar(self):
        window = "fun main() = application { Window(onCloseRequest = ::exitApplication, state = s) { %s } }\n"
        self.assertIn("DESK-20", self.out({"src/desktopMain/kotlin/M.kt": window % "App()"}))
        self.assertNotIn("DESK-20", self.out({"src/desktopMain/kotlin/M.kt": window % "MenuBar { Menu(\"File\") { } }"}))


if __name__ == "__main__":
    unittest.main()
