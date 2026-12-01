import glob
import os
import subprocess
import sys
import unittest

from helpers import project, run

import check

UI = "src/qml/Main.qml"
BAD = 'import QtQuick\nimport org.kde.kirigami as Kirigami\nKirigami.Page {\n    title: "Devices"\n    Rectangle { color: "#ff0000" }\n}\n'
CLEAN = "import QtQuick\nItem {}\n"


class CheckTest(unittest.TestCase):
    def test_groups_by_rule_with_level_and_title(self):
        code, out = run(check, [project({UI: BAD})])
        self.assertEqual(code, 1)
        self.assertRegex(out, r"COLOR-01 \[must\] .+\(1, references/style\.md\)")
        self.assertIn("I18N-01 [must]", out)
        self.assertTrue(out.strip().endswith("rule(s)"))

    def test_must_comes_first(self):
        out = run(check, [project({UI: BAD})])[1]
        levels = [l.split("[", 1)[1].split("]", 1)[0] for l in out.splitlines() if not l.startswith(" ") and "[" in l]
        self.assertEqual(levels, sorted(levels, key=lambda x: x != "must"))

    def test_only_and_must_filters(self):
        root = project({UI: BAD})
        out = run(check, [root, "--only", "COLOR"])[1]
        self.assertIn("COLOR-01", out)
        self.assertNotIn("I18N-01", out)
        out = run(check, [root, "--must"])[1]
        self.assertNotIn("[should]", out)

    def test_clean_project(self):
        self.assertEqual(run(check, [project({UI: CLEAN})]), (0, "no findings\n"))

    def test_changed_keeps_only_files_in_the_diff(self):
        root = project({UI: BAD, "src/qml/Other.qml": BAD})
        g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=root, check=True, capture_output=True)  # noqa: E731
        g("init", "-q")
        g("add", "-A")
        g("commit", "-qm", "base")
        with open(os.path.join(root, UI), "a") as f:
            f.write("\n")
        out = run(check, [root, "--changed", "HEAD"])[1]
        self.assertIn("Main.qml", out)
        self.assertNotIn("Other.qml", out)
        self.assertNotIn("(project)", out)

    def test_every_script_runs_isolated(self):
        # `python3 -I` drops the script directory from sys.path
        scripts = os.path.join(os.path.dirname(__file__), "..", "scripts")
        root = project({UI: CLEAN})
        for path in sorted(glob.glob(os.path.join(scripts, "*.py"))):
            if os.path.basename(path) in ("qml.py", "kdepage.py"):
                continue
            r = subprocess.run([sys.executable, "-I", path, root], capture_output=True, text=True)
            self.assertNotIn("ModuleNotFoundError", r.stderr, os.path.basename(path))
            self.assertEqual(r.returncode, 0, os.path.basename(path) + r.stderr)

    def test_paths_are_relative_to_the_project_root(self):
        out = run(check, [project({UI: BAD})])[1]
        self.assertIn(f"\n  {UI}:5: ", out)
        self.assertNotIn("../", out)

    def test_project_level_findings_have_no_file_and_line(self):
        out = run(check, [project({UI: BAD})])[1]
        self.assertIn("\n  (project): no .desktop file", out)

    def test_bad_flag(self):
        self.assertEqual(run(check, ["--nope"])[0], 2)


if __name__ == "__main__":
    unittest.main()
