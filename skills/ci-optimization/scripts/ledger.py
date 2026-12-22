#!/usr/bin/env python3
"""The skill's memory of its own fixes: a baseline when a fix is proposed, a verdict once it has landed.

  ledger.py record --rule IMG-01 --workflow release.yml [--job JOB] [--step STEP] --change TEXT [--expect SECONDS]
                   [--metric time|runner] [--pr N] [--ref TEXT] [--event E] [--branch B] [--min-runs 5]
                   [--load runs.json | --benchmark FILE [--case NAME]]
  ledger.py link ID (--pr N | --landed ISO-TIME)    the change's pull request, or when it landed
  ledger.py verify [--min-runs N] [--load runs.json | --benchmark FILE]  verdicts for this repository's pending entries
  ledger.py note ID TEXT                              a lesson learned from the entry
  ledger.py retract ID --because TEXT                 takes a verdict back; stats leaves the entry out
  ledger.py list [--all]                              this repository's entries (--all: every repository)
  ledger.py stats [--json]                            per rule: verdicts and the seconds actually saved
  ledger.py import PATH                               this repository's entries from another ledger file

A verdict compares medians. When the runs after a change skip the work more often, or with --metric runner, it compares the
runner time per run instead, with skipped work as zero. It stays inconclusive when the runs did a different kind of work.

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
# why: past these, the runs before and after did different work, and their times say nothing about the change
SKIP_SHIFT = 0.2
EVENT_SHIFT = 0.5
REST_FACTOR = 1.5
REST_FLOOR = 60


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


def stat(values):
    if not values:
        return None
    return {"median": timings.pct(values, .5), "p90": timings.pct(values, .9), "n": len(values), "spread": max(values) - min(values)}


def of_job(j, job, exact):
    """Whether j is the job, or, with no exact match anywhere, one of its matrix family. A matrix job skipped as a whole is
    listed once, without its variant."""
    if j["name"] == job:
        return True
    same_family = timings.family(j["name"]) == timings.family(job)
    return same_family and (not exact and timings.family(j["name"]) == job or j["conclusion"] == "skipped" and "(" not in j["name"])


def target_time(run, job, step, exact):
    """(seconds, ran) of the target in one run, a skipped target as zero seconds; None when the run does not list it."""
    jobs = [j for j in run["jobs"] if of_job(j, job, exact)]
    if not jobs:
        return None
    if not step:
        return sum(timings.worked(j) for j in jobs), any(j["conclusion"] != "skipped" for j in jobs)
    steps = [s for j in jobs for s in j["steps"] if s["name"] == step]
    if not steps and any(j["conclusion"] != "skipped" for j in jobs):
        return None
    return sum(timings.worked(s) for s in steps), any(s["conclusion"] != "skipped" for s in steps)


def runner_time(runs, job=None, step=None):
    """What a finished run costs in runner seconds, as means with skipped work as zero, and what tells the kind of runs:
    their events and the mean time of every other job. Runs that were run again are left out: a rerun can skip every job
    or carry jobs over. None without a run to read."""
    runs = [r for r in runs if r["conclusion"] in ("success", "failure") and r.get("attempts", 1) == 1]
    exact = any(j["name"] == job for r in runs for j in r["jobs"])
    if job:
        timed = [(r, target_time(r, job, step, exact)) for r in runs]
        runs, targets = [r for r, t in timed if t], [t for _, t in timed if t]
    if not runs:
        return None
    n, rest, events = len(runs), {}, {}
    for r in runs:
        events[r.get("event") or "-"] = events.get(r.get("event") or "-", 0) + 1 / n
        for j in r["jobs"]:
            if job and not of_job(j, job, exact):
                rest[j["name"]] = rest.get(j["name"], 0) + timings.worked(j) / n
    whole = [sum(timings.worked(j) for j in r["jobs"]) for r in runs]
    judged_by = [s for s, _ in targets] if job else whole
    out = {"n": n, "run": round(sum(whole) / n, 1), "spread": max(judged_by) - min(judged_by),
           "events": {k: round(v, 3) for k, v in events.items()}}
    if job:
        out.update({"target": round(sum(s for s, _ in targets) / n, 1), "skipped": round(sum(not ran for _, ran in targets) / n, 3),
                    "rest": {k: round(v, 1) for k, v in rest.items()}})
    return out


def not_comparable(before, after, job):
    """Why the runs before and after did a different kind of work, or None. Reads the `runner` part of two measures."""
    b, a = before.get("runner"), after.get("runner")
    if not b or not a:
        return None
    for event in sorted(set(b["events"]) | set(a["events"])):
        x, y = b["events"].get(event, 0), a["events"].get(event, 0)
        if abs(x - y) > EVENT_SHIFT:
            return f"{event} started {x:.0%} of the runs before and {y:.0%} after"
    if job:
        # why: jobs only one side has can be the change itself; the ones on both sides, bar the target, should cost the same
        both = set(b["rest"]) & set(a["rest"])
        x, y = sum(b["rest"][n] for n in both), sum(a["rest"][n] for n in both)
        if max(x, y) >= REST_FLOOR and max(x, y) > REST_FACTOR * min(x, y):
            return f"the other jobs took {timings.fmt(x)} of runner time per run before and {timings.fmt(y)} after, so the runs had different work to do"
    return None


def measure(runs, workflow, job=None, step=None):
    """The step's, the job's and the workflow's wall times over runs, each {median, p90, n} or None.
    A job name that matches no job exactly matches the jobs of that matrix family."""
    runs = [r for r in runs if r["workflow"] == workflow]
    jobs = [j for r in runs for j in r["jobs"] if j["conclusion"] != "skipped"]
    if job:
        exact = [j for j in jobs if j["name"] == job]
        jobs = exact or [j for j in jobs if timings.family(j["name"]) == job]
    out = {"wall": stat([w for w in (timings.wall(r) for r in runs if r["conclusion"] in ("success", "failure")) if w is not None])}
    out["job"] = stat([d for d in (timings.span(j["started"], j["completed"]) for j in jobs) if d is not None]) if job else None
    out["step"] = stat([d for j in jobs for s in j["steps"] if s["name"] == step and s["conclusion"] != "skipped"
                        for d in [timings.span(s["started"], s["completed"])] if d is not None]) if job and step else None
    out["runner"] = runner_time(runs, job, step)
    return out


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


def runner_verdict(before, after, min_runs, repeats=False):
    """verdict() on the runner time per run with skipped work as zero: the target's, or the whole run's without a job."""
    b, a = before.get("runner"), after.get("runner")
    if not a or a["n"] < min_runs or not b:
        return "inconclusive", "runner", None
    status, saved = judged(b.get("target", b["run"]), a.get("target", a["run"]), spread_of(b, a, repeats))
    return status, "runner", saved


def verdict(before, after, min_runs, repeats=False):
    """(status, level, saved seconds) from the first level both sides measured; inconclusive below min_runs. With repeats,
    a difference smaller than how far the repeats lie apart is no effect."""
    for level in LEVELS:
        b, a = before.get(level), after.get(level)
        if not b:
            continue
        if not a:
            # why: a step the fix removed, or a job it renamed, is judged by the level above it
            continue
        if a["n"] < min_runs:
            return "inconclusive", level, None
        status, saved = judged(b["median"], a["median"], spread_of(b, a, repeats))
        return status, level, saved
    return "inconclusive", None, None


def judge(entry, after, min_runs):
    """(status, level, saved, why): verdict() for an entry, by runner time when the change skips work, and inconclusive with
    the reason when the runs cannot be compared."""
    before = entry["before"]
    b, a = before.get("runner"), after.get("runner")
    skipped = (a or {}).get("skipped", 0)
    # why: a run that skips the work has no time to compare, so the runs left over are the ones with work to do
    skips = skipped - (b or {}).get("skipped", 0) >= SKIP_SHIFT
    if skips and not b:
        return "inconclusive", "runner", None, (f"{skipped:.0%} of the runs after skip it, and this baseline has no runner time to set "
                                                "that against")
    by_runner = skips or entry.get("metric") == "runner"
    status, level, saved = (runner_verdict if by_runner else verdict)(before, after, min_runs, bool(entry.get("benchmark")))
    if status == "inconclusive":
        n = (a["n"] if a else 0) if by_runner else (after[level]["n"] if level and after.get(level) else 0)
        return status, level, None, f"{n} runs after the change, need {min_runs}"
    # why: the repeats of a benchmark ran the same code on both sides
    why = None if entry.get("benchmark") else not_comparable(before, after, entry["job"])
    if why:
        return "inconclusive", level, None, why
    return status, level, saved, None


def change_text(before, after, level):
    """The before and after numbers behind a verdict, with the runner time per run beside a time."""
    b, a = before.get("runner"), after.get("runner")
    parts = []
    if level == "runner":
        name = "target" if "target" in b else "run"
        parts.append(f"{timings.fmt(b[name])} -> {timings.fmt(a[name])} of runner time per run, skipped runs as zero ({a['n']} runs after"
                     + (f", {a['skipped']:.0%} skipped" if "skipped" in a else "") + ")")
    else:
        x, y = before[level], after[level]
        parts.append(f"{level} median {timings.fmt(x['median'])} -> {timings.fmt(y['median'])}, p90 {timings.fmt(x['p90'])} -> "
                     f"{timings.fmt(y['p90'])} ({y['n']} runs after)")
    if b and a:
        parts.append(f"whole run {timings.fmt(b['run'])} -> {timings.fmt(a['run'])} of runner time")
    return "; ".join(parts)


def cmd_record(a, api, entries):
    repo, forge = resolve(a)
    case = None
    if a.benchmark:
        case, runs = benchmark.usable_runs(a.benchmark, a.case)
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
    if a.benchmark:
        cases = {name for name in benchmark.load(a.benchmark)["cases"]}
        pending = [e for e in pending if e.get("benchmark") in cases]
    if not pending:
        print(f"nothing pending for {repo}")
        return 0
    cache = {}
    for e in pending:
        if a.benchmark:
            # why: the repeats carry the change whether or not it has landed
            give_verdict(e, benchmark.usable_runs(a.benchmark, e["benchmark"])[1], a.min_runs)
            continue
        if e.get("benchmark"):
            print(f"#{e['id']} {e['rule']}: its baseline is the benchmark case {e['benchmark']}: ledger.py verify --benchmark FILE")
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
    r.add_argument("--change", required=True)
    r.add_argument("--metric", choices=["time", "runner"], default="time",
                   help="what to judge: the median time, or the runner time per run with skipped work as zero")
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
    v.add_argument("--min-runs", type=int)
    v.add_argument("--load")
    v.add_argument("--benchmark", help="judge the entries recorded with --benchmark by the repeats in this file")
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
