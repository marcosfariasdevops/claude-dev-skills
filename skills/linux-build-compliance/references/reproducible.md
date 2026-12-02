# Reproducible builds

Prefix `REPRO-`. Sources: https://reproducible-builds.org/docs/, https://doc.rust-lang.org/cargo/commands/cargo-build.html, https://docs.npmjs.com/cli/v10/commands/npm-ci, https://wiki.debian.org/ReproducibleBuilds/Howto, https://manpages.debian.org/unstable/dpkg-dev/dpkg-buildpackage.1.en.html, https://fedoraproject.org/wiki/Changes/ReproducibleBuildsClampMtimes, https://docs.fedoraproject.org/en-US/packaging-guidelines/, https://man.archlinux.org/man/makepkg.8. A build is reproducible when the same source, build environment and instructions give bit-identical artifacts. Fedora cannot reach that fully (RPM signatures are embedded, `BUILDTIME` and `BUILDHOST` are recorded), so for rpm compare with signatures and those header fields ignored. `use_source_date_epoch_as_buildtime` is an RPM macro for the second case; the pages above do not describe it, so it appears only in a rule body.

## Locked dependencies

### REPRO-01: Build Rust with `--locked` (or `--frozen`) so `Cargo.lock` is used as is.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://doc.rust-lang.org/cargo/commands/cargo-build.html, "Asserts that the exact same dependencies and versions are used as when the existing Cargo.lock file was originally generated."
- Source: https://doc.rust-lang.org/cargo/commands/cargo-build.html, "Equivalent to specifying both --locked and --offline."

`cargo build --release --locked`; also for `cargo install` and `cargo test`.

### REPRO-02: Install Node dependencies with `npm ci`, not `npm install`.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://docs.npmjs.com/cli/v10/commands/npm-ci, "The project must have an existing package-lock.json or npm-shrinkwrap.json."
- Source: https://docs.npmjs.com/cli/v10/commands/npm-ci, "It will never write to package.json or any of the package-locks: installs are essentially frozen."

## Archives and timestamps

### REPRO-03: Create tar archives in a fixed order with fixed metadata.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://reproducible-builds.org/docs/archives/, "GNU Tar has gained the --sort=name option which will sort filenames in a locale independent manner"
- Source: https://reproducible-builds.org/docs/archives/, "Using 0/0 and --numeric-owner is a safe bet, as it will effectively record 0 as values"
- Source: https://reproducible-builds.org/docs/archives/, "Tar has a way to specify the modification time that is used for all archive members"

`tar --sort=name --mtime=@$SOURCE_DATE_EPOCH --owner=0 --group=0 --numeric-owner -cf out.tar dir`; add `--clamp-mtime` to keep older mtimes, and `--pax-option=exthdr.name=%d/PaxHeaders/%f,delete=atime,delete=ctime` for pax format.

### REPRO-04: Compress with `gzip -n` so the header carries no name or timestamp.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://reproducible-builds.org/docs/archives/, "Using git archive --format=tar TAG | gzip -6 -n is more reliable."
- Source: https://reproducible-builds.org/docs/build-path/, "Some tools have flags (like gzip’s -n) that prevent them from writing the path in the"

### REPRO-05: Take build dates from `SOURCE_DATE_EPOCH`, never from the clock.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://reproducible-builds.org/docs/timestamps/, "The Reproducible Builds effort proposed the SOURCE_DATE_EPOCH environment variable to address the problem."

Use `date -u -d "@$SOURCE_DATE_EPOCH"`, not a bare `date`. Same for `__DATE__`, `__TIME__`, `time.time()`, `now()` in generators and docs.

### REPRO-06: Set `SOURCE_DATE_EPOCH` for every package build, from the last commit's time.

- Scope: `all`
- Level: `must`
- Check: `script` (repro.py)
- Source: https://reproducible-builds.org/docs/source-date-epoch/, "To set SOURCE_DATE_EPOCH to the last modification of a Git repository you can use git log."

`export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)`; pass it into the container (`podman run -e SOURCE_DATE_EPOCH`), and to `podman build` as `--source-date-epoch`.

## Fixed build environment

### REPRO-07: Pin the toolchain: a `rust-toolchain.toml`, a fixed rustup version, or the compiler of a pinned image.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://reproducible-builds.org/docs/perimeter/, "It usually comprises the set of tools, required versions, and other assumptions about the operating system and its configuration."
- Source: https://rust-lang.github.io/rustup/overrides.html, "The rust-toolchain.toml file."

### REPRO-08: Pin build images by digest, not only by tag.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/building/best-practices/, "you can pin the image version to a specific digest."
- Source: https://github.com/ossf/scorecard/blob/main/docs/checks.md, "They ensure that checking and deployment are all done with the same"

`FROM debian:trixie@sha256:...`; keep the tag in the line for readers and let a bot bump the digest.

### REPRO-09: Lock or vendor every dependency so the build needs no mutable remote input.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://reproducible-builds.org/docs/volatile-inputs/, "Inputs from the network"
- Source: https://doc.rust-lang.org/cargo/commands/cargo-fetch.html, "Subsequent Cargo commands will be able to run offline after a cargo fetch unless the lock file changes."

Rust: `cargo fetch --locked`, then `cargo build --offline --locked`, or `cargo vendor`. Check each downloaded source against a checksum.

### REPRO-10: Run the compile step without network.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "none: no networking."

Fetch dependencies in one step, then build in `podman run --network=none` (or `RUN` under `podman build --network=none`); a build that fails offline fetches something unpinned.

### REPRO-11: Remap build paths out of the outputs.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://doc.rust-lang.org/rustc/command-line-arguments.html, "Remap source path prefixes in all output, including compiler diagnostics, debug information, macro expansions, etc."
- Source: https://reproducible-builds.org/docs/build-path/, "-ffile-prefix-map=OLD=NEW is an alias for both -fdebug-prefix-map and -fmacro-prefix-map."

`RUSTFLAGS="--remap-path-prefix=$PWD=/build --remap-path-prefix=$CARGO_HOME=/cargo"`; C/C++: `-ffile-prefix-map=$PWD=.`. Debian: `DEB_BUILD_MAINT_OPTIONS = reproducible=+fixfilepath`.

### REPRO-12: Fix locale and timezone for the build (`LC_ALL=C.UTF-8`, `TZ=UTC`).

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://reproducible-builds.org/docs/locales/, "For build systems, it’s thus best to use LC_ALL directly:"
- Source: https://reproducible-builds.org/docs/timezones/, "it is most often possible to set the TZ environment variable"

### REPRO-13: Build with a fixed `umask` (`022`).

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/ReproducibleBuilds/Howto, "The permissions of files shipped by Debian packages should not change with the value of the file creation mask (umask)."

### REPRO-14: Keep build-host data (hostname, user name, absolute paths, `uname`) out of the outputs.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/ReproducibleBuilds/Howto, "Remove places where the information is recorded. If that's not possible, use dummy values."
- Source: https://reproducible-builds.org/docs/perimeter/, "name of the user running the build,"

Check with `strings` / `grep -r "$HOSTNAME\|$USER\|$PWD"` over the unpacked package.

## Distro mechanisms

### REPRO-15: Debian and Ubuntu: let dpkg derive `SOURCE_DATE_EPOCH` from `debian/changelog`, and keep the `.buildinfo`.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg-dev/dpkg-buildpackage.1.en.html, "This variable is set to the Unix timestamp since the epoch of the latest entry in debian/changelog, if it is not already defined."
- Source: https://wiki.debian.org/ReproducibleBuilds/About, "Information on a build will be recorded in a new control file with extension"

Bump the `debian/changelog` date with each release (`dch`); upload or archive the `*.buildinfo` next to the `.deb`.

### REPRO-16: Fedora: set `%source_date_epoch_from_changelog` and `%clamp_mtime_to_source_date_epoch`.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://fedoraproject.org/wiki/Changes/ReproducibleBuildsClampMtimes, "sets the $SOURCE_DATE_EPOCH environment variable based on the latest %changelog entry because the %source_date_epoch_from_changelog macro is set to 1."
- Source: https://fedoraproject.org/wiki/Changes/ReproducibleBuildsClampMtimes, "The %clamp_mtime_to_source_date_epoch RPM macro will be set to 1."

Fedora's rpm config sets both; outside Fedora's own buildroot set them in the spec or with `--define`. `%use_source_date_epoch_as_buildtime 1` also pins `BUILDTIME`.

### REPRO-17: Fedora: keep the default BRP step that removes embedded build metadata.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "One of the BRP scripts that is invoked by default is %__os_install_post_build_reproducibility."
- Source: https://docs.fedoraproject.org/en-US/reproducible-builds/, "rpm builds inject some information about the build time and place into the outputs: BUILDTIME and BUILDHOST in the rpm header."

### REPRO-18: Arch: build with `makepkg` and `SOURCE_DATE_EPOCH` set, and keep the `.BUILDINFO`.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://man.archlinux.org/man/makepkg.8, "If the SOURCE_DATE_EPOCH environment variable is set, it will be exported to subprocesses"
- Source: https://man.archlinux.org/man/BUILDINFO.5, "BUILDINFO - Makepkg package build information file"

## Verifying

### REPRO-19: Verify by building twice in different conditions and comparing the results.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://reproducible-builds.org/tools/, "reprotest builds the same source code in different environments and then checks the binaries produced by the builds"
- Source: https://reproducible-builds.org/tools/, "diffoscope will try to get to the bottom of what makes files or directories different."

Build twice with a different clock, directory, user and hostname, then `diffoscope a.deb b.deb`, or run `reprotest`. Run it in CI.

### REPRO-20: Publish checksums of the release artifacts so others can compare their rebuild.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://reproducible-builds.org/docs/checksums/, "The other benefit of having identical bytes is that it makes it possible to use cryptographic checksums."
- Source: https://reproducible-builds.org/docs/definition/, "any party can recreate bit-by-bit identical copies of all specified artifacts."

`sha256sum *.deb *.rpm *.pkg.tar.zst > SHA256SUMS`; see SEC rules for signing it.
