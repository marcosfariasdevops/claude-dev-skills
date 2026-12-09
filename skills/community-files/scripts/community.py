#!/usr/bin/env python3
"""Gives a public GitHub repo its community files, and checks them.

  community.py new <dir> --title "Kanata GUI" --license GPL-3.0-or-later [--owner O --repo R --maintainer M]
      writes every community file the repo lacks from templates/ (never overwrites), and LICENSE from GitHub's
      licence API; owner and repo default to the github.com origin remote, the maintainer to the owner
  community.py check <dir> [--forge]
      lists missing files, unfilled {{...}} and TODO(community) markers, links to a sibling repo (a file copied
      from another project), and README lines that do not link the files; --forge also checks the GitHub
      settings (private vulnerability reporting, licence detected, description, topics, wiki, labels) and
      prints the command that fixes each. Exits 1 when there is any finding, 2 on a setup error.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
FILES = [
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/pull_request_template.md",
]
# SPDX id -> (GitHub licence key, how CONTRIBUTING names it)
LICENSES = {
    "GPL-3.0-or-later": ("gpl-3.0", "GPL v3 or later"),
    "GPL-3.0-only": ("gpl-3.0", "GPL v3"),
    "AGPL-3.0-or-later": ("agpl-3.0", "AGPL v3 or later"),
    "LGPL-3.0-or-later": ("lgpl-3.0", "LGPL v3 or later"),
    "MPL-2.0": ("mpl-2.0", "MPL 2.0"),
    "Apache-2.0": ("apache-2.0", "Apache License 2.0"),
    "MIT": ("mit", "MIT licence"),
}
README_LINKS = ["CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "LICENSE"]
MARKER = re.compile(r"\{\{[a-z_]+\}\}|TODO\(community\)")


def origin(repo):
    url = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"],
                         capture_output=True, text=True).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?$", url)
    return (m.group(1), m.group(2)) if m else (None, None)


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f"gh {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def license_text(spdx, holder, fetch=None):
    key = LICENSES[spdx][0]
    body = (fetch or (lambda k: json.loads(gh("api", f"licenses/{k}"))["body"]))(key)
    return body.replace("[year]", str(date.today().year)).replace("[fullname]", holder)


def render(text, values):
    return re.sub(r"\{\{([a-z_]+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)


def new(repo, values, spdx=None, fetch=None):
    """Writes the files the repo lacks; returns (written, skipped)."""
    written, skipped = [], []
    if spdx:
        values = {**values, "license_name": LICENSES[spdx][1]}
    for rel in FILES:
        dest = repo / rel
        if dest.exists():
            skipped.append(rel)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render((TEMPLATES / rel).read_text(), values))
        written.append(rel)
    if spdx:
        if any((repo / n).exists() for n in ("LICENSE", "LICENSE.md", "COPYING")):
            skipped.append("LICENSE")
        else:
            (repo / "LICENSE").write_text(license_text(spdx, values["maintainer"], fetch))
            written.append("LICENSE")
    return written, skipped


def check_files(repo, owner=None, name=None):
    findings = []
    for rel in FILES + ["LICENSE"]:
        path = repo / rel
        if not path.exists() and not (rel == "LICENSE" and (repo / "COPYING").exists()):
            findings.append(f"missing {rel}")
            continue
        text = path.read_text()
        for n, line in enumerate(text.splitlines(), 1):
            if rel != "LICENSE" and MARKER.search(line):
                findings.append(f"unfilled {rel}:{n}: {line.strip()[:100]}")
            if owner and name:
                for other in re.findall(rf"github\.com/{re.escape(owner)}/([A-Za-z0-9_.-]+)", line):
                    if other != name and other.lower() != owner.lower():
                        findings.append(f"foreign link {rel}:{n}: {owner}/{other}")
    readme = repo / "README.md"
    if not readme.exists():
        findings.append("missing README.md")
    else:
        text = readme.read_text()
        for n, line in enumerate(text.splitlines(), 1):
            if MARKER.search(line):
                findings.append(f"unfilled README.md:{n}: {line.strip()[:100]}")
        for target in README_LINKS:
            if f"]({target})" not in text:
                findings.append(f"README.md does not link {target}")
    return findings


def check_forge(owner, name):
    slug = f"{owner}/{name}"
    findings = []
    info = json.loads(gh("api", f"repos/{slug}"))
    if not json.loads(gh("api", f"repos/{slug}/private-vulnerability-reporting")).get("enabled"):
        findings.append(f"private vulnerability reporting off: gh api -X PUT repos/{slug}/private-vulnerability-reporting")
    if not info.get("license") or info["license"].get("spdx_id") in (None, "NOASSERTION"):
        findings.append("GitHub detects no licence: LICENSE must be the licence's text alone, at the root, on the default branch")
    if not info.get("description"):
        findings.append(f'no description: gh repo edit {slug} --description "..."')
    if not info.get("topics"):
        findings.append(f"no topics: gh repo edit {slug} --add-topic a,b")
    if info.get("has_wiki"):
        findings.append(f"wiki on (the docs live in the repo): gh repo edit {slug} --enable-wiki=false")
    labels = {l["name"] for l in json.loads(gh("label", "list", "-R", slug, "--limit", "200", "--json", "name"))}
    for label in ("bug", "enhancement"):
        if label not in labels:
            findings.append(f"no '{label}' label (the issue forms set it): gh label create {label} -R {slug}")
    return findings


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("dir", type=Path)
    n.add_argument("--title", required=True, help="the project's display name")
    n.add_argument("--license", required=True, choices=[*LICENSES, "none"])
    n.add_argument("--owner")
    n.add_argument("--repo")
    n.add_argument("--maintainer", help="GitHub login named in the Code of Conduct (default: the owner)")
    n.add_argument("--default-branch", default="main")
    c = sub.add_parser("check")
    c.add_argument("dir", type=Path)
    c.add_argument("--forge", action="store_true")
    c.add_argument("--owner")
    c.add_argument("--repo")
    a = p.parse_args(argv)

    repo = a.dir.resolve()
    o, r = origin(repo)
    owner, name = a.owner or o, a.repo or r
    if not owner or not name:
        print("no github.com origin remote: pass --owner and --repo", file=sys.stderr)
        return 2
    try:
        if a.cmd == "new":
            values = {"owner": owner, "repo": name, "title": a.title, "maintainer": a.maintainer or owner,
                      "default_branch": a.default_branch}
            written, skipped = new(repo, values, None if a.license == "none" else a.license)
            for rel in written:
                print(f"wrote {rel}")
            for rel in skipped:
                print(f"kept {rel} (exists)")
            return 0
        findings = check_files(repo, owner, name)
        if a.forge:
            findings += check_forge(owner, name)
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 2
    for f in findings:
        print(f)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
