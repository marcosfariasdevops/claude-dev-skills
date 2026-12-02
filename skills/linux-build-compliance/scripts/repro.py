#!/usr/bin/env python3
"""Build steps that make the output depend on when, where or with what it was
built.

  REPRO-01  `cargo build` / `cargo install` without `--locked` or `--frozen`
  REPRO-02  `npm install` of the project's dependencies (use `npm ci`)
  REPRO-03  `tar` creating an archive without `--sort=name`, `--mtime` and a fixed owner
  REPRO-04  `gzip` compressing without `-n`
  REPRO-05  `date` reading the clock instead of `SOURCE_DATE_EPOCH`
  REPRO-06  packages are built (dpkg-deb, rpmbuild, makepkg) but no file sets
            `SOURCE_DATE_EPOCH` (a finding about the project)

REPRO-03 to REPRO-05 read packaging files only: a path that names
packaging, a package, a release, a build or dist step, a distro format, or a
Containerfile, spec, PKGBUILD or debian/ file.

    repro.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

PACKAGING = re.compile(r"packag|release|build|dist|deb|rpm|arch|pkg|/debian/")
BUILDERS = re.compile(r"\b(?:dpkg-deb|rpmbuild|makepkg)\b")
DATE = re.compile(r"(?:\$\(|`)\s*date\b([^)`]*)")


def packaging(src):
    return src.kind in ("container", "spec", "pkgbuild", "debian") or bool(PACKAGING.search(src.path.replace(os.sep, "/").lower()))


def tar_creates(words):
    for w in words[1:]:
        if w == "--create" or (w.startswith("-") and not w.startswith("--") and "c" in w[1:]):
            return True
    first = words[1] if len(words) > 1 else ""
    return bool(re.fullmatch(r"[a-zA-Z]*c[a-zA-Z]*", first))  # old-style `tar czf`


def scan(paths):
    report = common.Report()
    builds_packages, sets_epoch = False, False
    for src in common.sources(paths):
        if "SOURCE_DATE_EPOCH" in src.text:
            sets_epoch = True
        pkg = packaging(src)
        for line, cmd in src.shell():
            if BUILDERS.search(cmd):
                builds_packages = True
            if src.documented(line):
                continue
            for words, _ in common.invocations(cmd, "cargo"):
                sub = next((w for w in words[1:] if not w.startswith(("-", "+"))), None)
                if sub in ("build", "install", "b") and not ({"--locked", "--frozen"} & set(words)):
                    report.add(src.path, line, "REPRO-01", f"cargo {sub} without --locked can resolve other dependency versions than Cargo.lock")
            for words, _ in common.invocations(cmd, "npm"):
                if len(words) > 1 and words[1] in ("install", "i") and not [w for w in words[2:] if not w.startswith("-")]:
                    report.add(src.path, line, "REPRO-02", "npm install can change the lockfile; use npm ci")
            if not pkg:
                continue
            for words, _ in common.invocations(cmd, "tar"):
                if not tar_creates(words):
                    continue
                joined = " ".join(words)
                missing = [o for o, ok in (("--sort=name", "--sort=name" in joined), ("--mtime", "--mtime" in joined),
                                           ("--owner=0 --group=0 --numeric-owner", "--owner" in joined or "--numeric-owner" in joined)) if not ok]
                if missing:
                    report.add(src.path, line, "REPRO-03", f"tar archive without {', '.join(missing)}: its order and metadata depend on the build")
            for words, _ in common.invocations(cmd, "gzip"):
                flags = "".join(w[1:] for w in words[1:] if w.startswith("-") and not w.startswith("--"))
                long = [w for w in words[1:] if w.startswith("--")]
                if any(f in flags for f in "dtl") or {"--decompress", "--test", "--list", "--no-name"} & set(long) or "n" in flags:
                    continue
                report.add(src.path, line, "REPRO-04", "gzip stores the file name and time; add -n")
            for m in DATE.finditer(cmd):
                args = m.group(1)
                if "SOURCE_DATE_EPOCH" in args or re.search(r"(?:^|\s)(?:-d|--date|-r|--reference)\b", args):
                    continue
                report.add(src.path, line, "REPRO-05", 'date reads the clock; use date -u -d "@$SOURCE_DATE_EPOCH"')
    if builds_packages and not sets_epoch:
        report.add(None, 0, "REPRO-06", "packages are built but nothing sets SOURCE_DATE_EPOCH (e.g. from git log -1 --format=%ct)")
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
