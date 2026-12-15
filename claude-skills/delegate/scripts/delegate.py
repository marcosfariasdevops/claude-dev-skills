#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand a coding task to Codex or OpenCode at a tier's model.

Two engines run the same unit of work. `codex` runs `codex exec`, which takes a
permission profile, so a unit can be held to its file scope; a background run
goes through the Codex plugin's companion `task` call instead, which cannot take
one (issue #76). `opencode` runs `opencode run --standalone` on the free models of
the OpenCode account only, inside bubblewrap, because OpenCode's own permission
rules were not enforced in tests: the root is read-only and only the scope's
write paths are writable. Tiers map to a model (and, for Codex, an effort); the
defaults below are overridden per engine and tier by a JSON file (--tiers, else
$DELEGATE_TIERS, else ~/.config/delegate/tiers.json) shaped like ENGINE_TIERS.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger  # noqa: E402
import scope as scoping  # noqa: E402

NAME = "delegate"
ENGINES = ["opencode", "codex"]
DEFAULT_ENGINE = "opencode"
DEFAULT_TIERS = {
    "easy": {"model": "gpt-6.2-sol", "effort": "low"},
    "medium": {"model": "gpt-6.2-sol", "effort": "medium"},
    # why: Codex only implements; reasoning and design stay with Claude, so no tier uses the top reasoning model
    "hard": {"model": "gpt-6.2-sol", "effort": "high"},
}
# why: OpenCode takes no effort here; a model name carries its variant, and only free models are used
OPENCODE_TIERS = {
    # why: only zero-retention models (the others keep or train on the code); see references/benchmarks.md
    "easy": {"model": "opencode/hy4-flash-free", "effort": None},
    "medium": {"model": "opencode/deepseek-v4.1-flash-free", "effort": None},
    "hard": {"model": "opencode/deepseek-v4.1-flash-free", "effort": None},
}
ENGINE_TIERS = {"codex": DEFAULT_TIERS, "opencode": OPENCODE_TIERS}
ORDER = ["easy", "medium", "hard"]
# why: ultra hands work on to sub-agents and persistent runs open-ended; a delegated unit is bounded, so both stay out
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
PROFILE = "delegate"
CHECK_SERVER = "delegate_check"
# why: the one free model of OpenCode Zen whose name does not end in -free
FREE_EXTRA = {"opencode/big-pickle"}


def is_free(model):
    return model.endswith("-free") or model in FREE_EXTRA


def tiers_path(explicit=None, env=None, home=None):
    env = os.environ if env is None else env
    if explicit:
        return explicit
    for var in ("DELEGATE_TIERS", "CODEX_DELEGATE_TIERS"):
        if env.get(var):
            return env[var]
    home = home or os.path.expanduser("~")
    path = os.path.join(home, ".config", "delegate", "tiers.json")
    legacy = os.path.join(home, ".config", "codex-delegate", "tiers.json")
    return legacy if not os.path.isfile(path) and os.path.isfile(legacy) else path


def load_tiers(path, engine="codex"):
    """The tier table of one engine. The file is {"codex": {...}, "opencode": {...}}; a flat file is Codex's."""
    tiers = {name: dict(spec) for name, spec in ENGINE_TIERS[engine].items()}
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        override = data.get(engine, {}) if any(k in ENGINES for k in data) else (data if engine == "codex" else {})
        for name, spec in override.items():
            if name not in tiers:
                raise ValueError(f"unknown tier {name!r} in {path}: use one of {', '.join(ORDER)}")
            tiers[name].update(spec)
    for name, spec in tiers.items():
        if not spec.get("model"):
            raise ValueError(f"tier {name}: no model")
        if engine == "codex" and spec.get("effort") not in EFFORTS:
            raise ValueError(f"tier {name}: effort {spec.get('effort')!r} is not one of {sorted(EFFORTS)}")
    return tiers


def check_free(spec):
    """OpenCode runs spend the free quota only: refuse a model that is not free."""
    if not is_free(spec["model"]):
        raise ValueError(f"{spec['model']} is not a free OpenCode model; pick one from --show-models, or pass --allow-paid")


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


def toml(value):
    """A TOML inline value for a -c override: strings, lists and tables."""
    if isinstance(value, dict):
        return "{" + ", ".join(f"{json.dumps(k)} = {toml(v)}" for k, v in value.items()) + "}"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(toml(v) for v in value) + "]"
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(value)


def filesystem_profile(cwd, plan, write=True):
    """[permissions.delegate.filesystem] for a scope plan.

    The machine stays readable as in workspace-write; in the worktree only the write
    paths and existing build outputs are writable, and the read-blocked paths are denied
    (more specific entries win). Temp stays writable; the network stays off.
    """
    tree = {}
    if write:
        for p in plan["write"] + plan["outputs"]:
            tree[p] = "write"
    for p in plan["deny_read"]:
        tree[p] = "deny"
    fs = {":root": "read", ":tmpdir": "write", ":slash_tmp": "write"}
    if tree:
        fs[cwd] = tree
    return fs


def exec_command(codex, spec, prompt, cwd, write=True, plan=None, check=None):
    """The codex exec argv; the handoff goes last, as the prompt argument."""
    cmd = [codex, "exec", "-C", cwd, "--json", "-m", spec["model"],
           "-c", f"model_reasoning_effort={toml(spec['effort'])}",
           # why: nobody answers an approval in a delegated run
           "-c", 'approval_policy="never"']
    if plan is None:
        cmd += ["-s", "workspace-write" if write else "read-only"]
    else:
        cmd += ["-c", f"default_permissions={toml(PROFILE)}",
                "-c", f"permissions.{PROFILE}.filesystem={toml(filesystem_profile(cwd, plan, write))}"]
    if check:
        server = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_check_mcp.py")
        key = f"mcp_servers.{CHECK_SERVER}"
        cmd += ["-c", f"{key}.command={toml(sys.executable)}",
                "-c", f"{key}.args={toml([server, cwd, check])}",
                # why: with approval_policy never, an MCP call that needs approval fails
                "-c", f'{key}.default_tools_approval_mode="approve"']
    cmd.append(prompt)
    return cmd


def parse_events(stdout):
    """Usage, tool calls and the final message from codex exec --json."""
    usage = {"input_tokens": 0, "cached_tokens": 0, "output_tokens": 0}
    tools, text, thread = 0, "", None
    for line in stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        kind, item = e.get("type"), e.get("item") or {}
        if kind == "thread.started":
            thread = e.get("thread_id")
        elif kind == "turn.completed":
            u = e.get("usage") or {}
            usage["input_tokens"] += u.get("input_tokens", 0)
            usage["cached_tokens"] += u.get("cached_input_tokens", 0)
            usage["output_tokens"] += u.get("output_tokens", 0)
        elif kind == "item.completed":
            if item.get("type") == "agent_message":
                text = item.get("text", "")
            elif item.get("type") in ("command_execution", "mcp_tool_call", "file_change", "web_search"):
                tools += 1
    return {**usage, "cost_usd": None, "turns": None, "tool_calls": tools, "session_id": thread, "text": text}


def sandbox_prefix(cwd, plan, write=True, home=None, bwrap="bwrap", tmp=True):
    """The bubblewrap argv that holds an OpenCode run to its scope.

    The root is read-only; the worktree (or only the scope's write paths and existing build
    outputs) is writable; OpenCode's own state directories stay writable; the read-blocked
    paths are masked. The network stays on, because the model is remote.
    """
    home = home or os.path.expanduser("~")
    cmd = [bwrap, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
           "--unshare-pid", "--die-with-parent", "--chdir", cwd]
    # why: a worktree under /tmp would be hidden by a fresh tmpfs there
    if tmp and not (cwd + os.sep).startswith("/tmp/"):
        cmd += ["--tmpfs", "/tmp"]
    for rel in (".local/share/opencode", ".local/state/opencode", ".cache/opencode", ".config/opencode"):
        path = os.path.join(home, rel)
        if os.path.isdir(path):
            cmd += ["--bind", path, path]
    if write:
        paths = [cwd] if plan is None else [os.path.join(cwd, p) for p in plan["write"] + plan["outputs"]]
        for path in paths:
            if not os.path.exists(path):
                if "." in os.path.basename(path):
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    open(path, "a").close()
                else:
                    os.makedirs(path, exist_ok=True)
            cmd += ["--bind", path, path]
    for rel in (plan or {}).get("deny_read", []):
        path = os.path.join(cwd, rel)
        if os.path.isdir(path):
            cmd += ["--tmpfs", path]
        elif os.path.exists(path):
            cmd += ["--ro-bind", "/dev/null", path]
    return cmd


def opencode_command(opencode, spec, prompt, cwd, write=True, plan=None, sandbox=True, bwrap="bwrap"):
    """The opencode run argv, inside bubblewrap unless the sandbox is off; the handoff goes last."""
    cmd = [opencode, "run", "--standalone", "--auto", "--format", "json", "--archived", "-m", spec["model"], prompt]
    return (sandbox_prefix(cwd, plan, write, bwrap=bwrap) + cmd) if sandbox else cmd


def parse_opencode_events(stdout):
    """Usage, tool calls and the final message from opencode run --format json."""
    usage = {"input_tokens": 0, "cached_tokens": 0, "output_tokens": 0}
    cost, tools, turns, text, session = 0.0, 0, 0, "", None
    for line in stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        session = session or e.get("sessionID")
        part, kind = e.get("part") or {}, e.get("type")
        if kind == "step_finish":
            t = part.get("tokens") or {}
            usage["input_tokens"] += t.get("input", 0)
            usage["cached_tokens"] += (t.get("cache") or {}).get("read", 0)
            usage["output_tokens"] += t.get("output", 0) + t.get("reasoning", 0)
            cost += part.get("cost") or 0
            turns += 1
        elif kind == "tool_use":
            tools += 1
        elif kind == "text":
            text = part.get("text", text)
    return {**usage, "cost_usd": cost, "turns": turns, "tool_calls": tools, "session_id": session, "text": text}


def free_models(opencode="opencode"):
    out = subprocess.run([opencode, "models"], capture_output=True, text=True).stdout
    return [m for m in out.split() if is_free(m)]


def run_check(cwd, command):
    """The check once more, outside any sandbox, for the ledger's verdict."""
    return subprocess.run(command, shell=True, cwd=cwd, capture_output=True).returncode == 0


def execute(a, spec, prompt, prompt_file, cwd, ledger_root, unit_scope, check, replay_of=None):
    """One delegated run: build the command, run it, guard it, check it, record it."""
    write = not a.read_only
    if a.engine == "opencode":
        if a.background:
            raise ValueError("--background is for the Codex engine only")
        if not a.allow_paid:
            check_free(spec)
        opencode = os.environ.get("OPENCODE_BIN") or shutil.which("opencode")
        bwrap = shutil.which("bwrap")
        if not a.dry_run and not opencode:
            print(f"{NAME}: opencode not found on PATH; install OpenCode, or set OPENCODE_BIN", file=sys.stderr)
            return 3
        if not a.dry_run and not bwrap and not a.no_sandbox:
            print(f"{NAME}: bwrap (bubblewrap) not found; it holds an OpenCode run to its scope. "
                  "Install it, or pass --no-sandbox to rely on the post-run guard only", file=sys.stderr)
            return 3
        plan = scoping.plan(cwd, unit_scope, read_block=not a.no_read_block) if unit_scope else None
        cmd = opencode_command(opencode or "opencode", spec, prompt, cwd, write=write, plan=plan,
                               sandbox=not a.no_sandbox, bwrap=bwrap or "bwrap")
        parse = parse_opencode_events
    elif a.background:
        if unit_scope or check:
            raise ValueError("--background runs through the Codex plugin, which cannot take a scope or a check (#76)")
        companion = find_companion()
        if not companion:
            print(f"{NAME}: Codex plugin companion not found; install the codex plugin "
                  "(openai/codex-plugin-cc) and run /codex:setup, or set CODEX_COMPANION", file=sys.stderr)
            return 3
        cmd = build_command(companion, spec, cwd, prompt_file, write=write, background=True, as_json=a.json)
        if a.dry_run:
            print(" ".join(cmd))
            return 0
        print(f"{NAME}: background run, not recorded in the ledger", file=sys.stderr)
        return subprocess.call(cmd, cwd=cwd)
    else:
        if not a.codex and not a.dry_run:
            print(f"{NAME}: codex not found on PATH; install the Codex CLI and log in, or set CODEX_BIN",
                  file=sys.stderr)
            return 3
        a.codex = a.codex or "codex"
        plan = scoping.plan(cwd, unit_scope, read_block=not a.no_read_block) if unit_scope else None
        cmd = exec_command(a.codex, spec, prompt, cwd, write=write, plan=plan, check=check)
        parse = parse_events
    if a.dry_run:
        print(" ".join(cmd[:-1] + ["<handoff>"]))
        return 0
    if ledger_root is None or a.no_ledger:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        print(parse(proc.stdout)["text"])
        return proc.returncode
    entry = ledger.new_entry(a.engine, a.tier, spec, read_only=a.read_only, base=ledger.head(cwd),
                             handoff=None if a.no_handoff else ledger.save_handoff(ledger_root, prompt),
                             scope=unit_scope, read_block=not a.no_read_block, check=check, replay_of=replay_of)
    before = scoping.snapshot(cwd)
    started = time.monotonic()
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    result = parse(proc.stdout)
    text = result.pop("text")
    result.update({"exit": proc.returncode, "secs": round(time.monotonic() - started, 1)})
    entry["result"] = result
    entry["size"] = {"handoff_chars": len(prompt), **ledger.written(cwd, scoping.run_changed(cwd, before))}
    if unit_scope:
        entry["guard"] = scoping.guard(cwd, unit_scope, before)
    if check:
        entry["check_passed"] = run_check(cwd, check)
    path = ledger.record(ledger_root, entry)
    if a.json:
        print(json.dumps({**entry, "text": text}, indent=2, sort_keys=True))
    else:
        print(text)
        if proc.returncode and proc.stderr:
            print(proc.stderr[-4000:], file=sys.stderr)
    print(f"{NAME}: ledger entry {entry['id']} in {os.path.relpath(path, ledger_root)}", file=sys.stderr)
    if proc.returncode:
        return proc.returncode
    if entry["guard"]:
        print(f"{NAME}: changed outside the write scope: " + ", ".join(entry["guard"]), file=sys.stderr)
        return 4
    if entry["check_passed"] is False:
        print(f"{NAME}: the check failed: {check}", file=sys.stderr)
        return 5
    return 0


def tier_spec(tiers, a):
    return {**tiers[a.tier], **({"model": a.model} if a.model else {}), **({"effort": a.effort} if a.effort else {})}


def default_engine(env=None):
    env = os.environ if env is None else env
    engine = env.get("DELEGATE_ENGINE") or DEFAULT_ENGINE
    if engine not in ENGINES:
        raise ValueError(f"DELEGATE_ENGINE {engine!r} is not one of {', '.join(ENGINES)}")
    return engine


def replay(a, root):
    """Run a recorded handoff again, at its base commit, with this call's settings where given."""
    entry = ledger.find(root, a.replay)
    if not entry:
        raise ValueError(f"no ledger entry {a.replay}")
    if not entry.get("base"):
        raise ValueError(f"entry {a.replay} has no base commit to replay from")
    prompt = ledger.load_handoff(root, entry["handoff"] or "")
    a.tier = a.tier or entry["tier"]
    # why: a replay runs on the engine that made the entry, unless told otherwise; an entry of the other delegate skill has none of ours
    a.engine = a.engine or (entry["harness"] if entry["harness"] in ENGINES else default_engine())
    tiers = load_tiers(tiers_path(a.tiers), a.engine)
    spec = tier_spec(tiers, a)
    if not (a.model or a.effort) and entry["harness"] == a.engine and a.tier == entry["tier"]:
        spec = {"model": entry["model"], "effort": entry["effort"]}
    recorded = entry.get("scope") or {}
    unit_scope = scoping.Scope(recorded.get("write", []) + a.write, recorded.get("read", []) + a.read,
                               name=recorded.get("name"))
    a.no_read_block = a.no_read_block or (bool(recorded) and not entry.get("read_block"))
    a.read_only = a.read_only or entry.get("read_only", False)
    check = a.check or entry.get("check")
    with ledger.worktree_at(root, entry["base"], setup=a.setup) as tree:
        return execute(a, spec, prompt, None, tree, root, unit_scope or None, check, replay_of=entry["id"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("tier", nargs="?", choices=ORDER)
    p.add_argument("--prompt-file", help="the handoff prompt")
    p.add_argument("--cwd", default=os.getcwd(), help="the worktree Codex works in")
    p.add_argument("--read-only", action="store_true", help="no edits: diagnosis, research, review")
    p.add_argument("--engine", choices=ENGINES, help="who implements: opencode (free models, the default) or codex")
    p.add_argument("--allow-paid", action="store_true", help="opencode: allow a model that is not free")
    p.add_argument("--no-sandbox", action="store_true", help="opencode: skip bubblewrap; the scope is then only checked after the run")
    p.add_argument("--show-models", action="store_true", help="opencode: list the free models of the account")
    p.add_argument("--background", action="store_true", help="codex: run through the Codex plugin; no scope, not recorded")
    p.add_argument("--json", action="store_true", help="print the ledger entry and the result as JSON")
    p.add_argument("--scope", metavar="NAME", help="a named scope from .agent-scopes.toml")
    p.add_argument("--write", action="append", default=[], metavar="PATH", help="a path the unit may write (repeatable)")
    p.add_argument("--read", action="append", default=[], metavar="PATH",
                   help="a path the unit may read besides its write paths (repeatable)")
    p.add_argument("--no-read-block", action="store_true", help="with a scope, let the unit read the whole repository")
    p.add_argument("--check", metavar="CMD", help="the unit's check, offered as the run_check tool and run after")
    p.add_argument("--no-ledger", action="store_true", help="do not record the run in .agent-delegate/")
    p.add_argument("--no-handoff", action="store_true", help="record the run but not the handoff text")
    p.add_argument("--replay", metavar="ID", help="run a ledger entry's handoff again at its base commit")
    p.add_argument("--setup", metavar="CMD", help="with --replay: prepare the fresh worktree first (e.g. npm ci)")
    p.add_argument("--model", help="override the tier's model")
    p.add_argument("--effort", choices=sorted(EFFORTS), help="codex: override the tier's effort")
    p.add_argument("--tiers", help="JSON file overriding the tier table")
    p.add_argument("--dry-run", action="store_true", help="print the command, run nothing")
    p.add_argument("--show-tiers", action="store_true", help="print the tier table in effect")
    p.add_argument("--next", metavar="TIER", choices=ORDER, help="print the tier above TIER")
    a = p.parse_args(argv)

    try:
        if not a.replay:
            a.engine = a.engine or default_engine()
        tiers = load_tiers(tiers_path(a.tiers), a.engine) if a.engine else None
    except (ValueError, json.JSONDecodeError) as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 2
    if a.show_models:
        print("\n".join(free_models(os.environ.get("OPENCODE_BIN") or "opencode")))
        return 0
    if a.show_tiers:
        print(json.dumps(tiers, indent=2))
        return 0
    if a.next:
        up = escalate(a.next)
        print(up or "none")
        return 0 if up else 1
    a.codex = os.environ.get("CODEX_BIN") or shutil.which("codex")
    cwd = os.path.abspath(a.cwd)
    try:
        root = scoping.repo_root(cwd)
    except ValueError:
        root = None  # why: outside a repository there is no scope to hold and no ledger to write
    try:
        if a.replay:
            if not root:
                raise ValueError("--replay needs a git repository")
            return replay(a, root)
        if not a.tier or not a.prompt_file:
            p.error("tier and --prompt-file are required")
        prompt_file = os.path.abspath(a.prompt_file)
        if not os.path.isfile(prompt_file):
            print(f"{NAME}: no prompt file {prompt_file}", file=sys.stderr)
            return 2
        with open(prompt_file, encoding="utf-8") as fh:
            prompt = fh.read()
        if not root and (a.scope or a.write or a.read):
            raise ValueError("a scope needs a git repository")
        unit_scope = scoping.resolve_scope(root, a.scope, a.write, a.read) if root else scoping.Scope()
        check = a.check or unit_scope.check
        return execute(a, tier_spec(tiers, a), prompt, prompt_file, cwd, root, unit_scope or None, check)
    except ValueError as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
