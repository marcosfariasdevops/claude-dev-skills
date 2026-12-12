#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand a coding task to Claude Code at a tier's model and effort.

Builds and runs a non-interactive `claude -p` call. Tiers map to a model and
an effort; the defaults below are overridden per tier by a JSON file
(--tiers, else $CLAUDE_DELEGATE_TIERS, else
~/.config/claude-delegate/tiers.json) shaped like DEFAULT_TIERS.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

DEFAULT_TIERS = {
    "easy": {"model": "claude-sonnet-5-5", "effort": "low"},
    "medium": {"model": "claude-opus-5-5", "effort": "medium"},
    # why: Claude only implements; reasoning and design stay with Codex, so no tier uses the top reasoning model
    "hard": {"model": "claude-opus-5-5", "effort": "xhigh"},
}
ORDER = ["easy", "medium", "hard"]
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
# why: a delegated unit runs unattended; bypassPermissions would let it do anything, manual would stall on a prompt nobody answers
WRITE_MODES = {"auto", "acceptEdits", "dontAsk"}


def tiers_path(explicit=None, env=None, home=None):
    env = os.environ if env is None else env
    if explicit:
        return explicit
    if env.get("CLAUDE_DELEGATE_TIERS"):
        return env["CLAUDE_DELEGATE_TIERS"]
    home = home or os.path.expanduser("~")
    return os.path.join(home, ".config", "claude-delegate", "tiers.json")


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


def git_common_dir(cwd):
    """The repository's shared .git directory, or None outside a repository."""
    try:
        out = subprocess.run(["git", "-C", cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip() or None


def sandbox_settings(cwd, git_dir=None, write=True, domains=()):
    """Settings that hold Claude to what Codex's own sandbox allows.

    Codex runs a delegated unit in workspace-write: it writes the worktree and
    temp, not $HOME or the repository's .git, and has no network. The same here:
    Bash runs in Claude Code's sandbox, the tools that sandbox does not cover
    (WebFetch, WebSearch, Edit and Write on .git) are denied, and git commit and
    push are denied as rules too. The orchestrator commits after review.
    """
    deny_write = [git_dir] if git_dir else []
    if not write:
        deny_write.append(cwd)
    deny = ["WebFetch", "WebSearch", "Bash(git commit *)", "Bash(git push *)"]
    # why: "//" makes a permission path absolute; Edit rules cover Write too
    deny += [f"Edit(/{p}/**)" for p in deny_write]
    return {
        "sandbox": {
            "enabled": True,
            # why: without bubblewrap the sandbox would silently not start and Bash would run unconfined
            "failIfUnavailable": True,
            "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False,
            "network": {"allowedDomains": list(domains), "strictAllowlist": True},
            "filesystem": {"denyWrite": deny_write},
        },
        "permissions": {"deny": deny},
    }


def build_command(claude, spec, prompt, write=True, mode="auto", background=False, as_json=False, budget=None,
                  settings=None):
    """The claude argv; the handoff goes last, as the prompt argument."""
    if write and mode not in WRITE_MODES:
        raise ValueError(f"permission mode {mode!r} is not one of {sorted(WRITE_MODES)}")
    cmd = [claude]
    # why: --bg starts a detached session that prints its id; -p runs to the end and prints the result
    cmd.append("--bg" if background else "-p")
    cmd += ["--model", spec["model"], "--effort", spec["effort"],
            "--permission-mode", mode if write else "plan"]
    if settings is not None:
        # why: MCP servers run outside the sandbox and could reach the network
        cmd += ["--strict-mcp-config", "--settings", json.dumps(settings, separators=(",", ":"))]
    if not background:
        # why: nobody answers a prompt in a delegated run; deny it instead of hanging
        cmd += ["--permission-prompts", "none"]
        if as_json:
            cmd += ["--output-format", "json"]
        if budget:
            cmd += ["--max-budget-usd", str(budget)]
    cmd.append(prompt)
    return cmd


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("tier", nargs="?", choices=ORDER)
    p.add_argument("--prompt-file", help="the handoff prompt")
    p.add_argument("--cwd", default=os.getcwd(), help="the worktree Claude works in")
    p.add_argument("--read-only", action="store_true", help="no edits: diagnosis, research, review (plan mode)")
    p.add_argument("--permission-mode", default="auto", help=f"for a writing run: {', '.join(sorted(WRITE_MODES))}")
    p.add_argument("--background", action="store_true", help="start a background session (claude --bg)")
    p.add_argument("--json", action="store_true", help="print the result as JSON (cost, turns, session id)")
    p.add_argument("--max-budget-usd", type=float, help="stop the run past this spend")
    p.add_argument("--allow-domain", action="append", default=[], metavar="HOST",
                   help="let sandboxed commands reach HOST (repeatable); none by default, as in Codex")
    p.add_argument("--tiers", help="JSON file overriding the tier table")
    p.add_argument("--dry-run", action="store_true", help="print the command, run nothing")
    p.add_argument("--show-tiers", action="store_true", help="print the tier table in effect")
    p.add_argument("--next", metavar="TIER", choices=ORDER, help="print the tier above TIER")
    a = p.parse_args(argv)

    try:
        tiers = load_tiers(tiers_path(a.tiers))
    except (ValueError, json.JSONDecodeError) as e:
        print(f"claude-delegate: {e}", file=sys.stderr)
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
        print(f"claude-delegate: no prompt file {prompt_file}", file=sys.stderr)
        return 2
    with open(prompt_file, encoding="utf-8") as fh:
        prompt = fh.read()
    claude = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if not claude and not a.dry_run:
        print("claude-delegate: claude not found on PATH; install Claude Code and log in, or set CLAUDE_BIN",
              file=sys.stderr)
        return 3
    cwd = os.path.abspath(a.cwd)
    settings = sandbox_settings(cwd, git_common_dir(cwd), write=not a.read_only, domains=a.allow_domain)
    try:
        cmd = build_command(claude or "claude", tiers[a.tier], prompt, write=not a.read_only,
                            mode=a.permission_mode, background=a.background, as_json=a.json,
                            budget=a.max_budget_usd, settings=settings)
    except ValueError as e:
        print(f"claude-delegate: {e}", file=sys.stderr)
        return 2
    if a.dry_run:
        print(" ".join(cmd[:-1] + [f"<{prompt_file}>"]))
        return 0
    return subprocess.call(cmd, cwd=cwd)


if __name__ == "__main__":
    sys.exit(main())
