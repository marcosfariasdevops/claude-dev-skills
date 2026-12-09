import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import project  # noqa: E402

CONFIG = {
    "profile": "rust-kirigami",
    "name": "demo-gui",
    "title": "Demo",
    "app_id": "dev.example.DemoGui",
    "description": "A demo app.",
    "date": "2026-12-01",
}


class RepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.written = project.new(self.repo, dict(CONFIG))

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, old, new):
        path = self.repo / rel
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))


class NewTest(RepoTest):
    def test_fresh_repo_has_no_drift(self):
        self.assertEqual(project.plan(self.repo), [])

    def test_every_value_is_rendered(self):
        for rel in self.written:
            text = (self.repo / rel).read_text()
            self.assertNotRegex(text, r"\{\{(include:|[a-z_]+\}\})", rel)

    def test_values_land(self):
        self.assertIn('name = "demo-gui"', (self.repo / "crates/app/Cargo.toml").read_text())
        self.assertIn('QML_MODULE: &str = "dev.example.demogui"', (self.repo / "crates/app/build.rs").read_text())
        self.assertIn("qrc:/qt/qml/dev/example/demogui/qml/Main.qml", (self.repo / "crates/app/src/main.rs").read_text())
        self.assertIn("use demo_gui_core::about;", (self.repo / "crates/app/src/main.rs").read_text())
        self.assertIn("image: localhost/demo-gui-ci:1", (self.repo / ".forgejo/workflows/ci.yml").read_text())

    def test_profile_blocks_are_included(self):
        self.assertIn("rust.sh", (self.repo / "scripts/README.md").read_text())
        self.assertIn("qt6-qtbase-devel", (self.repo / ".forgejo/ci.Containerfile").read_text())

    def test_gate_checks_rustdoc_qmlformat_and_strict_qmllint(self):
        gate = (self.repo / "scripts/check/rust.sh").read_text()
        for part in ('RUSTDOCFLAGS="-D warnings" cargo doc "$@" --no-deps --locked', "qmlformat", "--unused-imports warning", "--multiline-strings warning"):
            self.assertIn(part, gate)

    def test_seeded_lint_policy(self):
        cargo = (self.repo / "Cargo.toml").read_text()
        for lint in ("cognitive_complexity", "excessive_nesting", "undocumented_unsafe_blocks", "allow_attributes_without_reason", "unwrap_used", "expect_used", 'unsafe_code = "deny"'):
            self.assertIn(lint, cargo)
        self.assertNotIn("unsafe_op_in_unsafe_fn", cargo)
        clippy = (self.repo / "clippy.toml").read_text()
        for setting in ("cognitive-complexity-threshold = 25", "too-many-lines-threshold = 100", "excessive-nesting-threshold = 5"):
            self.assertIn(setting, clippy)
        self.assertIn("unsafe_code", (self.repo / "crates/app/src/main.rs").read_text())

    def test_rust_step_holds_its_build_dir_lock(self):
        self.assertIn(
            """run: flock -o "$TARGET_DIR.lock" sh -c 'git ls-files -z | xargs -0 touch -- && CARGO_TARGET_DIR=/ci-target sh scripts/check/rust.sh shared'""",
            (self.repo / ".forgejo/workflows/ci.yml").read_text(),
        )

    def test_every_lock_in_ci_closes_its_descriptor(self):
        # why: without -o the sccache server the first compile starts inherits the lock and holds it until its idle timeout
        text = (self.repo / ".forgejo/workflows/ci.yml").read_text()
        locks = re.findall(r"(?m)^\s*run: (flock(?: -\w+)* )", text)
        self.assertTrue(locks)
        self.assertEqual([lock for lock in locks if " -o" not in lock], [])

    def test_ci_builds_through_sccache_in_a_dir_per_job(self):
        ci = (self.repo / ".forgejo/workflows/ci.yml").read_text()
        for line in ("RUSTC_WRAPPER: sccache", "SCCACHE_DIR: /ci-cache/demo-gui/sccache", "SCCACHE_SERVER_UDS: /tmp/sccache.sock",
                     "CARGO_INCREMENTAL: '0'", "TARGET_DIR: /ci-cache/demo-gui/target/", 'run: sh scripts/ci/target.sh "$TARGET_DIR"',
                     "run: sccache --show-stats"):
            self.assertIn(line, ci)
        self.assertNotIn("CARGO_TARGET_DIR: ", ci)
        self.assertRegex((self.repo / ".forgejo/ci.Containerfile").read_text(), r"dnf install .* sccache")

    def test_blocks_dir_is_not_written(self):
        self.assertFalse((self.repo / "blocks").exists())
        self.assertFalse((self.repo / "profile.toml").exists())

    def test_scripts_are_executable(self):
        for rel in ("scripts/dev/box", "scripts/dev/setup.sh", "scripts/hooks/commit-msg", "scripts/check/rust.sh"):
            self.assertTrue(os.access(self.repo / rel, os.X_OK), rel)
        self.assertFalse(os.access(self.repo / "scripts/README.md", os.X_OK))

    def test_adr_index_matches_the_script(self):
        index = subprocess.run(["sh", "scripts/check/adr-index.sh"], cwd=self.repo, capture_output=True, text=True, check=True)
        self.assertEqual(index.stdout, (self.repo / "docs/adr/README.md").read_text())
        self.assertIn("0002-stack.md", index.stdout)

    def test_config_round_trips(self):
        self.assertEqual(project.read_config(self.repo), CONFIG)

    def test_refuses_a_repo_that_has_the_files(self):
        with self.assertRaisesRegex(project.StandardError, "AGENTS.md"):
            project.new(self.repo, dict(CONFIG))


class ValuesTest(unittest.TestCase):
    def test_rejects_bad_values(self):
        for field, bad in (("name", "Demo GUI"), ("app_id", "demo"), ("description", 'say "hi"'), ("profile", "nope")):
            with self.subTest(field=field), self.assertRaises(project.StandardError):
                project.values({**CONFIG, field: bad})

    def test_frontends_are_the_profile_s(self):
        project.values({**CONFIG, "frontends": ["kde"]})
        project.values({**CONFIG, "frontends": ["kde", "gnome"]})
        for bad in (["gtk"], "kde", [1]):
            with self.subTest(frontends=bad), self.assertRaises(project.StandardError):
                project.values({**CONFIG, "frontends": bad})

    def test_own_is_path_and_block(self):
        project.values({**CONFIG, "own": ["AGENTS.md:stack"]})
        for bad in (["stack"], "AGENTS.md:stack", ["AGENTS.md:"]):
            with self.subTest(own=bad), self.assertRaises(project.StandardError):
                project.values({**CONFIG, "own": bad})

    def test_unknown_template_value_fails(self):
        with self.assertRaisesRegex(project.StandardError, "nope"):
            project.render("x {{nope}}", "rust-kirigami", project.values(CONFIG))

    def test_leaves_other_braces_alone(self):
        text = "${{ github.sha }} {{.ImageName}}"
        self.assertEqual(project.render(text, "rust-kirigami", project.values(CONFIG)), text)


class SyncTest(RepoTest):
    def sync(self):
        problems = project.plan(self.repo)
        for _, rel, text in problems:
            project.write(self.repo, rel, text)
        return [p for p, _, _ in problems]

    def test_changed_managed_file_is_restored(self):
        self.edit("scripts/dev/box", "set -eu", "set -u")
        self.assertEqual(self.sync(), ["changed scripts/dev/box"])
        self.assertIn("set -eu", (self.repo / "scripts/dev/box").read_text())
        self.assertEqual(project.plan(self.repo), [])

    def test_missing_managed_file_is_written_executable(self):
        (self.repo / "scripts/check/commits.sh").unlink()
        self.assertEqual(self.sync(), ["missing scripts/check/commits.sh"])
        self.assertTrue(os.access(self.repo / "scripts/check/commits.sh", os.X_OK))

    def test_lost_executable_bit_is_drift(self):
        (self.repo / "scripts/dev/setup.sh").chmod(0o644)
        self.assertEqual(self.sync(), ["not executable scripts/dev/setup.sh"])
        self.assertTrue(os.access(self.repo / "scripts/dev/setup.sh", os.X_OK))

    def test_project_text_outside_blocks_is_kept(self):
        self.edit("AGENTS.md", "- What it is: A demo app.", "- What it is: our own words.")
        self.edit("Cargo.toml", 'cxx-qt = "0.10"', 'cxx-qt = "0.10"\nserde = "1"')
        self.assertEqual(self.sync(), [])
        self.assertIn("our own words", (self.repo / "AGENTS.md").read_text())

    def test_edited_block_is_restored_and_the_rest_kept(self):
        self.edit("AGENTS.md", "- What it is: A demo app.", "- What it is: our own words.")
        self.edit("AGENTS.md", "Never commit to `dev`", "Commit anywhere")
        self.assertEqual(self.sync(), ["block git in AGENTS.md"])
        text = (self.repo / "AGENTS.md").read_text()
        self.assertIn("Never commit to `dev`", text)
        self.assertIn("our own words", text)

    def test_blocks_of_other_lengths_are_replaced_in_place(self):
        path = self.repo / ".forgejo/workflows/ci.yml"
        text = path.read_text()
        text = text.replace("      - name: docs\n        run: sh scripts/check/docs.sh\n", "")
        text = text.replace("rust.sh shared'\n", "rust.sh shared'\n        timeout-minutes: 30\n")
        path.write_text(text + "      - name: extra\n        run: true\n")
        self.assertEqual(self.sync(), ["block common-steps, rust-steps in .forgejo/workflows/ci.yml"])
        text = path.read_text()
        self.assertIn("run: sh scripts/check/docs.sh", text)
        self.assertNotIn("timeout-minutes", text)
        self.assertTrue(text.endswith("      - name: extra\n        run: true\n"))

    def test_missing_block_is_appended(self):
        path = self.repo / "AGENTS.md"
        lines = path.read_text().splitlines()
        b, e = project.blocks(path.read_text())["standard"]
        path.write_text("\n".join(lines[:b] + lines[e + 1 :]) + "\n")
        self.assertEqual(self.sync(), ["block standard in AGENTS.md"])
        self.assertIn("standard:begin standard", path.read_text())

    def test_missing_seed_file_stays_missing(self):
        shutil.rmtree(self.repo / "crates/app")
        (self.repo / "docs/testing.md").unlink()
        self.assertEqual(self.sync(), [])

    def test_missing_file_with_blocks_is_written(self):
        (self.repo / "AGENTS.md").unlink()
        self.assertEqual(self.sync(), ["missing AGENTS.md"])

    def configure(self, **fields):
        project.write_config(self.repo, {**project.read_config(self.repo), **fields})

    def test_owned_block_is_left_alone(self):
        self.configure(own=["AGENTS.md:stack", "scripts/README.md:table"])
        self.edit("AGENTS.md", "`crates/app` holds", "`crates/frontend-kde` holds")
        path = self.repo / "scripts/README.md"
        lines = path.read_text().splitlines()
        b, e = project.blocks(path.read_text())["table"]
        path.write_text("\n".join(lines[:b] + lines[e + 1 :]) + "\n")
        self.edit("AGENTS.md", "Never commit to `dev`", "Commit anywhere")
        self.assertEqual(self.sync(), ["block git in AGENTS.md"])
        self.assertIn("`crates/frontend-kde` holds", (self.repo / "AGENTS.md").read_text())
        self.assertNotIn("standard:begin table", path.read_text())

    def test_owning_a_block_the_standard_does_not_ship_is_an_error(self):
        self.configure(own=["AGENTS.md:nope"])
        with self.assertRaisesRegex(project.StandardError, "AGENTS.md:nope"):
            project.plan(self.repo)

    def test_retired_block_is_replaced_in_place(self):
        path = self.repo / ".forgejo/ci.Containerfile"
        fresh = path.read_text()
        lines = fresh.splitlines()
        found = project.blocks(fresh)
        old = ["# standard:begin rust-kirigami", "RUN dnf install rust qt6-qtbase-devel", "# standard:end rust-kirigami"]
        path.write_text("\n".join(lines[: found["rust"][0]] + old + lines[found["kirigami"][1] + 1 :] + ["# the repo's own"]) + "\n")
        self.assertEqual(self.sync(), ["block rust, kirigami, rust-kirigami in .forgejo/ci.Containerfile", "image tag 2 in .forgejo/workflows/ci.yml"])
        self.assertEqual(path.read_text(), fresh + "# the repo's own\n")

    def test_retired_block_alone_is_removed(self):
        path = self.repo / ".forgejo/ci.Containerfile"
        fresh = path.read_text()
        path.write_text(fresh + "# standard:begin rust-kirigami\nRUN true\n# standard:end rust-kirigami\n")
        self.assertEqual(self.sync(), ["block rust-kirigami in .forgejo/ci.Containerfile", "image tag 2 in .forgejo/workflows/ci.yml"])
        self.assertEqual(path.read_text(), fresh)

    def test_config_keeps_frontends_and_own(self):
        self.configure(frontends=["kde"], own=["AGENTS.md:stack"])
        self.assertEqual(project.read_config(self.repo), {**CONFIG, "frontends": ["kde"], "own": ["AGENTS.md:stack"]})
        self.assertEqual(project.plan(self.repo), [])

    def test_containerfile_change_bumps_every_ci_image_tag(self):
        self.edit(".forgejo/ci.Containerfile", "sccache", "nothing")
        ci = self.repo / ".forgejo/workflows/ci.yml"
        ci.write_text(ci.read_text().replace("image: localhost/demo-gui-ci:1", "image: localhost/demo-gui-ci-base:4"))
        release = self.repo / ".forgejo/workflows/release.yml"
        release.write_text("jobs:\n  a:\n    container:\n      image: localhost/demo-gui-ci-kde:4\n"
                           "  b:\n    container:\n      image: 'localhost/demo-gui-package-build-kde:6'\n")
        self.assertEqual(sorted(self.sync()), ["block rust in .forgejo/ci.Containerfile",
                                               "image tag 5 in .forgejo/workflows/ci.yml", "image tag 5 in .forgejo/workflows/release.yml"])
        self.assertIn("image: localhost/demo-gui-ci-base:5", ci.read_text())
        self.assertIn("image: localhost/demo-gui-ci-kde:5", release.read_text())
        self.assertIn("package-build-kde:6", release.read_text())
        self.assertEqual(project.plan(self.repo), [])

    def test_bump_joins_a_workflow_block_change(self):
        self.edit(".forgejo/ci.Containerfile", "sccache", "nothing")
        self.edit(".forgejo/workflows/ci.yml", "RUSTC_WRAPPER: sccache", "RUSTC_WRAPPER: ''")
        self.assertEqual(sorted(self.sync()), ["block rust in .forgejo/ci.Containerfile",
                                               "block rust-env in .forgejo/workflows/ci.yml, image tag 2 in .forgejo/workflows/ci.yml"])
        text = (self.repo / ".forgejo/workflows/ci.yml").read_text()
        self.assertIn("RUSTC_WRAPPER: sccache", text)
        self.assertIn("image: localhost/demo-gui-ci:2", text)

    def test_owned_containerfile_block_bumps_nothing(self):
        self.configure(own=[".forgejo/ci.Containerfile:rust"])
        self.edit(".forgejo/ci.Containerfile", "sccache", "nothing")
        self.assertEqual(self.sync(), [])
        self.assertIn("image: localhost/demo-gui-ci:1", (self.repo / ".forgejo/workflows/ci.yml").read_text())

    def test_unbalanced_block_is_an_error(self):
        self.edit("AGENTS.md", "<!-- standard:end git -->\n", "")
        with self.assertRaisesRegex(project.StandardError, "git"):
            project.plan(self.repo)


class CliTest(RepoTest):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(Path(project.__file__)), *args], capture_output=True, text=True)

    def test_check_exit_codes(self):
        self.assertEqual(self.run_cli("check", str(self.repo)).returncode, 0)
        (self.repo / "scripts/dev/box").write_text("x\n")
        result = self.run_cli("check", str(self.repo))
        self.assertEqual((result.returncode, result.stdout), (1, "changed scripts/dev/box\n"))
        self.assertEqual(self.run_cli("sync", str(self.repo)).returncode, 0)
        self.assertEqual(self.run_cli("check", str(self.repo)).returncode, 0)

    def test_check_without_config_explains(self):
        (self.repo / ".standard.toml").unlink()
        result = self.run_cli("check", str(self.repo))
        self.assertEqual(result.returncode, 2)
        self.assertIn("new first", result.stderr)

    def test_profiles_lists_rust_kirigami(self):
        self.assertIn("rust-kirigami:", self.run_cli("profiles").stdout)


class ShellTest(RepoTest):
    def test_commit_header(self):
        for header, ok in (("feat(ui): device list (#3)", True), ("Merge branch 'dev'", True), ("added stuff", False)):
            result = subprocess.run(["sh", "scripts/check/commit-header.sh"], cwd=self.repo, input=header + "\n", capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, ok, header)

    def test_image_tag(self):
        result = subprocess.run(["sh", "scripts/ci/image.sh", "--tag"], cwd=self.repo, capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout, "localhost/demo-gui-ci:1\n")

    def fake(self, **tools):
        bin_dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, bin_dir, True)
        log = bin_dir / "log"
        for name in tools:
            (bin_dir / name).write_text(f'#!/bin/sh\necho "{name} $*" >> "{log}"\n')
            (bin_dir / name).chmod(0o755)
        return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}, log

    def stages(self, *tags):
        path = self.repo / ".forgejo/workflows/ci.yml"
        text = path.read_text().replace("image: localhost/demo-gui-ci:1", f"image: localhost/demo-gui-ci-{tags[0]}")
        path.write_text(text + "".join(f"      image: localhost/demo-gui-ci-{t}\n" for t in tags[1:]))

    def test_image_builds_each_stage_then_the_box(self):
        self.stages("base:7", "kde:7", "base:7")
        env, log = self.fake(podman=1)
        tag = subprocess.run(["sh", "scripts/ci/image.sh", "--tag"], cwd=self.repo, env=env, capture_output=True, text=True, check=True)
        self.assertEqual(tag.stdout, "localhost/demo-gui-ci:7\n")
        subprocess.run(["sh", "scripts/ci/image.sh"], cwd=self.repo, env=env, check=True)
        builds = [line.split(" -f ")[0] for line in log.read_text().splitlines()]
        self.assertEqual(builds, [
            "podman build --target base -t localhost/demo-gui-ci-base:7",
            "podman build --target kde -t localhost/demo-gui-ci-kde:7",
            "podman build -t localhost/demo-gui-ci:7",
        ])

    def test_image_builds_one_image_without_stages(self):
        env, log = self.fake(podman=1)
        subprocess.run(["sh", "scripts/ci/image.sh"], cwd=self.repo, env=env, check=True)
        self.assertEqual(log.read_text(), "podman build -t localhost/demo-gui-ci:1 -f .forgejo/ci.Containerfile .forgejo\n")

    def test_image_stages_share_one_number(self):
        self.stages("base:7", "kde:8")
        result = subprocess.run(["sh", "scripts/ci/image.sh", "--tag"], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("bump them together", result.stderr)

    def rust_env(self, extra, *args):
        self.rust_extra = extra
        try:
            return self.rust(*args)
        finally:
            self.rust_extra = {}

    rust_extra = {}

    def rust(self, *args, frontends=None):
        if frontends is not None:
            project.write_config(self.repo, {**CONFIG, "frontends": frontends})
        for crate in ("frontend-kde", "frontend-headless"):
            (self.repo / "crates" / crate).mkdir(exist_ok=True)
            (self.repo / "crates" / crate / "Cargo.toml").write_text(f'[package]\nname = "demo-gui-{crate}"\n')
        # why: qmllint is an absolute path into the image's Qt, which the host running the tests may not have
        shutil.rmtree(self.repo / "crates/app/qml", ignore_errors=True)
        env, log = self.fake(cargo=1)
        env.update(self.rust_extra)
        result = subprocess.run(["sh", "scripts/check/rust.sh", *args], cwd=self.repo, env=env, capture_output=True, text=True)
        return result.returncode, log.read_text().splitlines() if log.exists() else []

    def test_rust_whole_workspace(self):
        code, calls = self.rust(frontends=["kde"])
        self.assertEqual((code, calls[0], calls[1]), (0, "cargo fmt --all --check", "cargo clippy --workspace --all-targets --locked -- -D warnings"))

    def test_rust_shared_leaves_out_the_listed_frontends(self):
        code, calls = self.rust("shared", frontends=["kde"])
        crates = "-p demo-gui -p demo-gui-core -p demo-gui-frontend-headless"
        self.assertEqual((code, calls), (0, [f"cargo fmt {crates} --check", f"cargo clippy {crates} --all-targets --locked -- -D warnings",
                                             f"cargo test {crates} --locked", f"cargo doc {crates} --no-deps --locked"]))

    def test_rust_shared_without_frontends_is_the_workspace(self):
        code, calls = self.rust("shared")
        self.assertEqual((code, calls[0]), (0, "cargo fmt --all --check"))

    def test_rust_frontend_part(self):
        code, calls = self.rust("kde", frontends=["kde"])
        self.assertEqual((code, calls[0]), (0, "cargo fmt -p demo-gui-frontend-kde --check"))
        self.assertEqual(self.rust("gtk")[0], 2)

    def test_docs_check_passes_on_a_fresh_repo(self):
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        result = subprocess.run(["sh", "scripts/check/docs.sh"], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def hook_env(self, tools):
        bin_dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, bin_dir, True)
        for tool in ("git", "sed", "dirname", "sh"):
            (bin_dir / tool).symlink_to(shutil.which(tool))
        for name, body in tools.items():
            (bin_dir / name).write_text("#!/bin/sh\n" + body)
            (bin_dir / name).chmod(0o755)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        return {"PATH": str(bin_dir), "HOME": str(bin_dir)}

    def run_hook(self, env):
        return subprocess.run(["/bin/sh", "scripts/hooks/pre-commit"], cwd=self.repo, env=env, capture_output=True, text=True)

    def test_pre_commit_uses_the_host_gitleaks(self):
        env = self.hook_env({"gitleaks": 'echo "host $*"; exit 3\n'})
        result = self.run_hook(env)
        self.assertEqual((result.returncode, result.stdout.split()[:2]), (3, ["host", "git"]))

    def test_pre_commit_falls_back_to_the_box(self):
        env = self.hook_env({"toolbox": "exit 0\n", "podman": "exit 0\n"})
        (self.repo / "scripts/dev/box").write_text('#!/bin/sh\necho "box $*"; exit 4\n')
        result = self.run_hook(env)
        self.assertEqual((result.returncode, result.stdout.split()[:2]), (4, ["box", "gitleaks"]))

    def test_pre_commit_skips_with_a_notice_when_neither_exists(self):
        result = self.run_hook(self.hook_env({"podman": "exit 1\n", "toolbox": "exit 0\n"}))
        self.assertEqual(result.returncode, 0)
        self.assertIn("skipping the secret scan", result.stderr)

    def test_commits_check_fails_closed_on_a_bad_range(self):
        git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.repo, capture_output=True, text=True, check=True)
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "chore: scaffold")
        git("commit", "-q", "--allow-empty", "-m", "added stuff")
        run = lambda rng: subprocess.run(["sh", "scripts/check/commits.sh", rng], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(run("HEAD~1..HEAD").returncode, 1)
        self.assertEqual(run("HEAD~1..HEAD~1").returncode, 0)
        bad = run("origin/nothing..HEAD")
        self.assertNotEqual(bad.returncode, 0, "an invalid range must not pass")

    def lint_env(self, tools):
        bin_dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, bin_dir, True)
        for tool in ("git", "sh", "grep", "head", "xargs", "tr", "mktemp", "wc", "rm", "cat", "sed", "dirname"):
            (bin_dir / tool).symlink_to(shutil.which(tool))
        for name in tools:
            (bin_dir / name).write_text('#!/bin/sh\necho "$0 $*" >> "$LINT_LOG"\n')
            (bin_dir / name).chmod(0o755)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        log = bin_dir / "log"
        return {"PATH": str(bin_dir), "HOME": str(bin_dir), "LINT_LOG": str(log)}, log

    def run_lint(self, env):
        return subprocess.run(["/bin/sh", "scripts/check/lint.sh"], cwd=self.repo, env=env, capture_output=True, text=True)

    def test_lint_runs_every_tool_over_its_files(self):
        env, log = self.lint_env(["shellcheck", "actionlint", "zizmor", "hadolint", "codespell"])
        result = self.run_lint(env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text()
        for tool in ("shellcheck", "actionlint", "zizmor", "hadolint", "codespell"):
            self.assertIn("/" + tool + " ", calls)
        self.assertIn("scripts/dev/box", calls)  # a script with no .sh suffix
        self.assertIn("scripts/hooks/pre-commit", calls)
        self.assertIn(".forgejo/workflows/ci.yml", calls)
        self.assertIn(".forgejo/ci.Containerfile", calls)

    def test_lint_fails_when_a_tool_is_missing(self):
        env, _ = self.lint_env(["shellcheck", "actionlint", "zizmor", "hadolint"])
        result = self.run_lint(env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("codespell is not installed", result.stderr)

    def test_lint_fails_when_a_tool_finds_something(self):
        env, _ = self.lint_env(["shellcheck", "actionlint", "zizmor", "hadolint", "codespell"])
        (Path(env["PATH"]) / "shellcheck").write_text("#!/bin/sh\nexit 1\n")
        self.assertEqual(self.run_lint(env).returncode, 1)

    def test_lint_passes_codespell_the_repos_ignore_file(self):
        (self.repo / ".codespell-ignore").write_text("ba\n")
        env, log = self.lint_env(["shellcheck", "actionlint", "zizmor", "hadolint", "codespell"])
        self.assertEqual(self.run_lint(env).returncode, 0)
        self.assertIn("--ignore-words .codespell-ignore", log.read_text())

    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck is not installed")
    def test_managed_scripts_pass_shellcheck(self):
        scripts = sorted(p for p in self.written if project.executable(p))
        result = subprocess.run(["shellcheck", "-x", "--source-path=SCRIPTDIR", *scripts], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ci_checks_lint_and_the_whole_history_on_a_push(self):
        text = (self.repo / ".forgejo/workflows/ci.yml").read_text()
        self.assertIn("run: sh scripts/check/lint.sh", text)
        self.assertIn("run: gitleaks git --no-banner --redact .\n", text)
        self.assertIn("github.event_name == 'push'", text)

    def test_base_image_is_pinned_and_the_lint_tools_are_in_it(self):
        text = (self.repo / ".forgejo/ci.Containerfile").read_text()
        self.assertRegex(text, r"(?m)^FROM \S+:45@sha256:[0-9a-f]{64} AS base$")
        self.assertRegex(text, r"dnf install .*ShellCheck hadolint codespell")
        self.assertRegex(text, r"sha256sum -c")  # actionlint, a binary
        self.assertRegex(text, r"--require-hashes")  # zizmor, a wheel
        self.assertIn('SHELL ["/bin/bash", "-o", "pipefail", "-c"]', text)

    def test_forgejo_ci_has_no_permissions_block_and_zizmor_knows(self):
        # why: Forgejo ignores permissions: and warns on every job; .forgejo/zizmor.yml turns the audit that asks for it off
        self.assertNotIn("permissions:", (self.repo / ".forgejo/workflows/ci.yml").read_text())
        self.assertIn("excessive-permissions:\n    disable: true", (self.repo / ".forgejo/zizmor.yml").read_text())

    def test_missing_zizmor_config_is_written(self):
        (self.repo / ".forgejo/zizmor.yml").unlink()
        self.assertEqual(SyncTest.sync(self), ["missing .forgejo/zizmor.yml"])
        self.assertIn("excessive-permissions", (self.repo / ".forgejo/zizmor.yml").read_text())

    def test_lint_gives_forgejo_workflows_their_zizmor_config(self):
        (self.repo / ".github/workflows").mkdir(parents=True)
        (self.repo / ".github/workflows/ci.yml").write_text("name: ci\n")
        env, log = self.lint_env(["shellcheck", "actionlint", "zizmor", "hadolint", "codespell"])
        self.assertEqual(self.run_lint(env).returncode, 0)
        zizmor = [line for line in log.read_text().splitlines() if "/zizmor " in line]
        self.assertEqual(len(zizmor), 2, zizmor)
        self.assertIn("--config .forgejo/zizmor.yml .forgejo/workflows/ci.yml", zizmor[0])
        self.assertNotIn("--config", zizmor[1])
        self.assertIn(".github/workflows/ci.yml", zizmor[1])

    def test_target_prune_removes_only_old_unlocked_dirs(self):
        parent = self.repo / "volume"
        for d in ("old", "new"):
            (parent / d).mkdir(parents=True)
        os.utime(parent / "old", (0, 0))
        result = subprocess.run(["sh", "scripts/ci/target.sh", "--prune", str(parent)], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in parent.iterdir() if p.is_dir()), ["new"])

    def test_rust_no_tests_leaves_out_cargo_test(self):
        code, calls = self.rust_env({"NO_TESTS": "1"}, "shared")
        self.assertEqual(code, 0)
        self.assertFalse([c for c in calls if c.startswith("cargo test")], calls)
        self.assertTrue([c for c in calls if c.startswith("cargo clippy")])

    def test_scripts_parse(self):
        for rel in sorted(p for p in self.written if project.executable(p)):
            subprocess.run(["sh", "-n", rel], cwd=self.repo, check=True)


if __name__ == "__main__":
    unittest.main()
