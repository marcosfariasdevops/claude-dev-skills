# Distribution targets

Prefix `DISTRO-`. Which distributions, releases and architectures a project builds native packages for, and from which images. Sources: Fedora Docs (release life cycle, EOL releases, Packaging Guidelines), debian.org releases and the Debian wiki (LTS, sbuild), ubuntu.com release cycle, the Docker Official Images pages (fedora, debian, ubuntu, archlinux), the ArchWiki, archlinuxarm.org and the Mock documentation. Not covered: openSUSE (no readable primary source for its lifetime or images could be fetched, so no rule is made for it; if a project targets it, check Leap's support dates and use the images from registry.opensuse.org).

## Fedora

### DISTRO-01: Build for every Fedora release that still receives updates (at least the current stable one).

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/releases/lifecycle/, "provides updated packages (maintenance) to these releases for approximately 13 months."

Users skip a release, so two Fedora releases are in use at any time: N and N-1 (N-2 is dropped four weeks after N ships). Rawhide may be built as a non-gating job to see breakage early.

### DISTRO-02: Drop a Fedora release from the build matrix when it reaches end of life.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/releases/, "The N-2 release reaches End of Life four weeks after Fedora Linux N is released."
- Source: https://docs.fedoraproject.org/en-US/releases/eol/, "They are no longer maintained and do not receive any updates."

### DISTRO-03: Take the Fedora build image from the Fedora registry or Docker Hub official images, with an explicit release tag.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://hub.docker.com/_/fedora, "The fedora:latest tag will always point to the latest stable release."

`registry.fedoraproject.org/fedora:<N>` or `docker.io/library/fedora:<N>`; never `latest`, which moves under the build and hides which release the package was built for. Fedora's rolling development tree is `fedora:rawhide`.

### DISTRO-04: Build for x86_64 and aarch64 on Fedora, the primary architectures.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Fedora packagers should make every effort to support all primary architectures."

Other architectures (riscv64, ppc64le, s390x) are alternative architectures in Fedora; the `fedora` image on Docker Hub lists amd64, arm64v8, ppc64le and s390x. Build them only where the project has users on them, and list a real `ExcludeArch` with a bug reference for any architecture left out.

## Debian

### DISTRO-05: Build for Debian stable, and for oldstable while it is still supported.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://www.debian.org/releases/, "The Debian release life cycle encompasses five years: the first three years of full support followed by two years of Long Term Support (LTS)."

Debian releases a new stable about every two years, so two releases (stable, oldstable) are in support at a time. Testing and unstable are not release targets: "Only stable is recommended for production use" (https://wiki.debian.org/DebianReleases). A non-gating build on testing shows breakage early.

### DISTRO-06: Drop a Debian release from the build matrix when its LTS ends.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://wiki.debian.org/LTS, "Debian Long Term Support (LTS) is a project to extend the lifetime of all Debian stable releases to (at least) 5 years."

The dates are in the release table on https://www.debian.org/releases/ (End of LTS column). Extended LTS (ELTS) is third-party paid support and does not keep a release in the matrix.

### DISTRO-07: Take the Debian build image from Docker Hub official images, with the release codename as the tag.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://hub.docker.com/_/debian, "Debian is an operating system which is composed primarily of free and open-source software"

`docker.io/library/debian:trixie`, `debian:bookworm`; not `stable`, `latest` or `testing`, which change meaning when a new release ships. Use the full image, not `-slim`, only if the build needs what `-slim` lacks; `-slim` is fine for the install test.

## Ubuntu

### DISTRO-08: Build for every Ubuntu LTS that is in standard security maintenance.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://ubuntu.com/about/release-cycle, "LTS are released every two years and receive 5 years of standard security maintenance."

At any time that is two or three LTS releases. Ubuntu Pro (ESM) extends a release's life with a paid or personal subscription; it does not keep a release in the matrix.

### DISTRO-09: Build for the latest Ubuntu interim release only if users run it, and drop it when its nine months end.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://ubuntu.com/about/release-cycle, "but with only 9 months of updates."

Interim releases appear every six months and are used by people who want the newest toolchains; they are the first place a new library version breaks a package.

### DISTRO-10: Take the Ubuntu build image from Docker Hub official images with a version tag, not `latest`, `rolling` or `devel`.

- Scope: `deb`
- Level: `must`
- Check: `review`
- Source: https://hub.docker.com/_/ubuntu, "The ubuntu:rolling tag points to the latest release (regardless of LTS status)."

`docker.io/library/ubuntu:24.04`, `ubuntu:26.04`. `latest` is the latest LTS and `rolling` the latest release: both move.

## Arch Linux

### DISTRO-11: Build Arch packages against the current repositories, in an image refreshed before every build.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://hub.docker.com/_/archlinux, "Given the rolling-release nature of Arch Linux, images are tagged with the included meta package and the timestamp"
- Source: https://wiki.archlinux.org/title/System_maintenance, "never run pacman -Sy; instead, always use pacman -Syu."

Arch has no releases to keep: a package is built against whatever is current, and a stale image or a stale cached layer links against libraries that are already gone from the repositories. Pull `docker.io/library/archlinux:base-devel` fresh (the image is regenerated weekly) and run `pacman -Syu` first; never `-Sy` alone, which is a partial upgrade.

### DISTRO-12: Build the Arch package in a clean container or chroot, not on the host.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/DeveloperWiki:Building_in_a_clean_chroot, "Building in a clean chroot prevents missing dependencies in packages, whether due to unwanted linking or packages missing in the depends array in a PKGBUILD file."

`pkgctl build` (devtools) does this in a chroot; in a rootless container, start from `archlinux:base-devel` and run `makepkg` as a non-root user.

### DISTRO-13: Treat Arch Linux ARM as a separate distribution, and build for aarch64 only from its own repositories.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://hub.docker.com/_/archlinux, "Currently, we have official packages optimized for the x86-64 architecture."
- Source: https://archlinuxarm.org/about, "A custom package build infrastructure brings new upstream Arch package releases to the four supported ARM architectures within hours of their release to x86 systems."

The official `archlinux` image is amd64 only. Arch Linux ARM is a port run by another project, with its own repositories, mirrors and (lagging) update timing; do not describe its packages as official Arch packages, and build them in an Arch Linux ARM root filesystem, not in the x86_64 image.

## Building per release and architecture

### DISTRO-14: Build in a container of the target release itself, so the package links against that release's libraries.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://rpm-software-management.github.io/mock/, "It can build packages for different architectures and different Fedora, RHEL, and Mageia versions than the build host have."
- Source: https://wiki.debian.org/sbuild, "packages are built and tested in a clean and ephemeral chroot"

The host's distribution is irrelevant: a package built on Fedora 45 and installed on Fedora 43 can need a newer glibc or Qt than exists there. One container image per target (`fedora:43`, `debian:bookworm`, `ubuntu:24.04`), the same locally and in CI.

### DISTRO-15: Build rpm packages in a clean build root (mock, or a fresh Fedora container) with no network access during the build.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Packages in the Fedora buildsystem are built in a mock chroot with no access to the internet."

### DISTRO-16: Build deb packages in a clean, throwaway chroot or container (sbuild with mmdebstrap, or a fresh container), not in a long-lived one.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/sbuild, "ensuring builds and tests happen in a clean environment."

### DISTRO-17: Run one build per distribution release and architecture, and name each artifact with both.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/DeveloperWiki:Building_in_a_clean_chroot, "Consult the table below for information on which script to use when building for a specific repository and architecture."

The matrix is releases x architectures: one job, one container and one output directory for each cell (`fedora-43-x86_64`, `debian-bookworm-arm64`). Never reuse a build tree, cache or built artifact across cells; a package that built for one release is not proof it builds for the next. Architectures are built natively or under emulation of the target, not cross-compiled, so the dependency set matches what users get.

### DISTRO-18: Build for riscv64 only where the distribution publishes it, and from that distribution's own image.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://ubuntu.com/about/release-cycle, "amd64, armhf, arm64, s390x, riscv64, ppc64el-p9"

Debian (`debian`) and Ubuntu (`ubuntu`) official images list riscv64 as an architecture; the Fedora and Arch Linux official images do not, and the Debian LTS team supports a smaller set (i386, amd64, armhf, arm64, ppc64el for bookworm, https://wiki.debian.org/LTS). A missing target is a documented exclusion, not a silent one.

### DISTRO-19: Use only the distribution's official images, from its own registry or Docker Hub official images.

- Scope: `all`
- Level: `must`
- Check: `review`
- Source: https://hub.docker.com/_/ubuntu, "This image is built from official rootfs tarballs provided by Canonical"
- Source: https://hub.docker.com/_/fedora, "This image serves as the official Fedora image for the Fedora Distribution"

`registry.fedoraproject.org/fedora`, `docker.io/library/debian`, `docker.io/library/ubuntu`, `docker.io/library/archlinux`. Not third-party "build" images: the package must be built against what the distribution ships. Pinning by digest is covered with the supply-chain rules.
