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
import datetime
import glob
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs as background  # noqa: E402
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
EXPLORE_SCHEMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates",
                              "explore-report.schema.json")
# why: the planner reads this report instead of the code, so it must be short and the same shape every time
EXPLORE_RULES = """

## Report format
This is a read-only exploration: change no file. Read only what answers the questions above.
Reply with one JSON object and nothing else, with these keys:
- "summary": what the code does where the task lands, at most five sentences.
- "files": [{"path", "why"}], the files the change would touch or must follow, at most 15.
- "symbols": [{"name", "path", "why"}], the functions, types or routes involved, at most 15.
- "risks": what could break, at most 8 short items.
- "questions": what the planner must decide before the change, at most 5.
- "check": the command that would prove the change done, or null.
"""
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


BILLING = {"free", "flat", "metered"}
TIER_NAMES = ORDER + ["explore", "review"]
REVIEW_SCHEMA = os.path.join(os.path.dirname(EXPLORE_SCHEMA), "review-report.schema.json")
MAX_REVIEWS = 2
REVIEW_DIFF_LIMIT = 60000


def routing_path(env=None, home=None):
    env = os.environ if env is None else env
    if env.get("DELEGATE_ROUTING"):
        return env["DELEGATE_ROUTING"]
    return os.path.join(home or os.path.expanduser("~"), ".config", "delegate", "routing.toml")


def route_entry(item, providers, where):
    """One model of a profile: "provider:model" or {provider, model, effort}, with its provider's engine and billing."""
    if isinstance(item, str):
        provider, _, model = item.partition(":")
        effort = None
    else:
        provider, model, effort = item.get("provider", ""), item.get("model", ""), item.get("effort")
    if not model:
        raise ValueError(f"{where}: {item!r} names no model; write \"provider:model\"")
    if "<" in model:
        raise ValueError(f"{where}: {model!r} is a placeholder; fill in a model the account lists")
    if provider not in providers:
        raise ValueError(f"{where}: unknown provider {provider!r}; add it under [providers.{provider}]")
    p = providers[provider]
    if p.get("engine") not in ENGINES:
        raise ValueError(f"provider {provider}: engine {p.get('engine')!r} is not one of {', '.join(ENGINES)}")
    if p.get("billing") not in BILLING:
        raise ValueError(f"provider {provider}: billing {p.get('billing')!r} is not one of {', '.join(sorted(BILLING))}")
    if p["engine"] == "codex":
        effort = effort or "medium"
        if effort not in EFFORTS:
            raise ValueError(f"{where}: effort {effort!r} is not one of {sorted(EFFORTS)}")
    return {"model": model, "effort": effort, "engine": p["engine"], "provider": provider, "billing": p["billing"]}


def load_routing(path, plan=None, env=None):
    """(profile name, {tier: spec}) from a routing file.

    Providers say which engine runs a model and how it is billed (free, flat: a subscription, metered: per token);
    a profile maps each tier to an ordered list of models, the first one used, the others its fallbacks.
    """
    env = os.environ if env is None else env
    with open(path, "rb") as fh:
        data = tomllib.load(fh)
    name = plan or env.get("DELEGATE_PLAN") or data.get("active")
    profiles = data.get("profiles") or {}
    if not name:
        raise ValueError(f"{path}: no active profile; set active, DELEGATE_PLAN or --plan")
    if name not in profiles:
        raise ValueError(f"{path}: no profile {name!r}; profiles: {', '.join(sorted(profiles)) or 'none'}")
    tiers = {}
    for tier, items in profiles[name].items():
        if tier not in TIER_NAMES:
            raise ValueError(f"profile {name}: unknown tier {tier!r}; use {', '.join(TIER_NAMES)}")
        items = items if isinstance(items, list) else [items]
        specs = [route_entry(item, data.get("providers") or {}, f"profile {name}, tier {tier}") for item in items]
        if not specs:
            raise ValueError(f"profile {name}, tier {tier}: no model")
        # why: a fallback continues the same engine session, which cannot move to another engine
        if len({s["engine"] for s in specs}) > 1:
            raise ValueError(f"profile {name}, tier {tier}: all models of a tier must run on one engine")
        tiers[tier] = {**specs[0], "fallback": [s["model"] for s in specs[1:]],
                       "fallback_billing": [s["billing"] for s in specs[1:]]}
    return name, tiers


def load_identities(path):
    """[identities."<provider or model>"] name and email from the routing file, for Co-authored-by; none without it."""
    if not path or not os.path.isfile(path):
        return {}
    with open(path, "rb") as fh:
        return tomllib.load(fh).get("identities") or {}


PROTECTED = {"main", "master", "dev", "develop"}


def trailers(entry, orchestrator=None, identities=None):
    """The commit trailers of a ledger entry: who ran it, on which model, how it went."""
    identities = identities or {}
    provider = entry.get("provider")
    out = []
    for model in entry.get("models") or [entry["model"]]:
        who = identities.get(model) or identities.get(provider or "") or {}
        if who.get("email"):
            out.append(("Co-authored-by", f"{who.get('name') or model} <{who['email']}>"))
    out.append(("AI-Executor", entry["harness"]))
    for model in entry.get("models") or [entry["model"]]:
        out.append(("AI-Model", f"{provider}/{model}" if provider and not model.startswith(provider + "/") else model))
    if orchestrator:
        out.append(("AI-Orchestrator", orchestrator))
    if entry.get("reviewer"):
        out.append(("AI-Reviewer", entry["reviewer"]))
    out += [("AI-Delegation-ID", entry["id"]), ("AI-Attempts", str(entry.get("attempts", 1))),
            ("AI-Validation", ledger.status(entry))]
    out += [("Fixes-Delegation", d) for d in entry.get("fixes") or []]
    return out


def with_trailers(cwd, message, pairs):
    """The message with the trailers added through git, which keeps the ones already there and skips repeats."""
    cmd = ["git", "-C", cwd, "interpret-trailers", "--if-exists", "addIfDifferent"]
    for key, value in pairs:
        cmd += ["--trailer", f"{key}: {value}"]
    return subprocess.run(cmd, input=message, capture_output=True, text=True, check=True).stdout


def commit_unit(cwd, ledger_root, entry, paths, message, pairs):
    """Commit the unit's changes and its ledger line on the current branch. (ok, sha or the reason it did not)"""
    git = ["git", "-C", cwd]
    branch = subprocess.run(git + ["rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
    if branch in PROTECTED or branch == "HEAD":
        return False, f"not committing on {branch!r}: run the unit on its own branch"
    # why: the handoff is committed on purpose so --replay and compare work from any checkout
    meta = [os.path.relpath(p, cwd) for p in (ledger.ledger_path(ledger_root), os.path.join(ledger_root, ledger.DIR,
            ".gitignore")) + ((ledger.handoff_path(ledger_root, entry["handoff"]),) if entry.get("handoff") else ())
            if os.path.exists(p) and not os.path.relpath(p, cwd).startswith("..")]
    # why: files the check made (caches, build output) stay out when the repository ignores them
    ignored = set(subprocess.run(git + ["check-ignore", "--stdin"], input="\n".join(paths), capture_output=True,
                                 text=True).stdout.split("\n"))
    files = [p for p in paths if p not in ignored] + meta
    add = subprocess.run(git + ["add", "-A", "--", *files], capture_output=True, text=True)
    if add.returncode:
        return False, add.stderr.strip()[-300:]
    done = subprocess.run(git + ["commit", "-q", "-F", "-"], input=with_trailers(cwd, message, pairs),
                          capture_output=True, text=True)
    if done.returncode:
        return False, (done.stderr or done.stdout).strip()[-300:]
    return True, subprocess.run(git + ["rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def check_billing(spec, allow_paid=False):
    """Only free and subscription (flat) models run on their own; per-token (metered) ones need --allow-paid."""
    if "billing" not in spec:
        return
    for model, billing in [(spec["model"], spec["billing"])] + list(zip(spec.get("fallback") or [],
                                                                        spec.get("fallback_billing") or [])):
        if billing == "metered" and not allow_paid:
            raise ValueError(f"{model} is billed per token ({spec.get('provider')}); pass --allow-paid to use it")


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


def exec_command(codex, spec, prompt, cwd, write=True, plan=None, check=None, schema=None):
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
    if schema:
        cmd += ["--output-schema", schema]
    cmd.append(prompt)
    return cmd


def parse_events(stdout):
    """Usage, tool calls and the final message from codex exec --json."""
    usage = {"input_tokens": 0, "cached_tokens": 0, "output_tokens": 0}
    tools, text, thread, error = 0, "", None, None
    for line in stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        kind, item = e.get("type"), e.get("item") or {}
        if kind == "thread.started":
            thread = e.get("thread_id")
        elif kind in ("error", "turn.failed"):
            error = e.get("message") or (e.get("error") or {}).get("message") or error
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
    return {**usage, "cost_usd": None, "turns": None, "tool_calls": tools, "session_id": thread, "text": text,
            "error": error}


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


def opencode_command(opencode, spec, prompt, cwd, write=True, plan=None, sandbox=True, bwrap="bwrap", session=None):
    """The opencode run argv, inside bubblewrap unless the sandbox is off; the handoff goes last.

    With a session, the run continues that session (a fix round) instead of starting one.
    """
    cmd = [opencode, "run", "--standalone", "--auto", "--format", "json", "--archived", "-m", spec["model"]]
    cmd += (["-s", session] if session else []) + [prompt]
    return (sandbox_prefix(cwd, plan, write, bwrap=bwrap) + cmd) if sandbox else cmd


def parse_opencode_events(stdout):
    """Usage, tool calls and the final message from opencode run --format json."""
    usage = {"input_tokens": 0, "cached_tokens": 0, "output_tokens": 0}
    cost, tools, turns, text, session, error, retry_after = 0.0, 0, 0, "", None, None, None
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
        elif kind == "error":
            err = e.get("error") or {}
            error = " ".join(x for x in (err.get("type"), err.get("message")) if x) or error
            retry_after = (err.get("retryAfterMs") or 0) / 1000 or retry_after
    return {**usage, "cost_usd": cost, "turns": turns, "tool_calls": tools, "session_id": session, "text": text,
            "error": error, "retry_after": retry_after}


def codex_resume(cmd, session, prompt):
    """codex exec resume with the settings of the first run's argv: same model, effort, profile and check server.

    resume takes no -C (it runs in the process's directory) and no -s, so the sandbox mode goes in as config.
    """
    out, rest, i = cmd[:2] + ["resume"], cmd[2:-1], 0
    while i < len(rest):
        if rest[i] == "-C":
            i += 2
            continue
        if rest[i] == "-s":
            out += ["-c", f"sandbox_mode={toml(rest[i + 1])}"]
            i += 2
            continue
        out.append(rest[i])
        i += 1
    return out + [session, prompt]


# why: build and test tools print errors in many shapes; these catch most of them, and the tail catches the rest
ERROR_LINE = re.compile(r"error|fail|exception|traceback|assert|panic|cannot|unresolved|undefined|expected"
                        r"|^\s*at |:\d+(:\d+)?[:)]", re.IGNORECASE)


def filter_check(output, tail=30, limit=4000):
    """The part of a check's output worth sending back: error-looking lines, then the last lines, no repeats."""
    lines = output.splitlines()
    keep, seen = [], set()
    for line in [x for x in lines[:-tail] if ERROR_LINE.search(x)] + lines[-tail:]:
        if line.strip() and line not in seen:
            seen.add(line)
            keep.append(line)
    text = "\n".join(keep)
    return text if len(text) <= limit else "...\n" + text[-limit:]


def failure_signature(output):
    """A hash of the error lines with numbers masked, so the same failure in another round matches."""
    errors = [re.sub(r"\d+", "#", x.strip()) for x in output.splitlines() if ERROR_LINE.search(x)]
    return ledger.digest("\n".join(errors or output.splitlines()[-5:]))[:16]


def fix_prompt(check, filtered, attempt, max_attempts):
    return (f"The check `{check}` failed after your changes (attempt {attempt} of {max_attempts}). "
            "Find the cause and fix it, within the same scope and rules as before, then report as before.\n\n"
            f"Check output, filtered:\n```\n{filtered}\n```\n")


def diff_of(root, paths):
    """The run's changes as one patch: tracked paths against HEAD, new files whole."""
    if not paths:
        return ""
    git = ["git", "-C", root, "-c", "core.quotepath=off"]
    tracked = [p for p in subprocess.run(git + ["ls-files", "-z", "--", *paths], capture_output=True,
                                         text=True).stdout.split("\0") if p]
    out = subprocess.run(git + ["diff", "--no-color", "--no-ext-diff", "HEAD", "--", *tracked], capture_output=True,
                         text=True, errors="replace").stdout if tracked else ""
    for rel in sorted(set(paths) - set(tracked)):
        if os.path.isfile(os.path.join(root, rel)):
            out += subprocess.run(git + ["diff", "--no-color", "--no-index", "--", "/dev/null", rel], cwd=root,
                                  capture_output=True, text=True, errors="replace").stdout
    return out


def diff_stat(patch):
    """[(path, added, removed)] from a patch."""
    stats, current = [], None
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            current = [line.rsplit(" b/", 1)[-1], 0, 0]
            stats.append(current)
        elif current and line.startswith("+") and not line.startswith("+++"):
            current[1] += 1
        elif current and line.startswith("-") and not line.startswith("---"):
            current[2] += 1
    return [tuple(s) for s in stats]


def summary(entry, patch, text, run_path, full=False, report_lines=10, files=15):
    """The compact result the orchestrator reads; the artifacts hold the rest."""
    r, state = entry["result"], ledger.status(entry)
    effort = f"/{entry['effort']}" if entry.get("effort") else ""
    attempts = entry.get("attempts", 1)
    out = [f"status: {state}" + (f" after {attempts} attempt(s)" if attempts else "")
           + ("" if state in ledger.OK else " - needs Claude"),
           f"run: {entry['id']}  {entry['harness']} {entry['model']}{effort}  tier {entry['tier']}  {r.get('secs')}s  "
           f"tokens in {r.get('input_tokens')} cached {r.get('cached_tokens')} out {r.get('output_tokens')}"]
    if entry.get("error"):
        out.append(f"error: {entry['error']}")
    review = entry.get("review")
    if review:
        blocking = [f for f in review.get("findings") or [] if f.get("severity") == "blocking"]
        out.append(f"review: {review['verdict']} by {review['model']} after {review['rounds']} round(s)"
                   + (f", {len(blocking)} blocking" if blocking else "") + (f" ({review['error']})" if review.get("error")
                                                                           else ""))
        out += [f"  {f.get('file')}:{f.get('line') or '-'}: {f.get('summary')}" for f in blocking[:5]]
    if entry.get("retries") or len(entry.get("models") or []) > 1:
        out.append(f"recovered: {entry.get('retries', 0)} retries, models " + " -> ".join(entry.get("models") or []))
    if entry.get("check"):
        verdict = {True: "pass", False: "fail", None: "not run"}[entry.get("check_passed")]
        out.append(f"check: {verdict}  {entry['check']}")
    if entry.get("scope"):
        out.append("guard: " + ("ok" if not entry.get("guard") else "outside the scope: " + ", ".join(entry["guard"])))
    stat = diff_stat(patch)
    shown = ", ".join(f"{p} +{a}/-{d}" for p, a, d in stat[:files])
    out.append("changed: " + (shown + (f" and {len(stat) - files} more" if len(stat) > files else "") if stat
                              else "nothing"))
    lines = text.strip().splitlines()
    if full or len(lines) <= report_lines:
        body = lines
    else:
        body = [x[:200] for x in lines[:report_lines]] + [f"... {len(lines) - report_lines} more lines in report.md"]
    out.append("report:")
    out += ["  " + x for x in body] or ["  (none)"]
    out.append(f"artifacts: {run_path}  (ledger.py show {entry['id']} --diff | --log | --check | --report)")
    return "\n".join(out)


def parse_report(text):
    """The exploration report as a dict, or None when the engine did not answer in JSON."""
    body = text.strip()
    fence = re.match(r"^```(?:json)?\s*\n(.*)\n```$", body, re.DOTALL)
    body = fence.group(1) if fence else body
    start, end = body.find("{"), body.rfind("}")
    try:
        data = json.loads(body[start:end + 1]) if start >= 0 else None
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def render_report(data, items=15):
    """The exploration report as short text lines."""
    out = [data.get("summary") or ""]
    for key, title in (("files", "files"), ("symbols", "symbols")):
        rows = data.get(key) or []
        if rows:
            out.append(f"{title}:")
            for r in rows[:items]:
                name = r.get("name")
                where = f"{name} ({r.get('path')})" if name else r.get("path")
                out.append(f"  {where}: {r.get('why', '')}")
    for key in ("risks", "questions"):
        if data.get(key):
            out.append(f"{key}:")
            out += [f"  - {x}" for x in data[key][:items]]
    if data.get("check"):
        out.append(f"check: {data['check']}")
    return "\n".join(x for x in out if x)


TIMEOUT_PROMPT = ("This round was stopped at its time limit. Finish the unit with the smallest change that "
                  "completes it, without starting anything new, then report as before.")
# why: an engine reports failures as free text; these words separate what a wait or another model can fix
FAILURE_KINDS = [
    ("session", re.compile(r"session.{0,40}(not found|invalid|no such|does not exist|unknown)", re.IGNORECASE)),
    ("limit", re.compile(r"free.?limit|usage limit|quota|insufficient|billing|credit", re.IGNORECASE)),
    ("transient", re.compile(r"\b429\b|rate.?limit|overloaded|\b5\d\d\b|timed? ?out|timeout|ECONNRESET|connection"
                             r"|network|disconnected|unavailable|temporar", re.IGNORECASE)),
]
BACKOFF = [30, 120, 480]
SLEEP = time.sleep


def classify_failure(text):
    """session, limit, transient or other: what kind of engine failure the text reports."""
    return next((kind for kind, pattern in FAILURE_KINDS if pattern.search(text or "")), "other")


def backoff(retries, retry_after=None):
    """Seconds to wait before the next try: the engine's own retry-after when it gives one."""
    return int(retry_after) if retry_after else BACKOFF[min(retries, len(BACKOFF) - 1)]


ENGINE = []


def stop_engine(signum, frame):
    """SIGTERM to a background job: stop the engine round it runs (its own process group), then the job."""
    for proc in ENGINE:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    sys.exit(128 + signum)


def run_engine(cmd, cwd, timeout=None):
    """Run one engine round; past the timeout its whole process group is killed. (code, stdout, stderr, timed_out)"""
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                            text=True, errors="replace", start_new_session=True)
    ENGINE[:] = [proc]
    try:
        out, err = proc.communicate(timeout=timeout)
        return proc.returncode, out, err, False
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, err = proc.communicate()
        return 124, out or "", err or "", True


def review_prompt(handoff, check, patch, files):
    """The handoff of an independent review: the task, its check and the change, and only blocking findings asked."""
    cut = len(patch) > REVIEW_DIFF_LIMIT
    task = handoff if len(handoff) <= 6000 else handoff[:6000] + "\n[...]"
    check_line = f"`{check}` passes on this change." if check else "No check was given."
    cut_line = "The diff is cut here; read the changed files themselves: " + ", ".join(files) if cut else ""
    body = patch[:REVIEW_DIFF_LIMIT]
    return f"""# Review a delegated change

Another agent made this change; you did not write it. This is a read-only review: change no file.

## The task it was given
{task}

## Its check
{check_line}

## The change
```diff
{body}
```
{cut_line}

## Report
Report only what blocks the change: a bug, a requirement of the task not met, a change the task did not ask for,
a security problem. Not style, naming or another way to write it; mark anything you mention but would not block on
as minor. Reply with one JSON object and nothing else:
{{"verdict": "pass" or "fail", "findings": [{{"file", "line" (or null), "severity": "blocking" or "minor", "summary"}}],
"notes": ""}}. Fail only with at least one blocking finding.
"""


def review_fix_prompt(findings):
    lines = [f"- {f.get('file')}:{f.get('line') or '-'}: {f.get('summary')}" for f in findings]
    return ("An independent review found blocking problems in your change. Fix them, within the same scope and rules "
            "as before, then report as before.\n\n" + "\n".join(lines) + "\n")


def review_verdict(data):
    """pass, fail (a blocking finding) or unclear (no JSON), and the blocking findings."""
    if not data:
        return "unclear", []
    blocking = [f for f in data.get("findings") or [] if isinstance(f, dict) and f.get("severity") == "blocking"]
    return ("fail" if blocking else "pass"), blocking


def add_usage(totals, r):
    for k in ("input_tokens", "cached_tokens", "output_tokens", "tool_calls"):
        totals[k] += r.get(k) or 0
    for k in ("cost_usd", "turns"):
        if r.get(k) is not None:
            totals[k] = (totals[k] or 0) + r[k]


def free_models(opencode="opencode"):
    out = subprocess.run([opencode, "models"], capture_output=True, text=True).stdout
    return [m for m in out.split() if is_free(m)]


def run_check(cwd, command):
    """The check, outside any sandbox: whether it passed, and its output (stdout and stderr together)."""
    proc = subprocess.run(command, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, errors="replace", stdin=subprocess.DEVNULL)
    return proc.returncode == 0, proc.stdout


def execute(a, spec, prompt, prompt_file, cwd, ledger_root, unit_scope, check, replay_of=None, session=None):
    """One delegated run: build the command, run it, guard it, check it, record it.

    With a session, the run continues that engine session (an implementation after its exploration).
    """
    write = not a.read_only
    explore = getattr(a, "explore", False)
    if explore:
        prompt += EXPLORE_RULES
    if a.engine == "opencode":
        if a.background:
            raise ValueError("--background is for the Codex engine only")
        if "billing" in spec:
            check_billing(spec, a.allow_paid)
        elif not a.allow_paid:
            for model in [spec["model"]] + list(spec.get("fallback") or []):
                check_free({"model": model})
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

        def build(model_spec, message, thread=None):
            return opencode_command(opencode or "opencode", model_spec, message, cwd, write=write, plan=plan,
                                    sandbox=not a.no_sandbox, bwrap=bwrap or "bwrap", session=thread)

        def build_review(model_spec, message):
            return opencode_command(opencode or "opencode", model_spec, message, cwd, write=False,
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
        check_billing(spec, a.allow_paid)
        plan = scoping.plan(cwd, unit_scope, read_block=not a.no_read_block) if unit_scope else None

        def build(model_spec, message, thread=None):
            cmd = exec_command(a.codex, model_spec, message, cwd, write=write, plan=plan, check=check,
                               schema=EXPLORE_SCHEMA if explore else None)
            return codex_resume(cmd, thread, message) if thread else cmd

        def build_review(model_spec, message):
            return exec_command(a.codex, model_spec, message, cwd, write=False, schema=REVIEW_SCHEMA)
        parse = parse_events
    cmd = build(spec, prompt, session)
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
    entry.update({"status": None, "attempts": 0, "kind": "explore" if explore else "change",
                  "continues": getattr(a, "continue_from", None), "rounds": 0, "retries": 0,
                  "models": [spec["model"]], "plan": getattr(a, "plan_name", None),
                  "provider": spec.get("provider"), "unit": getattr(a, "unit_id", None),
                  "job": os.environ.get("DELEGATE_JOB"), "fixes": getattr(a, "fixes", None) or []})
    before = scoping.snapshot(cwd)
    started = time.monotonic()
    totals = {"input_tokens": 0, "cached_tokens": 0, "output_tokens": 0, "cost_usd": None, "turns": None,
              "tool_calls": 0}
    events, stderr, check_log, text, seen = [], "", "", "", set()
    fallbacks, current, message, timed_out_once = list(spec.get("fallback") or []), dict(spec), prompt, False
    code, last_failure = 0, ""
    max_attempts = max(1, a.max_attempts)
    review_spec = getattr(a, "review_spec", None) or spec
    wants_review = write and not explore and (getattr(a, "review", "auto") == "always"
                                              or (getattr(a, "review", "auto") == "auto" and a.tier == "hard"))
    reviews = []

    def review_round():
        """Run the independent review when the unit calls for one; the fix message when it found blocking problems."""
        if not wants_review:
            return None
        paths = scoping.run_changed(cwd, before)
        if not paths:
            return None
        patch_now = diff_of(cwd, paths)
        rcode, rout, rerr, _ = run_engine(build_review(review_spec, review_prompt(prompt, check, patch_now, paths)),
                                          cwd, a.timeout or None)
        r = parse(rout)
        data = parse_report(r["text"])
        verdict, blocking = review_verdict(data if not rcode else None)
        reviews.append(verdict)
        ledger.save_artifact(ledger_root, entry["id"], f"review-{len(reviews)}.md", r["text"] or rerr)
        entry["reviewer"] = f"{a.engine}/{review_spec['model']}"
        entry["review"] = {"verdict": verdict, "rounds": len(reviews), "model": review_spec["model"],
                           "tokens": (r.get("input_tokens") or 0) + (r.get("output_tokens") or 0),
                           "findings": (data or {}).get("findings", [])[:10] if data else [],
                           "error": (r.get("error") or rerr.strip()[-200:]) if rcode else None}
        if verdict == "fail" and session and len(reviews) < MAX_REVIEWS:
            return review_fix_prompt(blocking)
        if verdict == "fail":
            entry["status"] = "review_failed"
        return None
    # why: every failure the engine can get past on its own (a failed check, a timeout, a transient error, a used-up
    # model) is handled here, bounded, so only a decision goes back to the orchestrator
    while True:
        entry["rounds"] += 1
        code, out, err, timed_out = run_engine(cmd, cwd, a.timeout or None)
        events.append(out)
        stderr += err
        result = parse(out)
        text, session = result.pop("text") or text, result.get("session_id") or session
        error, retry_after = result.pop("error", None), result.pop("retry_after", None)
        entry["error"] = (error or (err.strip().splitlines() or [""])[-1] if code else None) or None
        entry["error"] = entry["error"][:300] if entry["error"] else None
        add_usage(totals, result)
        entry["guard"] = scoping.guard(cwd, unit_scope, before) if unit_scope else []
        if entry["guard"]:
            entry["status"] = "scope_breach"
            break
        if timed_out:
            if session and not timed_out_once:
                timed_out_once, message = True, TIMEOUT_PROMPT
                cmd = build(current, message, session)
                continue
            entry["status"] = "timeout"
            break
        if code:
            kind = classify_failure(f"{error or ''}\n{err[-2000:]}")
            if kind == "session" and session and entry["retries"] < a.max_retries:
                entry["retries"] += 1
                session, message = None, prompt + (f"\n\nAn earlier round failed:\n{last_failure}" if last_failure
                                                   else "")
                cmd = build(current, message)
                continue
            wait = backoff(entry["retries"], retry_after)
            if kind == "transient" and entry["retries"] < a.max_retries and wait <= a.max_wait:
                entry["retries"] += 1
                print(f"{NAME}: {entry['error'] or 'engine failed'}; retrying in {wait}s", file=sys.stderr)
                SLEEP(wait)
                continue
            if kind in ("transient", "limit") and fallbacks:
                current = {**current, "model": fallbacks.pop(0)}
                entry["models"].append(current["model"])
                print(f"{NAME}: {entry['error'] or 'engine failed'}; falling back to {current['model']}", file=sys.stderr)
                cmd = build(current, message, session)
                continue
            entry["status"] = "engine_error"
            break
        entry["attempts"] += 1
        attempt = entry["attempts"]
        if not check:
            entry["status"] = "unchecked"
            fix = review_round()
            if fix is None:
                break
            message = fix
            cmd = build(current, message, session)
            continue
        passed, output = run_check(cwd, check)
        check_log += f"$ {check}    # attempt {attempt}\n{output}\n"
        entry["check_passed"] = passed
        if passed:
            entry["status"] = "passed"
            fix = review_round()
            if fix is None:
                break
            message = fix
            cmd = build(current, message, session)
            continue
        signature = failure_signature(output)
        if signature in seen:
            entry["status"] = "no_progress"
            break
        seen.add(signature)
        if attempt == max_attempts or not session:
            entry["status"] = "check_failed"
            break
        last_failure = filter_check(output)
        message = fix_prompt(check, last_failure, attempt, max_attempts)
        cmd = build(current, message, session)
    totals.update({"exit": code, "secs": round(time.monotonic() - started, 1), "session_id": session})
    entry["result"] = totals
    changed = scoping.run_changed(cwd, before)
    entry["size"] = {"handoff_chars": len(prompt), **ledger.written(cwd, changed)}
    patch = diff_of(cwd, changed)
    rid = entry["id"]
    ledger.save_artifact(ledger_root, rid, "events.jsonl", "".join(events))
    ledger.save_artifact(ledger_root, rid, "report.md", text)
    report = parse_report(text) if explore else None
    if report:
        ledger.save_artifact(ledger_root, rid, "report.json", json.dumps(report, indent=2))
        text = render_report(report)
    ledger.save_artifact(ledger_root, rid, "diff.patch", patch)
    if check_log:
        ledger.save_artifact(ledger_root, rid, "check.log", check_log)
    if stderr:
        ledger.save_artifact(ledger_root, rid, "stderr.log", stderr)
    path = ledger.record(ledger_root, entry)
    committed = None
    if getattr(a, "commit", None) and ledger.status(entry) in ledger.OK and write and changed:
        message = a.commit + (f"\n\n{a.commit_body}" if a.commit_body else "") + "\n"
        pairs = trailers(entry, a.orchestrator, load_identities(routing_path()))
        committed = commit_unit(cwd, ledger_root, entry, changed, message, pairs)
    if a.json:
        print(json.dumps({**entry, "text": text}, indent=2, sort_keys=True))
    else:
        print(summary(entry, patch, text, os.path.relpath(ledger.run_dir(ledger_root, rid), ledger_root),
                      full=a.full or bool(report), report_lines=60 if explore else 10))
        if committed:
            print(f"commit: {committed[1]}" if committed[0] else f"commit: not made: {committed[1]}")
        if code and stderr:
            print(stderr[-2000:], file=sys.stderr)
    print(f"{NAME}: ledger entry {rid} in {os.path.relpath(path, ledger_root)}", file=sys.stderr)
    if entry["guard"]:
        print(f"{NAME}: changed outside the write scope: " + ", ".join(entry["guard"]), file=sys.stderr)
        return 4
    if entry["status"] == "timeout":
        print(f"{NAME}: the engine ran past --timeout {a.timeout}s", file=sys.stderr)
        return 124
    if code:
        return code
    if entry["check_passed"] is False:
        print(f"{NAME}: the check failed ({entry['status']}): {check}", file=sys.stderr)
        return 5
    if entry["status"] == "review_failed":
        print(f"{NAME}: the review still finds blocking problems; see {ledger.run_dir(ledger_root, rid)}",
              file=sys.stderr)
        return 7
    if committed and not committed[0]:
        return 6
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


def continued_entry(a):
    """The ledger entry --continue names; its session, engine, tier and model carry over."""
    try:
        root = scoping.repo_root(os.path.abspath(a.cwd))
    except ValueError:
        raise ValueError("--continue needs a git repository")
    entry = ledger.find(root, a.continue_from)
    if not entry:
        raise ValueError(f"no ledger entry {a.continue_from}")
    if entry["harness"] not in ENGINES:
        raise ValueError(f"entry {a.continue_from} ran on {entry['harness']}, not an engine of this skill")
    if not (entry.get("result") or {}).get("session_id"):
        raise ValueError(f"entry {a.continue_from} recorded no session to continue")
    if a.engine and a.engine != entry["harness"]:
        raise ValueError(f"entry {a.continue_from} ran on {entry['harness']}; a session cannot move to {a.engine}")
    return entry


UNIT_KEYS = {"id", "goal", "fixes", "tier", "engine", "model", "effort", "plan", "handoff", "handoff_file", "explore",
             "read_only", "continue", "scope", "write", "read", "check", "depends_on", "max_attempts", "timeout",
             "review", "commit", "commit_body", "cwd", "on_fail"}


def load_unit(path):
    """A unit contract: one TOML file that says what to run, where, how it is checked and what to do when it fails."""
    with open(path, "rb") as fh:
        unit = tomllib.load(fh)
    unknown = set(unit) - UNIT_KEYS
    if unknown:
        raise ValueError(f"{path}: unknown key(s) {', '.join(sorted(unknown))}; known: {', '.join(sorted(UNIT_KEYS))}")
    for key in ("id", "tier"):
        if not unit.get(key):
            raise ValueError(f"{path}: {key} is required")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", unit["id"]):
        raise ValueError(f"{path}: id {unit['id']!r} may hold only letters, digits, '.', '_' and '-'")
    if bool(unit.get("handoff")) == bool(unit.get("handoff_file")):
        raise ValueError(f"{path}: give the handoff inline (handoff) or as a file (handoff_file), one of them")
    if unit.get("on_fail", "stop") not in ("stop", "next-tier"):
        raise ValueError(f"{path}: on_fail is stop or next-tier")
    return unit


def unit_argv(unit, path, prompt_file):
    """The command line a contract stands for; flags given beside --unit come after it and win."""
    here = os.path.dirname(os.path.abspath(path))
    argv = [unit["tier"], "--prompt-file", prompt_file]
    for key, flag in (("engine", "--engine"), ("model", "--model"), ("effort", "--effort"), ("plan", "--plan"),
                      ("scope", "--scope"), ("check", "--check"), ("max_attempts", "--max-attempts"),
                      ("timeout", "--timeout"), ("review", "--review"), ("commit", "--commit"),
                      ("commit_body", "--commit-body")):
        if unit.get(key) is not None:
            argv += [flag, str(unit[key])]
    for key, flag in (("write", "--write"), ("read", "--read"), ("fixes", "--fixes")):
        for value in unit.get(key) or []:
            argv += [flag, value]
    for key, flag in (("explore", "--explore"), ("read_only", "--read-only")):
        if unit.get(key):
            argv.append(flag)
    if unit.get("cwd"):
        argv += ["--cwd", os.path.normpath(os.path.join(here, unit["cwd"]))]
    return argv


def latest_of_unit(root, unit_id):
    """The newest ledger entry of a unit, for continue = "<unit id>"."""
    found = [e for e in ledger.entries(root) if e.get("unit") == unit_id]
    return found[-1] if found else None


def failure_note(root, entry):
    """What the next tier should know about the run that failed: its status, blocking findings, the check's output."""
    lines = [f"## An earlier run of this unit failed",
             f"It ran at tier {entry['tier']} on {entry['model']} and ended as {ledger.status(entry)}. Its changes are "
             "still in the working tree: start from them, keep what is right, fix what is not."]
    for f in (entry.get("review") or {}).get("findings") or []:
        if f.get("severity") == "blocking":
            lines.append(f"- review: {f.get('file')}:{f.get('line') or '-'}: {f.get('summary')}")
    log = os.path.join(ledger.run_dir(root, entry["id"]), "check.log")
    if os.path.isfile(log):
        with open(log, encoding="utf-8", errors="replace") as fh:
            lines += ["", "Check output, filtered:", "```", filter_check(fh.read(), tail=20, limit=2000), "```"]
    return "\n".join(lines) + "\n"


def run_unit(path, extra):
    """Run a contract; with on_fail = "next-tier", a unit that fails on its own work runs once more a tier up."""
    unit = load_unit(path)
    here = os.path.dirname(os.path.abspath(path))
    if unit.get("handoff_file"):
        prompt_file = os.path.normpath(os.path.join(here, unit["handoff_file"]))
    else:
        fd, prompt_file = tempfile.mkstemp(prefix=f"delegate-{unit['id']}-", suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(unit["handoff"])
    argv = unit_argv(unit, path, prompt_file)
    both = argv + extra
    # why: flags beside --unit win, so the last --cwd is the run's
    cwd = next((both[i + 1] for i in range(len(both) - 2, -1, -1) if both[i] == "--cwd"), os.getcwd())
    if unit.get("continue"):
        prior = latest_of_unit(scoping.repo_root(cwd), unit["continue"])
        if not prior:
            raise ValueError(f"unit {unit['id']}: no run of unit {unit['continue']} to continue")
        argv += ["--continue", prior["id"]]
    tier, temps = unit["tier"], [] if unit.get("handoff_file") else [prompt_file]
    try:
        while True:
            code = main(argv + extra, unit_id=unit["id"])
            up = escalate(tier) if tier in ORDER else None
            # why: a failed check, no progress or a blocking review is the model's limit; a tier up may get past it
            if code not in (5, 7) or unit.get("on_fail", "stop") != "next-tier" or not up:
                return code
            root = scoping.repo_root(cwd)
            fd, escalated = tempfile.mkstemp(prefix=f"delegate-{unit['id']}-{up}-", suffix=".md")
            temps.append(escalated)
            with open(argv[2], encoding="utf-8") as src, os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(src.read() + "\n" + failure_note(root, latest_of_unit(root, unit["id"])))
            print(f"{NAME}: unit {unit['id']} failed at {tier}; running it again at {up}", file=sys.stderr)
            argv = [up, "--prompt-file", escalated] + [x for i, x in enumerate(argv[3:], 3) if x != "--continue"
                                                       and argv[i - 1] != "--continue"]
            tier = up
    finally:
        for path in temps:
            os.unlink(path)


def batch_files(paths):
    """The unit files of a batch: files as given, directories by their *.toml."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            files += sorted(os.path.join(path, f) for f in os.listdir(path) if f.endswith(".toml"))
        else:
            files.append(path)
    return files


def batch_plan(files, cwd):
    """Units by id, in an order that puts every unit after the ones it depends on; refuses gaps and cycles."""
    units = {}
    for path in files:
        unit = load_unit(path)
        if unit["id"] in units:
            raise ValueError(f"unit {unit['id']} is in {units[unit['id']]['path']} and {path}")
        here = os.path.dirname(os.path.abspath(path))
        unit.update(path=os.path.abspath(path),
                    tree=os.path.normpath(os.path.join(here, unit["cwd"])) if unit.get("cwd") else os.path.abspath(cwd))
        units[unit["id"]] = unit
    for unit in units.values():
        for dep in unit.get("depends_on") or []:
            if dep not in units:
                raise ValueError(f"unit {unit['id']} depends on {dep}, which is not in the batch")
    order, done = [], set()
    while len(order) < len(units):
        ready = [u for u in units if u not in done and set(units[u].get("depends_on") or []) <= done]
        if not ready:
            left = sorted(set(units) - done)
            raise ValueError(f"the batch has a dependency cycle among {', '.join(left)}")
        for u in ready:
            order.append(u)
            done.add(u)
    return units, order


def write_paths(unit):
    """The unit's write paths, or None for a named scope or none (the whole tree)."""
    return [p.strip("/") for p in unit.get("write") or []] or None


def clash(a, b):
    """Whether two units may not run at once: the same working tree, or write paths that overlap."""
    if a["tree"] == b["tree"]:
        return True
    pa, pb = write_paths(a), write_paths(b)
    if pa is None or pb is None:
        return False
    # why: in separate trees overlapping writes still conflict when the branches merge; run them one after the other
    return any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for x in pa for y in pb)


def batch_flags(raw):
    """The flags a batch passes on to each unit: all but its own (--batch and its paths, --parallel, --cwd)."""
    out, i = [], 0
    while i < len(raw):
        if raw[i] == "--batch":
            i += 1
            while i < len(raw) and not raw[i].startswith("--"):
                i += 1
        elif raw[i] in ("--parallel", "--cwd"):
            i += 2
        else:
            out.append(raw[i])
            i += 1
    return out


def run_batch(a, raw):
    """Run planned units in dependency order, up to --parallel at once, without the orchestrator."""
    cwd = os.path.abspath(a.cwd)
    units, order = batch_plan(batch_files(a.batch), cwd)
    root = scoping.repo_root(cwd)
    ledger.ignore_runs(root)
    name = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")
    logs = os.path.join(root, ledger.DIR, "runs", "batch", name)
    os.makedirs(logs, exist_ok=True)
    flags = batch_flags(raw)
    pending, running, results = list(order), {}, {}
    while pending or running:
        for uid in list(pending):
            deps = units[uid].get("depends_on") or []
            if any(results.get(d, {}).get("state") in ("failed", "blocked") for d in deps):
                results[uid] = {"state": "blocked", "exit": None}
                pending.remove(uid)
                continue
            if not all(results.get(d, {}).get("state") == "passed" for d in deps):
                continue
            if len(running) >= max(1, a.parallel) or any(clash(units[uid], units[r]) for r in running):
                continue
            log = open(os.path.join(logs, f"{uid}.log"), "w", encoding="utf-8")
            proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--unit", units[uid]["path"], *flags],
                                    cwd=units[uid]["tree"], stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL)
            running[uid] = (proc, log)
            pending.remove(uid)
            print(f"{NAME}: batch {name}: started {uid}", file=sys.stderr, flush=True)
        for uid, (proc, log) in list(running.items()):
            if proc.poll() is not None:
                log.close()
                results[uid] = {"state": "passed" if proc.returncode == 0 else "failed", "exit": proc.returncode}
                del running[uid]
                print(f"{NAME}: batch {name}: {uid} {results[uid]['state']}", file=sys.stderr, flush=True)
        if running:
            time.sleep(0.2)
    rel = os.path.relpath(logs, root)
    print(f"batch {name}: " + ", ".join(f"{s} {sum(1 for r in results.values() if r['state'] == s)}"
                                         for s in ("passed", "failed", "blocked")))
    for uid in order:
        r = results[uid]
        first = ""
        path = os.path.join(logs, f"{uid}.log")
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as fh:
                first = next((x.strip() for x in fh if x.startswith(("status:", "commit:"))), "")
        print(f"  {uid}: {r['state']}" + (f" (exit {r['exit']})" if r["exit"] else "") + (f"  {first}" if first else ""))
    print(f"logs: {rel}/<unit>.log")
    return 0 if all(r["state"] == "passed" for r in results.values()) else 1


def without(argv, flag, takes_value=False):
    out, skip = [], False
    for x in argv:
        if skip:
            skip = False
        elif x == flag:
            skip = takes_value
        else:
            out.append(x)
    return out


def run_as_job(a, raw, unit_id):
    """The detached side of --submit: record the start and the end around an ordinary run."""
    root = scoping.repo_root(os.path.abspath(a.cwd))
    os.environ["DELEGATE_JOB"] = a.job
    signal.signal(signal.SIGTERM, stop_engine)
    background.write(root, a.job, status="running", pid=os.getpid())
    code = 1
    try:
        code = main(without(raw, "--job", True), unit_id)
    finally:
        entries = [e["id"] for e in ledger.entries(root) if e.get("job") == a.job]
        background.write(root, a.job, status="done", exit=code, finished=background.now(), entries=entries)
    return code


def job_command(a, raw):
    root = scoping.repo_root(os.path.abspath(a.cwd))
    if a.submit:
        argv = without(raw, "--submit")
        job = background.submit(root, os.path.abspath(__file__), argv, os.path.abspath(a.cwd),
                                label=("batch" if a.batch else os.path.basename(a.unit) if a.unit else a.tier))
        print(f"job {job} started; wait in a background shell: python3 {os.path.abspath(__file__)} "
              f"--cwd {root} --wait {job}")
        return 0
    if a.retry:
        state = background.read(root, a.retry)
        job = background.submit(root, os.path.abspath(__file__), state["argv"], state["cwd"], label=state.get("label"))
        print(f"job {job} started again from {a.retry}")
        return 0
    if a.jobs:
        print(background.table(background.jobs(root)))
        return 0
    if a.cancel:
        state = background.cancel(root, a.cancel)
        print(f"job {a.cancel}: {state['status']}")
        return 0
    job = a.wait or a.collect
    state = background.wait(root, job) if a.wait else background.read(root, job)
    out = background.output(root, job)
    print(f"job {job}: {state['status']}" + (f", exit {state['exit']}" if state.get("exit") is not None else ""))
    print(out.rstrip())
    if state["status"] == "running":
        return 0
    return state.get("exit") or (0 if state["status"] == "done" else 1)


def main(argv=None, unit_id=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("tier", nargs="?", choices=TIER_NAMES)
    p.add_argument("--prompt-file", help="the handoff prompt")
    p.add_argument("--cwd", default=os.getcwd(), help="the worktree Codex works in")
    p.add_argument("--read-only", action="store_true", help="no edits: diagnosis, research, review")
    p.add_argument("--explore", action="store_true",
                   help="read-only exploration that answers with a fixed, short report (templates/explore.md)")
    p.add_argument("--continue", dest="continue_from", metavar="ID",
                   help="continue the engine session of a ledger entry (e.g. implement after --explore)")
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
    p.add_argument("--max-attempts", type=int, default=3, metavar="N",
                   help="with a check: rounds in the same engine session, the first run included (default 3)")
    p.add_argument("--timeout", type=int, default=1800, metavar="SECS",
                   help="stop an engine round after this long, resume it once to finish (default 1800; 0: none)")
    p.add_argument("--max-retries", type=int, default=2, metavar="N",
                   help="retries of a transient engine error (rate limit, network) before a fallback model (default 2)")
    p.add_argument("--max-wait", type=int, default=300, metavar="SECS",
                   help="longest wait before a retry; a longer retry-after goes to the fallback model (default 300)")
    p.add_argument("--commit", metavar="SUBJECT",
                   help="when the unit passes, commit its changes and ledger line on the current (unit) branch")
    p.add_argument("--commit-body", metavar="TEXT", help="with --commit: the message body (e.g. Refs #n)")
    p.add_argument("--fixes", action="append", default=[], metavar="ID",
                   help="this unit fixes the work of that delegation: a Fixes-Delegation trailer (repeatable)")
    p.add_argument("--orchestrator", default=os.environ.get("DELEGATE_ORCHESTRATOR"),
                   help="who planned the unit, for the AI-Orchestrator trailer (else $DELEGATE_ORCHESTRATOR)")
    p.add_argument("--trailers", dest="trailers_of", metavar="ID",
                   help="print the commit trailers of a ledger entry, for a commit made by hand")
    p.add_argument("--review", choices=["auto", "always", "never"], default="auto",
                   help="independent review in a fresh read-only session: auto for hard units (default), always, never")
    p.add_argument("--unit", metavar="FILE", help="run a unit contract (TOML; templates/unit.toml)")
    p.add_argument("--batch", nargs="+", metavar="PATH",
                   help="run unit contracts (files, or directories of *.toml) in the order their depends_on gives")
    p.add_argument("--parallel", type=int, default=1, metavar="N",
                   help="with --batch: units at once, never two in one tree or with overlapping writes (default 1)")
    p.add_argument("--submit", action="store_true",
                   help="run in the background and print the job id at once (then --wait, --collect, --cancel)")
    p.add_argument("--jobs", action="store_true", help="list the background jobs of this repository")
    p.add_argument("--wait", metavar="JOB", help="block until the job ends, then print its result")
    p.add_argument("--collect", metavar="JOB", help="print the job's result so far, without waiting")
    p.add_argument("--cancel", metavar="JOB", help="stop the job and its engine round")
    p.add_argument("--retry", metavar="JOB", help="submit the job's command again")
    p.add_argument("--job", help=argparse.SUPPRESS)
    p.add_argument("--full", action="store_true", help="print the engine's whole final message, not its first lines")
    p.add_argument("--no-ledger", action="store_true", help="do not record the run in .agent-delegate/")
    p.add_argument("--no-handoff", action="store_true", help="record the run but not the handoff text")
    p.add_argument("--replay", metavar="ID", help="run a ledger entry's handoff again at its base commit")
    p.add_argument("--setup", metavar="CMD", help="with --replay: prepare the fresh worktree first (e.g. npm ci)")
    p.add_argument("--model", help="override the tier's model")
    p.add_argument("--effort", choices=sorted(EFFORTS), help="codex: override the tier's effort")
    p.add_argument("--tiers", help="JSON file overriding the tier table (ignores the routing file)")
    p.add_argument("--plan", help="the routing profile to use (else $DELEGATE_PLAN, else the file's active)")
    p.add_argument("--dry-run", action="store_true", help="print the command, run nothing")
    p.add_argument("--show-tiers", action="store_true", help="print the tier table in effect")
    p.add_argument("--next", metavar="TIER", choices=ORDER, help="print the tier above TIER")
    a = p.parse_args(argv)
    a.unit_id = unit_id
    raw = list(argv if argv is not None else sys.argv[1:])
    if a.job:
        return run_as_job(a, raw, unit_id)
    if a.submit or a.jobs or a.wait or a.collect or a.cancel or a.retry:
        try:
            return job_command(a, raw)
        except ValueError as e:
            print(f"{NAME}: {e}", file=sys.stderr)
            return 2
    if a.batch:
        try:
            return run_batch(a, raw)
        except (ValueError, OSError, tomllib.TOMLDecodeError) as e:
            print(f"{NAME}: {e}", file=sys.stderr)
            return 2
    if a.unit:
        try:
            rest = list(argv if argv is not None else sys.argv[1:])
            i = rest.index("--unit")
            return run_unit(a.unit, rest[:i] + rest[i + 2:])
        except (ValueError, OSError, tomllib.TOMLDecodeError) as e:
            print(f"{NAME}: {e}", file=sys.stderr)
            return 2

    try:
        if a.explore:
            a.read_only = True
        if a.continue_from and not a.replay:
            continued = continued_entry(a)
            a.tier = a.tier or continued["tier"]
            a.engine = continued["harness"]
            a.model = a.model or continued["model"]
        routing = None
        if not a.tiers and not a.replay and os.path.isfile(routing_path()):
            a.plan_name, routing = load_routing(routing_path(), a.plan)
        elif a.plan:
            raise ValueError(f"--plan needs a routing file ({routing_path()})")
        if a.explore and not a.tier:
            a.tier = "explore" if routing and "explore" in routing else "easy"
        if routing and not a.show_tiers:
            tier = a.tier or "easy"
            if tier not in routing:
                raise ValueError(f"profile {a.plan_name} has no tier {tier}")
            if a.engine and a.engine != routing[tier]["engine"]:
                raise ValueError(f"profile {a.plan_name} runs tier {tier} on {routing[tier]['engine']}, not {a.engine}")
            a.engine = routing[tier]["engine"]
            if "review" in routing:
                if routing["review"]["engine"] != a.engine:
                    raise ValueError(f"profile {a.plan_name}: the review tier must run on {a.engine}, like tier {tier}")
                a.review_spec = routing["review"]
        if not a.replay:
            a.engine = a.engine or default_engine()
        tiers = routing or (load_tiers(tiers_path(a.tiers), a.engine) if a.engine else None)
        if a.tier == "explore" and not routing:
            raise ValueError("tier explore needs a routing profile; use easy, medium or hard")
    except (ValueError, json.JSONDecodeError) as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 2
    if a.trailers_of:
        try:
            root = scoping.repo_root(os.path.abspath(a.cwd))
        except ValueError:
            root = None
        entry = ledger.find(root, a.trailers_of) if root else None
        if not entry:
            print(f"{NAME}: no ledger entry {a.trailers_of}", file=sys.stderr)
            return 2
        print("\n".join(f"{k}: {v}" for k, v in trailers(entry, a.orchestrator, load_identities(routing_path()))))
        return 0
    if a.show_models:
        print("\n".join(free_models(os.environ.get("OPENCODE_BIN") or "opencode")))
        return 0
    if a.show_tiers:
        print(json.dumps({"plan": a.plan_name, "tiers": tiers} if routing else tiers, indent=2))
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
        session = continued["result"]["session_id"] if a.continue_from else None
        return execute(a, tier_spec(tiers, a), prompt, prompt_file, cwd, root, unit_scope or None, check,
                       session=session)
    except ValueError as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
