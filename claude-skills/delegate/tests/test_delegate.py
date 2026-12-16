# SPDX-License-Identifier: GPL-3.0-or-later
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import delegate  # noqa: E402
import ledger  # noqa: E402


def setUpModule():
    # why: main() defaults to the OpenCode engine, and these tests drive the fake Codex binary
    os.environ["DELEGATE_ENGINE"] = "codex"
    # why: a routing file in the developer's home would change which engine and model the tests get
    os.environ["DELEGATE_ROUTING"] = "/nonexistent/routing.toml"


def tearDownModule():
    os.environ.pop("DELEGATE_ENGINE", None)
    os.environ.pop("DELEGATE_ROUTING", None)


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
        self.assertEqual(delegate.tiers_path(None, {"DELEGATE_TIERS": "c.json", "CODEX_DELEGATE_TIERS": "b.json"}), "c.json")
        self.assertEqual(delegate.tiers_path(None, {}, "/h"), "/h/.config/delegate/tiers.json")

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
        self.assertIn('exec -C ', out.getvalue())
        self.assertIn('-m gpt-6.2-sol -c model_reasoning_effort="high"', out.getvalue())
        self.assertIn("-s workspace-write <handoff>", out.getvalue())

    def test_background_goes_through_the_plugin(self):
        with tempfile.TemporaryDirectory() as d:
            prompt = os.path.join(d, "p.md")
            open(prompt, "w").close()
            os.environ["CODEX_COMPANION"] = "/c.mjs"
            out = io.StringIO()
            try:
                with redirect_stdout(out):
                    code = delegate.main(["easy", "--prompt-file", prompt, "--cwd", d, "--dry-run", "--background",
                                          "--tiers", "/nonexistent"])
            finally:
                del os.environ["CODEX_COMPANION"]
        self.assertEqual(code, 0)
        self.assertIn("/c.mjs task", out.getvalue())
        self.assertIn("--background", out.getvalue())

    def test_next_from_top_exits_1(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(delegate.main(["--next", "hard"]), 1)
        self.assertEqual(out.getvalue().strip(), "none")


class ExecCommandTest(unittest.TestCase):
    spec = {"model": "m", "effort": "low"}
    plan = {"write": ["app"], "outputs": ["desktop/build"], "deny_write": ["core"], "deny_read": ["docs", "x.md"]}

    def overrides(self, cmd):
        return [cmd[i + 1] for i, c in enumerate(cmd) if c == "-c"]

    def test_unscoped_uses_the_legacy_sandbox(self):
        cmd = delegate.exec_command("codex", self.spec, "go", "/w")
        self.assertEqual(cmd[:6], ["codex", "exec", "-C", "/w", "--json", "-m"])
        self.assertIn("workspace-write", cmd)
        self.assertEqual(delegate.exec_command("codex", self.spec, "go", "/w", write=False)[-2], "read-only")
        self.assertEqual(cmd[-1], "go")

    def test_scope_becomes_a_permission_profile(self):
        cmd = delegate.exec_command("codex", self.spec, "go", "/w", plan=self.plan)
        self.assertNotIn("-s", cmd)
        parsed = tomllib.loads("\n".join(self.overrides(cmd)[2:4]).replace("permissions.delegate.filesystem",
                                                                            "fs", 1))
        self.assertEqual(parsed["default_permissions"], "delegate")
        self.assertEqual(parsed["fs"][":root"], "read")
        self.assertEqual(parsed["fs"]["/w"], {"app": "write", "desktop/build": "write", "docs": "deny",
                                              "x.md": "deny"})

    def test_read_only_scope_writes_nothing_in_the_tree(self):
        fs = delegate.filesystem_profile("/w", self.plan, write=False)
        self.assertEqual(fs["/w"], {"docs": "deny", "x.md": "deny"})

    def test_check_adds_an_approved_mcp_server(self):
        cmd = delegate.exec_command("codex", self.spec, "go", "/w", check="make test")
        joined = "\n".join(self.overrides(cmd))
        parsed = tomllib.loads(joined)
        server = parsed["mcp_servers"]["delegate_check"]
        self.assertEqual(server["args"][1:], ["/w", "make test"])
        self.assertEqual(server["default_tools_approval_mode"], "approve")


FAKE = r'''#!/usr/bin/env python3
import json, os, sys, time
with open(os.environ["FAKE_ARGV"], "w") as fh:
    json.dump(sys.argv[1:], fh)
with open(os.environ["FAKE_ARGV"] + ".all", "a") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\n")
count = os.environ["FAKE_ARGV"] + ".n"
n = int(open(count).read()) if os.path.exists(count) else 0
open(count, "w").write(str(n + 1))
print(json.dumps({"type": "thread.started", "thread_id": "t1"}), flush=True)
steps = json.loads(os.environ.get("FAKE_STEPS", "[]"))
step = steps[n] if n < len(steps) else None
if step and step[0] == "fail":
    print(json.dumps({"type": "turn.failed", "error": {"message": step[1]}}))
    sys.exit(1)
if step and step[0] == "sleep":
    time.sleep(step[1])
if step and step[0] == "text":
    os.environ["FAKE_TEXT"] = step[1]
touch = os.environ.get("FAKE_TOUCH")
if touch:
    with open(touch, "a") as fh:
        fh.write("changed")
for e in ({"type": "item.completed", "item": {"type": "command_execution", "command": "ls"}},
          {"type": "item.completed", "item": {"type": "agent_message", "text": os.environ.get("FAKE_TEXT", "done")}},
          {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 80,
                                               "output_tokens": 5}}):
    print(json.dumps(e))
'''


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def git_repo():
    root = tempfile.mkdtemp()
    subprocess.run(["git", "init", "-q", root], check=True)
    for rel in ("app/Main.kt", "core/Core.kt", "docs/guide.md", "README.md"):
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
            fh.write("x")
    subprocess.run(["git", "-C", root, "add", "-A"], check=True)
    subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i"], check=True)
    return root


class ScopedRunTest(unittest.TestCase):
    def setUp(self):
        self.root = git_repo()
        tmp = tempfile.mkdtemp()
        self.fake = os.path.join(tmp, "codex")
        with open(self.fake, "w", encoding="utf-8") as fh:
            fh.write(FAKE)
        os.chmod(self.fake, 0o755)
        self.argv_file = os.path.join(tmp, "argv.json")
        self.prompt = os.path.join(tmp, "handoff.md")
        with open(self.prompt, "w", encoding="utf-8") as fh:
            fh.write("add a thing")
        self.env = {"CODEX_BIN": self.fake, "FAKE_ARGV": self.argv_file}

    def main(self, argv, touch=None, tiers=True):
        env = dict(self.env, **({"FAKE_TOUCH": os.path.join(self.root, touch)} if touch else {}))
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        out, err = io.StringIO(), io.StringIO()
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = delegate.main(argv + ["--cwd", self.root]
                                     + ([] if "--tiers" in argv or not tiers else ["--tiers", "/nonexistent"]))
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return code, out.getvalue(), err.getvalue()

    def run_unit(self, extra, touch=None):
        return self.main(["easy", "--prompt-file", self.prompt] + extra, touch)

    def argv(self):
        with open(self.argv_file, encoding="utf-8") as fh:
            return json.load(fh)

    def test_scoped_run_is_enforced_and_recorded(self):
        code, out, _ = self.run_unit(["--write", "app", "--read", "core", "--check", "true"], touch="app/Main.kt")
        self.assertEqual(code, 0)
        self.assertIn("status: passed after 1 attempt(s)", out)
        self.assertIn("changed: app/Main.kt +1/-1", out)
        self.assertIn("\n  done\n", out)
        argv = self.argv()
        self.assertIn('default_permissions="delegate"', argv)
        profile = next(c for c in argv if c.startswith("permissions.delegate.filesystem="))
        self.assertIn('"app" = "write"', profile)
        self.assertIn('"docs" = "deny"', profile)
        self.assertNotIn('"core"', profile)
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["harness"], entry["guard"], entry["check_passed"]), ("codex", [], True))
        self.assertEqual(entry["result"]["input_tokens"], 100)
        self.assertEqual(entry["result"]["cached_tokens"], 80)
        self.assertEqual(entry["result"]["tool_calls"], 1)
        self.assertEqual(entry["result"]["session_id"], "t1")
        self.assertEqual(entry["size"]["handoff_chars"], len("add a thing"))
        self.assertGreater(entry["size"]["chars_added"], 0)

    def test_write_outside_scope_fails_the_unit(self):
        code, _, err = self.run_unit(["--write", "app"], touch="core/Core.kt")
        self.assertEqual(code, 4)
        self.assertIn("core/Core.kt", err)

    def test_failed_check_fails_the_unit(self):
        self.assertEqual(self.run_unit(["--write", "app", "--check", "false"])[0], 5)

    def test_background_refuses_a_scope(self):
        os.environ["CODEX_COMPANION"] = "/c.mjs"
        try:
            code, _, err = self.run_unit(["--write", "app", "--background"])
        finally:
            del os.environ["CODEX_COMPANION"]
        self.assertEqual(code, 2)
        self.assertIn("#76", err)

    def test_replay_with_another_effort(self):
        self.run_unit(["--write", "app"])
        first = ledger.entries(self.root)[0]
        code, _, _ = self.main(["--replay", first["id"], "--effort", "high"])
        self.assertEqual(code, 0)
        again = ledger.entries(self.root)[1]
        self.assertEqual((again["replay_of"], again["effort"], again["model"]), (first["id"], "high", first["model"]))
        self.assertTrue(again["read_block"])

    def test_failed_check_resumes_the_same_session_until_it_passes(self):
        marker = os.path.join(tempfile.mkdtemp(), "seen")
        check = f"test -f {marker} || {{ touch {marker}; echo 'error: Main.kt:3: boom'; exit 1; }}"
        code, out, _ = self.run_unit(["--write", "app", "--check", check], touch="app/Main.kt")
        self.assertEqual(code, 0)
        self.assertIn("status: passed after 2 attempt(s)", out)
        argv = self.argv()
        self.assertEqual(argv[:2], ["exec", "resume"])
        self.assertEqual(argv[-2], "t1")
        self.assertIn("error: Main.kt:3: boom", argv[-1])
        self.assertNotIn("-C", argv)
        self.assertIn('default_permissions="delegate"', argv)
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["status"], entry["attempts"], entry["result"]["input_tokens"]), ("passed", 2, 200))
        run = ledger.run_dir(self.root, entry["id"])
        self.assertIn("app/Main.kt", read(os.path.join(run, "diff.patch")))
        self.assertIn("attempt 1", read(os.path.join(run, "check.log")))
        self.assertIn("runs/", read(os.path.join(self.root, ".agent-delegate", ".gitignore")))

    def test_the_same_failure_twice_stops_the_loop(self):
        code, out, _ = self.run_unit(["--write", "app", "--check", "echo 'error: took 12 ms'; exit 1",
                                      "--max-attempts", "5"])
        self.assertEqual(code, 5)
        self.assertIn("status: no_progress after 2 attempt(s) - needs Claude", out)

    def test_max_attempts_one_runs_once(self):
        code, _, _ = self.run_unit(["--write", "app", "--check", "false", "--max-attempts", "1"])
        self.assertEqual(code, 5)
        self.assertEqual(ledger.entries(self.root)[0]["status"], "check_failed")

    def explore(self):
        report = {"summary": "Routes live in app.", "files": [{"path": "app/Main.kt", "why": "the router"}],
                  "symbols": [{"name": "route", "path": "app/Main.kt", "why": "matches paths"}],
                  "risks": ["prefix match"], "questions": [], "check": "make test"}
        os.environ["FAKE_TEXT"] = "```json\n" + json.dumps(report) + "\n```"
        try:
            return self.run_unit(["--explore"])
        finally:
            del os.environ["FAKE_TEXT"]

    def test_explore_is_read_only_with_a_schema_and_a_short_report(self):
        code, out, _ = self.explore()
        self.assertEqual(code, 0)
        argv = self.argv()
        self.assertEqual(argv[argv.index("-s") + 1], "read-only")
        self.assertTrue(argv[argv.index("--output-schema") + 1].endswith("explore-report.schema.json"))
        self.assertIn("Reply with one JSON object", argv[-1])
        self.assertIn("  route (app/Main.kt): matches paths", out)
        self.assertIn("  - prefix match", out)
        self.assertNotIn("questions:", out)
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["kind"], entry["read_only"], entry["status"]), ("explore", True, "unchecked"))
        self.assertTrue(os.path.isfile(os.path.join(ledger.run_dir(self.root, entry["id"]), "report.json")))

    def test_continue_resumes_the_exploration_session_to_implement(self):
        self.explore()
        first = ledger.entries(self.root)[0]
        code, out, _ = self.main(["--prompt-file", self.prompt, "--continue", first["id"], "--write", "app"],
                                 touch="app/Main.kt")
        self.assertEqual(code, 0)
        argv = self.argv()
        self.assertEqual((argv[:2], argv[-2], argv[-1]), (["exec", "resume"], "t1", "add a thing"))
        self.assertNotIn("--output-schema", argv)
        self.assertIn('default_permissions="delegate"', argv)
        again = ledger.entries(self.root)[1]
        self.assertEqual((again["continues"], again["kind"], again["tier"], again["model"]),
                         (first["id"], "change", first["tier"], first["model"]))

    def test_continue_refuses_another_engine_and_a_missing_entry(self):
        self.explore()
        first = ledger.entries(self.root)[0]
        code, _, err = self.main(["--prompt-file", self.prompt, "--continue", first["id"], "--engine", "opencode"])
        self.assertEqual(code, 2)
        self.assertIn("cannot move", err)
        self.assertEqual(self.main(["--prompt-file", self.prompt, "--continue", "nope"])[0], 2)

    def steps(self, steps, extra, touch=None):
        os.environ["FAKE_STEPS"] = json.dumps(steps)
        slept = []
        old_sleep, delegate.SLEEP = delegate.SLEEP, slept.append
        try:
            code, out, err = self.run_unit(extra, touch)
        finally:
            delegate.SLEEP = old_sleep
            del os.environ["FAKE_STEPS"]
        return code, out, err, slept

    def all_argv(self):
        with open(self.argv_file + ".all", encoding="utf-8") as fh:
            return [json.loads(x) for x in fh]

    def tiers(self, fallback):
        path = os.path.join(tempfile.mkdtemp(), "tiers.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"codex": {"easy": {"fallback": fallback}}}, fh)
        return ["--tiers", path]

    def test_transient_error_waits_and_retries(self):
        code, out, _, slept = self.steps([["fail", "429 Too Many Requests"]], ["--write", "app"])
        self.assertEqual((code, slept), (0, [30]))
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["status"], entry["rounds"], entry["retries"], entry["attempts"]),
                         ("unchecked", 2, 1, 1))

    def test_used_up_model_falls_back_without_waiting(self):
        code, _, err, slept = self.steps([["fail", "usage limit reached"]], ["--write", "app"] + self.tiers(["fb-1"]))
        self.assertEqual((code, slept), (0, []))
        self.assertIn("falling back to fb-1", err)
        second = self.all_argv()[1]
        self.assertEqual(second[second.index("-m") + 1], "fb-1")
        self.assertEqual(ledger.entries(self.root)[0]["models"], ["gpt-6.2-sol", "fb-1"])

    def test_retries_are_bounded_and_end_in_engine_error(self):
        code, out, _, slept = self.steps([["fail", "503 unavailable"]] * 5, ["--write", "app", "--max-retries", "2"])
        self.assertEqual((code, slept), (1, [30, 120]))
        self.assertIn("status: engine_error - needs Claude", out)
        self.assertIn("error: 503 unavailable", out)
        self.assertIn("recovered: 2 retries, models gpt-6.2-sol", out)

    def test_other_errors_are_not_retried(self):
        code, _, _, slept = self.steps([["fail", "invalid handoff"]], ["--write", "app"] + self.tiers(["fb-1"]))
        self.assertEqual((code, slept, len(self.all_argv())), (1, [], 1))

    def test_timeout_resumes_once_to_finish(self):
        code, out, _, _ = self.steps([["sleep", 5]], ["--write", "app", "--timeout", "1"])
        self.assertEqual(code, 0)
        second = self.all_argv()[1]
        self.assertEqual(second[:2], ["exec", "resume"])
        self.assertIn("time limit", second[-1])
        self.assertEqual(ledger.entries(self.root)[0]["rounds"], 2)

    def test_second_timeout_stops_the_unit(self):
        code, out, _, _ = self.steps([["sleep", 5], ["sleep", 5]], ["--write", "app", "--timeout", "1"])
        self.assertEqual(code, 124)
        self.assertIn("status: timeout", out)

    def test_lost_session_starts_fresh_with_the_last_failure(self):
        marker = os.path.join(tempfile.mkdtemp(), "seen")
        check = f"test -f {marker} || {{ touch {marker}; echo 'error: boom'; exit 1; }}"
        code, _, _, _ = self.steps([None, ["fail", "session t1 not found"]], ["--write", "app", "--check", check])
        self.assertEqual(code, 0)
        third = self.all_argv()[2]
        self.assertEqual(third[0], "exec")
        self.assertNotEqual(third[1], "resume")
        self.assertIn("An earlier round failed", third[-1])
        self.assertIn("error: boom", third[-1])

    def routed(self, extra, text=None):
        os.environ["DELEGATE_ROUTING"] = routing_file(text or ROUTING)
        try:
            return self.main(extra, tiers=False)
        finally:
            os.environ["DELEGATE_ROUTING"] = "/nonexistent/routing.toml"

    def test_routing_picks_engine_model_and_records_the_plan(self):
        code, _, _ = self.routed(["easy", "--prompt-file", self.prompt, "--write", "app"])
        self.assertEqual(code, 0)
        argv = self.argv()
        self.assertEqual((argv[argv.index("-m") + 1], argv[argv.index("-m") + 3]),
                         ("c-small", 'model_reasoning_effort="low"'))
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["plan"], entry["provider"], entry["harness"]), ("sub", "oa", "codex"))

    def test_plan_flag_switches_profile_and_engine_must_match(self):
        self.assertEqual(self.routed(["easy", "--prompt-file", self.prompt, "--plan", "other"])[0], 0)
        self.assertEqual(self.argv()[self.argv().index("-m") + 1], "c-other")
        code, _, err = self.routed(["easy", "--prompt-file", self.prompt, "--engine", "opencode"])
        self.assertEqual(code, 2)
        self.assertIn("runs tier easy on codex", err)
        code, _, err = self.routed(["hard", "--prompt-file", self.prompt])
        self.assertIn("no tier hard", err)

    def test_show_tiers_names_the_plan(self):
        code, out, _ = self.routed(["--show-tiers"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["plan"], "sub")

    def test_explore_without_routing_uses_easy_and_explore_tier_needs_routing(self):
        self.assertEqual(self.main(["--prompt-file", self.prompt, "--explore"])[0], 0)
        self.assertEqual(ledger.entries(self.root)[0]["tier"], "easy")
        code, _, err = self.main(["explore", "--prompt-file", self.prompt])
        self.assertEqual(code, 2)
        self.assertIn("needs a routing profile", err)

    def review_text(self, *blocking):
        findings = [{"file": "app/Main.kt", "line": 3, "severity": "blocking", "summary": s} for s in blocking]
        findings.append({"file": "app/Main.kt", "line": None, "severity": "minor", "summary": "naming"})
        return ["text", json.dumps({"verdict": "fail" if blocking else "pass", "findings": findings, "notes": ""})]

    def test_auto_review_skips_an_easy_unit(self):
        code, out, _, _ = self.steps([None, self.review_text()], ["--write", "app", "--check", "true"],
                                     touch="app/Main.kt")
        self.assertEqual((code, len(self.all_argv())), (0, 1))
        self.assertNotIn("review:", out)

    def test_review_round_trip_on_a_hard_unit(self):
        os.environ["FAKE_STEPS"] = json.dumps([None, self.review_text("off by one"), None, self.review_text()])
        try:
            code, out, _ = self.main(["hard", "--prompt-file", self.prompt, "--write", "app", "--check", "true"],
                                     touch="app/Main.kt")
        finally:
            del os.environ["FAKE_STEPS"]
        self.assertEqual(code, 0)
        calls = self.all_argv()
        self.assertEqual(len(calls), 4)
        review = calls[1]
        self.assertEqual(review[review.index("-s") + 1], "read-only")
        self.assertTrue(review[review.index("--output-schema") + 1].endswith("review-report.schema.json"))
        self.assertIn("app/Main.kt", review[-1])
        self.assertNotEqual(review[1], "resume")
        fix = calls[2]
        self.assertEqual((fix[:2], fix[-2]), (["exec", "resume"], "t1"))
        self.assertIn("app/Main.kt:3: off by one", fix[-1])
        self.assertNotIn("naming", fix[-1])
        self.assertIn("review: pass by gpt-6.2-sol after 2 round(s)", out)
        entry = ledger.entries(self.root)[0]
        self.assertEqual((entry["status"], entry["reviewer"]), ("passed", "codex/gpt-6.2-sol"))

    def test_review_that_keeps_failing_goes_back_to_claude(self):
        steps = [None, self.review_text("a"), None, self.review_text("still a")]
        code, out, _, _ = self.steps(steps, ["--write", "app", "--review", "always"], touch="app/Main.kt")
        self.assertEqual(code, 7)
        self.assertIn("status: review_failed", out)
        self.assertIn("1 blocking", out)
        self.assertIn("app/Main.kt:3: still a", out)

    def test_no_review_when_never_or_nothing_changed(self):
        self.steps([], ["--write", "app", "--review", "never"], touch="app/Main.kt")
        self.assertEqual(len(self.all_argv()), 1)
        self.steps([], ["--write", "app", "--review", "always"])
        self.assertEqual(len(self.all_argv()), 2)

    def test_unscoped_resume_keeps_the_sandbox_as_config(self):
        argv = delegate.codex_resume(["codex", "exec", "-C", "/w", "--json", "-m", "m", "-s", "workspace-write", "go"],
                                     "t9", "fix it")
        self.assertEqual(argv, ["codex", "exec", "resume", "--json", "-m", "m", "-c", 'sandbox_mode="workspace-write"',
                                "t9", "fix it"])


ROUTING = """
active = "sub"
[providers.oc]
engine = "opencode"
billing = "free"
[providers.paid]
engine = "opencode"
billing = "metered"
[providers.oa]
engine = "codex"
billing = "flat"
[profiles.sub]
easy = [{ provider = "oa", model = "c-small", effort = "low" }, "oa:c-backup"]
medium = ["oa:c-mid"]
explore = ["oc:opencode/e-free"]
[profiles.other]
easy = ["oa:c-other"]
"""


def routing_file(text=ROUTING):
    path = os.path.join(tempfile.mkdtemp(), "routing.toml")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class RoutingTest(unittest.TestCase):
    def test_profile_maps_tiers_to_engine_model_and_fallbacks(self):
        name, tiers = delegate.load_routing(routing_file(), env={})
        self.assertEqual(name, "sub")
        self.assertEqual(tiers["easy"], {"model": "c-small", "effort": "low", "engine": "codex", "provider": "oa",
                                         "billing": "flat", "fallback": ["c-backup"], "fallback_billing": ["flat"]})
        self.assertEqual(tiers["medium"]["effort"], "medium")
        self.assertEqual((tiers["explore"]["engine"], tiers["explore"]["effort"]), ("opencode", None))

    def test_plan_flag_then_env_then_active(self):
        path = routing_file()
        self.assertEqual(delegate.load_routing(path, env={"DELEGATE_PLAN": "other"})[0], "other")
        self.assertEqual(delegate.load_routing(path, "sub", env={"DELEGATE_PLAN": "other"})[0], "sub")
        with self.assertRaisesRegex(ValueError, "no profile 'nope'"):
            delegate.load_routing(path, "nope", env={})

    def test_bad_profiles_are_refused(self):
        head = ROUTING.split("[profiles.sub]")[0]
        for body, msg in (("easy = ['nobody:m']", "unknown provider"),
                          ("easy = ['oa:m', 'oc:opencode/x-free']", "one engine"),
                          ("huge = ['oa:m']", "unknown tier"),
                          ("easy = ['oa:<model>']", "placeholder"),
                          ("easy = [{ provider = 'oa', model = 'm', effort = 'ultra' }]", "effort")):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, msg):
                delegate.load_routing(routing_file(head + "[profiles.sub]\n" + body + "\n"), env={})
        with self.assertRaisesRegex(ValueError, "billing"):
            delegate.load_routing(routing_file(ROUTING.replace('billing = "free"', 'billing = "cheap"')), env={})

    def test_the_shipped_sample_loads_and_its_placeholders_are_refused(self):
        sample = os.path.join(os.path.dirname(__file__), "..", "templates", "routing.toml")
        name, tiers = delegate.load_routing(sample, env={})
        self.assertEqual(name, "free")
        self.assertTrue(all(delegate.is_free(t["model"]) for t in tiers.values()))
        self.assertEqual(tiers["easy"]["model"], delegate.OPENCODE_TIERS["easy"]["model"])
        with self.assertRaisesRegex(ValueError, "placeholder"):
            delegate.load_routing(sample, "go", env={})
        self.assertEqual(delegate.load_routing(sample, "codex", env={})[1]["hard"]["effort"], "high")

    def test_metered_models_need_allow_paid(self):
        spec = {"model": "m", "billing": "flat", "provider": "p", "fallback": ["x"], "fallback_billing": ["metered"]}
        with self.assertRaisesRegex(ValueError, "allow-paid"):
            delegate.check_billing(spec)
        delegate.check_billing(spec, allow_paid=True)
        delegate.check_billing({"model": "legacy"})


class CommitTest(unittest.TestCase):
    def setUp(self):
        self.case = ScopedRunTest("run")
        self.case.setUp()
        self.root = self.case.root
        for key, value in (("user.name", "Dev"), ("user.email", "dev@example.org")):
            subprocess.run(["git", "-C", self.root, "config", key, value], check=True)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True).stdout

    def test_passed_unit_is_committed_with_trailers_on_its_branch(self):
        self.git("checkout", "-q", "-b", "feat/1-thing")
        code, out, _ = self.case.run_unit(["--write", "app", "--check", "true", "--commit", "feat(app): a thing",
                                           "--commit-body", "Refs #1", "--orchestrator", "claude-code/opus"],
                                          touch="app/Main.kt")
        self.assertEqual(code, 0)
        self.assertIn("commit: ", out)
        msg = self.git("log", "-1", "--format=%B")
        entry = ledger.entries(self.root)[0]
        for line in ("feat(app): a thing", "Refs #1", "AI-Executor: codex", "AI-Model: gpt-6.2-sol",
                     "AI-Orchestrator: claude-code/opus", f"AI-Delegation-ID: {entry['id']}", "AI-Attempts: 1",
                     "AI-Validation: passed"):
            self.assertIn(line, msg)
        self.assertNotIn("Co-authored-by", msg)
        self.assertEqual(self.git("log", "-1", "--format=%an"), "Dev\n")
        files = self.git("show", "--name-only", "--format=", "HEAD").split()
        self.assertIn("app/Main.kt", files)
        self.assertIn(".agent-delegate/ledger.jsonl", files)
        self.assertNotIn(f".agent-delegate/handoffs/{entry['handoff']}.md", files)
        self.assertTrue(os.path.isfile(ledger.handoff_path(self.root, entry["handoff"])))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_protected_branch_is_not_committed_to(self):
        branch = self.git("rev-parse", "--abbrev-ref", "HEAD").strip()
        self.assertIn(branch, delegate.PROTECTED)
        code, out, _ = self.case.run_unit(["--write", "app", "--commit", "feat: x"], touch="app/Main.kt")
        self.assertEqual(code, 6)
        self.assertIn(f"commit: not made: not committing on '{branch}'", out)

    def test_failed_unit_is_not_committed(self):
        self.git("checkout", "-q", "-b", "feat/2")
        head = self.git("rev-parse", "HEAD")
        code, _, _ = self.case.run_unit(["--write", "app", "--check", "false", "--max-attempts", "1",
                                         "--commit", "feat: x"], touch="app/Main.kt")
        self.assertEqual((code, self.git("rev-parse", "HEAD")), (5, head))

    def test_trailers_add_configured_identities_and_keep_existing_ones(self):
        entry = {"id": "e1", "harness": "opencode", "model": "glm-x", "models": ["glm-x", "free-y"],
                 "provider": "go", "attempts": 2, "status": "passed"}
        pairs = delegate.trailers(entry, "claude-code/opus", {"go": {"name": "GLM", "email": "glm@example.org"}})
        self.assertIn(("Co-authored-by", "GLM <glm@example.org>"), pairs)
        self.assertIn(("AI-Model", "go/glm-x"), pairs)
        self.assertIn(("AI-Model", "go/free-y"), pairs)
        msg = delegate.with_trailers(self.root, "feat: x\n\nCo-authored-by: GLM <glm@example.org>\n", pairs)
        self.assertEqual(msg.count("Co-authored-by: GLM <glm@example.org>"), 1)
        self.assertIn("AI-Attempts: 2", msg)

    def test_fixes_adds_a_trailer(self):
        self.git("checkout", "-q", "-b", "fix/3")
        code, _, _ = self.case.run_unit(["--write", "app", "--commit", "fix: x", "--fixes", "d-old"],
                                        touch="app/Main.kt")
        self.assertEqual(code, 0)
        self.assertIn("Fixes-Delegation: d-old", self.git("log", "-1", "--format=%B"))

    def test_trailers_flag_prints_them_for_a_manual_commit(self):
        self.case.run_unit(["--write", "app"], touch="app/Main.kt")
        entry = ledger.entries(self.root)[0]
        code, out, _ = self.case.main(["--trailers", entry["id"]])
        self.assertEqual(code, 0)
        self.assertIn(f"AI-Delegation-ID: {entry['id']}", out)
        self.assertIn("AI-Validation: unchecked", out)


class UnitTest(unittest.TestCase):
    def setUp(self):
        self.case = ScopedRunTest("run")
        self.case.setUp()
        self.root = self.case.root
        self.dir = tempfile.mkdtemp()

    def unit(self, body, name="u.toml"):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        return path

    def test_contract_runs_like_its_flags_and_is_recorded(self):
        with open(os.path.join(self.dir, "h.md"), "w", encoding="utf-8") as fh:
            fh.write("the handoff")
        path = self.unit('id = "u1"\ntier = "easy"\nhandoff_file = "h.md"\nwrite = ["app"]\ncheck = "true"\n')
        code, out, _ = self.case.main(["--unit", path], touch="app/Main.kt")
        self.assertEqual(code, 0)
        self.assertEqual(self.case.argv()[-1], "the handoff")
        [entry] = ledger.entries(self.root)
        self.assertEqual((entry["unit"], entry["tier"], entry["scope"]["write"], entry["check"]),
                         ("u1", "easy", ["app"], "true"))

    def test_flags_beside_the_unit_win(self):
        path = self.unit('id = "u2"\ntier = "easy"\nhandoff = "inline"\nmodel = "from-file"\n')
        self.case.main(["--unit", path, "--model", "from-flag"])
        argv = self.case.argv()
        self.assertEqual((argv[argv.index("-m") + 1], argv[-1]), ("from-flag", "inline"))

    def test_bad_contracts_are_refused(self):
        for body, msg in (('id = "x"\ntier = "easy"\nhandoff = "h"\ntypo = 1\n', "unknown key"),
                          ('tier = "easy"\nhandoff = "h"\n', "id is required"),
                          ('id = "a b"\ntier = "easy"\nhandoff = "h"\n', "may hold only"),
                          ('id = "x"\ntier = "easy"\n', "one of them"),
                          ('id = "x"\ntier = "easy"\nhandoff = "h"\non_fail = "retry"\n', "on_fail")):
            with self.subTest(msg=msg):
                code, _, err = self.case.main(["--unit", self.unit(body)])
                self.assertEqual(code, 2)
                self.assertIn(msg, err)

    def test_continue_names_a_unit(self):
        self.case.main(["--unit", self.unit('id = "look"\ntier = "easy"\nhandoff = "find it"\nexplore = true\n')])
        code, _, _ = self.case.main(["--unit", self.unit('id = "do"\ntier = "easy"\nhandoff = "do it"\n'
                                                         'continue = "look"\nwrite = ["app"]\n', "do.toml")])
        self.assertEqual(code, 0)
        self.assertEqual(self.case.argv()[:2], ["exec", "resume"])
        self.assertEqual(ledger.entries(self.root)[1]["continues"], ledger.entries(self.root)[0]["id"])

    def test_next_tier_reruns_once_per_tier_with_the_failure(self):
        body = ('id = "esc"\ntier = "medium"\nhandoff = "fix it"\nwrite = ["app"]\nmax_attempts = 1\n'
                'check = "echo error: still broken; exit 1"\non_fail = "next-tier"\n')
        code, _, err = self.case.main(["--unit", self.unit(body)])
        self.assertEqual(code, 5)
        self.assertIn("failed at medium; running it again at hard", err)
        tiers = [e["tier"] for e in ledger.entries(self.root)]
        self.assertEqual(tiers, ["medium", "hard"])
        last = self.case.argv()[-1]
        self.assertIn("fix it", last)
        self.assertIn("ended as check_failed", last)
        self.assertIn("error: still broken", last)


class JobTest(unittest.TestCase):
    def setUp(self):
        self.case = ScopedRunTest("run")
        self.case.setUp()
        self.root = self.case.root

    def submit(self, extra, steps=()):
        os.environ["FAKE_STEPS"] = json.dumps(list(steps))
        try:
            code, out, _ = self.case.run_unit(["--write", "app", "--submit"] + extra, touch="app/Main.kt")
        finally:
            del os.environ["FAKE_STEPS"]
        self.assertEqual(code, 0)
        return out.split()[1]

    def test_submit_returns_at_once_and_wait_prints_the_result(self):
        job = self.submit(["--check", "true"])
        code, out, _ = self.case.main(["--wait", job])
        self.assertEqual(code, 0)
        self.assertIn(f"job {job}: done, exit 0", out)
        self.assertIn("status: passed after 1 attempt(s)", out)
        [entry] = ledger.entries(self.root)
        self.assertEqual(entry["job"], job)
        import jobs
        self.assertEqual(jobs.read(self.root, job)["entries"], [entry["id"]])
        self.assertIn(job, self.case.main(["--jobs"])[1])

    def test_failed_job_keeps_its_exit_code(self):
        job = self.submit(["--check", "false", "--max-attempts", "1"])
        self.assertEqual(self.case.main(["--wait", job])[0], 5)

    def test_cancel_stops_the_job_and_its_engine(self):
        job = self.submit([], steps=[["sleep", 30]])
        import jobs
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not os.path.exists(self.case.argv_file + ".n"):
            time.sleep(0.1)
        code, out, _ = self.case.main(["--cancel", job])
        self.assertIn("cancelled", out)
        state = jobs.read(self.root, job)
        self.assertEqual(state["status"], "cancelled")
        self.assertFalse(jobs.alive(state["pid"]))
        fakes = subprocess.run(["pgrep", "-f", self.case.fake], capture_output=True, text=True).stdout.split()
        self.assertEqual(fakes, [])

    def test_collect_does_not_wait_and_retry_runs_again(self):
        job = self.submit([], steps=[["sleep", 3]])
        code, out, _ = self.case.main(["--collect", job])
        self.assertIn(f"job {job}: running", out)
        self.case.main(["--wait", job])
        code, out, _ = self.case.main(["--retry", job])
        again = out.split()[1]
        self.assertNotEqual(again, job)
        self.assertEqual(self.case.main(["--wait", again])[0], 0)
        self.assertEqual(len(ledger.entries(self.root)), 2)

    def test_a_dead_job_reads_as_lost(self):
        import jobs
        jobs.write(self.root, "j1", job="j1", pid=2 ** 22 + 7, status="running")
        self.assertEqual(jobs.read(self.root, "j1")["status"], "lost")
        self.assertEqual(self.case.main(["--wait", "j1"])[0], 1)
        self.assertEqual(self.case.main(["--collect", "nope"])[0], 2)


class BatchTest(unittest.TestCase):
    def setUp(self):
        self.case = ScopedRunTest("run")
        self.case.setUp()
        self.root = self.case.root
        self.dir = tempfile.mkdtemp()

    def unit(self, uid, check="true", deps=(), extra=""):
        path = os.path.join(self.dir, f"{uid}.toml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f'id = "{uid}"\ntier = "easy"\nhandoff = "do {uid}"\nwrite = ["app"]\ncheck = "{check}"\n'
                     f'max_attempts = 1\ndepends_on = {json.dumps(list(deps))}\n{extra}')
        return path

    def test_units_run_after_their_dependencies_and_failures_block_dependents(self):
        self.unit("a")
        self.unit("b", deps=["a"])
        self.unit("c", check="false")
        self.unit("d", deps=["c"])
        code, out, err = self.case.main(["--batch", self.dir, "--parallel", "3"], touch="app/Main.kt")
        self.assertEqual(code, 1)
        self.assertIn("batch ", out)
        self.assertIn("passed 2, failed 1, blocked 1", out)
        self.assertIn("  b: passed  status: passed", out)
        self.assertIn("  c: failed (exit 5)", out)
        self.assertIn("  d: blocked", out)
        units = [e["unit"] for e in ledger.entries(self.root)]
        self.assertLess(units.index("a"), units.index("b"))
        self.assertNotIn("d", units)

    def test_plan_refuses_cycles_unknown_dependencies_and_duplicates(self):
        self.unit("a", deps=["b"])
        self.unit("b", deps=["a"])
        code, _, err = self.case.main(["--batch", self.dir])
        self.assertEqual(code, 2)
        self.assertIn("dependency cycle among a, b", err)
        with self.assertRaisesRegex(ValueError, "not in the batch"):
            delegate.batch_plan([self.unit("x", deps=["nope"])], self.root)
        dup = os.path.join(self.dir, "x2.toml")
        with open(dup, "w", encoding="utf-8") as fh:
            fh.write('id = "x"\ntier = "easy"\nhandoff = "h"\n')
        with self.assertRaisesRegex(ValueError, "unit x is in"):
            delegate.batch_plan([os.path.join(self.dir, "x.toml"), dup], self.root)

    def test_clash(self):
        u = lambda tree, write=None: {"tree": tree, "write": write}  # noqa: E731
        self.assertTrue(delegate.clash(u("/t"), u("/t", ["a"])))
        self.assertTrue(delegate.clash(u("/t1", ["app/"]), u("/t2", ["app/feed"])))
        self.assertFalse(delegate.clash(u("/t1", ["app"]), u("/t2", ["application"])))
        self.assertFalse(delegate.clash(u("/t1"), u("/t2", ["app"])))

    def test_batch_flags_drop_its_own(self):
        self.assertEqual(delegate.batch_flags(["--batch", "a", "b", "--parallel", "2", "--cwd", "/x", "--plan", "go"]),
                         ["--plan", "go"])

    def test_submitted_batch_runs_detached(self):
        self.unit("a")
        code, out, _ = self.case.main(["--batch", self.dir, "--submit"], touch="app/Main.kt")
        job = out.split()[1]
        code, out, _ = self.case.main(["--wait", job])
        self.assertEqual(code, 0)
        self.assertIn("passed 1, failed 0, blocked 0", out)


class FailureTest(unittest.TestCase):
    def test_classify(self):
        c = delegate.classify_failure
        self.assertEqual(c("provider.free-limit Free usage limit reached"), "limit")
        self.assertEqual(c("429 rate limit exceeded"), "transient")
        self.assertEqual(c("stream disconnected before completion"), "transient")
        self.assertEqual(c("Session ses_9 not found"), "session")
        self.assertEqual(c("syntax error in prompt"), "other")
        self.assertEqual(c(None), "other")

    def test_backoff(self):
        self.assertEqual([delegate.backoff(i) for i in range(5)], [30, 120, 480, 480, 480])
        self.assertEqual(delegate.backoff(0, 12.5), 12)

    def test_opencode_fallbacks_must_be_free(self):
        d = tempfile.mkdtemp()
        prompt, tiers = os.path.join(d, "p.md"), os.path.join(d, "tiers.json")
        open(prompt, "w").close()
        with open(tiers, "w", encoding="utf-8") as fh:
            json.dump({"opencode": {"easy": {"fallback": ["opencode/x-free", "opencode/paid"]}}}, fh)
        err = io.StringIO()
        with redirect_stderr(err), redirect_stdout(io.StringIO()):
            code = delegate.main(["easy", "--engine", "opencode", "--prompt-file", prompt, "--cwd", d,
                                  "--tiers", tiers, "--dry-run"])
        self.assertEqual(code, 2)
        self.assertIn("opencode/paid is not a free OpenCode model", err.getvalue())


class ReviewTest(unittest.TestCase):
    def test_verdict(self):
        self.assertEqual(delegate.review_verdict(None), ("unclear", []))
        self.assertEqual(delegate.review_verdict({"verdict": "fail", "findings": [{"severity": "minor"}]}),
                         ("pass", []))
        bad = {"severity": "blocking", "summary": "x"}
        self.assertEqual(delegate.review_verdict({"verdict": "pass", "findings": [bad]}), ("fail", [bad]))

    def test_prompt_cuts_a_long_diff_and_names_the_files(self):
        text = delegate.review_prompt("do it", None, "+" * (delegate.REVIEW_DIFF_LIMIT + 10), ["a.py", "b.py"])
        self.assertIn("No check was given.", text)
        self.assertIn("read the changed files themselves: a.py, b.py", text)
        self.assertLess(len(text), delegate.REVIEW_DIFF_LIMIT + 3000)


class ReportTest(unittest.TestCase):
    def test_parse_report_takes_json_in_a_fence_or_around_text(self):
        self.assertEqual(delegate.parse_report('```json\n{"summary": "s"}\n```'), {"summary": "s"})
        self.assertEqual(delegate.parse_report('Here: {"summary": "s"} done'), {"summary": "s"})
        self.assertIsNone(delegate.parse_report("no json here"))
        self.assertIsNone(delegate.parse_report("[1, 2]"))

    def test_render_caps_lists(self):
        data = {"summary": "s", "files": [{"path": f"f{i}", "why": "w"} for i in range(30)], "check": None}
        lines = delegate.render_report(data, items=3).splitlines()
        self.assertEqual(lines, ["s", "files:", "  f0: w", "  f1: w", "  f2: w"])


class CheckOutputTest(unittest.TestCase):
    def test_filter_keeps_errors_and_the_tail_once(self):
        noise = [f"compiling {i}" for i in range(100)]
        out = "\n".join(noise[:10] + ["src/a.rs:4:2: error: no field"] + noise[10:] + ["FAILED"])
        got = delegate.filter_check(out, tail=5).splitlines()
        self.assertEqual(got[0], "src/a.rs:4:2: error: no field")
        self.assertEqual(got[-1], "FAILED")
        self.assertEqual(len(got), 6)

    def test_filter_caps_its_size(self):
        self.assertLessEqual(len(delegate.filter_check("error " * 5000, limit=100)), 105)

    def test_signature_ignores_numbers_but_not_messages(self):
        sig = delegate.failure_signature
        self.assertEqual(sig("error: x took 12 ms"), sig("error: x took 31 ms"))
        self.assertNotEqual(sig("error: x"), sig("error: y"))

    def test_summary_shortens_a_long_report(self):
        entry = {"id": "r1", "harness": "codex", "model": "m", "effort": "low", "tier": "easy", "attempts": 1,
                 "status": "passed", "check": "make", "check_passed": True, "scope": None,
                 "result": {"secs": 1, "input_tokens": 1, "cached_tokens": 0, "output_tokens": 1}}
        text = "\n".join(f"line {i}" for i in range(40))
        out = delegate.summary(entry, "", text, "runs/r1")
        self.assertIn("... 30 more lines in report.md", out)
        self.assertIn("changed: nothing", out)
        self.assertIn("line 39", delegate.summary(entry, "", text, "runs/r1", full=True))
        entry.update({"check_passed": None, "status": "engine_error", "error": "429 limit"})
        out = delegate.summary(entry, "", "", "runs/r1")
        self.assertIn("check: not run  make", out)
        self.assertIn("error: 429 limit", out)


class OpenCodeEngineTest(unittest.TestCase):
    def test_default_tiers_are_all_free(self):
        for name, spec in delegate.load_tiers(None, "opencode").items():
            with self.subTest(tier=name):
                self.assertTrue(delegate.is_free(spec["model"]))

    def test_free_check(self):
        self.assertTrue(delegate.is_free("opencode/hy4-flash-free"))
        self.assertTrue(delegate.is_free("opencode/big-pickle"))
        self.assertFalse(delegate.is_free("opencode/claude-haiku-5-5"))
        with self.assertRaises(ValueError):
            delegate.check_free({"model": "opencode/claude-haiku-5-5"})

    def test_per_engine_override_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"opencode": {"easy": {"model": "opencode/x-free"}}, "codex": {"easy": {"model": "c"}}}, fh)
        try:
            self.assertEqual(delegate.load_tiers(fh.name, "opencode")["easy"]["model"], "opencode/x-free")
            self.assertEqual(delegate.load_tiers(fh.name, "codex")["easy"]["model"], "c")
        finally:
            os.unlink(fh.name)

    def test_flat_file_is_codex_only(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"easy": {"model": "c"}}, fh)
        try:
            self.assertEqual(delegate.load_tiers(fh.name, "codex")["easy"]["model"], "c")
            self.assertEqual(delegate.load_tiers(fh.name, "opencode"), delegate.OPENCODE_TIERS)
        finally:
            os.unlink(fh.name)

    def test_sandbox_binds_only_the_scope(self):
        with tempfile.TemporaryDirectory(dir=os.path.expanduser("~")) as cwd:
            os.makedirs(os.path.join(cwd, "src"))
            os.makedirs(os.path.join(cwd, "docs"))
            plan = {"write": ["src"], "outputs": [], "deny_write": [], "deny_read": ["docs"]}
            cmd = delegate.sandbox_prefix(cwd, plan, home="/nonexistent")
            self.assertEqual(cmd[:4], ["bwrap", "--ro-bind", "/", "/"])
            self.assertIn(["--bind", os.path.join(cwd, "src"), os.path.join(cwd, "src")],
                          [cmd[i:i + 3] for i in range(len(cmd))])
            self.assertNotIn(["--bind", cwd, cwd], [cmd[i:i + 3] for i in range(len(cmd))])
            self.assertIn(["--tmpfs", os.path.join(cwd, "docs")], [cmd[i:i + 2] for i in range(len(cmd))])

    def test_sandbox_without_scope_binds_the_worktree_and_read_only_binds_nothing(self):
        with tempfile.TemporaryDirectory(dir=os.path.expanduser("~")) as cwd:
            rw = delegate.sandbox_prefix(cwd, None, home="/nonexistent")
            self.assertIn(["--bind", cwd, cwd], [rw[i:i + 3] for i in range(len(rw))])
            ro = delegate.sandbox_prefix(cwd, None, write=False, home="/nonexistent")
            self.assertNotIn("--bind", ro)

    def test_command_runs_standalone_with_the_handoff_last(self):
        cmd = delegate.opencode_command("opencode", {"model": "opencode/big-pickle"}, "do it", "/w", sandbox=False)
        self.assertEqual(cmd[:3], ["opencode", "run", "--standalone"])
        self.assertEqual(cmd[-1], "do it")
        self.assertIn("opencode/big-pickle", cmd)
        again = delegate.opencode_command("opencode", {"model": "m"}, "fix", "/w", sandbox=False, session="ses_1")
        self.assertEqual(again[-3:], ["-s", "ses_1", "fix"])

    def test_parse_events(self):
        lines = [
            {"type": "step_start", "sessionID": "ses_1", "part": {}},
            {"type": "tool_use", "sessionID": "ses_1", "part": {"tool": "write"}},
            {"type": "step_finish", "sessionID": "ses_1", "part": {"cost": 0, "tokens": {
                "input": 10, "output": 2, "reasoning": 3, "cache": {"read": 5, "write": 0}}}},
            {"type": "text", "sessionID": "ses_1", "part": {"text": "done"}},
            {"type": "step_finish", "sessionID": "ses_1", "part": {"cost": 0, "tokens": {
                "input": 1, "output": 1, "reasoning": 0, "cache": {"read": 2, "write": 0}}}},
        ]
        got = delegate.parse_opencode_events("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
        self.assertEqual(got, {"input_tokens": 11, "cached_tokens": 7, "output_tokens": 6, "cost_usd": 0.0,
                               "turns": 2, "tool_calls": 1, "session_id": "ses_1", "text": "done",
                               "error": None, "retry_after": None})

    def test_parse_events_keeps_the_engine_error(self):
        line = {"type": "error", "sessionID": "ses_1", "error": {"type": "provider.free-limit",
                                                                 "message": "Free usage limit reached."}}
        got = delegate.parse_opencode_events(json.dumps(line))
        self.assertEqual(got["error"], "provider.free-limit Free usage limit reached.")
        line["error"]["retryAfterMs"] = 3846000
        self.assertEqual(delegate.parse_opencode_events(json.dumps(line))["retry_after"], 3846)
        failed = {"type": "turn.failed", "error": {"message": "stream disconnected"}}
        self.assertEqual(delegate.parse_events(json.dumps(failed))["error"], "stream disconnected")


if __name__ == "__main__":
    unittest.main()
