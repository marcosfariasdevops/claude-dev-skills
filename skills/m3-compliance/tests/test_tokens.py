import unittest

from helpers import project, run

import tokens

UI = "src/commonMain/kotlin/ui/Screen.kt"


class TokensTest(unittest.TestCase):
    def findings(self, files):
        return run(tokens, [project(files)])[1]

    def test_literals_in_ui_code_are_flagged_with_rule_ids(self):
        out = self.findings({UI: """
            @Composable fun Screen() {
                Text("x", color = Color(0xFF112233), fontSize = 14.sp)
                Box(Modifier.clip(RoundedCornerShape(12.dp)).background(Color.Red))
                val a by animateFloatAsState(1f, tween(300))
            }
        """})
        for rule in ("COLOR-01", "TYPE-01", "SHAPE-01", "MOTION-01"):
            self.assertIn(rule, out)
        self.assertEqual(out.count("COLOR-01"), 2)

    def test_theme_files_comments_and_media_ink_pass(self):
        out = self.findings({
            "src/commonMain/kotlin/ui/theme/Color.kt": "val Brand = Color(0xFF6750A4)\n",
            "src/commonMain/kotlin/app/Type.kt": "val T = TextStyle(fontSize = 14.sp)\n",
            UI: "@Composable fun S() {\n // Color(0xFF000000)\n Icon(tint = Color.White)\n Box(Modifier.background(Color.Transparent))\n}\n",
        })
        self.assertEqual(out, "")


if __name__ == "__main__":
    unittest.main()
