# SPDX-License-Identifier: GPL-3.0-or-later
"""The delegate skills share their scope, check-server and ledger scripts; the copies must not drift."""
import filecmp
import os
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
SKILLS = ["claude-skills/codex-delegate", "codex-skills/claude-delegate"]
SHARED = ["scripts/scope.py", "scripts/run_check_mcp.py", "scripts/ledger.py",
          "tests/test_scope.py", "tests/test_run_check_mcp.py", "tests/test_ledger.py"]


class SharedDelegateScriptsTest(unittest.TestCase):
    def test_copies_are_identical(self):
        first, *others = SKILLS
        for rel in SHARED:
            for other in others:
                with self.subTest(file=rel, skill=other):
                    a, b = os.path.join(ROOT, first, rel), os.path.join(ROOT, other, rel)
                    self.assertTrue(filecmp.cmp(a, b, shallow=False), f"{b} differs from {a}: copy one over the other")


if __name__ == "__main__":
    unittest.main()
