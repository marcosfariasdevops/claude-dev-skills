#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Delegated runs in the background, tracked in files: no daemon, no model call to ask how one is doing.

A job is one detached delegate.py process. Its state is .agent-delegate/runs/jobs/<job>/state.json (ignored by
git, with the other run artifacts) and its output, the compact result, is out.log beside it.
"""
import datetime
import json
import os
import secrets
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger  # noqa: E402

DONE = {"done", "cancelled", "lost"}


def job_dir(root, job):
    return os.path.join(root, ledger.DIR, "runs", "jobs", job)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def read(root, job):
    path = os.path.join(job_dir(root, job), "state.json")
    if not os.path.isfile(path):
        raise ValueError(f"no job {job}")
    with open(path, encoding="utf-8") as fh:
        state = json.load(fh)
    # why: no pid yet means the job is still starting, not gone
    if state["status"] == "running" and state.get("pid") and not alive(state["pid"]):
        state["status"] = "lost"  # why: killed with the machine or by hand, so it never wrote its end
    return state


def write(root, name, **fields):
    path = os.path.join(job_dir(root, name), "state.json")
    state = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            state = json.load(fh)
    state.update(fields)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)
    os.replace(tmp, path)
    return state


def alive(pid):
    if not pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    # why: a finished child that nobody reaped is a zombie; it is not running
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as fh:
            return fh.read().split(")")[-1].split()[0] != "Z"
    except OSError:
        return True


def submit(root, script, argv, cwd, label=None):
    """Start argv as a detached delegate.py run; return the job id at once."""
    ledger.ignore_local(root)
    job = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + secrets.token_hex(2)
    # why: the state is written before the job starts; the job adds its pid and its end, so a fast job is not raced
    write(root, job, job=job, pid=None, argv=argv, cwd=cwd, label=label, status="running", started=now(),
          finished=None, exit=None)
    with open(os.path.join(job_dir(root, job), "out.log"), "w", encoding="utf-8") as log:
        subprocess.Popen([sys.executable, script, *argv, "--job", job], cwd=cwd, stdout=log,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    return job


def jobs(root):
    base = os.path.join(root, ledger.DIR, "runs", "jobs")
    found = sorted(os.listdir(base)) if os.path.isdir(base) else []
    return [read(root, j) for j in found if os.path.isfile(os.path.join(base, j, "state.json"))]


def output(root, job):
    path = os.path.join(job_dir(root, job), "out.log")
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def wait(root, job, poll=2.0, timeout=None):
    """Block until the job ends; the orchestrator runs this in a background shell and is told when it returns."""
    started = time.monotonic()
    while True:
        state = read(root, job)
        if state["status"] in DONE:
            return state
        if timeout is not None and time.monotonic() - started > timeout:
            return state
        time.sleep(poll)


def cancel(root, job, grace=5.0):
    """Stop the job and the engine round it runs (the job forwards SIGTERM to it)."""
    state = read(root, job)
    if state["status"] in DONE:
        return state
    end = time.monotonic() + 10
    while not state.get("pid") and time.monotonic() < end:
        time.sleep(0.1)
        state = read(root, job)
    if not state.get("pid"):
        return write(root, job, status="lost", finished=now())
    try:
        os.killpg(state["pid"], signal.SIGTERM)
        end = time.monotonic() + grace
        while time.monotonic() < end and alive(state["pid"]):
            time.sleep(0.1)
        if alive(state["pid"]):
            os.killpg(state["pid"], signal.SIGKILL)
    except ProcessLookupError:
        pass
    return write(root, job, status="cancelled", finished=now())


def table(states):
    cols = [("job", 20), ("status", 9), ("exit", 4), ("label", 24), ("started", 25), ("finished", 25)]
    out = ["  ".join(n.ljust(w) for n, w in cols)]
    for s in states:
        out.append("  ".join(str("-" if s.get(n) is None else s.get(n)).ljust(w) for n, w in cols))
    return "\n".join(out)
