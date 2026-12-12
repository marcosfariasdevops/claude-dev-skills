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


def write_json(data):
    fh = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    with fh:
        json.dump(data, fh)
    return fh.name


class TiersTest(unittest.TestCase):
    def test_defaults_when_no_file(self):
        self.assertEqual(delegate.load_tiers("/nonexistent/tiers.json"), delegate.DEFAULT_TIERS)

    def test_defaults_are_valid(self):
        for name, spec in delegate.DEFAULT_TIERS.items():
            with self.subTest(tier=name):
                self.assertIn(spec["effort"], delegate.EFFORTS)
                self.assertTrue(spec["model"].startswith("claude-"))

    def test_override_merges_per_tier(self):
        path = write_json({"easy": {"model": "small-model"}})
        try:
            tiers = delegate.load_tiers(path)
        finally:
            os.unlink(path)
        self.assertEqual(tiers["easy"], {"model": "small-model", "effort": delegate.DEFAULT_TIERS["easy"]["effort"]})
        self.assertEqual(tiers["hard"], delegate.DEFAULT_TIERS["hard"])

    def test_rejects_unknown_tier_and_bad_effort(self):
        for bad in ({"huge": {"model": "x"}}, {"hard": {"effort": "ultra"}},
                    {"easy": {"effort": "minimal"}}, {"medium": {"model": ""}}):
            path = write_json(bad)
            try:
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    delegate.load_tiers(path)
            finally:
                os.unlink(path)

    def test_accepts_max_effort(self):
        path = write_json({"hard": {"effort": "max"}})
        try:
            self.assertEqual(delegate.load_tiers(path)["hard"]["effort"], "max")
        finally:
            os.unlink(path)

    def test_path_precedence(self):
        self.assertEqual(delegate.tiers_path("x.json", env={"CLAUDE_DELEGATE_TIERS": "y.json"}), "x.json")
        self.assertEqual(delegate.tiers_path(None, env={"CLAUDE_DELEGATE_TIERS": "y.json"}), "y.json")
        self.assertEqual(delegate.tiers_path(None, env={}, home="/h"), "/h/.config/claude-delegate/tiers.json")

    def test_escalate(self):
        self.assertEqual(delegate.escalate("easy"), "medium")
        self.assertEqual(delegate.escalate("medium"), "hard")
        self.assertIsNone(delegate.escalate("hard"))


class CommandTest(unittest.TestCase):
    spec = {"model": "m", "effort": "high"}

    def test_write_run(self):
        cmd = delegate.build_command("claude", self.spec, "do it")
        self.assertEqual(cmd, ["claude", "-p", "--model", "m", "--effort", "high",
                               "--permission-mode", "auto", "--permission-prompts", "none", "do it"])

    def test_read_only_uses_plan_mode(self):
        cmd = delegate.build_command("claude", self.spec, "look", write=False, mode="bypassPermissions")
        self.assertEqual(cmd[cmd.index("--permission-mode") + 1], "plan")

    def test_refuses_unattended_modes(self):
        for mode in ("bypassPermissions", "manual", "plan"):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                delegate.build_command("claude", self.spec, "x", mode=mode)

    def test_json_and_budget(self):
        cmd = delegate.build_command("claude", self.spec, "x", as_json=True, budget=2.5)
        self.assertIn("--output-format", cmd)
        self.assertEqual(cmd[cmd.index("--max-budget-usd") + 1], "2.5")
        self.assertEqual(cmd[-1], "x")

    def test_settings_go_before_the_prompt(self):
        cmd = delegate.build_command("claude", self.spec, "x", settings={"a": 1})
        i = cmd.index("--settings")
        self.assertEqual(json.loads(cmd[i + 1]), {"a": 1})
        self.assertIn("--strict-mcp-config", cmd)
        self.assertEqual(cmd[-1], "x")

    def test_background(self):
        cmd = delegate.build_command("claude", self.spec, "x", background=True, as_json=True)
        self.assertEqual(cmd[1], "--bg")
        self.assertNotIn("-p", cmd)
        self.assertNotIn("--permission-prompts", cmd)
        self.assertNotIn("--output-format", cmd)


class SandboxTest(unittest.TestCase):
    def test_write_run_matches_codex_workspace_write(self):
        s = delegate.sandbox_settings("/wt", "/repo/.git")
        sb = s["sandbox"]
        self.assertTrue(sb["enabled"] and sb["failIfUnavailable"] and sb["autoAllowBashIfSandboxed"])
        self.assertFalse(sb["allowUnsandboxedCommands"])
        self.assertEqual(sb["network"], {"allowedDomains": [], "strictAllowlist": True})
        self.assertEqual(sb["filesystem"]["denyWrite"], ["/repo/.git"])
        deny = s["permissions"]["deny"]
        for rule in ("WebFetch", "WebSearch", "Bash(git commit *)", "Bash(git push *)", "Edit(//repo/.git/**)"):
            self.assertIn(rule, deny)
        self.assertNotIn("Edit(//wt/**)", deny)

    def test_read_only_run_denies_the_worktree_too(self):
        s = delegate.sandbox_settings("/wt", "/repo/.git", write=False)
        self.assertEqual(s["sandbox"]["filesystem"]["denyWrite"], ["/repo/.git", "/wt"])
        self.assertIn("Edit(//wt/**)", s["permissions"]["deny"])

    def test_outside_a_repository_and_allowed_domains(self):
        s = delegate.sandbox_settings("/wt", None, domains=["registry.npmjs.org"])
        self.assertEqual(s["sandbox"]["filesystem"]["denyWrite"], [])
        self.assertEqual(s["sandbox"]["network"]["allowedDomains"], ["registry.npmjs.org"])

    def test_git_common_dir(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(delegate.git_common_dir(d))


class MainTest(unittest.TestCase):
    def run_main(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = delegate.main(argv)
        return code, out.getvalue()

    def test_dry_run_prints_command_without_prompt_text(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
            fh.write("secret handoff text")
        try:
            code, out = self.run_main(["medium", "--prompt-file", fh.name, "--dry-run", "--tiers", "/nonexistent"])
        finally:
            os.unlink(fh.name)
        self.assertEqual(code, 0)
        spec = delegate.DEFAULT_TIERS["medium"]
        self.assertIn(f"--model {spec['model']} --effort {spec['effort']}", out)
        self.assertNotIn("secret handoff text", out)

    def test_show_tiers(self):
        code, out = self.run_main(["--show-tiers", "--tiers", "/nonexistent"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), delegate.DEFAULT_TIERS)

    def test_next(self):
        self.assertEqual(self.run_main(["--next", "easy", "--tiers", "/nonexistent"]), (0, "medium\n"))
        self.assertEqual(self.run_main(["--next", "hard", "--tiers", "/nonexistent"]), (1, "none\n"))

    def test_missing_prompt_file(self):
        code, _ = self.run_main(["easy", "--prompt-file", "/nonexistent.md", "--tiers", "/nonexistent"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
