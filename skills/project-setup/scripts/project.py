#!/usr/bin/env python3
"""Sets a repository up to the project-setup standard, and keeps it there.

  project.py new <dir> --profile rust-kirigami --name usbguard-gui --title USBGuard \
      --app-id dev.example.UsbguardGui --description "KDE GUI for USBGuard."
  project.py check <dir>    lists drift from the standard, exits 1 if there is any
  project.py sync <dir>     fixes that drift
  project.py profiles       lists the profiles

Templates live in templates/base and templates/<profile>; a profile's file replaces base's at the same path. Files
under blocks/ are only included ({{include:blocks/x}}), never written; {{value}} takes a value from .standard.toml.
A file under scripts/ (but scripts/README.md) is managed: sync rewrites it whole. Every other file belongs to the
project once written, except its standard:begin/standard:end blocks, which sync rewrites; sync writes a missing file
only when it is managed or has blocks. .standard.toml may also list the toolkit frontends (frontends = ["kde"]) and the
blocks the repo owns (own = ["AGENTS.md:stack"]), which sync leaves alone. A block a profile's profile.toml lists in
retired_blocks is removed, and the blocks that replace it go where it was. When sync changes .forgejo/ci.Containerfile it
bumps the number of every localhost/<name>-ci image tag in .forgejo/workflows, so the runner takes the new image once built.
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
CONFIG = ".standard.toml"
CONTAINERFILE = ".forgejo/ci.Containerfile"
WORKFLOWS = ".forgejo/workflows"
FIELDS = ("profile", "name", "title", "app_id", "description", "date")
OPTIONAL = ("frontends", "own")
OWNED = re.compile(r"[^:\s]+:[\w-]+")
VALUE = re.compile(r"\{\{([a-z_]+)\}\}")
INCLUDE = re.compile(r"\{\{include:([^}]+)\}\}")
BEGIN = re.compile(r"standard:begin ([\w-]+)")
END = re.compile(r"standard:end ([\w-]+)")
CHECKS = {
    "name": (re.compile(r"[a-z][a-z0-9-]*"), "lowercase letters, digits and dashes"),
    "app_id": (re.compile(r"[a-z][a-z0-9]*(\.[A-Za-z][A-Za-z0-9]*)+"), "reverse DNS, as dev.example.MyApp"),
    "title": (re.compile(r'[^"{}\n]+'), "one line without quotes or braces"),
    "description": (re.compile(r'[^"{}\n]+'), "one line without quotes or braces"),
}


class StandardError(Exception):
    pass


def profiles():
    return sorted(p.name for p in TEMPLATES.iterdir() if p.is_dir() and p.name != "base")


def profile_toml(profile):
    return tomllib.loads((TEMPLATES / profile / "profile.toml").read_text())


def strings(config, field):
    items = config.get(field, [])
    if not isinstance(items, list) or not all(isinstance(i, str) for i in items):
        raise StandardError(f"{field} {items!r}: a list of strings")
    return items


def values(config):
    for field, (pattern, rule) in CHECKS.items():
        if not pattern.fullmatch(config.get(field, "")):
            raise StandardError(f"{field} {config.get(field)!r}: {rule}")
    if config.get("profile") not in profiles():
        raise StandardError(f"unknown profile {config.get('profile')!r}; profiles: {', '.join(profiles())}")
    known = profile_toml(config["profile"]).get("frontends", [])
    for frontend in strings(config, "frontends"):
        if frontend not in known:
            raise StandardError(f"frontend {frontend!r}: {config['profile']} has {', '.join(known) or 'none'}")
    for owned in strings(config, "own"):
        if not OWNED.fullmatch(owned):
            raise StandardError(f"own {owned!r}: <path>:<block>, as AGENTS.md:stack")
    uri = config["app_id"].lower()
    return {**config, "crate": config["name"].replace("-", "_"), "qml_uri": uri, "qml_path": uri.replace(".", "/")}


def source(rel, profile):
    for root in (TEMPLATES / profile, TEMPLATES / "base"):
        if (root / rel).is_file():
            return root / rel
    raise StandardError(f"no template {rel} in {profile} or base")


def expand(text, profile):
    return INCLUDE.sub(lambda m: expand(source(m[1], profile).read_text().rstrip("\n"), profile), text)


def render(text, profile, vals):
    def value(m):
        if m[1] not in vals:
            raise StandardError(f"unknown template value {{{{{m[1]}}}}}")
        return vals[m[1]]

    return VALUE.sub(value, expand(text, profile))


def template_files(profile):
    """Maps each path the standard writes to its rendered source path (a profile's file wins over base's)."""
    files = {}
    for root in (TEMPLATES / "base", TEMPLATES / profile):
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root).as_posix()
            if path.is_file() and not rel.startswith("blocks/") and rel != "profile.toml":
                files[rel] = path
    return files


def managed(rel):
    return rel.startswith("scripts/") and rel != "scripts/README.md"


def executable(rel):
    return rel.startswith("scripts/") and not rel.endswith(".md")


def blocks(text):
    """Maps each block name to its (begin, end) line indexes, markers included."""
    found, open_ = {}, {}
    for i, line in enumerate(text.splitlines()):
        if m := BEGIN.search(line):
            open_[m[1]] = i
        elif m := END.search(line):
            if m[1] not in open_:
                raise StandardError(f"standard:end {m[1]} without its begin")
            found[m[1]] = (open_.pop(m[1]), i)
    if open_:
        raise StandardError(f"standard:begin {', '.join(open_)} without its end")
    return found


def merge_blocks(current, wanted, owned=(), retired=()):
    """Returns current with every block of wanted put in: replaced where current has it, put where the first retired
    block was (the retired ones removed) or else appended where it does not. A block in owned is left as it is."""
    lines = current.splitlines()
    have = blocks(current)
    want = sorted((b, e, name) for name, (b, e) in blocks(wanted).items() if name not in owned)
    want_lines = wanted.splitlines()
    edits = [(*have[name], want_lines[b : e + 1]) for b, e, name in want if name in have]
    missing = [want_lines[b : e + 1] for b, e, name in want if name not in have]
    old = sorted(have[name] for name in retired if name in have)
    for i, (b, e) in enumerate(old):
        edits.append((b, e, [line for block in missing for line in block] if i == 0 else []))
    if old:
        missing = []
    for b, e, new_lines in sorted(edits, reverse=True):
        lines[b : e + 1] = new_lines
    for block in missing:
        lines += [""] + block
    return "\n".join(lines) + "\n"


def read_config(repo):
    path = repo / CONFIG
    if not path.is_file():
        raise StandardError(f"{path} missing: set the repo up with new first")
    return tomllib.loads(path.read_text())


def write_config(repo, config):
    lines = ["# The project-setup standard (claude-dev-skills, skills/project-setup): sync renders the managed files from these."]
    lines += [f"{field} = {json.dumps(config[field])}" for field in FIELDS]
    lines += [f"{field} = {json.dumps(config[field])}" for field in OPTIONAL if config.get(field)]
    (repo / CONFIG).write_text("\n".join(lines) + "\n")


def plan(repo):
    """Lists (problem, path, fixed text) for every place the repo differs from the standard."""
    config = read_config(repo)
    vals = values(config)
    retired = profile_toml(config["profile"]).get("retired_blocks", [])
    owned = {tuple(o.split(":", 1)) for o in strings(config, "own")}
    shipped = set()
    problems = []
    for rel, src in template_files(config["profile"]).items():
        wanted = render(src.read_text(), config["profile"], vals)
        want = blocks(wanted)
        shipped |= {(rel, name) for name in want}
        target = repo / rel
        if not target.is_file():
            if managed(rel) or want:
                problems.append((f"missing {rel}", rel, wanted))
            continue
        current = target.read_text()
        if managed(rel):
            if current != wanted:
                problems.append((f"changed {rel}", rel, wanted))
            elif executable(rel) and not target.stat().st_mode & 0o100:
                problems.append((f"not executable {rel}", rel, wanted))
            continue
        mine = {name for path, name in owned if path == rel}
        merged = merge_blocks(current, wanted, mine, retired)
        if merged != current:
            have = blocks(current)
            names = [n for n, (b, e) in want.items() if n not in mine and (n not in have or
                     current.splitlines()[have[n][0] : have[n][1] + 1] != wanted.splitlines()[b : e + 1])]
            names += [n for n in retired if n in have]
            problems.append((f"block {', '.join(names)} in {rel}", rel, merged))
    if unknown := sorted(owned - shipped):
        raise StandardError("own lists blocks the standard does not ship: " + ", ".join(f"{p}:{n}" for p, n in unknown))
    if any(rel == CONTAINERFILE and (repo / rel).is_file() for _, rel, _ in problems):
        problems = bump_images(repo, vals["name"], problems)
    return problems


def bump_images(repo, name, problems):
    """A change to the Containerfile makes a new image, so every localhost/<name>-ci[-<stage>]:<n> tag in the Forgejo workflows
    takes the next number (one for all, as scripts/ci/image.sh wants): the runner would otherwise go on running the old image
    under the old tag, without what the change put in it."""
    tag = re.compile(rf"(image:\s*['\"]?localhost/{re.escape(name)}-ci(?:-[a-z0-9-]+)?:)(\d+)")
    fixed = {rel: (problem, text) for problem, rel, text in problems}
    texts = {}
    for path in sorted((repo / WORKFLOWS).glob("*.y*ml")):
        rel = path.relative_to(repo).as_posix()
        texts[rel] = fixed[rel][1] if rel in fixed else path.read_text()
    numbers = [int(m[2]) for text in texts.values() for m in tag.finditer(text)]
    if not numbers:
        return problems
    n = max(numbers) + 1
    for rel, text in texts.items():
        bumped = tag.sub(lambda m: f"{m[1]}{n}", text)
        if bumped == text:
            continue
        problem = f"image tag {n} in {rel}"
        if rel in fixed:
            problem = f"{fixed[rel][0]}, {problem}"
        fixed[rel] = (problem, bumped)
    return [(problem, rel, text) for rel, (problem, text) in fixed.items()]


def write(repo, rel, text):
    target = repo / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    if executable(rel):
        target.chmod(target.stat().st_mode | 0o111)


def new(repo, config):
    vals = values(config)
    files = template_files(config["profile"])
    taken = sorted(rel for rel in [*files, CONFIG] if (repo / rel).exists())
    if taken:
        raise StandardError("already there, move them away first: " + ", ".join(taken))
    for rel, src in files.items():
        write(repo, rel, render(src.read_text(), config["profile"], vals))
    write_config(repo, config)
    index = subprocess.run(["sh", "scripts/check/adr-index.sh"], cwd=repo, check=True, capture_output=True, text=True)
    (repo / "docs/adr/README.md").write_text(index.stdout)
    return sorted([*files, CONFIG, "docs/adr/README.md"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    n = sub.add_parser("new", help="write the standard into a repo")
    n.add_argument("repo", type=Path)
    n.add_argument("--profile", required=True)
    for field in ("name", "title", "app_id", "description"):
        n.add_argument("--" + field.replace("_", "-"), dest=field, required=True)
    for command in ("check", "sync"):
        sub.add_parser(command).add_argument("repo", type=Path)
    sub.add_parser("profiles")
    args = parser.parse_args(argv)
    try:
        if args.command == "profiles":
            for p in profiles():
                print(f"{p}: {profile_toml(p)['description']}")
        elif args.command == "new":
            config = {f: getattr(args, f) for f in FIELDS if f != "date"}
            config["date"] = datetime.date.today().isoformat()
            for rel in new(args.repo, config):
                print(f"wrote {rel}")
        else:
            problems = plan(args.repo)
            for problem, rel, text in problems:
                if args.command == "sync":
                    write(args.repo, rel, text)
                    print(f"fixed: {problem}")
                else:
                    print(problem)
            if args.command == "check" and problems:
                return 1
    except StandardError as e:
        print(f"project.py: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
