# Arch Linux packages (PKGBUILD)

Prefix `ARCH-`. Package-format policy for Arch packages built with makepkg: lint, checksums, version scheme, dependencies, file layout, licence. Sources: the PKGBUILD, makepkg, namcap, pacman and vercmp manual pages and the ArchWiki (Arch package guidelines, PKGBUILD, System maintenance, DeveloperWiki).

## Lint and build rules

### ARCH-01: Run `namcap` on the PKGBUILD and on the built package.

- Scope: `arch`
- Level: `must`
- Check: `script` (project.py)
- Source: https://wiki.archlinux.org/title/Namcap, "Namcap is an Arch Linux tool to check binary packages and source PKGBUILDs for common packaging mistakes."

`namcap PKGBUILD` and `namcap <pkg>.pkg.tar.zst`. It flags missing and redundant dependencies, bad permissions and wrong licence handling; fix findings instead of ignoring them.

### ARCH-02: Never run `pacman -Sy` without `-u` (partial upgrades are unsupported): use `pacman -Syu`.

- Scope: `arch`
- Level: `must`
- Check: `script` (speed.py)
- Source: https://wiki.archlinux.org/title/System_maintenance, "never run pacman -Sy; instead, always use pacman -Syu."

In a container: `pacman -Syu --noconfirm --needed <packages>` (also in the `RUN` line that installs the build dependencies, and never a bare `pacman -Sy` followed by `pacman -S`).

### ARCH-03: Keep `pkgver` free of hyphens (and colons, slashes, whitespace).

- Scope: `arch`
- Level: `must`
- Check: `script` (formats.py)
- Source: https://man.archlinux.org/man/PKGBUILD.5, "The variable is not allowed to contain colons, forward slashes, hyphens or whitespace."

Replace an upstream hyphen with an underscore for a plain version (`1.2.0-2` becomes `1.2.0_2`). For a pre-release do not turn the hyphen into a separator: `_` and `.` both separate segments, so `1.2.0_beta.1` would sort after `1.2.0` (see ARCH-08).

### ARCH-04: Never run makepkg as root nor patch it to allow root: build as an unprivileged user.

- Scope: `arch`
- Level: `must`
- Check: `script` (formats.py)
- Source: https://wiki.archlinux.org/title/Makepkg, "Running makepkg itself as root is disallowed."
- Source: https://wiki.archlinux.org/title/Makepkg, "building as root is generally considered unsafe."

In a rootless container create a build user (`useradd -m builder`) and run `runuser -u builder -- makepkg ...`; do not edit makepkg to remove the root check.

### ARCH-05: Give every non-VCS source a real checksum, not `SKIP`.

- Scope: `arch`
- Level: `should`
- Check: `script` (formats.py)
- Source: https://man.archlinux.org/man/PKGBUILD.5, "If SKIP is put in the array in place of a normal hash, the integrity check for that source file will be skipped."

`makepkg -g >> PKGBUILD` generates the sums; prefer `b2sums` or `sha512sums`. `SKIP` is acceptable only for VCS sources (`git+https://...#tag=...`), which are pinned by commit or signed tag instead.

### ARCH-06: Build in a clean chroot (devtools `pkgctl build`, `makechrootpkg`) or an equivalent clean container, not on a developer's own system.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/DeveloperWiki:Building_in_a_clean_chroot, "Building in a clean chroot prevents missing dependencies in packages"

Trade-off: a plain `makepkg -s` in an `archlinux` container is also clean as long as the image holds only `base-devel`; a pre-populated image hides missing `makedepends`.

### ARCH-07: Build with `makepkg` and a PKGBUILD, not a hand-written tarball with a forged `.PKGINFO`.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://man.archlinux.org/man/makepkg.8, "install the package into a temporary root, make customizations, generate meta-info, and package the whole thing up for pacman to use."

makepkg fills `.PKGINFO`, `.MTREE` and the size and applies `options` (strip, docs, debug); a hand-rolled archive loses all of that. For a prebuilt binary, a PKGBUILD whose `package()` copies the staged tree to `$pkgdir` still gives the same result.

## Version scheme

### ARCH-08: Order pre-releases with `vercmp` before choosing the `pkgver` spelling; write them without a dot before the letters (`1.2.0beta1`, `1.2.0rc1`).

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://man.archlinux.org/man/vercmp.8, "1.0a < 1.0b < 1.0beta < 1.0p < 1.0pre < 1.0rc < 1.0 < 1.0.a < 1.0.1"

Unlike dpkg and rpm there is no tilde: a letter directly after the digits sorts before the release, but `1.0.a` sorts after `1.0`. So `1.2.0beta1` < `1.2.0rc1` < `1.2.0`, while `1.2.0.beta1` > `1.2.0`. Check with `vercmp 1.2.0rc1 1.2.0` (negative output).

### ARCH-09: Reset `pkgrel` to 1 for every new upstream version and bump it by 1 for packaging-only changes.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/PKGBUILD, "When a new version of the software is released, this value must be reset to 1."

### ARCH-10: Use `epoch` only when the version scheme breaks ordering, and never to order pre-releases.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/PKGBUILD, "Warning epoch should only be used when absolutely required to do so."

An epoch outranks everything: `vercmp 2:1.0-1 1:3.6-1` is positive. It can never be removed again.

## Dependencies

### ARCH-11: List every runtime dependency in `depends` and check the list with `namcap` and `ldd`/`readelf`.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines, "Dependencies are the most common packaging error."
- Source: https://wiki.archlinux.org/title/PKGBUILD, "An array of packages that must be installed for the software to build and run."

Unlike deb and rpm nothing is added automatically (`depends=('libfoo.so=2-64')` pins a soname). Runtime-only needs that linking does not reveal (QML modules such as `kirigami`, `qt6-declarative`, helper tools, polkit) must be declared by hand.

### ARCH-12: Put build-only tools in `makedepends` and test-only tools in `checkdepends`, not in `depends`; put optional features in `optdepends`.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/PKGBUILD, "An array of packages that are only required to build the package."
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines, "should not be included in the depends array"

`base-devel` is assumed installed, so do not list its members in `makedepends`.

## Files and layout

### ARCH-13: Install into `$pkgdir` from `package()`, never into the live system or `$srcdir`.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://man.archlinux.org/man/PKGBUILD.5, "This directory will become the root directory of your built package."

`make DESTDIR="$pkgdir/" install`, or `install -Dm755 target/release/app "$pkgdir/usr/bin/app"`. Use `/usr/bin`, `/usr/share/applications`, `/usr/share/metainfo`, `/usr/share/icons/hicolor`.

### ARCH-14: Install nothing under `/usr/local`.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines, "Packages should never be installed to /usr/local/."

Configure with `--prefix=/usr`; helpers go in `/usr/lib/$pkgname/`, not `/usr/libexec`.

### ARCH-15: Set `arch=('x86_64')` (add `aarch64` where built) for compiled packages and `arch=('any')` for architecture-independent ones.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines, "The arch array should contain 'x86_64' if the compiled package is architecture-specific."

### ARCH-16: Run the test suite in `check()` and list its tools in `checkdepends`.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://man.archlinux.org/man/PKGBUILD.5, "This function is run between the build() and package() functions."

`--nocheck` skips it, so do not use that flag in the release build.

### ARCH-17: Change `options=()` only for a stated reason, keeping the makepkg defaults (`strip`, `debug` handling, `!lto` where upstream breaks).

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/PKGBUILD, "This array allows overriding some of the default behavior of makepkg, defined in /etc/makepkg.conf."

Comment each override (`options=('!lto') # fails with LTO, see issue`).

## Metadata

### ARCH-18: Set `license=()` to SPDX identifiers.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines, "The licenses in this field must be in the SPDX license format."

`license=('GPL-3.0-or-later')`. A missing `license` makes makepkg warn.

### ARCH-19: Install the licence file into `/usr/share/licenses/$pkgname/` for every licence that the `licenses` package does not provide (MIT, BSD, custom).

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://wiki.archlinux.org/title/PKGBUILD, "each instance requires a separate license file"

`install -Dm644 LICENSE -t "$pkgdir/usr/share/licenses/$pkgname/"` in `package()`. Common licences such as `GPL-3.0-or-later` are already in `/usr/share/licenses/spdx/`.
