#!/usr/bin/env python3
"""Shared parts of the checks: which files to read, the commands in them, and
the findings.

The checks read the files a native package build is made of:

  shell      *.sh, *.bash, a file with a sh/bash shebang, Makefile, *.mk, justfile
  container  Containerfile, Dockerfile, *.Containerfile, *.Dockerfile
  workflow   .forgejo/, .gitea/, .github/ workflows, .gitlab-ci.yml
  spec       *.spec, *.spec.in
  pkgbuild   PKGBUILD
  debian     files under a debian/ directory

A command is a logical line: continuation lines (a trailing backslash) are
joined onto the line they start on, and shell comments are dropped. A value
with a `why:` comment on its line, or in the comment lines directly above, is
a documented exception and passes.
"""

import os
import re
import shlex
import sys

SKIP_DIRS = {".git", "node_modules", "target", "build", "dist", "vendor", "third_party", "__pycache__", ".flatpak-builder", "tests", "test", "testdata"}
WORKFLOW_DIRS = (".forgejo/workflows", ".gitea/workflows", ".github/workflows")
SHEBANG = re.compile(r"^#!.*\b(?:ba|da|k|z)?sh\b")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def kind(path):
    """The kind of build file `path` is, or None."""
    name = os.path.basename(path)
    norm = path.replace(os.sep, "/")
    if name == "PKGBUILD":
        return "pkgbuild"
    if name.endswith((".spec", ".spec.in")):
        return "spec"
    if "/debian/" in "/" + norm:
        return "debian"
    if re.match(r"(?:Containerfile|Dockerfile)(?:\..*)?$", name) or name.endswith((".Containerfile", ".Dockerfile")):
        return "container"
    if name == ".gitlab-ci.yml" or (name.endswith((".yml", ".yaml")) and any(d in norm for d in WORKFLOW_DIRS)):
        return "workflow"
    if name.endswith((".sh", ".bash", ".mk")) or name in ("Makefile", "GNUmakefile", "justfile", "Justfile"):
        return "shell"
    if "." not in name:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                if SHEBANG.match(f.readline()):
                    return "shell"
        except OSError:
            return None
    return None


def files(paths, kinds=None):
    """(path, kind) of every build file under `paths`, sorted."""
    out = []
    for p in paths:
        if os.path.isfile(p):
            k = kind(p)
            if k:
                out.append((p, k))
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (d.startswith(".") and d not in (".forgejo", ".gitea", ".github")))
            for n in sorted(names):
                path = os.path.join(root, n)
                k = kind(path)
                if k:
                    out.append((path, k))
    return [(p, k) for p, k in out if kinds is None or k in kinds]


def strip_comment(line):
    """`line` without a trailing shell comment (a `#` outside quotes, at the start or after a blank)."""
    quote = None
    for i, c in enumerate(line):
        if quote:
            if c == quote:
                quote = None
            elif c == "\\" and quote == '"':
                continue
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t;"):
            return line[:i]
    return line


def commands(text):
    """(line number, logical line) for each command in `text`, comments dropped."""
    out, buf, start = [], [], None
    for n, raw in enumerate(text.split("\n"), 1):
        line = strip_comment(raw)
        if start is None:
            start = n
        if line.rstrip().endswith("\\"):
            buf.append(line.rstrip()[:-1])
            continue
        buf.append(line)
        joined = " ".join(s.strip() for s in buf).strip()
        if joined:
            out.append((start, joined))
        buf, start = [], None
    if buf:
        joined = " ".join(s.strip() for s in buf).strip()
        if joined:
            out.append((start, joined))
    return out


def documented(lines, line):
    """True when line `line` (1-based), or the comment lines directly above, say `why:`."""
    if 0 < line <= len(lines) and "why:" in lines[line - 1]:
        return True
    i = line - 2
    while i >= 0 and lines[i].lstrip().startswith("#"):
        if "why:" in lines[i]:
            return True
        i -= 1
    return False


def tokens(command):
    """The words of a command; a command shlex cannot split is split on blanks."""
    try:
        return shlex.split(command, posix=True)
    except ValueError:
        return command.split()


SEPARATORS = re.compile(r"\s*(?:&&|\|\||;|\|(?!\|))\s*")


def segments(command):
    """The simple commands of a logical line, split on `&&`, `||`, `;` and `|` (outside quotes, roughly)."""
    return [s for s in SEPARATORS.split(command) if s.strip()]


def invocations(command, program):
    """The word lists of each simple command in `command` that runs `program` (after sudo/env/exec prefixes)."""
    for seg in segments(command):
        words = tokens(seg)
        i, wrapper = 0, False
        while i < len(words):
            w = words[i]
            if w in ("sudo", "exec", "env", "command", "time", "nice"):
                wrapper = True
            elif not (re.match(r"^[A-Za-z_]\w*=", w) or (wrapper and w.startswith("-"))):
                break
            i += 1
        if i < len(words) and os.path.basename(words[i]) == program:
            yield words[i:], words[:i]


class Report:
    def __init__(self):
        self.findings = []

    def add(self, path, line, rule, message):
        self.findings.append((path, line, rule, message))

    def emit(self):
        for path, line, rule, message in sorted(set(self.findings), key=lambda f: (f[0] or "", f[1], f[2])):
            where = f"{path}:{line}" if path else "(project)"
            print(f"{where}: {rule}: {message}")
        return 1 if self.findings else 0


class Source:
    """A build file: its path, kind, lines and commands."""

    def __init__(self, path, kind):
        self.path, self.kind = path, kind
        self.text = read(path)
        self.lines = self.text.split("\n")
        self.commands = commands(self.text)

    def documented(self, line):
        return documented(self.lines, line)

    def shell(self):
        """(line, command) of the shell commands: a Containerfile's `RUN`, a workflow's `run:` line, a Makefile recipe."""
        for line, cmd in self.commands:
            if self.kind == "container":
                m = re.match(r"(?i)RUN\s+(?:--\S+\s+)*(.*)$", cmd)
                if not m:
                    continue
                cmd = m.group(1)
            elif self.kind == "workflow":
                cmd = re.sub(r"^-?\s*run:\s*[|>]?-?\s*", "", cmd)
            cmd = re.sub(r"^[@-]+", "", cmd)
            if cmd:
                yield line, cmd


def sources(paths, kinds=None):
    return [Source(p, k) for p, k in files(paths, kinds)]


def main_paths(argv):
    if any(a.startswith("-") for a in argv):
        print(sys.modules["__main__"].__doc__, file=sys.stderr)
        sys.exit(2)
    return argv or ["."]
