import os
import subprocess
import unittest

from helpers import project, run

import check

UI = "src/commonMain/kotlin/ui/A.kt"
BAD = "@Composable fun A(modifier: Modifier) { Box(Modifier.background(Color(0xFF112233)).then(modifier)) }\n"


class CheckTest(unittest.TestCase):
    def test_groups_by_rule_with_level_and_title(self):
        code, out = run(check, [project({UI: BAD})])
        self.assertEqual(code, 1)
        self.assertRegex(out, r"COLOR-01 \[must\] .+\(1, references/foundations\.md\)")
        self.assertIn("API-04 [must]", out)
        self.assertTrue(out.strip().endswith("rule(s)"))

    def test_only_and_must_filters(self):
        root = project({UI: BAD})
        out = run(check, [root, "--only", "COLOR"])[1]
        self.assertIn("COLOR-01", out)
        self.assertNotIn("API-0", out)

    def test_clean_project(self):
        self.assertEqual(run(check, [project({UI: "val x = 1\n"})]), (0, "no findings\n"))

    def test_changed_keeps_only_files_in_the_diff(self):
        root = project({UI: BAD, "src/commonMain/kotlin/ui/B.kt": BAD.replace("fun A", "fun B")})
        g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=root, check=True, capture_output=True)  # noqa: E731
        g("init", "-q")
        g("add", "-A")
        g("commit", "-qm", "base")
        with open(os.path.join(root, UI), "a") as f:
            f.write("\n")
        out = run(check, [root, "--changed", "HEAD"])[1]
        self.assertIn("A.kt", out)
        self.assertNotIn("B.kt", out)

    def test_bad_flag(self):
        self.assertEqual(run(check, ["--nope"])[0], 2)


if __name__ == "__main__":
    unittest.main()
