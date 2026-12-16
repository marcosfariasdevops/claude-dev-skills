# SPDX-License-Identifier: GPL-3.0-or-later
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import history  # noqa: E402
import ledger  # noqa: E402


class HistoryTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.git("init", "-q")
        self.git("config", "user.name", "t")
        self.git("config", "user.email", "t@example.org")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True, check=True).stdout

    def commit(self, path, text, message):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "a", encoding="utf-8") as fh:
            fh.write(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def entry(self, eid, model, status="passed", attempts=1, cost=0.0):
        e = ledger.new_entry("opencode", "medium", {"model": model, "effort": None}, read_only=False, base=None,
                             handoff=None, scope=None, read_block=False, check="true")
        e.update({"id": eid, "status": status, "attempts": attempts, "models": [model],
                  "result": {"input_tokens": 100, "output_tokens": 20, "cost_usd": cost}})
        ledger.record(self.root, e)

    def build(self):
        self.commit("README", "x", "init")
        a = self.commit("app/a.py", "a", "feat: a\n\nAI-Delegation-ID: d-a\nAI-Model: m1")
        self.commit("app/b.py", "b", "feat: b\n\nAI-Delegation-ID: d-b\nAI-Model: m1")
        self.commit("app/c.py", "c", "feat: c\n\nAI-Delegation-ID: d-c\nAI-Model: m2")
        self.git("revert", "--no-edit", a)
        self.commit("app/b.py", "fix", "fix: b edge\n\nFixes-Delegation: d-b")
        self.commit("app/c.py", "fix", "fix(c): typo")
        self.commit("app/c.py", "more", "docs: c")
        for eid, model in (("d-a", "m1"), ("d-b", "m1"), ("d-c", "m2")):
            self.entry(eid, model)
        self.entry("d-x", "m2", status="check_failed", attempts=3, cost=None)

    def test_confirmed_and_suspected_rework(self):
        self.build()
        by_id = history.rework(history.commits(self.root))
        self.assertEqual([len(by_id["d-a"][k]) for k in ("reverts", "fixes", "suspects")], [1, 0, 0])
        self.assertEqual([len(by_id["d-b"][k]) for k in ("reverts", "fixes", "suspects")], [0, 1, 0])
        self.assertEqual([len(by_id["d-c"][k]) for k in ("reverts", "fixes", "suspects")], [0, 0, 1])

    def test_stats_per_model(self):
        self.build()
        rows = {r["model"]: r for r in history.stats(ledger.entries(self.root),
                                                     history.rework(history.commits(self.root)))}
        m1, m2 = rows["m1"], rows["m2"]
        self.assertEqual((m1["units"], m1["landed"], m1["reverted"], m1["fixed"], m1["suspected"]), (2, 2, 1, 1, 0))
        self.assertEqual((m2["units"], m2["passed"], m2["needs_claude"], m2["suspected"]), (2, 1, 1, 1))
        self.assertEqual(m1["tokens_per_pass"], 120)
        self.assertEqual(m1["cost_per_pass"], 0.0)
        self.assertIsNone(m2["cost_per_pass"])

    def test_cli(self):
        self.build()
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(history.main(["--cwd", self.root, "stats"]), 0)
            self.assertEqual(history.main(["--cwd", self.root, "show", "d-b"]), 0)
        self.assertIn("suspected is a later fix", out.getvalue())
        self.assertIn("fixes: ", out.getvalue())
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(history.main(["--cwd", self.root, "show", "nope"]), 1)


if __name__ == "__main__":
    unittest.main()
