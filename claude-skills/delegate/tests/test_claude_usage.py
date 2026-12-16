# SPDX-License-Identifier: GPL-3.0-or-later
import datetime
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import claude_usage  # noqa: E402


def line(msg_id, at, out, model="claude-x"):
    return json.dumps({"type": "assistant", "timestamp": at, "message": {"id": msg_id, "model": model, "usage": {
        "input_tokens": 2, "cache_creation_input_tokens": 10, "cache_read_input_tokens": 100, "output_tokens": out}}})


class UsageTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.session = os.path.join(self.dir, "s1.jsonl")
        with open(self.session, "w", encoding="utf-8") as fh:
            fh.write("\n".join([line("m1", "2026-12-15T10:00:00Z", 5), line("m1", "2026-12-15T10:00:01Z", 5),
                                 line("m2", "2026-12-15T12:00:00Z", 7), "not json",
                                 line("m4", "2026-12-15T10:00:00Z", 0, model="<synthetic>"),
                                 json.dumps({"type": "user", "message": {"content": "hi"}})]) + "\n")
        sub = os.path.join(self.dir, "s1", "subagents")
        os.makedirs(sub)
        with open(os.path.join(sub, "agent-a.jsonl"), "w", encoding="utf-8") as fh:
            fh.write(line("m3", "2026-12-15T10:30:00Z", 11, model="claude-y") + "\n")

    def test_counts_each_response_once_with_subagents(self):
        models = claude_usage.usage(claude_usage.session_files(self.session))
        self.assertEqual(models["claude-x"]["requests"], 2)
        self.assertEqual(models["claude-x"]["output_tokens"], 12)
        self.assertEqual(models["claude-y"]["output_tokens"], 11)
        self.assertNotIn("<synthetic>", models)

    def test_window(self):
        since = claude_usage.when("2026-12-15T09:00:00Z")
        until = claude_usage.when("2026-12-15T11:00:00")
        models = claude_usage.usage(claude_usage.session_files(self.session), since, until)
        self.assertEqual(sum(m["requests"] for m in models.values()), 2)

    def test_per_passed_unit_leaves_cache_reads_out(self):
        models = claude_usage.usage([self.session])
        r = claude_usage.report(models, {"units": 3, "passed": 2})
        self.assertTrue(r["estimate"])
        self.assertEqual(r["fresh_tokens"], 2 * (2 + 10) + 12)
        self.assertEqual(r["fresh_tokens_per_passed_unit"], 18)
        self.assertIsNone(claude_usage.report(models, {"units": 1, "passed": 0})["fresh_tokens_per_passed_unit"])

    def test_project_dir(self):
        self.assertEqual(claude_usage.project_dir("/home/u/my.repo", "/h"), "/h/.claude/projects/-home-u-my-repo")

    def test_naive_times_are_utc(self):
        self.assertEqual(claude_usage.when("2026-12-15T10:00:00").tzinfo, datetime.timezone.utc)


if __name__ == "__main__":
    unittest.main()
