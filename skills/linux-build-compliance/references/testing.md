# Testing the built packages

Prefix `TEST-`. What to run against a built `.deb`, `.rpm` or Arch package before it is published: install, run, remove, upgrade, lint, and validate desktop metadata. Sources: Debian wiki (piuparts, sbuild, lintian), piuparts and autopkgtest documentation, Fedora Packaging Guidelines, ArchWiki and namcap, the AppStream and desktop-file-utils documentation, Qt documentation.

## Install test

### TEST-01: Install the built package with the distribution's own installer in a fresh container of the same release and architecture.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://wiki.debian.org/piuparts, "piuparts tests .deb packages by installing, upgrading, and removing packages in a minimal Debian chroot."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "dnf install foo-1.0-1.f20.x86_64.rpm; rpmlint -i foo"

`apt-get install ./pkg.deb`, `dnf install ./pkg.rpm`, `pacman -U pkg.pkg.tar.zst`: the installer resolves the package's declared dependencies, so a dependency the package forgot to declare is missing and the next step fails. Do not use `dpkg -i` or `rpm -i`, which skip resolution.

### TEST-02: Run the install test in a container that is not the build container.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://wiki.debian.org/sbuild, "Run piuparts after every build (in a new, temporary, chroot); use --no-run-piuparts to override."
- Source: https://wiki.archlinux.org/title/DeveloperWiki:Building_in_a_clean_chroot, "Building in a clean chroot prevents missing dependencies in packages"

The build container holds the compilers, `-dev` packages and `base-devel` that mask an undeclared dependency. Start the test from the plain distribution image (`debian:bookworm-slim`, `fedora:43`, `archlinux:base`) and give it only the package file.

### TEST-03: Test each package on the same release and the same architecture it was built for.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://salsa.debian.org/ci-team/autopkgtest/raw/master/doc/README.package-tests.rst, "the architecture of the packages that are being tested is made available in the test environment"

One test job per cell of the build matrix (see `DISTRO-17`). An aarch64 package is tested on aarch64 (native or emulated), not unpacked on x86_64.

## Running the program

### TEST-04: Run the installed program under a timeout and fail the job if it exits non-zero or hangs.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://salsa.debian.org/ci-team/autopkgtest/raw/master/doc/README.package-tests.rst, "Each test program should, on success, exit with status 0 and print nothing to stderr"

`timeout 30 prog --version`. A command-line tool runs `--version` or `--help`; a service starts and answers once. The test uses the installed binary from `PATH`, not the build tree.

### TEST-05: Smoke-test a GUI program headless, with the Qt offscreen platform, under a timeout.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qguiapplication.html, "the QT_QPA_PLATFORM environment variable"
- Source: https://wiki.archlinux.org/title/Creating_packages, "If you are testing a GUI application, you can run it in a virtual xserver."

`QT_QPA_PLATFORM=offscreen timeout 20 prog`: exit 124 (still running when the timeout fired) is a pass for an app that does not quit by itself; a crash, a missing plugin or library error (`could not load the Qt platform plugin`) is a fail. Without Qt, run under `xvfb-run`.

### TEST-06: Make the smoke test fail on a missing shared library.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Namcap, "Namcap is an Arch Linux tool to check binary packages and source PKGBUILDs for common packaging mistakes."

`ldd /usr/bin/prog | grep 'not found'` must print nothing. It catches a library the package links but neither depends on nor bundles, the same class of fault namcap and rpmlint report statically.

## Removal

### TEST-07: Remove the package, purge it on Debian, and check that it leaves nothing behind.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://manpages.debian.org/unstable/piuparts/piuparts.1.en.html, "reports any files that have been added, removed, or modified during this process."
- Source: https://www.debian.org/doc/debian-policy/ch-maintainerscripts.html, "postrm purge"

`apt-get remove`, then `apt-get purge`, then compare the file list with the image before the install. Files the package owns, its configuration files and its logs are gone after purge; piuparts does exactly this.

### TEST-08: Uninstall the rpm and the Arch package and check that no packaged file remains and the scriptlets exit zero.

- Scope: `rpm, arch`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Scriptlets/, "Non-zero exit codes from scriptlets can break installs/upgrades/erases"
- Source: https://man.archlinux.org/man/PKGBUILD.5, "post_remove"

List the owned files first (`rpm -ql pkg`, `pacman -Ql pkg`), then `dnf remove -y pkg` or `pacman -Rns pkg`, and check that each is gone, except user data and files kept as `.rpmsave` or `.pacsave`.

## Upgrade

### TEST-09: Upgrade from the previous release's package and check that the upgrade is clean.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/piuparts/piuparts.1.en.html, "A simple install-upgrade-purge test within one Debian distribution."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Scriptlets/, "On upgrade, the scripts are run in the following order:"

Install the last published package from the repository, then install the new file over it with the same installer (`apt-get install ./new.deb`, `dnf upgrade ./new.rpm`, `pacman -U new.pkg.tar.zst`). The old and new scriptlets both run; check that the program still starts, the user's configuration survived, and no file of the old version is left over.

### TEST-10: Use piuparts to test install, upgrade and purge of a .deb.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/piuparts/piuparts.1.en.html, "piuparts tests that Debian packages handle installation, upgrading, and removal correctly."

`piuparts -d bookworm pkg.deb` runs install-purge and, with an old package installed first, install-upgrade-purge. `-d` twice tests the upgrade between releases. sbuild runs it after the build with `$run_piuparts = 1` (https://wiki.debian.org/sbuild).

## Linters

### TEST-11: Run lintian on every deb build in CI and fail on errors and warnings.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://wiki.debian.org/Lintian, "Debian Policy violations and violations of various sub-policies"
- Source: https://wiki.debian.org/sbuild, "$lintian_opts = ['--display-info', '--verbose', '--fail-on', 'error,warning', '--info'];"

`lintian --fail-on error,warning --info --display-info *.changes` on the `.changes` or `.deb`. An override carries a comment saying why.

### TEST-12: Run rpmlint on the source and binary rpm on every build, and run it on the installed package too.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Run rpmlint on binary and source rpms to examine them for common errors, and fix them"
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Note that rpmlint will perform additional checks if given the name of an installed package."

`rpmlint -i *.rpm`, then `dnf install ./pkg.rpm && rpmlint -i pkg`. A filter in the project's `rpmlintrc` carries a comment saying why.

### TEST-13: Run namcap on the PKGBUILD and on the built package on every build.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Creating_packages, "After testing package functionality, check it for errors using namcap:"
- Source: https://man.archlinux.org/man/namcap.1, "Errors (designated by 'E:') are things that namcap is very sure are wrong and need to be fixed."

`namcap PKGBUILD` and `namcap pkgname-*.pkg.tar.zst`; fail the job on any `E:` line, and read the `W:` lines (a missing or unneeded dependency shows up as one).

### TEST-14: Fail the CI job when the linter fails; do not run it as a report only.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://wiki.debian.org/sbuild, "Run lintian after every build (in the same chroot as the build); use --no-run-lintian to override."

The check runs in the same pipeline, with the same script, locally and in CI, on every build of the matrix, and its exit status gates the job.

## Desktop applications

### TEST-15: Validate the desktop file with desktop-file-validate on every build.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "desktop-file-validate (in %check or %install)"
- Source: https://man.archlinux.org/man/desktop-file-validate.1, "The desktop entry files are commonly called desktop files."

`desktop-file-validate share/applications/<id>.desktop` exits non-zero on errors. In an rpm spec it runs in `%check` with `BuildRequires: desktop-file-utils`; for deb and Arch it runs in the build or the test job.

### TEST-16: Validate the AppStream metainfo with appstreamcli validate on every build.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://www.freedesktop.org/software/appstream/docs/chap-Validation.html, "Validate AppStream XML metadata for compliance with the specification."

`appstreamcli validate --no-net share/metainfo/<id>.metainfo.xml` (`--pedantic` for style; `--no-net` so the test is deterministic offline; `validate-tree` checks an installed tree). Fedora's guideline names `appstream-util validate-relax` for the same file (https://docs.fedoraproject.org/en-US/packaging-guidelines/AppData/).

## Debian autopkgtest

### TEST-17: Ship an autopkgtest (`debian/tests/control`) that exercises the installed package.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://salsa.debian.org/ci-team/autopkgtest/raw/master/doc/README.package-tests.rst, "The source package provides a test metadata file ``debian/tests/control``."

autopkgtest installs the built binary package into a clean testbed and runs the tests against it, which is the same check as `TEST-01` with a reference runner. A test that starts services or opens ports declares `isolation-container`; a test that changes the system declares `breaks-testbed`. `autopkgtest ./*.deb -- podman <image>` or sbuild's `$run_autopkgtest = 1` runs it in a container (https://wiki.debian.org/sbuild).
