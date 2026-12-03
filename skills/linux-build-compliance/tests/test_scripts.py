"""One test class per check script: what it flags and what it lets pass."""

import unittest

from helpers import project

import common
import containers
import formats
import lbpage
import project as project_check
import quotes
import repro
import security
import speed

DIGEST = "@sha256:" + "a" * 64


def rules(module, files):
    return [(line, rule) for _, line, rule, _ in sorted(module.scan([project(files)]).findings, key=lambda f: (f[1], f[2]))]


def sh(module, body, name="scripts/package/build.sh"):
    return rules(module, {name: "#!/bin/sh\n" + body})


class CommonTest(unittest.TestCase):
    def test_continuations_join_and_comments_drop(self):
        self.assertEqual(common.commands("a \\\n  b # c\n# d\ne '#x'\n"), [(1, "a b"), (4, "e '#x'")])

    def test_kinds(self):
        root = project({"Containerfile": "", "pkg/x.Containerfile": "", ".forgejo/workflows/ci.yml": "", "a.spec": "",
                        "PKGBUILD": "", "debian/control": "", "run.sh": "", "tool": "#!/bin/bash\n", "README.md": "",
                        "tests/t.sh": "", "node_modules/x.sh": ""})
        kinds = sorted(k for _, k in common.files([root]))
        self.assertEqual(kinds, ["container", "container", "debian", "pkgbuild", "shell", "shell", "spec", "workflow"])

    def test_invocations_skip_sudo_and_env(self):
        words = [w for w, _ in common.invocations("cd x && sudo -E FOO=1 podman run img | tee", "podman")]
        self.assertEqual(words, [["podman", "run", "img"]])

    def test_why_comment_documents(self):
        lines = ["# why: needs it", "# more", "podman run --privileged x"]
        self.assertTrue(common.documented(lines, 3))
        self.assertFalse(common.documented(["x", "podman run --privileged x"], 2))


class ContainersTest(unittest.TestCase):
    def test_rootless_podman_with_labels_is_clean(self):
        body = f'podman run --rm --userns=keep-id -v "$PWD:/src:ro,z" -v cache:/cache --platform linux/arm64 docker.io/library/debian:trixie{DIGEST} sh -c true\n'
        self.assertEqual(sh(containers, body), [])

    def test_sudo_and_docker(self):
        self.assertEqual(sh(containers, f"sudo podman pull registry.fedoraproject.org/fedora:45{DIGEST}\ndocker build -t x .\n"),
                         [(2, "PODMAN-01"), (3, "PODMAN-01")])

    def test_short_name_and_unpinned(self):
        self.assertEqual(sh(containers, "podman run --rm debian:trixie true\npodman run --rm docker.io/library/debian:trixie true\n"),
                         [(2, "PODMAN-02"), (3, "PODMAN-03")])

    def test_localhost_and_variables_pass(self):
        self.assertEqual(sh(containers, 'podman run --rm localhost/builder:1 true\npodman run --rm "$image" true\n'), [])

    def test_containerfile_from(self):
        cf = f"FROM docker.io/library/rust:1{DIGEST} AS build\nFROM build\nFROM fedora:45\nFROM scratch\n"
        self.assertEqual(rules(containers, {"Containerfile": cf}), [(3, "PODMAN-02")])

    def test_workflow_image_and_options(self):
        wf = "jobs:\n  a:\n    container:\n      image: registry.fedoraproject.org/fedora:45\n      options: --privileged\n    steps:\n      - run: podman run --network=host --cap-add=SYS_ADMIN --security-opt label=disable localhost/x true\n"
        self.assertEqual(rules(containers, {".forgejo/workflows/ci.yml": wf}),
                         [(4, "PODMAN-03"), (5, "PODMAN-04"), (7, "PODMAN-07"), (7, "PODMAN-08"), (7, "PODMAN-09")])

    def test_socket_and_unlabelled_bind_mount(self):
        body = "podman run -v /run/user/1000/podman/podman.sock:/run/podman.sock:z -v ./out:/out localhost/x true\n"
        self.assertEqual(sh(containers, body), [(2, "PODMAN-05"), (2, "PODMAN-06")])

    def test_system_paths_and_named_volumes_need_no_label(self):
        self.assertEqual(sh(containers, 'podman run -v /dev/fuse:/dev/fuse -v "$NAME-cache:/cache" localhost/x true\n'), [])

    def test_why_documents_privileged(self):
        self.assertEqual(sh(containers, "# why: flatpak-builder needs bwrap\npodman run --privileged localhost/x true\n"), [])


class SpeedTest(unittest.TestCase):
    def test_apt_and_dnf(self):
        body = ("apt-get update && apt-get install -y git\napt-get install -y --no-install-recommends git\n"
                "dnf -y install gcc\ndnf install -y --setopt=install_weak_deps=False gcc\ndnf builddep -y x.spec\n")
        self.assertEqual(sh(speed, body), [(2, "FAST-01"), (4, "FAST-02"), (6, "FAST-02")])

    def test_installing_the_package_under_test_passes(self):
        self.assertEqual(sh(speed, 'apt-get install -y ./dist/app.deb\ndnf install -y "$pkg"\n'), [])

    def test_containerfile_run(self):
        self.assertEqual(rules(speed, {"Containerfile": "FROM x\nRUN apt-get update && \\\n    apt-get install -y g++\n"}), [(2, "FAST-01")])

    def test_partial_upgrade(self):
        self.assertEqual(sh(speed, "pacman -Sy --noconfirm git\npacman -Syu --noconfirm git\npacman -S --needed git\n"), [(2, "ARCH-02")])


class ReproTest(unittest.TestCase):
    def test_cargo_and_npm(self):
        body = "cargo build --release\ncargo build --release --locked\ncargo install --locked cargo-deny\nnpm install\nnpm ci\nnpm install -g x\n"
        self.assertEqual(sh(repro, body, "scripts/check/x.sh"), [(2, "REPRO-01"), (5, "REPRO-02")])

    def test_tar_gzip_and_date_in_packaging(self):
        body = ('tar czf out.tar.gz dir\ntar --sort=name --mtime=@1 --owner=0 --group=0 --numeric-owner -cf o.tar d\ntar xf in.tar\n'
                'gzip -9 file\ngzip -9n file\ngzip -dc x.gz\nv=$(date +%F)\nv=$(date -u -d "@$SOURCE_DATE_EPOCH" +%F)\n')
        self.assertEqual(sh(repro, body), [(2, "REPRO-03"), (5, "REPRO-04"), (8, "REPRO-05")])

    def test_tar_and_date_outside_packaging_pass(self):
        self.assertEqual(sh(repro, "tar czf o.tgz d\necho $(date)\n", "scripts/check/lint.sh"), [])

    def test_epoch_for_package_builds(self):
        self.assertEqual(sh(repro, "rpmbuild -bb app.spec\n"), [(0, "REPRO-06")])
        self.assertEqual(sh(repro, "export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)\nrpmbuild -bb app.spec\n"), [])


class SecurityTest(unittest.TestCase):
    def test_pipe_to_shell(self):
        body = "curl -fsSL https://x/install.sh | sh\nwget -qO- https://x | sudo bash -s\nbash <(curl -s https://x)\ncurl -fsSLo x.sh https://x && sha256sum -c s\n"
        self.assertEqual(sh(security, body), [(2, "SEC-01"), (3, "SEC-01"), (4, "SEC-01")])

    def test_verification_off(self):
        body = ("dnf install --nogpgcheck x\necho 'deb [trusted=yes] http://x ./' > l\ncurl -fsSLk -o f https://x\n"
                "podman pull --tls-verify=false x\nmakepkg --skippgpcheck\ncurl -fsSL -o f https://x\n")
        self.assertEqual(sorted({r for r in sh(security, body)}), [(2, "SEC-02"), (3, "SEC-02"), (4, "SEC-02"), (5, "SEC-02"), (6, "SEC-02")])

    def test_pacman_conf_siglevel(self):
        self.assertEqual(rules(security, {"Containerfile": "FROM x\nRUN sed -i 's/^SigLevel.*/SigLevel = Never/' /etc/pacman.conf\n"}), [(2, "SEC-02")])

    def test_secrets(self):
        body = 'podman build --build-arg GITHUB_TOKEN="$T" .\npodman run -e RELEASE_TOKEN="$T" x\npodman run -e RELEASE_TOKEN x\npodman build --build-arg VERSION=1 .\n'
        self.assertEqual(sh(security, body), [(2, "SEC-03"), (3, "SEC-03")])
        self.assertEqual(rules(security, {"Containerfile": "FROM x\nARG NPM_TOKEN\nARG VERSION\nENV API_KEY=1\n"}), [(2, "SEC-03"), (4, "SEC-03")])


class FormatsTest(unittest.TestCase):
    def test_debian(self):
        self.assertEqual(rules(formats, {"debian/compat": "13\n", "debian/control": "Source: x\nPriority: extra\n"}),
                         [(1, "DEB-02"), (2, "DEB-03")])

    def test_spec(self):
        spec = ("Name: x\nVersion: 1\nRelease: 1\nBuildRoot: %{_tmppath}/x\n%description\nx\n%install\nrm -rf %{buildroot}\n"
                "install -D x %{buildroot}/usr/bin/x\n%clean\nrm -rf $RPM_BUILD_ROOT\n%changelog\n")
        self.assertEqual(rules(formats, {"x.spec": spec}), [(3, "RPM-04"), (4, "RPM-02"), (8, "RPM-03"), (10, "RPM-03")])

    def test_good_spec(self):
        self.assertEqual(rules(formats, {"x.spec": "Name: x\nRelease: 1%{?dist}\n%install\n%make_install\n"}), [])

    def test_pkgbuild(self):
        pkg = ("pkgname=x\npkgver=1.2.0-alpha.1\nsource=(\"https://x/x.tar.gz\"\n        \"https://x/x.tar.gz.sig\"\n        \"git+https://x/y.git\")\n"
               "sha256sums=('SKIP'\n            'SKIP'\n            'SKIP')\n")
        self.assertEqual(rules(formats, {"PKGBUILD": pkg}), [(2, "ARCH-03"), (6, "ARCH-05")])

    def test_makepkg_as_root(self):
        body = "makepkg --asroot -f\nsed -i 's/EUID == 0/EUID == -1/' /usr/bin/makepkg\nsu builder -c 'makepkg -f'\n"
        self.assertEqual(sh(formats, body), [(2, "ARCH-04"), (3, "ARCH-04")])


class ProjectTest(unittest.TestCase):
    def test_builds_without_linters(self):
        body = "dpkg-deb --root-owner-group --build stage out.deb\nrpmbuild -bb x.spec\nmakepkg -f\n"
        self.assertEqual(sh(project_check, body), [(0, "ARCH-01"), (0, "DEB-01"), (0, "RPM-01")])

    def test_linters_run(self):
        body = "dpkg-deb --build s o.deb && lintian o.deb\nrpmbuild -bb x.spec\nrpmlint out/*.rpm\nmakepkg -f && namcap *.pkg.tar.zst\n"
        self.assertEqual(sh(project_check, body), [])

    def test_no_packages_no_findings(self):
        self.assertEqual(sh(project_check, "cargo build --locked\n"), [])


class QuotesTest(unittest.TestCase):
    def test_normalize_drops_markup(self):
        page = "Use ``--locked`` so “Cargo.lock” is **used**."
        self.assertIn(quotes.normalize('Use --locked so "Cargo.lock" is used.'), quotes.normalize(page))

    def test_resolve(self):
        self.assertEqual(lbpage.resolve("https://github.com/containers/podman/blob/main/docs/tutorials/rootless_tutorial.md#x"),
                         ("https://raw.githubusercontent.com/containers/podman/main/docs/tutorials/rootless_tutorial.md", False))
        self.assertEqual(lbpage.resolve("https://wiki.archlinux.org/title/Makepkg"), ("https://wiki.archlinux.org/title/Makepkg", True))

    def test_html_text(self):
        self.assertEqual(lbpage.html_text("<nav>menu</nav><h2>Title</h2><p>Body <code>x</code></p>").strip(), "## Title\nBody x")


if __name__ == "__main__":
    unittest.main()
