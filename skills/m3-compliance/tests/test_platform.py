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
                    ContextMenuArea(items = { listOf() }) { }
                    VerticalScrollbar(adapter)
                }
            }
        """}), "")


if __name__ == "__main__":
    unittest.main()
