#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand a coding task to Codex at a tier's model and reasoning effort.

Builds and runs the Codex plugin's companion `task` call. Tiers map to a
model and an effort; the defaults below are overridden per tier by a JSON
file (--tiers, else $CODEX_DELEGATE_TIERS, else
~/.config/codex-delegate/tiers.json) shaped like DEFAULT_TIERS.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

DEFAULT_TIERS = {
    "easy": {"model": "gpt-6.2-sol", "effort": "low"},
    "medium": {"model": "gpt-6.2-sol", "effort": "medium"},
    # why: Codex only implements; reasoning and design stay with Claude, so no tier uses the top reasoning model
    "hard": {"model": "gpt-6.2-sol", "effort": "high"},
}
ORDER = ["easy", "medium", "hard"]
# why: ultra hands work on to sub-agents and persistent runs open-ended; a delegated unit is bounded, so both stay out
EFFORTS = {"low", "medium", "high", "xhigh", "max"}


def tiers_path(explicit=None, env=None, home=None):
    env = os.environ if env is None else env
    if explicit:
        return explicit
    if env.get("CODEX_DELEGATE_TIERS"):
        return env["CODEX_DELEGATE_TIERS"]
    home = home or os.path.expanduser("~")
    return os.path.join(home, ".config", "codex-delegate", "tiers.json")


def load_tiers(path):
    tiers = {name: dict(spec) for name, spec in DEFAULT_TIERS.items()}
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            override = json.load(fh)
        for name, spec in override.items():
            if name not in tiers:
                raise ValueError(f"unknown tier {name!r} in {path}: use one of {', '.join(ORDER)}")
            tiers[name].update(spec)
    for name, spec in tiers.items():
        if spec.get("effort") not in EFFORTS:
            raise ValueError(f"tier {name}: effort {spec.get('effort')!r} is not one of {sorted(EFFORTS)}")
        if not spec.get("model"):
            raise ValueError(f"tier {name}: no model")
    return tiers


def escalate(tier):
    """The next tier up, or None from the top one."""
    i = ORDER.index(tier)
    return ORDER[i + 1] if i + 1 < len(ORDER) else None


def _version_key(path):
    version = os.path.basename(os.path.dirname(os.path.dirname(path)))
    return [int(p) if p.isdigit() else -1 for p in re.split(r"[.-]", version)]


def find_companion(env=None, home=None):
    env = os.environ if env is None else env
    if env.get("CODEX_COMPANION"):
        return env["CODEX_COMPANION"]
    home = home or os.path.expanduser("~")
    pattern = os.path.join(home, ".claude", "plugins", "cache", "*", "codex", "*", "scripts", "codex-companion.mjs")
    found = sorted(glob.glob(pattern), key=_version_key)
    return found[-1] if found else None


def build_command(companion, spec, cwd, prompt_file, write=True, background=False, as_json=False):
    cmd = ["node", companion, "task", "--cwd", cwd, "--prompt-file", prompt_file,
           "--model", spec["model"], "--effort", spec["effort"]]
    if write:
        cmd.append("--write")
    if background:
        cmd.append("--background")
    if as_json:
        cmd.append("--json")
    return cmd


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("tier", nargs="?", choices=ORDER)
    p.add_argument("--prompt-file", help="the handoff prompt")
    p.add_argument("--cwd", default=os.getcwd(), help="the worktree Codex works in")
    p.add_argument("--read-only", action="store_true", help="no edits: diagnosis, research, review")
    p.add_argument("--background", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--tiers", help="JSON file overriding the tier table")
    p.add_argument("--dry-run", action="store_true", help="print the command, run nothing")
    p.add_argument("--show-tiers", action="store_true", help="print the tier table in effect")
    p.add_argument("--next", metavar="TIER", choices=ORDER, help="print the tier above TIER")
    a = p.parse_args(argv)

    try:
        tiers = load_tiers(tiers_path(a.tiers))
    except (ValueError, json.JSONDecodeError) as e:
        print(f"codex-delegate: {e}", file=sys.stderr)
        return 2
    if a.show_tiers:
        print(json.dumps(tiers, indent=2))
        return 0
    if a.next:
        up = escalate(a.next)
        print(up or "none")
        return 0 if up else 1
    if not a.tier or not a.prompt_file:
        p.error("tier and --prompt-file are required")
    prompt_file = os.path.abspath(a.prompt_file)
    if not os.path.isfile(prompt_file):
        print(f"codex-delegate: no prompt file {prompt_file}", file=sys.stderr)
        return 2
    companion = find_companion()
    if not companion:
        print("codex-delegate: Codex plugin companion not found; install the codex plugin "
              "(openai/codex-plugin-cc) and run /codex:setup, or set CODEX_COMPANION", file=sys.stderr)
        return 3
    cmd = build_command(companion, tiers[a.tier], os.path.abspath(a.cwd), prompt_file,
                        write=not a.read_only, background=a.background, as_json=a.json)
    if a.dry_run:
        print(" ".join(cmd))
        return 0
    return subprocess.call(cmd, cwd=os.path.abspath(a.cwd))


if __name__ == "__main__":
    sys.exit(main())
