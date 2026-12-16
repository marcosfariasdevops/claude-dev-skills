#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""How many Claude tokens the orchestrating session spent, and per delegated unit that passed.

Reads the Claude Code session transcripts (~/.claude/projects/<project>/<session>.jsonl and its
subagents) and sums the usage of each API response once, between two times. With the repository's
ledger it also counts the units run in that window and divides. The figures are an estimate of
the orchestrator's share: the transcript is Claude Code's local record, not the bill, and a window
holds whatever else the session did in it.

    claude_usage.py [--since ISO] [--until ISO] [--session FILE | --project DIR] [--cwd REPO] [--json]
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger  # noqa: E402

FIELDS = ["input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"]


def project_dir(cwd, home=None):
    """Claude Code's transcript directory for a working directory: every non-alphanumeric character becomes -."""
    home = home or os.path.expanduser("~")
    return os.path.join(home, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", cwd))


def session_files(session):
    """The session transcript and the transcripts of its subagents."""
    base = session[:-len(".jsonl")] if session.endswith(".jsonl") else session
    return [session] + sorted(glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True))


def latest_session(project):
    found = glob.glob(os.path.join(project, "*.jsonl"))
    if not found:
        raise ValueError(f"no transcripts in {project}")
    return max(found, key=os.path.getmtime)


def when(text):
    if not text:
        return None
    t = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def usage(files, since=None, until=None):
    """Token totals per model, each response counted once (a response is logged once per content block)."""
    seen, models = set(), {}
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                msg = e.get("message") or {}
                # why: Claude Code logs local placeholder replies as model <synthetic>; no API call was made
                if (e.get("type") != "assistant" or not msg.get("usage") or msg.get("id") in seen
                        or msg.get("model") == "<synthetic>"):
                    continue
                t = when(e.get("timestamp"))
                if t and ((since and t < since) or (until and t > until)):
                    continue
                seen.add(msg.get("id"))
                m = models.setdefault(msg.get("model", "?"), dict.fromkeys(FIELDS + ["requests"], 0))
                m["requests"] += 1
                for k in FIELDS:
                    m[k] += msg["usage"].get(k) or 0
    return models


def units(root, since=None, until=None):
    rows = [e for e in ledger.entries(root) if (not since or when(e["at"]) >= since) and (not until or when(e["at"]) <= until)]
    return {"units": len(rows), "passed": sum(1 for e in rows if ledger.status(e) in ledger.OK)}


def report(models, counted):
    total = {k: sum(m[k] for m in models.values()) for k in FIELDS + ["requests"]}
    # why: cache reads cost a tenth of fresh input; they are shown apart and left out of the per-unit figure
    fresh = total["input_tokens"] + total["cache_creation_input_tokens"] + total["output_tokens"]
    per = round(fresh / counted["passed"]) if counted.get("passed") else None
    return {"estimate": True, "models": models, "total": total, "fresh_tokens": fresh, **counted,
            "fresh_tokens_per_passed_unit": per}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--since", help="start of the window, ISO 8601 (UTC unless it has an offset)")
    p.add_argument("--until", help="end of the window")
    p.add_argument("--session", help="a session transcript (.jsonl); default: the newest of the project")
    p.add_argument("--project", help="the transcript directory; default: the one of the main checkout")
    p.add_argument("--cwd", default=os.getcwd(), help="the repository whose ledger counts the units")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        since, until = when(a.since), when(a.until)
        out = subprocess.run(["git", "-C", a.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             capture_output=True, text=True).stdout.strip()
        # why: the orchestrator usually runs in the main checkout while units run in worktrees
        main_checkout = os.path.dirname(out) if out else os.path.abspath(a.cwd)
        session = a.session or latest_session(a.project or project_dir(main_checkout))
        root = subprocess.run(["git", "-C", a.cwd, "rev-parse", "--show-toplevel"], capture_output=True,
                              text=True).stdout.strip()
        r = report(usage(session_files(session), since, until), units(root, since, until) if root else {})
    except (ValueError, OSError) as e:
        print(f"claude_usage: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, indent=2, sort_keys=True))
        return 0
    t = r["total"]
    print(f"estimate from {os.path.basename(session)}: {t['requests']} requests, input {t['input_tokens']}, "
          f"cache write {t['cache_creation_input_tokens']}, cache read {t['cache_read_input_tokens']}, "
          f"output {t['output_tokens']}")
    for model, m in sorted(r["models"].items()):
        print(f"  {model}: {m['requests']} requests, output {m['output_tokens']}")
    if "units" in r:
        print(f"units in the window: {r['units']}, passed {r['passed']}; fresh tokens per passed unit: "
              f"{r['fresh_tokens_per_passed_unit'] or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
