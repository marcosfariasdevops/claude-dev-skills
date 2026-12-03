# Debian and Ubuntu packages (.deb)

Prefix `DEB-`. Package-format policy for .deb files: lint, debhelper setup, version scheme, dependencies, file layout, licence, changelog. Sources: Debian Policy, the copyright format specification, the dpkg and debhelper manual pages and the Lintian manual.

## Lint and build setup

### DEB-01: Run `lintian` on every built .deb (and its .changes or .dsc when there is one).

- Scope: `deb`
- Level: `must`
- Check: `script` (project.py)
- Source: https://lintian.debian.org/manual/, "Lintian is a Debian package checker."

`lintian --fail-on error,warning <file>.changes` (or `<file>.deb`) makes CI fail on findings; list any overrides in `debian/*.lintian-overrides` with a comment.

### DEB-02: Declare the debhelper compat level with `debhelper-compat (= N)` in Build-Depends, not a `debian/compat` file.

- Scope: `deb`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://manpages.debian.org/unstable/debhelper/debhelper.7.en.html, "In current debhelper, you can specify the compatibility level in debian/control by adding a Build-Depends on the debhelper-compat package."

`Build-Depends: debhelper-compat (= 14)`; it also pins a sufficient debhelper version, so no separate versioned debhelper dependency.

### DEB-03: Do not use `Priority: extra` (deprecated); use `optional`.

- Scope: `deb`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://www.debian.org/doc/debian-policy/ch-archive.html, "This priority is deprecated. Use the optional priority instead."

## Building

### DEB-04: Build the package from a `debian/` directory with `dpkg-buildpackage` (or `debuild`) and debhelper, not by hand-assembling the archive, when the project owns its Debian packaging.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg-dev/dpkg-buildpackage.1.en.html, "dpkg-buildpackage is a program that automates the process of building a Debian package."

`dpkg-buildpackage -us -uc -b` builds binaries unsigned inside the container (sign outside it). It gives you `${shlibs:Depends}`, dbgsym packages, the control and changes files and Lintian-clean permissions; a hand-rolled `dpkg-deb` flow gives up all of that.

### DEB-05: Use `dpkg-deb --build --root-owner-group` only for prebuilt staging trees, and write the `DEBIAN/control` dependencies by hand then.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg/dpkg-deb.1.en.html, "Creates a debian archive from the filesystem tree stored in binary-directory."
- Source: https://manpages.debian.org/unstable/dpkg/dpkg-deb.1.en.html, "This option can be useful for rootless builds"

Trade-off: the staging route is short for a single prebuilt binary, but nothing computes shared-library dependencies, so list every `Depends` yourself and still run Lintian on the result.

### DEB-06: Keep `Rules-Requires-Root: no` (the default) so the build runs as an unprivileged user.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-controlfields.html, "Package builders (e.g. dpkg-buildpackage) may choose to invoke any target in debian/rules with an unprivileged user."

Do not run the container build as root and do not set `Rules-Requires-Root: binary-targets` without a reason.

## Version scheme

### DEB-07: Version pre-releases with a tilde so they sort before the final release (`1.2.0~beta.1`, `1.2.0~rc1`).

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg-dev/deb-version.7.en.html, "a tilde sorts before anything, even the end of a part"

`1.2.0~beta.1` < `1.2.0~rc1` < `1.2.0` < `1.2.0+git1`. Check with `dpkg --compare-versions 1.2.0~beta.1 lt 1.2.0`. Map an upstream `1.2.0-beta.1` to `1.2.0~beta.1` (a hyphen would start the Debian revision).

### DEB-08: Use an epoch only to repair a version scheme that went wrong, never for pre-releases.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg-dev/deb-version.7.en.html, "Note that the purpose of epochs is to allow us to leave behind mistakes in version numbering"

### DEB-09: Add a Debian revision (`-1`) for a non-native package and restart it at 1 on every new upstream version; a native package has none.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-controlfields.html, "It is conventional to restart the debian_revision at 1 each time the upstream_version is increased."

Without a revision the upstream version may not contain a hyphen. Distro rebuilds append `~ubuntu1`-style suffixes, so leave room: `1.2.0-1`, then `1.2.0-2`.

## Dependencies

### DEB-10: Put `${shlibs:Depends}` and `${misc:Depends}` in `Depends` so library and debhelper dependencies are computed, not typed.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/manuals/maint-guide/dreq.en.html, "dh_shlibdeps(1) calculates shared library dependencies for binary packages."
- Source: https://manpages.debian.org/unstable/debhelper/debhelper.7.en.html, "Typically, ${misc:Depends} for the Depends field and ${misc:Pre-Depends} for the Pre-Depends fields."

`Depends: ${shlibs:Depends}, ${misc:Depends}`; add a hand-written entry only for what the substvars cannot see.

### DEB-11: Declare by hand every runtime dependency that linking does not reveal (QML modules, helper programs, plugins, data packages) in `Depends`.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-relationships.html, "This declares an absolute dependency."
- Source: https://manpages.debian.org/unstable/dpkg-dev/dpkg-shlibdeps.1.en.html, "dpkg-shlibdeps calculates shared library dependencies for executables named in its arguments."

Example: an app that loads `org.kde.kirigami` at run time needs `qml6-module-org-kde-kirigami` listed. Test by installing the .deb in a minimal container and starting the program.

### DEB-12: List in `Build-Depends` only what the build explicitly needs, not the build-essential set.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-source.html, "one should list only those packages explicitly required by the build."

Build in a clean chroot or container (`sbuild`, or a minimal image plus `apt-get build-dep`) so a missing entry fails the build.

## Files and layout

### DEB-13: Install files in their FHS locations: `/usr/bin`, `/usr/share/applications`, `/usr/share/metainfo`, `/usr/share/icons/hicolor`.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-opersys.html, "The location of all files and directories must comply with the Filesystem Hierarchy Standard (FHS)"

Configure the build with `--prefix=/usr` (debhelper's `dh_auto_configure` does this).

### DEB-14: Install nothing under `/usr/local`, neither in the archive nor from maintainer scripts.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-opersys.html, "packages must not place any files in /usr/local"

## Metadata

### DEB-15: Set `Standards-Version` in `debian/control` to a current Debian Policy version.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-controlfields.html, "The most recent version of the standards (the policy manual and associated texts) with which the package complies."

The field is mandatory for a source package. Policy version at the time of writing: 4.7.4.

### DEB-16: Set `Architecture:` to `any` for compiled packages and `all` for architecture-independent ones.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-controlfields.html, "any matches all Debian machine architectures and is the most frequently used."
- Source: https://www.debian.org/doc/debian-policy/ch-controlfields.html, "all, which indicates an architecture-independent package."

Use a concrete list (`amd64 arm64`) only for code that really builds on a subset.

### DEB-17: Ship `debian/copyright` in the machine-readable format, with a `Files:` stanza and licence for every part of the tree.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/, "In the simplest case, a single stanza with Files: * can be used to state the license and copyright for the whole package."
- Source: https://www.debian.org/doc/debian-policy/ch-docs.html, "Every package must be accompanied by a verbatim copy of its distribution license(s) in the file /usr/share/doc/PACKAGE/copyright."

Start the file with `Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/`.

### DEB-18: Keep a `debian/changelog` entry for every released version, with the version, distribution and a short description of the change.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-source.html, "Every source package must include the Debian changelog file, debian/changelog."

Generate it from the release process (`dch -v <version>`) so the top entry matches the built version; use `UNRELEASED` until it ships.

### DEB-19: Ship maintainer scripts only when the package needs one, and make each script idempotent.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/doc/debian-policy/ch-maintainerscripts.html, "It is necessary for the error recovery procedures that the scripts be idempotent."

Prefer debhelper-generated snippets (`dh_installdeb`, triggers for icon and desktop caches) over hand-written `postinst`/`prerm`.
