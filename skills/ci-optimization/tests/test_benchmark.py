import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import benchmark  # noqa: E402
import ledger  # noqa: E402
import timings  # noqa: E402

START = 1_800_000_000


def job(rid, number, name, start, seconds, steps=()):
    """A job as the API answers it; seconds None is a skipped job."""
    return {"id": rid * 100 + number * 10 + len(name), "name": name, "run_attempt": number, "created_at": timings.iso(start), "started_at": timings.iso(start),
            "completed_at": timings.iso(start + (seconds or 0)), "conclusion": "skipped" if seconds is None else "success",
            "runner_id": None if seconds is None else 1,
            "steps": [{"name": n, "started_at": timings.iso(start), "completed_at": timings.iso(start + (s or 0)),
                       "conclusion": "skipped" if s is None else "success"} for n, s in steps]}


class FakeForge:
    """One run (id 7) whose attempts last the seconds given, first attempt first; a rerun takes the next one."""

    def __init__(self, attempts, event="pull_request", merged=None, busy=0, conclusions=(), log="Cache restored from key: k"):
        self.attempts, self.event, self.merged, self.busy, self.conclusions = attempts, event, merged, busy, conclusions
        self.done, self.sleeps, self.deleted, self.others, self.caches = 1, 0, [], [], []
        self.log = log

    def run(self, number):
        start = START + number * 10_000
        return {"id": 7, "path": ".github/workflows/ci.yml", "event": self.event, "head_branch": "x", "head_sha": "abc", "status": "completed",
                "conclusion": dict(self.conclusions).get(number, "success"), "run_attempt": number, "created_at": timings.iso(START),
                "run_started_at": timings.iso(start), "updated_at": timings.iso(start + 900)}

    def jobs(self, number):
        spec = self.attempts[number - 1]
        spec = spec if isinstance(spec, dict) else {"checks": 10, "tests": spec}
        return [job(7, number, n, START + number * 10_000, *(s if isinstance(s, tuple) else (s,))) for n, s in spec.items()]

    def api(self, argv):
        path = argv[2].removeprefix("repos/o/r/")
        if path.startswith("actions/runs/7/attempts/"):
            number = int(path.split("/")[4].split("?")[0])
            return {"jobs": self.jobs(number)} if "/jobs" in path else self.run(number)
        if path == "actions/runs/7":
            return self.run(self.done)
        if path.startswith("pulls?state=all&head=o:x&"):
            return [{"number": 42, "state": "closed" if self.merged else "open", "merged_at": self.merged, "head": {"sha": "abc"}}]
        if path.startswith("actions/caches"):
            return {"actions_caches": self.caches}
        if "status=queued" in path and self.busy:
            self.busy -= 1
            return {"workflow_runs": [{"id": 9, "path": ".github/workflows/release.yml"}]}
        if "status=completed" in path and "&page=1&" in path:
            return {"workflow_runs": self.others}
        return {"workflow_runs": []}

    def text(self, argv):
        if argv[:3] == ["gh", "run", "rerun"]:
            self.done += 1
            return ""
        if "DELETE" in argv:
            self.deleted.append(argv[-1])
            return ""
        return "2026-01-01T00:00:00.0Z " + self.log + "\n"

    def sleep(self, _):
        self.sleeps += 1


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def path(self, name="b.json"):
        return os.path.join(self.dir, name)

    def main(self, *argv, forge=None):
        forge = forge or FakeForge([])
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = benchmark.main(list(argv), forge.api, forge.text, forge.sleep)
        return code, out.getvalue()

    def rerun(self, forge, *more, name="b.json", case="full"):
        return self.main("run", self.path(name), f"{case}=7", "--repo", "o/r", *more, forge=forge)


class Run(Case):
    def test_three_repeats_and_the_first_attempt_kept_apart(self):
        code, out = self.rerun(FakeForge([600, 500, 520, 540]))
        self.assertEqual(code, 0)
        self.assertIn("first: wall 10m00s", out)
        self.assertIn("median of 3: wall 8m40s (repeats 40s apart)", out)
        self.assertIn("caches warm", out)

    def test_a_rerun_that_skips_every_job_is_refused_and_not_repeated(self):
        forge = FakeForge([600, {"checks": 10, "tests": None}], merged="2026-01-01T00:00:00Z")
        code, out = self.rerun(forge)
        self.assertEqual((code, forge.done), (1, 2))
        self.assertIn("pull request #42 is merged", out)
        self.assertIn("not a measurement: 1 of 2 jobs were skipped that ran at first: tests", out)
        self.assertIn("no measurement", out)
        self.assertEqual(benchmark.usable_runs(self.path())[1], [])

    def test_a_job_that_skips_its_work_inside_is_refused(self):
        first, again = {"t": (600, [("diff", 5), ("build", 590)])}, {"t": (100, [("diff", 5), ("build", None)])}
        self.assertIn("t skipped steps that took 9m50s of its 10m00s", self.rerun(FakeForge([first, again]))[1])

    def test_a_job_that_leaves_early_without_a_skipped_step_is_refused(self):
        self.assertIn("it took 20s of runner time against 10m10s at first", self.rerun(FakeForge([600, 10]))[1])

    def test_a_failed_repeat_does_not_count_and_the_others_go_on(self):
        _, out = self.rerun(FakeForge([600, 500, 520, 540], conclusions=[(3, "failure")]))
        self.assertIn("attempt 3 is not a measurement: it ended as failure", out)
        self.assertIn("median of 2", out)

    def test_it_waits_for_a_release(self):
        forge = FakeForge([600, 500], busy=2)
        _, out = self.rerun(forge, "--times", "1")
        self.assertEqual(forge.sleeps, 2)
        self.assertIn("waiting: release.yml", out)

    def test_the_same_command_goes_on_where_it_stopped(self):
        forge = FakeForge([600, 500, 520, 540])
        self.rerun(forge, "--times", "1")
        with open(self.path(), encoding="utf-8") as f:
            data = json.load(f)
        forge.done, data["cases"]["full"]["started"] = 3, 3
        benchmark.save(self.path(), data)
        self.rerun(forge)
        self.assertEqual(forge.done, 4)
        self.assertEqual(len(benchmark.usable_runs(self.path())[1]), 3)

    def test_a_run_that_never_passed_is_refused(self):
        with self.assertRaises(SystemExit):
            self.rerun(FakeForge([600], conclusions=[(1, "failure")]))

    def test_the_rate_limit_stops_it_and_the_same_command_goes_on(self):
        forge = FakeForge([600, 500])
        answer, forge.api = forge.api, None

        def limited(argv):
            if "/attempts/2" in argv[2]:
                raise timings.RateLimited("used up")
            return answer(argv)
        forge.api = limited
        self.assertEqual(self.rerun(forge, "--times", "1")[0], 75)
        forge.api = answer
        self.assertEqual(self.rerun(forge, "--times", "1")[0], 0)
        self.assertEqual(forge.done, 2)

    def test_a_refusal_of_the_forge_is_shown(self):
        forge = FakeForge([600])

        def text(argv):
            if "rerun" in argv:
                raise subprocess.CalledProcessError(1, argv, stderr="run 7 cannot be rerun; it is too old")
            return ""
        forge.text = text
        self.assertEqual(self.rerun(forge)[0], 1)


class Compare(Case):
    def compare(self, before, after, **kw):
        self.rerun(FakeForge([600, *before]), name="b.json")
        self.rerun(FakeForge([600, *after], **kw), name="a.json")
        return self.main("compare", self.path("b.json"), self.path("a.json"))[1]

    def test_a_difference_past_the_spread_is_a_result(self):
        self.assertIn("wall: 8m40s -> 5m00s, 3m40s less (repeats 40s apart)", self.compare([500, 520, 540], [290, 300, 310]))

    def test_a_smaller_one_is_none(self):
        self.assertIn("no result: 20s of difference, and the repeats lie 1m40s apart", self.compare([500, 520, 600], [490, 500, 510]))

    def test_other_caches_are_named(self):
        self.assertIn("caches differ: warm before, cold after",
                      self.compare([500, 520, 540], [290, 300, 310], log="Cache not found for input keys: k"))


class Caches(Case):
    def reran(self, **kw):
        forge = FakeForge([600, 500], **kw)
        self.rerun(forge, "--times", "1")
        forge.caches = [{"id": i, "key": f"k{i}", "size_in_bytes": 1e6, "created_at": timings.iso(t)}
                        for i, t in ((1, START), (2, START + 20_100))]
        return forge

    def test_only_what_the_reruns_saved_is_deleted_and_only_when_asked(self):
        forge = self.reran()
        self.assertIn("1 caches saved on refs/pull/42/merge", self.main("caches", self.path(), forge=forge)[1])
        self.assertEqual(forge.deleted, [])
        self.main("caches", self.path(), "--delete", forge=forge)
        self.assertEqual(forge.deleted, ["repos/o/r/actions/caches/2"])

    def test_a_cache_another_run_may_have_saved_stays(self):
        forge = self.reran(event="push")
        forge.others = [dict(forge.run(2), id=8)]
        self.assertIn("left alone: runs 8", self.main("caches", self.path(), "--delete", forge=forge)[1])
        self.assertEqual(forge.deleted, [])


class Ledger(Case):
    def setUp(self):
        super().setUp()
        os.environ["CI_OPT_LEDGER"] = self.path("ledger.jsonl")
        self.addCleanup(os.environ.pop, "CI_OPT_LEDGER")

    def ledger(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = ledger.main([*argv, "--repo", "o/r", "--forge", "github"], None)
        return code, out.getvalue()

    def judge(self, before, after):
        self.rerun(FakeForge([600, *before]), name="b.json")
        self.rerun(FakeForge([600, *after]), name="a.json")
        code, out = self.ledger("record", "--rule", "WF-04", "--workflow", "ci.yml", "--job", "tests", "--change", "c", "--benchmark", self.path("b.json"))
        self.assertEqual(code, 0, out)
        return self.ledger("verify", "--benchmark", self.path("a.json"))[1]

    def test_a_benchmark_is_a_baseline_and_judges_it(self):
        self.assertIn("confirmed: job median 8m40s -> 5m00s", self.judge([500, 520, 540], [290, 300, 310]))

    def test_a_difference_inside_the_spread_is_no_effect(self):
        self.assertIn("no-effect", self.judge([400, 520, 640], [430, 440, 450]))

    def test_usual_runs_do_not_judge_a_benchmark(self):
        self.judge([500, 520, 540], [500] * 3)
        entries = ledger.load()
        entries[0]["status"] = "pending"
        ledger.save(entries)
        self.assertIn("verify --benchmark", self.ledger("verify")[1])

    def test_a_refused_benchmark_is_no_baseline(self):
        self.rerun(FakeForge([600, {"checks": 10, "tests": None}]))
        self.assertEqual(self.ledger("record", "--rule", "WF-04", "--workflow", "ci.yml", "--change", "c", "--benchmark", self.path())[0], 2)


if __name__ == "__main__":
    unittest.main()
