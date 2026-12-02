# Building in containers with Podman

Prefix `PODMAN-`. Building native packages (.deb, .rpm, Arch) inside Podman containers, rootless and with the default confinement left on. Sources: https://docs.podman.io/en/latest/markdown/podman-run.1.html, https://docs.podman.io/en/latest/markdown/podman-build.1.html, https://man.archlinux.org/man/containers-registries.conf.5.en, https://wiki.archlinux.org/title/Podman, https://docs.docker.com/engine/security/, https://docs.docker.com/build/building/best-practices/, https://www.kernel.org/doc/html/latest/admin-guide/binfmt-misc.html.
Not found in a readable source: no page states "never mount the container socket" as a rule, so PODMAN-05 quotes the Docker and Arch statements that control of the daemon socket is root equivalent. The Podman pages do not say "do not use `sudo podman`"; PODMAN-01 quotes the rootless security argument instead. Docker's best-practices page is used for Containerfile hygiene because Podman reads the same file format and has no equivalent page.

## Engine and images

### PODMAN-01: Run Podman rootless (no `sudo podman`, no root daemon) and use Podman rather than Docker.

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://wiki.archlinux.org/title/Podman, "Running rootless Podman improves security as an attacker will not have root privileges over your system"
- Source: https://wiki.archlinux.org/title/Podman, "Unlike Docker, Podman does not require a daemon"

Run `podman` as your own user; needs `/etc/subuid` and `/etc/subgid` entries.

### PODMAN-02: Name every image fully qualified (`registry/namespace/name:tag`), never a short name.

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://man.archlinux.org/man/containers-registries.conf.5.en, "The use of unqualified-search registries entails an ambiguity as it is unclear from which registry a given image, referenced by a short name, may be pulled from."

For example `registry.fedoraproject.org/fedora:43`, `docker.io/library/debian:trixie`, `docker.io/library/archlinux:latest`, never `fedora` or `debian`.

### PODMAN-03: Pin base images by digest (`@sha256:...`), not by a moving tag.

- Scope: `all`
- Level: `should`
- Check: `script` (containers.py)
- Source: https://docs.docker.com/build/building/best-practices/, "By pinning your images to a digest, you're guaranteed to always use the same image version, even if a publisher replaces the tag with a new image."

Keep the tag next to the digest (`debian:trixie@sha256:...`) so a reader sees the release; refresh the digest on purpose, in its own commit.

## Confinement

### PODMAN-04: Never run build containers with `--privileged`.

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "By default, Podman containers are unprivileged (=false) and cannot, for example, modify parts of the operating system."

A package build needs a writable output directory and a compiler, not device access.

### PODMAN-05: Never mount the Podman or Docker socket into a container.

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.docker.com/engine/security/, "only trusted users should be allowed to control your Docker daemon."
- Source: https://wiki.archlinux.org/title/Docker, "Anyone added to the docker group is root equivalent because they can use the docker run --privileged command to start containers with root privileges."

A container with `/run/podman/podman.sock` or `/var/run/docker.sock` can start privileged containers and so owns the host. Use a nested rootless build or a separate job instead.

### PODMAN-06: Label bind mounts for SELinux with `:z` or `:Z`, rather than turning labelling off.

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "z, Z: shorthand for relabel=shared and relabel=private, respectively."

`-v "$PWD/out:/out:Z"` (private to this container) or `:z` (shared between containers). `:Z` on a directory shared with other containers or the host breaks them; pick the directory for the build.

### PODMAN-07: Do not disable SELinux separation or seccomp (`label=disable`, `seccomp=unconfined`, `unmask=ALL`).

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "The option --security-opt label=disable disables SELinux separation for the container."
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "seccomp=unconfined: Turn off seccomp confinement for the container."
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "If set to ALL, it unmasks all the paths that are masked or made read-only by default."

If a build fails under the default profile, fix the mount label or the one syscall; do not drop the whole layer.

### PODMAN-08: Do not give build containers the host network (`--network=host`).

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "This gives the container full access to abstract Unix domain sockets and to TCP/UDP sockets bound to localhost."

The default rootless network (pasta) is enough to download packages.

### PODMAN-09: Do not add broad capabilities (`--cap-add=ALL`, `--cap-add=SYS_ADMIN`).

- Scope: `all`
- Level: `must`
- Check: `script` (containers.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Granting additional capabilities increases the privileges of the processes running inside the container and potentially allows it to break out of confinement."

### PODMAN-10: Drop all capabilities and block privilege gain where the build allows: `--cap-drop=all --security-opt=no-new-privileges`.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Drop these capabilities from the default podman capability set, or all to drop all capabilities."
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Disable container processes from gaining additional privileges through the execve(2) system call"

A makepkg or rpmbuild run as a normal user works with both; `dpkg-buildpackage -rfakeroot` works with `no-new-privileges`. Add back one capability by name only if a step fails, and comment why.

### PODMAN-11: Run the compile step with `--network=none` once sources and build dependencies are fetched.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "do not configure network interfaces for it, thus the container has no network connectivity."

Fetch step (network on): `makepkg --nobuild`, `dnf builddep`, `apt-get build-dep`, `cargo fetch`/`vendor`. Build step (network off): the rest. A build that needs the network at compile time is not reproducible.

## Users and files

### PODMAN-12: Build as a non-root user inside the container: `--userns=keep-id` or a `USER` in the Containerfile.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://docs.docker.com/build/building/best-practices/, "If a service can run without privileges, use USER to change to a non-root user."
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "keep-id  $UID  $UID (Map user account to same UID within container.)"

`makepkg` refuses to run as root. With `--userns=keep-id`, files written to the mounted output directory belong to you on the host, not to a subuid.

### PODMAN-13: Mount the source read-only and write only into a separate output directory.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "ro, readonly: true or false (default if unspecified: false)."

`-v "$PWD:/src:ro,Z" -v "$PWD/out:/out:Z"`; copy the tree to a scratch directory in the container when the build writes next to the sources. `--read-only` on the container root with a tmpfs for `/tmp` is a further step.

### PODMAN-14: Pass `--rm` so finished build containers do not pile up.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Automatically remove the container and any anonymous unnamed volume associated with the container when it exits."

Keep a container only while debugging a failure (`podman run` without `--rm`, then `podman logs`).

## Other architectures

### PODMAN-15: Build foreign architectures with `--platform` (or `--arch`) and qemu-user-static.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "RUN instructions are unable to succeed without the help of emulation provided by packages like qemu-user-static."

`podman build --platform linux/arm64 ...` or `podman run --platform linux/arm64 ...`. Pull images for the platform explicitly; a silently host-architecture image gives a wrong-architecture package.

### PODMAN-16: Register the qemu emulators in `binfmt_misc` with the `F` (fix binary) flag.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://www.kernel.org/doc/html/latest/admin-guide/binfmt-misc.html, "the F mode opens the binary as soon as the emulation is installed and uses the opened image to spawn the emulator"

The F flag is what makes the emulator available inside mount namespaces and chroots. The `qemu-user-static` packages ship the registration; check `/proc/sys/fs/binfmt_misc/qemu-aarch64` for `flags: F`. The registration is a one-time root step on the host; the builds stay rootless.

### PODMAN-17: Count the cost of emulation; prefer a native runner when one exists.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/building/multi-platform/, "Emulation with QEMU can be much slower than native builds, especially for compute-heavy tasks like compilation and compression or decompression."

See FAST-08 for the speed side. Emulated builds also hit more flaky tests and JIT crashes; allow longer timeouts, not skipped tests.

## Pulling and Containerfile hygiene

### PODMAN-18: Choose the pull policy on purpose: `--pull=missing` (default) for local builds, `--pull=always` for release builds and CI.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "Pull image policy. The default is missing."
- Source: https://docs.docker.com/build/building/best-practices/, "rebuild your images regularly with updated dependencies"

`missing` is fast and offline-friendly but can keep a stale image; `always` costs a registry round trip and picks up new security fixes. With a digest pin (PODMAN-03) the image is the same either way. `--pull=never` suits an air-gapped run of a pre-built builder image.

### PODMAN-19: Run `update` and `install` in one `RUN` and clean the package cache in the same layer.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.docker.com/build/building/best-practices/, "RUN apt-get update && apt-get install -y --no-install-recommends"

Debian: end with `&& rm -rf /var/lib/apt/lists/*`. Fedora: `dnf -y install ... && dnf clean all`. Arch: `pacman -Syu --noconfirm ... && pacman -Scc --noconfirm`. A separate `RUN apt-get update` layer is cached and goes stale.

### PODMAN-20: Keep secrets out of image layers: use `podman build --secret` with `RUN --mount=type=secret`.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "Pass secret information to be used in the Containerfile for building images in a safe way that will not end up stored in the final image"

Never `COPY` a token, `ARG` a password or `ENV` a key; they stay in the layer history. Package signing keys are used outside the image (SEC rules), not baked in.

### PODMAN-21: Build the package in a clean environment, not on the host.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/DeveloperWiki:Building_in_a_clean_chroot, "Building in a clean chroot prevents missing dependencies in packages"

A fresh container per build gives the same guarantee as `pbuilder`, `mock` or `extra-x86_64-build`: undeclared build dependencies show up as a failure here instead of on a user's machine.
