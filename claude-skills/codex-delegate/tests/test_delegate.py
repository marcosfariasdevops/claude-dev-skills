# SPDX-License-Identifier: GPL-3.0-or-later
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import delegate  # noqa: E402


class TiersTest(unittest.TestCase):
    def test_defaults_when_no_file(self):
        self.assertEqual(delegate.load_tiers("/nonexistent/tiers.json"), delegate.DEFAULT_TIERS)

    def test_override_merges_per_tier(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"easy": {"model": "small-model"}}, fh)
        try:
            tiers = delegate.load_tiers(fh.name)
        finally:
            os.unlink(fh.name)
        self.assertEqual(tiers["easy"], {"model": "small-model", "effort": "low"})
        self.assertEqual(tiers["hard"], delegate.DEFAULT_TIERS["hard"])

    def test_rejects_unknown_tier_and_bad_effort(self):
        for bad in ({"huge": {"model": "x"}}, {"hard": {"effort": "ultra"}},
                    {"hard": {"effort": "persistent"}}, {"easy": {"effort": "minimal"}}):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
                json.dump(bad, fh)
            try:
                with self.assertRaises(ValueError):
                    delegate.load_tiers(fh.name)
            finally:
                os.unlink(fh.name)

    def test_accepts_max_effort(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"hard": {"effort": "max"}}, fh)
        try:
            self.assertEqual(delegate.load_tiers(fh.name)["hard"]["effort"], "max")
        finally:
            os.unlink(fh.name)

    def test_path_precedence(self):
        self.assertEqual(delegate.tiers_path("a.json", {"CODEX_DELEGATE_TIERS": "b.json"}), "a.json")
        self.assertEqual(delegate.tiers_path(None, {"CODEX_DELEGATE_TIERS": "b.json"}), "b.json")
        self.assertEqual(delegate.tiers_path(None, {}, "/h"), "/h/.config/codex-delegate/tiers.json")

    def test_escalate(self):
        self.assertEqual(delegate.escalate("easy"), "medium")
        self.assertEqual(delegate.escalate("medium"), "hard")
        self.assertIsNone(delegate.escalate("hard"))


class CompanionTest(unittest.TestCase):
    def test_env_wins(self):
        self.assertEqual(delegate.find_companion({"CODEX_COMPANION": "/x.mjs"}, "/h"), "/x.mjs")

    def test_picks_highest_version(self):
        with tempfile.TemporaryDirectory() as home:
            for v in ("1.0.10", "1.0.9"):
                d = os.path.join(home, ".claude", "plugins", "cache", "openai-codex", "codex", v, "scripts")
                os.makedirs(d)
                open(os.path.join(d, "codex-companion.mjs"), "w").close()
            self.assertIn("/1.0.10/", delegate.find_companion({}, home))

    def test_none_when_missing(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertIsNone(delegate.find_companion({}, home))


class CommandTest(unittest.TestCase):
    def test_write_by_default(self):
        cmd = delegate.build_command("/c.mjs", {"model": "m", "effort": "low"}, "/w", "/p.md")
        self.assertEqual(cmd, ["node", "/c.mjs", "task", "--cwd", "/w", "--prompt-file", "/p.md",
                               "--model", "m", "--effort", "low", "--write"])

    def test_read_only_background_json(self):
        cmd = delegate.build_command("/c.mjs", {"model": "m", "effort": "high"}, "/w", "/p.md",
                                     write=False, background=True, as_json=True)
        self.assertNotIn("--write", cmd)
        self.assertEqual(cmd[-2:], ["--background", "--json"])

    def test_dry_run_prints_tier_model(self):
        with tempfile.TemporaryDirectory() as d:
            prompt = os.path.join(d, "p.md")
            open(prompt, "w").close()
            os.environ["CODEX_COMPANION"] = "/c.mjs"
            os.environ["CODEX_DELEGATE_TIERS"] = os.path.join(d, "none.json")
            out = io.StringIO()
            try:
                with redirect_stdout(out):
                    code = delegate.main(["hard", "--prompt-file", prompt, "--cwd", d, "--dry-run"])
            finally:
                del os.environ["CODEX_COMPANION"], os.environ["CODEX_DELEGATE_TIERS"]
        self.assertEqual(code, 0)
        self.assertIn("--model gpt-6.2-sol --effort high --write", out.getvalue())

    def test_next_from_top_exits_1(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(delegate.main(["--next", "hard"]), 1)
        self.assertEqual(out.getvalue().strip(), "none")


if __name__ == "__main__":
    unittest.main()
