#!/usr/bin/env python3
"""Package files (debian/, *.spec, PKGBUILD) that break their format's policy.

  DEB-02   a debian/compat file: declare `debhelper-compat (= N)` in Build-Depends
  DEB-03   `Priority: extra` in debian/control
  RPM-02   a `BuildRoot:` tag
  RPM-03   a `%clean` section, or `rm -rf %{buildroot}` in `%install`
  RPM-04   a `Release:` that does not end in `%{?dist}`
  ARCH-03  a `pkgver` with a hyphen
  ARCH-04  makepkg run as root: `--asroot`, or makepkg patched around its root check
  ARCH-05  a `SKIP` checksum for a source that is not a VCS checkout or a signature

    formats.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

VCS = re.compile(r"^(?:[^:]*::)?(?:git|svn|hg|bzr|fossil)(?:\+|://)")
SUMS = re.compile(r"^(?:md5|sha1|sha224|sha256|sha384|sha512|b2|ck)sums(?:_\w+)?$")


def debian(report, src):
    name = os.path.basename(src.path)
    if name == "compat" and os.path.basename(os.path.dirname(src.path)) == "debian" and not src.documented(1):
        report.add(src.path, 1, "DEB-02", "debian/compat: drop it and Build-Depend on debhelper-compat (= N)")
    if name == "control":
        for n, line in enumerate(src.lines, 1):
            if re.match(r"(?i)Priority:\s*extra\s*$", line) and not src.documented(n):
                report.add(src.path, n, "DEB-03", "Priority: extra is deprecated; use optional")


def spec(report, src):
    section = None
    for n, raw in enumerate(src.lines, 1):
        line = raw.strip()
        m = re.match(r"%(\w+)\b", line)
        if m and m.group(1) in ("prep", "build", "install", "check", "clean", "files", "changelog", "description", "package", "pre", "post", "preun", "postun", "generate_buildrequires", "conf"):
            section = m.group(1)
        if src.documented(n):
            continue
        if re.match(r"(?i)BuildRoot\s*:", line):
            report.add(src.path, n, "RPM-02", "BuildRoot: is ignored; rpm sets the buildroot, drop the tag")
        elif section == "clean" and m and m.group(1) == "clean":
            report.add(src.path, n, "RPM-03", "%clean section: rpm cleans the buildroot, drop it")
        elif section == "install" and re.search(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*\s+(?:\"?)(?:%\{?buildroot\}?|\$\{?RPM_BUILD_ROOT\}?)\"?/?\s*$", line):
            report.add(src.path, n, "RPM-03", "rm -rf of the buildroot in %install: rpm does it")
        elif section is None and re.match(r"(?i)Release\s*:", line) and "%{?dist}" not in line:
            report.add(src.path, n, "RPM-04", "Release: does not end in %{?dist}")


def shell_array(text, name):
    """(line, [words]) of the bash array `name=(...)` in text, or None."""
    m = re.search(r"^\s*" + re.escape(name) + r"\s*=\s*\(", text, re.M)
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        i += 1
    body = "\n".join(common.strip_comment(line) for line in text[m.end():i - 1].split("\n"))
    return text[:m.start()].count("\n") + 1 + (1 if text[m.start()] == "\n" else 0), common.tokens(body)


def pkgbuild(report, src):
    for n, line in enumerate(src.lines, 1):
        m = re.match(r"\s*pkgver\s*=\s*['\"]?([^'\"\s$]+)['\"]?\s*$", line)
        if m and "-" in m.group(1) and not src.documented(n):
            report.add(src.path, n, "ARCH-03", f'pkgver "{m.group(1)}" has a hyphen; drop it before a pre-release (1.2.0alpha1 sorts before 1.2.0), use "_" otherwise')
    for arch in [""] + sorted(set(re.findall(r"^\s*source_(\w+)\s*=", src.text, re.M))):
        sources = shell_array(src.text, "source" + ("_" + arch if arch else ""))
        if not sources:
            continue
        for name in sorted(set(re.findall(r"^\s*(\w+sums(?:_\w+)?)\s*=", src.text, re.M))):
            if not SUMS.match(name) or (name.split("sums")[1].lstrip("_") or "") != arch:
                continue
            sums = shell_array(src.text, name)
            if not sums or len(sums[1]) != len(sources[1]):
                continue
            for s, sm in zip(sources[1], sums[1]):
                if sm == "SKIP" and not VCS.match(s) and not s.endswith((".sig", ".asc", ".sign")) and not src.documented(sums[0]):
                    report.add(src.path, sums[0], "ARCH-05", f'{name} has SKIP for "{s}"; give its real checksum (updpkgsums)')


def scan(paths):
    report = common.Report()
    for src in common.sources(paths):
        if src.kind == "debian":
            debian(report, src)
        elif src.kind == "spec":
            spec(report, src)
        elif src.kind == "pkgbuild":
            pkgbuild(report, src)
        for line, cmd in src.shell() if src.kind in ("shell", "container", "workflow") else []:
            if src.documented(line):
                continue
            if re.search(r"\bmakepkg\b[^;&|]*--asroot\b", cmd):
                report.add(src.path, line, "ARCH-04", "makepkg --asroot: build as an unprivileged user")
            elif re.search(r"\bsed\b.*\bEUID\b.*\bmakepkg\b|\bsed\b.*\bmakepkg\b.*\bEUID\b", cmd):
                report.add(src.path, line, "ARCH-04", "makepkg patched to run as root: build as an unprivileged user")
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
