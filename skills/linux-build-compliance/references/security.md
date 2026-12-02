# Security and supply chain of the build

Prefix `SEC-`. Sources: https://docs.podman.io/en/latest/markdown/podman-build.1.html, https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html, https://wiki.debian.org/Hardening, https://docs.fedoraproject.org/en-US/packaging-guidelines/, https://wiki.archlinux.org/title/Arch_package_guidelines/Security, https://man.archlinux.org/man/PKGBUILD.5, https://man7.org/linux/man-pages/man8/rpmsign.8.html, https://manpages.debian.org/unstable/apt/apt-secure.8.en.html, https://slsa.dev/spec/v1.0/levels, https://github.com/ossf/scorecard/blob/main/docs/checks.md. No readable source states "never log secrets with `set -x`" for shell; SEC-20 rests on the CI platform's secret-handling page and the `set -x` advice is in its body only.

## Downloads and verification

### SEC-01: Never pipe a download into a shell (`curl ... | sh`); download, verify a checksum or signature, then run.

- Scope: `all`
- Level: `must`
- Check: `script` (security.py)
- Source: https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html, "Avoid curl bashing in RUN directives"
- Source: https://reproducible-builds.org/docs/volatile-inputs/, "ensure integrity using cryptographic checksums,"

`curl -fsSLo tool.tar.gz URL && echo "<sha256>  tool.tar.gz" | sha256sum -c - && tar -xf tool.tar.gz`.

### SEC-02: Never turn off signature or TLS verification.

- Scope: `all`
- Level: `must`
- Check: `script` (security.py)
- Source: https://dnf.readthedocs.io/en/latest/conf_ref.html, "Whether to perform GPG signature check on packages found in this repository."
- Source: https://manpages.debian.org/unstable/apt/sources.list.5.en.html, "The value yes tells APT always to consider this source as trusted, even if it doesn't pass authentication checks."
- Source: https://man.archlinux.org/man/pacman.conf.5, "If set to Never, no signature checking will take place."
- Source: https://curl.se/docs/manpage.html, "WARNING: using this option makes the transfer insecure."
- Source: https://www.gnu.org/software/wget/manual/wget.html, "Don’t check the server certificate against the available certificate authorities."

Flags to reject: `--nogpgcheck`, `gpgcheck=0`, `--allow-unauthenticated`, `[trusted=yes]`, `SigLevel = Never`, `curl -k`, `--no-check-certificate`. Import the repository key instead.

### SEC-03: Pass secrets with `podman build --secret` / `podman run --secret` or a file, never as a build argument or a command-line variable.

- Scope: `all`
- Level: `must`
- Check: `script` (security.py)
- Source: https://docs.podman.io/en/latest/markdown/podman-build.1.html, "Pass secret information to be used in the Containerfile for building images in a safe way that will not end up stored in the final image"
- Source: https://docs.docker.com/build/building/secrets/, "Build arguments and environment variables are inappropriate for passing secrets to your build, because they persist in the final image."
- Source: https://docs.podman.io/en/latest/markdown/podman-run.1.html, "Give the container access to a secret."

Not `--build-arg TOKEN=...`, `ARG TOKEN`, `ENV TOKEN=...` or `-e TOKEN=value` typed on the command line. Use `podman build --secret id=tok,src=$FILE` with `RUN --mount=type=secret,id=tok`.

## Hardening flags

### SEC-04: Debian and Ubuntu: build with `dpkg-buildflags` and `hardening=+all`, and do not strip the flags.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/Hardening, "Using dpkg-buildflags is the recommended way to set the build flags in Debian"
- Source: https://wiki.debian.org/Hardening, "Debian enables several hardening options by default (see dpkg-buildflags --dump for a list) but you can enable more by adding"

`export DEB_BUILD_MAINT_OPTIONS = hardening=+all` in `debian/rules`; add flags with `DEB_CFLAGS_MAINT_APPEND`, not by assigning `CFLAGS`.

### SEC-05: Fedora: use the flags of the system rpm configuration (`%{optflags}`, `%{build_ldflags}`) and do not override them away.

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Compilers used to build packages must honor the applicable compiler flags set in the system rpm configuration."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Overriding these flags for performance optimizations (for instance, -O3 instead of -O2) is generally discouraged."

### SEC-06: Arch: keep the `makepkg.conf` `CFLAGS` and `LDFLAGS`; use `!buildflags` only for a package that cannot build with them.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines/Security, "Arch Linux applies PIE, FORTIFY_SOURCE, stack protector, nx and relro by default."
- Source: https://man.archlinux.org/man/PKGBUILD.5, "More useful in its negative form !buildflags with select packages that have problems building with custom buildflags."

If the build tool ignores `LDFLAGS` the result has only partial RELRO; make it pass them.

### SEC-07: Fedora Rust: respect the distro's `RUSTFLAGS` (`%build_rustflags`, `%cargo_build`).

- Scope: `rpm`
- Level: `must`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Rust/, "The defaults for Rust are defined in the %build_rustflags macro from the rust-srpm-macros package."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/Rust/, "the same flags MUST be passed to them and %cargo_build."

Where a build script sets `RUSTFLAGS` itself (as in `.cargo/config.toml` `rustflags`), it replaces the distro's; append instead (`CARGO_ENCODED_RUSTFLAGS`, `--config`) or leave it unset in package builds.

### SEC-08: Check the hardening of the built binaries.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/Hardening, "To verify that the resulting binary does, in fact, have hardening features enabled, you can use"
- Source: https://wiki.archlinux.org/title/Arch_package_guidelines/Security, "Hardening protections can be reviewed by running checksec."
- Source: https://fedoraproject.org/wiki/Security_Features_Matrix, "annobin/annocheck are used to verify that the distribution was compiled with the proper flags."

Debian `hardening-check` (devscripts), Arch `checksec --file=...` (also `namcap`), Fedora `annocheck`. Run it on the files in the package, in CI.

## Upstream sources

### SEC-09: Fedora: verify the upstream signature in `%prep` with `%{gpgverify}`.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "Where the upstream project publishes OpenPGP signatures of their releases, Fedora packages SHOULD verify that signature as part of the RPM build process."
- Source: https://docs.fedoraproject.org/en-US/packaging-guidelines/, "When source file verification is done, it MUST be done first in the %prep section of the spec file"

`%{gpgverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'`. Where the project signs nothing, pin a checksum in `sources`.

### SEC-10: Debian and Ubuntu: check the upstream tarball with `debian/watch` and `debian/upstream/signing-key.asc`.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://wiki.debian.org/debian/watch, "you'd place Damien Miller's public key ascii-armored in debian/upstream/signing-key.asc"

`opts=pgpsigurlmangle=...` or `pgpmode=gittag` in `debian/watch`; `uscan` then verifies the signature.

### SEC-11: Arch: verify every source in the PKGBUILD by checksum, and by signature with `validpgpkeys` where upstream signs.

- Scope: `arch`
- Level: `must`
- Check: `review`
- Source: https://man.archlinux.org/man/PKGBUILD.5, "If this array is non-empty, makepkg will only accept signatures from the keys listed here"
- Source: https://man.archlinux.org/man/PKGBUILD.5, "Alternative integrity checks that makepkg supports; these"

`sha256sums=('...')` (not `SKIP` except for the `.sig` file), `validpgpkeys=('<full fingerprint>')`. `makepkg --verifysource` checks without building.

## Signing and publishing

### SEC-12: Sign rpm packages and the repository that serves them.

- Scope: `rpm`
- Level: `should`
- Check: `review`
- Source: https://man7.org/linux/man-pages/man8/rpmsign.8.html, "rpmsign --addsign generates and inserts a new OpenPGP signature"
- Source: https://dnf.readthedocs.io/en/latest/conf_ref.html, "Whether to perform GPG signature check on packages found in this repository."

`rpmsign --addsign *.rpm`; sign the metadata as well (`repo_gpgcheck=1` on the client). Keep the key off the build container; sign in a separate step.

### SEC-13: Sign .deb releases through a signed apt repository (`InRelease`), or with `debsigs`.

- Scope: `deb`
- Level: `should`
- Check: `review`
- Source: https://manpages.debian.org/unstable/apt/apt-secure.8.en.html, "Sign it. You can do this by running gpg --clearsign -o InRelease Release"
- Source: https://manpages.debian.org/unstable/debsigs/debsigs.1.en.html, "debsigs - process signatures in .deb packages"

Publish the key fingerprint and have users reference the key with `signed-by=` in the source entry, not a global keyring.

### SEC-14: Arch: sign packages and the repository database.

- Scope: `arch`
- Level: `should`
- Check: `review`
- Source: https://man.archlinux.org/man/makepkg.8, "Sign the resulting package with gpg, overriding the"
- Source: https://man.archlinux.org/man/repo-add.8, "Generate a PGP signature file using GnuPG."

`makepkg --sign` (or `GPGKEY` in `makepkg.conf`), `repo-add --sign`.

### SEC-15: Publish `SHA256SUMS` for the release artifacts and sign it.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://github.com/ossf/scorecard/blob/main/docs/checks.md, "This check tries to determine if the project cryptographically signs release"
- Source: https://reproducible-builds.org/docs/checksums/, "The other benefit of having identical bytes is that it makes it possible to use cryptographic checksums."

`sha256sum *.deb *.rpm *.pkg.tar.zst > SHA256SUMS && gpg --detach-sign --armor SHA256SUMS` (or `minisign`, `cosign sign-blob`).

### SEC-16: Ship an SBOM and build provenance with each release.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://slsa.dev/spec/v1.0/levels, "Provenance exists describing how the artifact was built, including the build platform, build process, and top-level inputs."
- Source: https://slsa.dev/spec/v1.0/about, "SLSA can be thought of as all the food safety handling guidelines that make an ingredient list credible."

SLSA build L1 is provenance, L2 is signed provenance from a hosted build. An SBOM (SPDX or CycloneDX, from `cargo cyclonedx`, `syft`, or `podman build --sbom`) lists the contents.

## Pipeline

### SEC-17: Give CI tokens the least access the job needs.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication, "As a good security practice, you should grant the GITHUB_TOKEN the least required access."
- Source: https://github.com/ossf/scorecard/blob/main/docs/checks.md, "principle of least privilege"

Read-only at the top of the workflow, write permissions per job; no long-lived publish token on pull-request builds. The same on Forgejo and GitLab.

### SEC-18: Audit dependencies for known vulnerabilities in CI (`cargo deny`, `cargo audit`).

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://github.com/EmbarkStudios/cargo-deny, "The advisories check is used to detect issues for crates by looking in an advisory database."
- Source: https://rustsec.org/, "Audit Cargo.lock files for crates with security vulnerabilities."

`cargo deny check advisories licenses bans sources` or `cargo audit`. For Node, `npm audit`.

### SEC-19: Pin the tools and actions the build downloads by hash.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://github.com/ossf/scorecard/blob/main/docs/checks.md, "They can help mitigate compromised dependencies from undermining the"

Container images by digest (REPRO-08), CI actions by commit SHA, downloaded binaries by `sha256`.

### SEC-20: Keep secrets out of logs: mask them and do not run `set -x` where a token is in scope.

- Scope: `all`
- Level: `should`
- Check: `review`
- Source: https://docs.github.com/en/actions/reference/security/secure-use, "Mask all sensitive information that is not a GitHub secret by using ::add-mask::VALUE."
- Source: https://docs.github.com/en/actions/reference/security/secure-use, "If an unredacted secret is sent to a workflow run log, you should delete the log and rotate the secret."

`set -x` prints every expanded command, token included; wrap it in `set +x` around the call or do not use it in release scripts.
