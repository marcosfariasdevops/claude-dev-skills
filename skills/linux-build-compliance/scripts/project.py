#!/usr/bin/env python3
"""What the project as a whole lacks: the format's linter, where it builds
that format.

  DEB-01   .deb packages are built (dpkg-deb, dpkg-buildpackage, debuild, sbuild) but `lintian` never runs
  RPM-01   .rpm packages are built (rpmbuild, mock, fedpkg) but `rpmlint` never runs
  ARCH-01  Arch packages are built (makepkg, extra-*-build) but `namcap` never runs

Each finding is about the project (`(project)`); a `why:` comment on the
line that builds the package documents an exception.

    project.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

FORMATS = [
    ("DEB-01", re.compile(r"\b(?:dpkg-deb\s+(?:\S+\s+)*(?:-b|--build|--root-owner-group)|dpkg-buildpackage|debuild|sbuild|pbuilder)\b"), "lintian", ".deb packages are built but lintian never runs on them"),
    ("RPM-01", re.compile(r"\b(?:rpmbuild|mock|fedpkg)\b"), "rpmlint", ".rpm packages are built but rpmlint never runs on them"),
    ("ARCH-01", re.compile(r"\b(?:makepkg|extra-\w+-build|pkgctl\s+build)\b"), "namcap", "Arch packages are built but namcap never runs on them"),
]


def scan(paths):
    report = common.Report()
    built, linted, excused = set(), set(), set()
    for src in common.sources(paths, {"shell", "container", "workflow"}):
        for line, cmd in src.shell():
            for rule, builds, linter, _ in FORMATS:
                if builds.search(cmd):
                    built.add(rule)
                    if src.documented(line):
                        excused.add(rule)
                if re.search(r"\b" + linter + r"\b", cmd):
                    linted.add(rule)
    for rule, _, _, message in FORMATS:
        if rule in built and rule not in linted and rule not in excused:
            report.add(None, 0, rule, message)
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
