---
name: linux-build-compliance
description: Compliance for building native Linux packages (.deb for Debian and Ubuntu, .rpm for Fedora, Arch packages) in containers. Covers which distros, releases and architectures to target and from which images, rootless and confined Podman (fully qualified images pinned by digest, no privileged containers or sockets, SELinux labels, non-root builds), the fastest way to build (builder images, caches, native runners over qemu, parallel jobs), reproducible builds (SOURCE_DATE_EPOCH, locked and offline dependencies, deterministic archives, build twice and compare), security and supply chain (hardening flags, verified sources, signatures, checksums, no secrets in images or arguments), each format's policy (lintian, rpmlint, namcap, versions, dependencies, FHS paths, licences) and testing the packages in a clean container. Use when writing or reviewing packaging scripts, Containerfiles, spec files, PKGBUILDs, debian/ directories or release workflows, setting up native package builds for a project, or when asked whether a Linux build is secure, fast or reproducible. Not for Flatpak (flatpak-compliance covers it).
---

# linux-build-compliance

A catalogue of numbered rules (`PODMAN-04`, `REPRO-06`), each with its scope (the package format: `deb`, `rpm`, `arch` or `all`), level (`must` / `should`), check (`script` or `review`) and a quoted source. Scripts check the `script` rules in shell scripts, Containerfiles, CI workflows, spec files, PKGBUILDs and `debian/`; you judge the `review` rules. Flatpak is out of scope: use `flatpak-compliance`.

All paths below are relative to this skill's directory.

## The build this catalogue describes

When you set up a build from scratch, aim for this shape. Each step names the rules behind it.

1. **Targets** (`references/targets.md`): one build per supported distro release and architecture, in a container of that release, from its official image: Fedora (the supported releases), Debian stable, Ubuntu LTS, Arch. Drop a release at its end of life.
2. **A builder image per target** (`FAST-03`, `PODMAN-02`, `PODMAN-03`): `FROM` a fully qualified base pinned by digest, with the build dependencies installed in one layer (`--no-install-recommends`, `install_weak_deps=False`). Rebuild it only when the dependency list or the base digest changes.
3. **Rootless, confined run** (`PODMAN-01`, `PODMAN-04` to `PODMAN-14`): `podman run --rm` as your user, source mounted read-only with `:z`, an output directory, named cache volumes per target and architecture, a non-root user inside (`--userns=keep-id` or `USER`), no `--privileged`, no socket, no host network, `--network=none` once dependencies are fetched.
4. **Reproducible inputs and outputs** (`references/reproducible.md`): `SOURCE_DATE_EPOCH` from the last commit, `--locked`/`npm ci`, a pinned toolchain, remapped paths, fixed locale, timezone and umask, deterministic archives.
5. **The format's own tools and policy** (`references/deb.md`, `rpm.md`, `arch.md`): a version that sorts right (`~` for pre-releases on deb and rpm), every runtime dependency declared, FHS paths, licence, the distro's hardening flags (`references/security.md`).
6. **Lint, then try** (`DEB-01`, `RPM-01`, `ARCH-01`, `references/testing.md`): run the format's linter, then install the package with apt, dnf or pacman into a fresh container of the same release and architecture and run the program: an undeclared dependency fails there, not on a user's machine.
7. **Release** (`references/security.md`, `references/reproducible.md`): publish checksums and signatures; build twice and compare (`diffoscope`) before you call it reproducible.
8. **Same scripts locally and in CI**, so a passing local build means a passing CI build. Run native architectures on native runners; qemu emulation is many times slower, so keep it off the fast path (`FAST-08`, `PODMAN-17`).

## Steps

1. **Pick the scope.** Writing or changing a build: the changed files (`--changed`). An audit of a project: the whole tree. Done when you know the project root and which of the two it is.

2. **Run the scripts.**

   ```sh
   python3 scripts/check.py <project-root> [--changed [BASE]] [--only PREFIX,...] [--must]
   ```

   Findings come grouped by rule, `must` first, each with its file and line relative to `<project-root>`; a rule about the whole project (no linter run, no `SOURCE_DATE_EPOCH`) prints `(project)` instead of a file. `--changed` leaves the `(project)` findings out. Done when the command has run and you have its output (exit 1 means findings, 0 means clean).

3. **Read the rules the build touches.**

   | The build touches | Read |
   |---|---|
   | which distros, releases and architectures; base images; end of life | `references/targets.md` |
   | `podman run`/`build`, Containerfiles, mounts, users, networks, foreign architectures | `references/containers.md` |
   | build time: builder images, caches, parallel jobs, emulation, disk | `references/speed.md` |
   | timestamps, lockfiles, toolchains, archives, paths, comparing two builds | `references/reproducible.md` |
   | downloads, signatures, checksums, hardening flags, secrets, tokens, SBOM | `references/security.md` |
   | a `.deb`: `debian/`, `dpkg-deb`, `dpkg-buildpackage`, lintian | `references/deb.md` |
   | an `.rpm`: a spec, `rpmbuild`, rpmlint | `references/rpm.md` |
   | an Arch package: a PKGBUILD, `makepkg`, namcap | `references/arch.md` |
   | installing and running the built package, upgrades, removal | `references/testing.md` |

   Done when every row that applies has been read.

4. **Judge every `review` rule** in the files you read against the build in scope, honouring each rule's scope (a `deb` rule does not apply to a project that ships only RPMs). Done when every applicable rule has a verdict: compliant, partial or non-compliant.

5. **Fix or report.** When writing a build, fix every `must` finding and every `should` finding you cannot justify, then re-run step 2 until it is clean or each remaining finding has a stated reason (a `why:` comment on the line, which the scripts honour). When reviewing, report.

## Report

One line per finding, `must` before `should`:

```
non-compliant PODMAN-04 [must]   .forgejo/workflows/release.yml:205: the build job runs --privileged (references/containers.md)
partial       REPRO-07  [should] scripts/package/build.sh:12: toolchain pinned for Debian but not for Arch
```

End with the count per verdict, and what you could not judge from the source (whether two builds really match, whether the package installs and runs) as things to run: a second build with `diffoscope`, and the install-and-run test.

## What the scripts check

The scripts decide only what source text decides; every other rule is `review` and is yours to judge in step 4. Scripted rules per reference file (`python3 scripts/check.py --coverage` prints this table; a test keeps it in step with the catalogue):

| File | Scripted | Rules |
|---|---|---|
| `references/arch.md` | 5 of 19 | ARCH-01, ARCH-02, ARCH-03, ARCH-04, ARCH-05 |
| `references/containers.md` | 9 of 21 | PODMAN-01, PODMAN-02, PODMAN-03, PODMAN-04, PODMAN-05, PODMAN-06, PODMAN-07, PODMAN-08, PODMAN-09 |
| `references/deb.md` | 3 of 19 | DEB-01, DEB-02, DEB-03 |
| `references/reproducible.md` | 6 of 20 | REPRO-01, REPRO-02, REPRO-03, REPRO-04, REPRO-05, REPRO-06 |
| `references/rpm.md` | 4 of 23 | RPM-01, RPM-02, RPM-03, RPM-04 |
| `references/security.md` | 3 of 20 | SEC-01, SEC-02, SEC-03 |
| `references/speed.md` | 2 of 17 | FAST-01, FAST-02 |
| `references/targets.md` | 0 of 19 | - |
| `references/testing.md` | 0 of 17 | - |

A clean run therefore says nothing about the other rules. The scripts read shell scripts (`*.sh`, shebang files, Makefiles, justfiles), Containerfiles and Dockerfiles (their `FROM`, `ARG`, `ENV` and `RUN`), CI workflows (`.forgejo/`, `.gitea/`, `.github/` and `.gitlab-ci.yml`: `image:`, `options:` and the commands), spec files, PKGBUILDs and `debian/`. They skip `tests/`, `vendor/`, `third_party/`, `node_modules/`, `target/`, `build/` and `dist/`. An image or path given by a variable cannot be judged and passes. A line with a `why:` comment on it, or in the comment lines directly above, is a documented exception and passes.

## Script findings that are wrong

The scripts read text, not a shell, so they can be wrong (an option they do not know takes a value, a command assembled in a variable, a `date` that only prints a log line). A finding the rule does not actually cover is a false positive. Say why in the report, and fix the script (`scripts/`, with a test in `tests/`) when the same pattern recurs. Tests: `python3 -m unittest discover -s tests -t tests`.

## Keeping the catalogue current

Rules follow `references/FORMAT.md`. `python3 scripts/lbpage.py <URL>` prints the text a quote is checked against; `python3 scripts/quotes.py [--cache DIR]` checks every quote against its page. Run it after editing a reference and now and then: distro release and end-of-life dates change every few months, so re-read `references/targets.md` against its sources when a release comes out. A new rule takes the next free number in its file. Scripts and reports refer to rules by ID, so an existing rule keeps its number for good.
