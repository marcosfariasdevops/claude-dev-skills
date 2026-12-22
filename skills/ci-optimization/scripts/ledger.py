#!/usr/bin/env python3
"""The skill's memory of its own fixes: a baseline when a fix is proposed, a verdict once it has landed.

  ledger.py record --rule IMG-01 --workflow release.yml [--job JOB] [--step STEP] [--expect SECONDS]
                   [--metric time|runner] [--pr N] [--ref TEXT] [--event E] [--branch B] [--min-runs 5]
                   (--change TEXT [--load runs.json] | --benchmark FILE [--case NAME])
  ledger.py link ID (--pr N | --landed ISO-TIME)    the change's pull request, or when it landed
  ledger.py verify [ID] [--min-runs N] [--load runs.json]  verdicts for this repository's pending entries
  ledger.py verify ID --benchmark FILE                the verdict for one entry recorded with --benchmark
  ledger.py note ID TEXT                              a lesson learned from the entry
  ledger.py retract ID --because TEXT                 takes a verdict back; stats leaves the entry out
  ledger.py list [--all]                              this repository's entries (--all: every repository)
  ledger.py stats [--json]                            per rule: verdicts and the seconds actually saved
  ledger.py import PATH                               this repository's entries from another ledger file

A verdict compares the medians of what passed, or with --metric runner the runner time per run with skipped work as zero. It
stays inconclusive, with the reason, when the runs before and after did a different kind of work or more of them fail.

The ledger is a JSON-lines file in the repository it measures (.ci-optimization/ledger.jsonl at the top level of the
checkout; CI_OPT_LEDGER overrides it), committed, so everyone who clones the repository has its fixes and verdicts.
--repo and --forge work as in timings.py and default to the origin remote.
"""

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone

import benchmark
import timings

# why: CI times are noisy (runner variance, cold caches); a change counts only when it moves the median past this
VERDICTS = ("confirmed", "no-effect", "regressed")
REL_THRESHOLD = 0.10
ABS_THRESHOLD = 15
DEFAULT_MIN_RUNS = 5
BENCHMARK_MIN_RUNS = 3
FETCH_LIMIT = 50
LEVELS = ("step", "job", "wall")
FINISHED = ("success", "failure", "timed_out")
# why: past these, the runs before and after did different work, and their times say nothing about the change
SHIFT = 0.2
FAILED_SHIFT = 0.1
KIND_SHIFT = 0.5
OTHERS_FACTOR = 1.5
OTHERS_FLOOR = 60


LEDGER = os.path.join(".ci-optimization", "ledger.jsonl")


def ledger_path():
    if os.environ.get("CI_OPT_LEDGER"):
        return os.environ["CI_OPT_LEDGER"]
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return os.path.join(top.stdout.strip() if top.returncode == 0 else os.getcwd(), LEDGER)


def load():
    path = ledger_path()
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def save(entries):
    path = ledger_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, sort_keys=True) + "\n")
    os.replace(tmp, path)


def iso(epoch):
    return datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stat(per_run):
    """Over the durations of each run; n counts runs, so a matrix does not count as many."""
    values = [v for run in per_run for v in run]
    if not values:
        return None
    return {"median": timings.pct(values, .5), "p90": timings.pct(values, .9), "n": sum(bool(run) for run in per_run),
            "spread": max(values) - min(values)}


def targets(run, job, exact):
    """The run's jobs that are the job, or, with no exact match in any run, its matrix family. A matrix job skipped as a
    whole is listed once, without its variant."""
    same = [j for j in run["jobs"] if timings.family(j["name"]) == timings.family(job)]
    if not exact:
        return [j for j in same if timings.family(j["name"]) == job]
    return [j for j in same if j["name"] == job or j["conclusion"] == "skipped" and "(" not in j["name"]]


def seconds(items):
    return [d for d in (timings.span(x["started"], x["completed"]) for x in items if x["conclusion"] == "success") if d is not None]


def steps_of(jobs, step):
    """The step in jobs; a job that was skipped as a whole skipped it too, and lists no steps."""
    return [s for j in jobs for s in (j["steps"] if j["conclusion"] != "skipped" else [dict(j, name=step)]) if s["name"] == step]


def runner_time(runs, job, step, exact):
    """What a run costs in runner seconds, as means with skipped work as zero: the target's and the whole run's."""
    costs = []
    for r in runs:
        whole = sum(timings.worked(j) for j in r["jobs"])
        jobs = targets(r, job, exact) if job else []
        items = steps_of(jobs, step) if step else jobs
        if not job:
            costs.append((whole, whole))
        elif items and all(x["conclusion"] in ("success", "skipped") for x in items):
            costs.append((sum(timings.worked(x) for x in items), whole))
    if not costs:
        return None
    mine = [c for c, _ in costs]
    return {"n": len(costs), "target": round(sum(mine) / len(costs), 1), "run": round(sum(w for _, w in costs) / len(costs), 1),
            "spread": max(mine) - min(mine)}


def found_caches(runs):
    """The share of caches the runs found, "none" when they use none, "unknown" without their logs."""
    if not any("cache" in j for r in runs for j in r["jobs"]):
        return "unknown"
    hit, miss = (sum(x) for x in zip(*(benchmark.cache_use(r) for r in runs)))
    return round(hit / (hit + miss), 3) if hit + miss else "none"


def kind_of(runs, job, step, exact):
    """What tells which work the runs had to do: shares of the runs per event, failed and skipped targets, the caches, and per
    other job group [the share of runs it ran in, its mean runner seconds]."""
    if not runs:
        return None
    n, events, others = len(runs), {}, {}
    failed = skipped = 0
    for r in runs:
        events[r.get("event") or "-"] = events.get(r.get("event") or "-", 0) + 1
        mine = targets(r, job, exact) if job else []
        failed += any(j["conclusion"] not in ("success", "skipped", "cancelled", "neutral") for j in mine) if job else r["conclusion"] != "success"
        items = steps_of(mine, step) if step else mine
        skipped += bool(items) and all(x["conclusion"] == "skipped" for x in items)
        groups = {}
        for j in r["jobs"]:
            if not any(j is m for m in mine):
                groups.setdefault(timings.family(j["name"]), []).append(timings.worked(j))
        for name, times in groups.items():
            ran, took = others.get(name, (0, 0))
            others[name] = (ran + any(times), took + sum(times))
    return {"n": n, "events": {k: round(v / n, 3) for k, v in events.items()}, "failed": round(failed / n, 3), "skipped": round(skipped / n, 3),
            "caches": found_caches(runs), "others": {k: [round(ran / n, 3), round(took / n, 1)] for k, (ran, took) in others.items()}}


def not_comparable(entry, after):
    """Why the runs before and after the change of an entry do not show what it did, or None."""
    b, a = entry["before"].get("kind"), after["kind"]
    job, repeats, by_runner = entry["job"], bool(entry.get("benchmark")), entry.get("metric") == "runner"
    if not a:
        return None
    if not b:
        # why: a baseline of an older version says nothing about its runs
        return f"{a['skipped']:.0%} of the runs after skip the work, and this baseline does not say how many did before" if a["skipped"] >= SHIFT else None
    if a["failed"] - b["failed"] > FAILED_SHIFT:
        return f"{job or 'the run'} failed in {b['failed']:.0%} of the runs before and {a['failed']:.0%} after"
    skips = abs(a["skipped"] - b["skipped"]) >= SHIFT
    if skips and not by_runner:
        return (f"{b['skipped']:.0%} of the runs before and {a['skipped']:.0%} after skip the work; a change that skips work is recorded with "
                "--metric runner")
    for event in sorted(set(b["events"]) | set(a["events"])):
        x, y = b["events"].get(event, 0), a["events"].get(event, 0)
        if abs(x - y) > KIND_SHIFT:
            return f"{event} started {x:.0%} of the runs before and {y:.0%} after"
    x, y = b["others"], a["others"]
    # why: without a job the change can be to split or fold jobs, so one that only one side lists says nothing
    for name in sorted(set(x) | set(y) if job else set(x) & set(y)):
        ran = x.get(name, (0, 0))[0], y.get(name, (0, 0))[0]
        if abs(ran[0] - ran[1]) > KIND_SHIFT:
            return f"the job {name} ran in {ran[0]:.0%} of the runs before and {ran[1]:.0%} after, so the runs had different work to do"
    if job:
        both = set(x) & set(y)
        x, y = sum(x[n][1] for n in both), sum(y[n][1] for n in both)
        if max(x, y) >= OTHERS_FLOOR and max(x, y) > OTHERS_FACTOR * min(x, y):
            return f"the other jobs took {timings.fmt(x)} of runner time per run before and {timings.fmt(y)} after, so the runs had different work to do"
        if skips and not repeats and not min(x, y):
            return "no other job shows whether the runs that skip the work had any to do"
    if repeats and b["caches"] != a["caches"]:
        x, y = b["caches"], a["caches"]
        if isinstance(x, str) or isinstance(y, str) or abs(x - y) > SHIFT:
            return "caches found: " + ", ".join(f"{v if isinstance(v, str) else format(v, '.0%')} {side}" for v, side in ((x, "before"), (y, "after")))
    return None


def measure(runs, workflow, job=None, step=None):
    """What a baseline or a verdict holds. Per level the {median, p90, n} of what passed, or None; the runner time per run; the
    kind of runs. A job name that matches no job exactly matches the jobs of that matrix family. Runs that were run again
    are left out: a rerun can skip every job or carry jobs over."""
    runs = [r for r in runs if r["workflow"] == workflow and r["conclusion"] in FINISHED and r.get("attempts", 1) == 1]
    passed = [r for r in runs if r["conclusion"] == "success"]
    exact = any(j["name"] == job for r in runs for j in r["jobs"])
    jobs = [targets(r, job, exact) if job else [] for r in runs]
    return {
        "wall": stat([[w] for w in (timings.wall(r) for r in passed) if w is not None]),
        "job": stat([seconds(js) for js in jobs]),
        "step": stat([seconds(steps_of([j for j in js if j["conclusion"] == "success"], step)) for js in jobs]) if step else None,
        "runner": runner_time(passed, job, step, exact),
        "kind": kind_of(runs, job, step, exact),
    }


def resolve(a):
    repo, forge = a.repo, a.forge
    if not repo or not forge:
        found, guess = timings.remote_repo()
        repo, forge = repo or found, forge or guess
    return repo, forge


def fetch_runs(api, repo, forge, workflow, branch, event, load_file=None):
    if load_file:
        with open(load_file, encoding="utf-8") as f:
            return [r for r in json.load(f) if timings.wanted(r, workflow, branch, event)]
    fetch = timings.github_runs if forge == "github" else timings.forgejo_runs
    return fetch(api, repo, FETCH_LIMIT, workflow, branch, event)


def merged_at(api, repo, forge, pr):
    """When the pull request merged, as epoch seconds, or None while it is open."""
    if forge == "github":
        data = api(["gh", "pr", "view", str(pr), "--repo", repo, "--json", "mergedAt"])
        return timings.ts(data.get("mergedAt"))
    data = api(["tea", "api", f"/repos/{repo}/pulls/{pr}"])
    return timings.ts(data.get("merged_at"))


def judged(before, after, noise=0):
    saved = before - after
    threshold = max(REL_THRESHOLD * before, ABS_THRESHOLD, noise)
    return ("confirmed" if saved >= threshold else "regressed" if -saved >= threshold else "no-effect"), saved


def spread_of(before, after, repeats):
    """How far the repeats of one commit lie apart; runs of different commits differ for other reasons."""
    return max(before.get("spread", 0), after.get("spread", 0)) if repeats else 0


def verdict(before, after, min_runs, repeats=False, levels=LEVELS):
    """(status, level, saved seconds) from the first level both sides measured; inconclusive below min_runs. With repeats,
    a difference smaller than how far the repeats lie apart is no effect."""
    for level in levels:
        b, a = before.get(level), after.get(level)
        # why: a step the fix removed, or a job it renamed, is judged by the level above it
        if not b or not a:
            continue
        if a["n"] < min_runs:
            return "inconclusive", level, None
        value = "target" if level == "runner" else "median"
        status, saved = judged(b[value], a[value], spread_of(b, a, repeats))
        return status, level, saved
    return "inconclusive", None, None


def judge(entry, after, min_runs):
    """(status, level, saved, why): verdict() for an entry, and inconclusive with the reason when the runs do not show it."""
    levels = ("runner",) if entry.get("metric") == "runner" else LEVELS
    status, level, saved = verdict(entry["before"], after, min_runs, bool(entry.get("benchmark")), levels)
    why = not_comparable(entry, after)
    if status == "inconclusive":
        few = f"{after[level]['n'] if level else 0} passed runs after the change, need {min_runs}"
        return status, level, None, f"{few}; {why}" if why else few
    return ("inconclusive", level, None, why) if why else (status, level, saved, None)


def change_text(before, after, level):
    """The before and after numbers behind a verdict, with the runner time per run beside a time."""
    x, y = before[level], after[level]
    if level == "runner":
        text = f"{timings.fmt(x['target'])} -> {timings.fmt(y['target'])} of runner time per run, skipped work as zero ({y['n']} runs after)"
    else:
        text = (f"{level} median {timings.fmt(x['median'])} -> {timings.fmt(y['median'])}, p90 {timings.fmt(x['p90'])} -> "
                f"{timings.fmt(y['p90'])} ({y['n']} runs after)")
    b, a = before.get("runner"), after.get("runner")
    return text + (f"; whole run {timings.fmt(b['run'])} -> {timings.fmt(a['run'])} of runner time" if b and a else "")


def cmd_record(a, api, entries):
    repo, forge = resolve(a)
    case = None
    if a.benchmark:
        a.change, case, runs = benchmark.usable_runs(a.benchmark, repo, a.case)
        if not runs:
            print(f"{a.benchmark}: {case} has no repeat that measured something", file=sys.stderr)
            return 2
    else:
        runs = fetch_runs(api, repo, forge, a.workflow, a.branch, a.event, a.load)
    before = measure(runs, a.workflow, a.job, a.step)
    target = "step" if a.step else "job" if a.job else "wall"
    if not before[target] or a.metric == "runner" and not before["runner"]:
        print(f"no {target} measured for {a.workflow} / {a.job or '-'} / {a.step or '-'}: check the names with timings.py", file=sys.stderr)
        return 2
    entry = {
        "id": max((e["id"] for e in entries), default=0) + 1, "repo": repo, "forge": forge, "rule": a.rule,
        "workflow": a.workflow, "job": a.job, "step": a.step, "event": a.event, "branch": a.branch, "change": a.change,
        "metric": a.metric, "expect": a.expect, "pr": a.pr, "ref": a.ref, "min_runs": a.min_runs or (BENCHMARK_MIN_RUNS if case else DEFAULT_MIN_RUNS),
        "benchmark": case, "recorded": iso(time.time()),
        "before": before, "status": "pending", "landed": None, "after": None, "level": None, "saved": None, "notes": [],
    }
    entries.append(entry)
    save(entries)
    b = before[target]
    print(f"#{entry['id']} {a.rule} {a.workflow} / {a.job or '-'} / {a.step or '-'}: baseline {target} median "
          f"{timings.fmt(b['median'])} p90 {timings.fmt(b['p90'])} over {b['n']} runs"
          + (f", {timings.fmt(before['runner']['run'])} of runner time per run" if before["runner"] else ""))
    return 0


def find(entries, ident):
    for e in entries:
        if e["id"] == ident:
            return e
    raise SystemExit(f"no ledger entry #{ident}")


def cmd_link(a, api, entries):
    e = find(entries, a.id)
    if a.pr:
        e["pr"] = a.pr
    if a.landed:
        e["landed"] = iso(timings.ts(a.landed))
    save(entries)
    print(f"#{e['id']}: pr {e['pr'] or '-'}, landed {e['landed'] or '-'}")
    return 0


def give_verdict(e, runs, min_runs):
    after = measure(runs, e["workflow"], e["job"], e["step"])
    status, level, saved, why = judge(e, after, min_runs or e.get("min_runs") or DEFAULT_MIN_RUNS)
    e.update({"status": status, "level": level, "saved": saved, "why": why, "after": after, "verified": iso(time.time())})
    print(f"#{e['id']} {e['rule']} {e['workflow']} / {e['job'] or '-'} / {e['step'] or '-'}: {status}: "
          f"{why or change_text(e['before'], after, level)}")


def cmd_verify(a, api, entries):
    repo, forge = resolve(a)
    pending = [e for e in entries if e["repo"] == repo and e["status"] in ("pending", "inconclusive")]
    if a.id:
        pending = [e for e in pending if e["id"] == a.id]
    if not pending:
        print(f"nothing pending for {repo}")
        return 0
    if a.benchmark:
        e = pending[0]
        if not e.get("benchmark"):
            raise SystemExit(f"#{e['id']} was not recorded with --benchmark")
        change, _, runs = benchmark.usable_runs(a.benchmark, repo, e["benchmark"])
        if change != e["change"]:
            raise SystemExit(f"{a.benchmark} measures another change: {change}")
        # why: the repeats carry the change whether or not it has landed
        give_verdict(e, runs, a.min_runs)
        save(entries)
        return 0
    cache = {}
    for e in pending:
        if e.get("benchmark"):
            print(f"#{e['id']} {e['rule']}: its baseline is the benchmark case {e['benchmark']}: ledger.py verify {e['id']} --benchmark FILE")
            continue
        landed = timings.ts(e["landed"]) if e["landed"] else None
        if landed is None and e["pr"]:
            landed = merged_at(api, repo, forge, e["pr"])
            if landed is not None:
                e["landed"] = iso(landed)
        if landed is None:
            print(f"#{e['id']} {e['rule']}: not landed yet ({'pr ' + str(e['pr']) if e['pr'] else 'no pr: ledger.py link'})")
            continue
        key = (e["workflow"], e["branch"], e["event"])
        if key not in cache:
            cache[key] = fetch_runs(api, repo, forge, *key, a.load)
        after_runs = [r for r in cache[key] if (r.get("created") or 0) >= landed]
        give_verdict(e, after_runs, a.min_runs)
    save(entries)
    return 0


def cmd_note(a, api, entries):
    e = find(entries, a.id)
    e["notes"].append(a.text)
    save(entries)
    print(f"#{e['id']}: {len(e['notes'])} note(s)")
    return 0


def cmd_list(a, api, entries):
    repo = None if a.all else resolve(a)[0]
    shown = [e for e in entries if repo is None or e["repo"] == repo]
    if not shown:
        print("no entries")
    for e in shown:
        saved = f", saved {timings.fmt(e['saved'])}" if e.get("saved") is not None and e["status"] == "confirmed" else ""
        print(f"#{e['id']} [{e['status']}] {e['rule']} {e['repo']} {e['workflow']} / {e['job'] or '-'} / {e['step'] or '-'}"
              f"{saved}: {e['change']}")
        if e.get("retracted"):
            print(f"    {e['retracted']['verdict']} taken back: {e['retracted']['because']}")
        for n in e["notes"]:
            print(f"    note: {n}")
    return 0


def cmd_retract(a, api, entries):
    e = find(entries, a.id)
    if e["status"] not in VERDICTS:
        print(f"#{e['id']} has no verdict to take back: {e['status']}", file=sys.stderr)
        return 2
    e["retracted"] = {"verdict": e["status"], "because": a.because, "at": iso(time.time())}
    e["status"] = "retracted"
    save(entries)
    print(f"#{e['id']}: {e['retracted']['verdict']} taken back")
    return 0


def rule_stats(entries):
    """Per rule: how its verdicts fell and what the confirmed ones saved, waiting time apart from runner time."""
    out = {}
    for e in entries:
        if e["status"] == "retracted":
            continue
        s = out.setdefault(e["rule"], {"confirmed": 0, "no-effect": 0, "regressed": 0, "pending": 0, "saved": [], "runner": []})
        status = e["status"] if e["status"] in VERDICTS else "pending"
        s[status] += 1
        if status == "confirmed" and e.get("saved") is not None:
            s["runner" if e.get("level") == "runner" else "saved"].append(e["saved"])
    for s in out.values():
        s["median_saved"] = statistics.median(s["saved"]) if s["saved"] else None
        s["flag"] = s["no-effect"] + s["regressed"] >= 2 and s["no-effect"] + s["regressed"] > s["confirmed"]
        s["median_saved_runner"] = statistics.median(s["runner"]) if s["runner"] else None
        del s["saved"], s["runner"]
    return out


def cmd_stats(a, api, entries):
    stats = rule_stats(entries)
    if a.json:
        print(json.dumps(stats, sort_keys=True))
        return 0
    if not stats:
        print("no entries")
    for rule, s in sorted(stats.items()):
        flag = "  <- failed more often than it worked" if s["flag"] else ""
        print(f"{rule}: confirmed {s['confirmed']}, no-effect {s['no-effect']}, regressed {s['regressed']}, pending {s['pending']}"
              f", median saved {timings.fmt(s['median_saved'])}"
              + (f", {timings.fmt(s['median_saved_runner'])} of runner time per run" if s["median_saved_runner"] is not None else "") + flag)
    return 0


def same(a, b):
    return all(a.get(k) == b.get(k) for k in ("repo", "rule", "workflow", "job", "step", "recorded"))


def cmd_import(a, api, entries):
    repo = resolve(a)[0]
    with open(a.path, encoding="utf-8") as f:
        theirs = [json.loads(line) for line in f if line.strip()]
    added = 0
    for e in theirs:
        if e.get("repo") != repo or any(same(e, mine) for mine in entries):
            continue
        # why: ids are only unique within one ledger
        entries.append(dict(e, id=max((m["id"] for m in entries), default=0) + 1))
        added += 1
    if added:
        save(entries)
    print(f"imported {added} of {sum(e.get('repo') == repo for e in theirs)} entries for {repo} into {ledger_path()}")
    return 0


def main(argv=None, api=timings.api_runner):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--repo")
        sp.add_argument("--forge", choices=["github", "forgejo"])
        return sp

    r = common(sub.add_parser("record"))
    r.add_argument("--rule", required=True)
    r.add_argument("--workflow", required=True)
    r.add_argument("--job")
    r.add_argument("--step")
    r.add_argument("--change", help="what the fix does; a --benchmark file already says it")
    r.add_argument("--metric", choices=["time", "runner"], default="time",
                   help="what to judge: the median time, or, for a change that skips work, the runner time per run with skipped work as zero")
    r.add_argument("--expect", type=float, help="seconds the fix should save")
    r.add_argument("--pr", type=int)
    r.add_argument("--ref", help="the issue or anything else that carries the change")
    r.add_argument("--event")
    r.add_argument("--branch")
    r.add_argument("--min-runs", type=int, help=f"runs a verdict needs: {DEFAULT_MIN_RUNS}, or {BENCHMARK_MIN_RUNS} repeats with --benchmark")
    r.add_argument("--load")
    r.add_argument("--benchmark", help="a file of benchmark.py: its usable repeats are the baseline")
    r.add_argument("--case", help="which case of that file, when it has several")
    k = sub.add_parser("link")
    k.add_argument("id", type=int)
    k.add_argument("--pr", type=int)
    k.add_argument("--landed")
    v = common(sub.add_parser("verify"))
    v.add_argument("id", type=int, nargs="?", help="only this entry")
    v.add_argument("--min-runs", type=int)
    v.add_argument("--load")
    v.add_argument("--benchmark", help="judge the entry ID, recorded with --benchmark, by the repeats in this file")
    n = sub.add_parser("note")
    n.add_argument("id", type=int)
    n.add_argument("text")
    t = sub.add_parser("retract")
    t.add_argument("id", type=int)
    t.add_argument("--because", required=True)
    li = common(sub.add_parser("list"))
    li.add_argument("--all", action="store_true")
    s = sub.add_parser("stats")
    s.add_argument("--json", action="store_true")
    im = common(sub.add_parser("import"))
    im.add_argument("path")
    a = p.parse_args(argv)
    if a.cmd == "record" and a.step and not a.job:
        p.error("--step needs --job")
    if a.cmd == "record" and bool(a.change) == bool(a.benchmark):
        p.error("give --change, or a --benchmark file, which says what the change is")
    if a.cmd == "verify" and a.benchmark and not a.id:
        p.error("--benchmark needs the ID of the entry it judges")
    handler = {"record": cmd_record, "link": cmd_link, "verify": cmd_verify, "note": cmd_note, "retract": cmd_retract, "list": cmd_list, "stats": cmd_stats, "import": cmd_import}
    entries = load()
    try:
        return handler[a.cmd](a, api, entries)
    except timings.RateLimited as e:
        if a.cmd == "verify":
            # why: the verdicts given before the limit stand
            save(entries)
        print(f"stopped: {e}", file=sys.stderr)
        return timings.RATE_LIMITED


if __name__ == "__main__":
    sys.exit(main())
