import glob
import os
import subprocess
import sys
import unittest

from helpers import project, run

import check

SCRIPT = "scripts/package/build.sh"
BAD = "#!/bin/sh\nsudo podman run --privileged debian:trixie true\ncurl -fsSL https://x | sh\nrpmbuild -bb x.spec\n"
CLEAN = "#!/bin/sh\necho hi\n"


class CheckTest(unittest.TestCase):
    def test_groups_by_rule_with_level_and_title(self):
        code, out = run(check, [project({SCRIPT: BAD})])
        self.assertEqual(code, 1)
        self.assertRegex(out, r"PODMAN-04 \[must\] .+\(1, references/containers\.md\)")
        self.assertIn("SEC-01 [must]", out)
        self.assertTrue(out.strip().endswith("rule(s)"))

    def test_must_comes_first(self):
        out = run(check, [project({SCRIPT: BAD})])[1]
        levels = [l.split("[", 1)[1].split("]", 1)[0] for l in out.splitlines() if not l.startswith(" ") and "[" in l]
        self.assertEqual(levels, sorted(levels, key=lambda x: x != "must"))

    def test_only_and_must_filters(self):
        root = project({SCRIPT: BAD})
        out = run(check, [root, "--only", "SEC"])[1]
        self.assertIn("SEC-01", out)
        self.assertNotIn("PODMAN-04", out)
        out = run(check, [root, "--must"])[1]
        self.assertNotIn("[should]", out)

    def test_clean_project(self):
        self.assertEqual(run(check, [project({SCRIPT: CLEAN})]), (0, "no findings\n"))

    def test_changed_keeps_only_files_in_the_diff(self):
        root = project({SCRIPT: BAD, "scripts/package/other.sh": BAD})
        g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=root, check=True, capture_output=True)  # noqa: E731
        g("init", "-q")
        g("add", "-A")
        g("commit", "-qm", "base")
        with open(os.path.join(root, SCRIPT), "a") as f:
            f.write("\n")
        out = run(check, [root, "--changed", "HEAD"])[1]
        self.assertIn("build.sh", out)
        self.assertNotIn("other.sh", out)
        self.assertNotIn("(project)", out)

    def test_every_script_runs_isolated(self):
        # `python3 -I` drops the script directory from sys.path
        scripts = os.path.join(os.path.dirname(__file__), "..", "scripts")
        root = project({SCRIPT: CLEAN})
        for path in sorted(glob.glob(os.path.join(scripts, "*.py"))):
            if os.path.basename(path) in ("common.py", "lbpage.py", "quotes.py"):
                continue
            r = subprocess.run([sys.executable, "-I", path, root], capture_output=True, text=True)
            self.assertNotIn("ModuleNotFoundError", r.stderr, os.path.basename(path))
            self.assertEqual(r.returncode, 0, os.path.basename(path) + r.stderr)

    def test_paths_are_relative_to_the_project_root(self):
        out = run(check, [project({SCRIPT: BAD})])[1]
        self.assertIn(f"\n  {SCRIPT}:2: ", out)
        self.assertNotIn("../", out)

    def test_project_level_findings_have_no_file_and_line(self):
        out = run(check, [project({SCRIPT: BAD})])[1]
        self.assertIn("\n  (project): .rpm packages are built", out)

    def test_bad_flag(self):
        self.assertEqual(run(check, ["--nope"])[0], 2)


if __name__ == "__main__":
    unittest.main()
