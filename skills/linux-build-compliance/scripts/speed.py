#!/usr/bin/env python3
"""Package manager calls that install more than the build needs, or upgrade
only part of an Arch system.

  FAST-01  `apt-get install` / `apt install` without `--no-install-recommends`
  FAST-02  `dnf install` / `dnf builddep` without `--setopt=install_weak_deps=False`
  ARCH-02  `pacman -Sy` without `-u`: a partial upgrade

Installing the package under test (an argument that is a path or a `.deb` /
`.rpm` file) passes FAST-01 and FAST-02: a smoke test should install it the
way a user does, recommends and weak dependencies included.

    speed.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

WEAK_OFF = re.compile(r"install_weak_deps=(?:False|false|0|no|No)\b")


def local_package(words):
    return any(w.endswith((".deb", ".rpm")) or "/" in w or w.startswith("$") for w in words if not w.startswith("-"))


def scan(paths):
    report = common.Report()
    for src in common.sources(paths, {"shell", "container", "workflow"}):
        for line, cmd in src.shell():
            if src.documented(line):
                continue
            for prog in ("apt-get", "apt"):
                for words, _ in common.invocations(cmd, prog):
                    rest = words[1:]
                    sub = next((w for w in rest if not w.startswith("-")), None)
                    if sub != "install":
                        continue
                    pkgs = rest[rest.index(sub) + 1:]
                    if "--no-install-recommends" in rest or "APT::Install-Recommends=false" in " ".join(rest) or local_package(pkgs):
                        continue
                    report.add(src.path, line, "FAST-01", f"{prog} install pulls in recommended packages; add --no-install-recommends")
            for prog in ("dnf", "dnf5", "yum"):
                for words, _ in common.invocations(cmd, prog):
                    rest = words[1:]
                    sub = next((w for w in rest if not w.startswith("-")), None)
                    if sub not in ("install", "builddep"):
                        continue
                    pkgs = rest[rest.index(sub) + 1:]
                    if WEAK_OFF.search(" ".join(rest)) or (sub == "install" and local_package(pkgs)):
                        continue
                    report.add(src.path, line, "FAST-02", f"{prog} {sub} pulls in weak dependencies; add --setopt=install_weak_deps=False")
            for words, _ in common.invocations(cmd, "pacman"):
                opts = [w for w in words[1:] if w.startswith("-")]
                short = "".join(w[1:] for w in opts if not w.startswith("--"))
                sync = "S" in short or "--sync" in opts
                refresh = "y" in short or "--refresh" in opts
                upgrade = "u" in short or "--sysupgrade" in opts
                if sync and refresh and not upgrade:
                    report.add(src.path, line, "ARCH-02", "pacman -Sy without -u is a partial upgrade; use pacman -Syu")
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
