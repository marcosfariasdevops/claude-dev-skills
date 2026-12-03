# Fedora and RPM packages (.rpm)

Prefix `RPM-`. Package-format policy for .rpm files and spec files: lint, spec hygiene, version scheme, dependencies, file layout, licence, changelog. Sources: the Fedora Packaging Guidelines (docs.fedoraproject.org), the RPM Packaging Guide.

## Lint and spec hygiene

### RPM-01: Run `rpmlint` on every built .rpm and .src.rpm.

- Scope: `rpm`
- Level: `must`
- Check: `script` (project.py)
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Run rpmlint on binary and source rpms to examine them for common errors, and fix them"

`rpmlint -i <file>.rpm <file>.src.rpm`; fix a finding rather than filter it, and keep any filter in the repo's `.rpmlintrc` with a comment.

### RPM-02: Do not set `BuildRoot:` in a spec (ignored, set by rpm).

- Scope: `rpm`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "The BuildRoot: tag, Group: tag, and %clean section SHOULD NOT be used."

Use `%{buildroot}` in `%install`. `Group:` is dropped too.

### RPM-03: Do not clean the buildroot yourself (`%clean` section, `rm -rf %{buildroot}` / `$RPM_BUILD_ROOT` in `%install`).

- Scope: `rpm`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "The contents of the buildroot SHOULD NOT be removed in the first line of %install."

rpmbuild already starts from an empty buildroot.

### RPM-04: End `Release:` with `%{?dist}`.

- Scope: `rpm`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Versioning/, "a commit that changes Version automatically gets Release: 1%{?dist}"

`Release: 1%{?dist}` or `Release: %autorelease` (which adds the tag itself). A `Release:` without the tag builds the same NEVR on every Fedora release.

## Building

### RPM-05: Build with `rpmbuild -ba` from a spec (inside a clean `mock` chroot or a minimal container) rather than assembling the rpm by hand.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://rpm-packaging-guide.github.io/, "Mock is a tool for building packages."
- Source: https://rpm-packaging-guide.github.io/, "$ rpmdev-setuptree $ rpmbuild -ba hello-world.spec"

Trade-off: a spec gives autodeps, debuginfo, macros that honour the distro flags, and a src.rpm; hand-rolled rpm creation (`fpm`, `rpmbuild` with a throw-away spec that copies a prebuilt tree) skips the BuildRequires check and so hides missing build dependencies.

### RPM-06: Build as an unprivileged user inside the container, never as root.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "That should hold true irrespective of the builder's uid."

Build scripts may only touch `%{buildroot}`, `%{_builddir}` and temporary directories, so no root is needed; run `rpmbuild` (or `mock`) as an ordinary user in a rootless container.

## Version scheme

### RPM-07: Version pre-releases with a tilde in `Version:` (`1.2.0~beta.1`) so they sort before `1.2.0`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Versioning/, "should use 0.5.0~rc1 and 0.5.0~rc2 in the Version: field"

Never put `beta` or `rc` in `Release:` (the old `0.1.beta1` scheme). Check with `rpmdev-vercmp 1.2.0~beta.1 1.2.0`. Post-release snapshots use a caret: `1.2.0^20260101git1234abc`.

### RPM-08: Manage `Release:` with `%autorelease` (or a manual counter that resets to 1 on a new `Version:`).

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Versioning/, "The Release: should be managed automatically using the %autorelease macro"

### RPM-09: Avoid `Epoch:`; add one only to repair an ordering that cannot be fixed another way, and never remove or lower it.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Versioning/, "must never be removed or decreased"

## Dependencies

### RPM-10: Rely on the automatic requires (library SONAMEs, interpreters) and add an explicit `Requires:` only for what the generators cannot see.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Automatically determined dependencies MUST NOT be duplicated by manual dependencies."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Packages must not contain unnecessary explicit Requires on libraries."

Runtime-only needs that linking does not show (QML modules such as `kf6-kirigami`, a helper program, polkit, a plugin) must be declared by hand; verify with `rpm -qpR <file>.rpm` and a start-up test in a minimal container.

### RPM-11: List every build dependency in `BuildRequires:`, and none arched with `%{?_isa}`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "It is important that your package list all necessary build dependencies using the BuildRequires: tag."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "You MUST NOT use arched BuildRequires."

A mock or minimal-container build proves the list is complete.

## Files and layout

### RPM-12: Use the path macros (`%{_bindir}`, `%{_datadir}`, `%{_metainfodir}`) and the real merged-`/usr` paths in `%files`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Packages must use the real filesystem paths in the %files section."

Targets: `/usr/bin`, `/usr/share/applications`, `/usr/share/metainfo`, `/usr/share/icons/hicolor`. In a spec: `%{_bindir}/%{name}`, `%{_datadir}/applications/*.desktop`.

### RPM-13: Install nothing under `/usr/local` or `/home/$USER`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "no Fedora package can contain files or directories or modify files under"

### RPM-14: Own every directory the package creates, and list each file once in `%files`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Packages must own all directories they put files in"

A file matched by two `%files` lines is built twice (rpmbuild warns "File listed twice"); treat that warning as an error. `rpm -qpl` shows the result.

### RPM-15: Validate the desktop file with `desktop-file-validate` (in `%check`) and `BuildRequires: desktop-file-utils`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "one MUST run desktop-file-install (in %install) OR desktop-file-validate (in %check or %install)"

### RPM-16: Install the AppStream metainfo into `%{_metainfodir}` for a GUI application.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/AppData/, "If a package contains a GUI application, then it SHOULD install a .metainfo.xml file into %{_metainfodir}."

Add `appstreamcli validate --no-net` to `%check` as well.

### RPM-17: Run the upstream test suite in `%check` when it can run in the build environment.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "it should be executed in the %check section, whenever it is practical to do so."

## Build commands

### RPM-18: Build with `%make_build` (or `%cmake_build`, `%meson_build`, `%cargo_build`) so rpm's parallelism and flags apply.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Whenever possible, invocations of make should be done as %make_build"

Do not hard-code `make -j`; `%{?_smp_mflags}` is what the macro expands.

### RPM-19: Let the build honour the distro compiler flags (`%{optflags}`, `%{build_ldflags}`); do not override them.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Compilers used to build packages must honor the applicable compiler flags set in the system rpm configuration."

The `%configure`, `%cmake` and `%meson` macros pass them already.

### RPM-20: Let rpmbuild produce `-debuginfo` packages, or disable them with a written reason.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Packages should produce useful -debuginfo packages, or explicitly disable them"

## Metadata

### RPM-21: Set `License:` to an SPDX expression and flag the licence text with `%license` in `%files`.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/LicensingGuidelines/, "must be filled with the appropriate SPDX license identifier or expression"
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/LicensingGuidelines/, "flagged with the %license directive"

`License: GPL-3.0-or-later`, `%license LICENSE`. Verify with `rpm -q --licensefiles`.

### RPM-22: Keep a `%changelog` (or `%autochangelog`) that describes each release for users.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "The changelog describes the changes to the package that are relevant to the users of the package."

`%changelog` followed by `%autochangelog` generates it from git commit messages. Hand-written entries use `* Mon Jan 01 2026 Name <mail> - 1.2.0-1`.

### RPM-23: Name the spec `%{name}.spec` and use `%{name}` / `%{version}` in `Source0:` and `%files`, not repeated literals.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "The spec file MUST be named %{name}.spec."

Use `BuildArch: noarch` for architecture-independent packages.
