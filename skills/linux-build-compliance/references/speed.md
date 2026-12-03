# Building fast

Prefix `FAST-`. Fastest ways to build native packages in containers: small installs, a prebuilt builder image, caches, native hardware and parallelism. Sources: https://docs.docker.com/build/building/best-practices/, https://dnf.readthedocs.io/en/latest/conf_ref.html, https://docs.docker.com/build/cache/optimize/, https://docs.docker.com/reference/dockerfile/, https://docs.docker.com/build/building/multi-platform/, https://wiki.debian.org/CrossCompiling, https://wiki.archlinux.org/title/Makepkg, https://docs.fedoraproject.org/en-US/packaging-guidelines/, https://manpages.debian.org/unstable/dpkg-dev/dpkg-buildpackage.1.en.html, https://www.debian.org/doc/debian-policy/ch-source.html, https://doc.rust-lang.org/cargo/guide/cargo-home.html, https://ccache.dev/manual/latest.html, https://docs.podman.io/en/latest/.
Not found in a readable source: the Fedora Change that made weak dependencies the default is on a page the tool cannot fetch, so FAST-02 quotes the dnf `install_weak_deps` option. No page states "do not run `dnf makecache` repeatedly"; FAST-07 quotes the dnf `--cacheonly` description.

## Install less

### FAST-01: Install with `apt-get install --no-install-recommends` in Debian and Ubuntu build images.

- Scope: `deb`
- Level: `should`
- Check: `script` (speed.py)
- Source: https://docs.docker.com/build/building/best-practices/, "Avoid installing extra or unnecessary packages just because they might be nice to have."
- Source: https://docs.docker.com/build/building/best-practices/, "RUN apt-get update && apt-get install -y --no-install-recommends"

`apt-get install -y --no-install-recommends ...` skips `Recommends:` (documentation tools, GUI helpers). Name the real build dependencies; a build that then fails lists a missing `Build-Depends`, which is the point.

### FAST-02: Install with `dnf --setopt=install_weak_deps=False` in Fedora build images.

- Scope: `rpm`
- Level: `should`
- Check: `script` (speed.py)
- Source: https://dnf.readthedocs.io/en/latest/conf_ref.html, "all packages linked by weak dependency relation (Recommends or Supplements flags) with this package will be pulled"

`dnf -y --setopt=install_weak_deps=False install ...`, or `install_weak_deps=False` once in the image's `dnf.conf`. `dnf builddep` honours the same option.

## Builder images and layers

### FAST-03: Bake the build dependencies into a builder image per distro release, built once and reused, instead of installing them on every run.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/cache/optimize/, "By installing dependencies in earlier layers of the Dockerfile, there is no need to rebuild those layers when a project file has changed."

One image per distro release (and architecture), tagged with a hash of its dependency list; rebuild it only when that list or the base image digest changes. The package build then starts from a ready image and only runs the compiler.

### FAST-04: Order the Containerfile so dependencies come before sources.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/cache/optimize/, "Putting the commands in your Dockerfile into a logical order can help you avoid unnecessary cache invalidation."

Base image, package installs, toolchain, then `COPY` of the sources last; a source change then reuses every layer above it. Keep the build context small with a `.containerignore` (`.dockerignore` is read too).

### FAST-05: Use `RUN --mount=type=cache` (or a named volume) for the package manager cache and the language caches.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/reference/dockerfile/, "This mount type allows the build container to cache directories for compilers and package managers."

One cache per distro and architecture, never shared between them: `/var/cache/apt` and `/var/cache/libdnf5` (or `/var/cache/dnf`), `/var/cache/pacman/pkg`, `~/.cache/pip`, the npm cache, and the items in FAST-06. For `podman run`: `-v builder-cargo-fedora43-x86_64:/home/build/.cargo:Z`.

### FAST-06: Keep a compiler cache and the language caches across runs: ccache or sccache, the Cargo home, and the Cargo `target` directory.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://ccache.dev/manual/latest.html, "Ccache is a compiler cache that speeds up recompilation by storing the results of previous compilations and reusing them when the same compilation is performed again."
- Source: https://doc.rust-lang.org/cargo/guide/cargo-home.html, "The “Cargo home” functions as a download and source cache."

Persist `CCACHE_DIR` (or `SCCACHE_DIR`), `CARGO_HOME` (registry and git checkouts) and `CARGO_TARGET_DIR` in cache volumes. Do not persist them into the package: a clean, uncached build must give the same result (REPRO rules).

### FAST-07: Do not repeat the metadata refresh on every run: reuse the package cache and refresh on a schedule or a dependency-list change.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://dnf.readthedocs.io/en/latest/command_ref.html, "Run entirely from system cache, don’t update the cache and use it even in case it is expired."

`dnf -C` (`--cacheonly`) after the image has run `dnf makecache` once; for apt, run `apt-get update` in the builder image layer, not in each build; for pacman, keep `/var/cache/pacman/pkg` in a volume. Refresh when the builder image is rebuilt.

## Hardware and architecture

### FAST-08: Run native-architecture builds on native hardware or runners when available; QEMU emulation is many times slower.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/building/multi-platform/, "Emulation with QEMU can be much slower than native builds, especially for compute-heavy tasks like compilation and compression or decompression."

Run the arm64 job on an arm64 host and the amd64 job on amd64; use emulation (see PODMAN-15) only for a target with no native runner, and expect a multiple of the native time.

### FAST-09: Cross-compile where the toolchain supports it, instead of emulating the target.

- Scope: `deb, rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/building/multi-platform/, "Use multiple native nodes or cross-compilation instead, if possible."
- Source: https://wiki.debian.org/CrossCompiling, "build on beefy hardware for slow hardware"

Debian: `dpkg-buildpackage -a arm64` with `crossbuild-essential-arm64` and multiarch `:arm64` build dependencies. Arch has no official cross-build support for its packages; use a native or emulated container there. Run the tests under emulation or on the target, since a cross build cannot run them.

## Parallelism

### FAST-10: Set the number of parallel jobs for makepkg with `MAKEFLAGS="-j$(nproc)"` in `makepkg.conf`.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Makepkg, "The make build system uses the MAKEFLAGS environment variable to specify additional options for make."

Set it in the builder image's `/etc/makepkg.conf` (or a drop-in), and `BUILDDIR` on a tmpfs or a cache volume if the sources are large.

### FAST-11: Build Debian packages in parallel: `dpkg-buildpackage -j$(nproc)` (or `DEB_BUILD_OPTIONS=parallel=N`) with a `debhelper` that honours it.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/dpkg-dev/dpkg-buildpackage.1.en.html, "Specifies the number of jobs allowed to be run simultaneously."
- Source: https://www.debian.org/doc/debian-policy/ch-source.html, "This tag means that the package should be built using up to n parallel processes if the package build system supports this."

Use `debhelper-compat` 10 or later, which builds in parallel by default.

### FAST-12: Build RPMs in parallel through `%make_build` and `%{?_smp_mflags}`, not a bare `make`.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Whenever possible, invocations of make should be done as %make_build"

`%cmake_build`, `%meson_build` and `%cargo_build` parallelise by themselves. `rpmbuild` takes the job count from the machine; do not hard-code `-j` in the spec.

### FAST-13: Size parallelism to the container's memory: cap jobs or set a memory limit so a parallel compile does not get killed.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Allows the memory available to a container to be constrained."
- Source: https://doc.rust-lang.org/cargo/reference/config.html, "number of parallel jobs, defaults to # of CPUs"

Linking and large C++ or Rust units need about 1-2 GiB per job. `podman run --memory 8g` plus `-j4` is safer than `-j$(nproc)` on a small runner; lower with `CARGO_BUILD_JOBS`.

### FAST-14: Run independent distro and architecture targets in parallel in CI, within the runner's memory and CPU limits.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "Run up to N concurrent stages in parallel."

One job per target (a CI matrix) beats a serial loop; do not also run each target at full `-j$(nproc)` on the same machine, or the jobs fight for memory. Locally, a small script that starts targets in the background and waits is enough.

## Housekeeping

### FAST-15: Clear old images, build cache and volumes when disk is tight: `podman image prune`, `podman system prune`.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-system-prune.1.html, "Use the --all option to delete all unused images."
- Source: https://docs.podman.io/en/latest/markdown/podman-image-prune.1.html, "Remove persistent build cache created for --mount=type=cache."

`podman image prune --build-cache` clears the cache mounts, which makes the next build slow, so do it on a schedule or when space is short, not before every build. Name builder images and cache volumes so a prune of unused ones does not remove the ones you still use.

### FAST-16: Use `--pull=missing` for local builds and reserve `--pull=always` for CI and release builds.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "missing: Pull the image only when the image is not in the local containers storage."

A local rebuild then starts at once from the stored builder image; see PODMAN-18 for the freshness side.

### FAST-17: Keep the build context and the cache small: exclude `.git`, `target/`, `out/` and caches with a `.containerignore`.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/cache/optimize/, "Keeping the context as small as possible reduces the amount of data that needs to be sent"

A bind-mounted source tree (`-v ...:/src:ro,Z`) sends nothing; a `COPY . .` sends the whole context every time.
