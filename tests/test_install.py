"""scripts/install.sh links each skill folder where the agents that can use it read skills."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def names(folder):
    return {d.name for d in (ROOT / folder).iterdir() if (d / "SKILL.md").is_file()}


class Install(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        self.claude = self.home / ".claude" / "skills"
        self.agents = self.home / ".agents" / "skills"
        self.codex = self.home / ".codex" / "skills"

    def run_install(self):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.home)}
        return subprocess.run(["sh", str(ROOT / "scripts" / "install.sh")], env=env, capture_output=True, text=True, check=True)

    def linked(self, folder):
        if not folder.is_dir():
            return {}
        return {p.name: os.readlink(p) for p in folder.iterdir() if p.is_symlink()}

    def test_each_folder_goes_where_its_agents_read(self):
        self.run_install()
        claude, agents = self.linked(self.claude), self.linked(self.agents)
        for name in names("skills"):
            with self.subTest(skill=name):
                self.assertEqual(claude.get(name), str(ROOT / "skills" / name))
                self.assertEqual(agents.get(name), str(ROOT / "skills" / name))
        for name in names("claude-skills"):
            with self.subTest(skill=name):
                self.assertEqual(claude.get(name), str(ROOT / "claude-skills" / name))
                self.assertNotIn(name, agents)
        for name in names("codex-skills"):
            with self.subTest(skill=name):
                self.assertEqual(agents.get(name), str(ROOT / "codex-skills" / name))
                self.assertNotIn(name, claude)

    def test_old_codex_links_and_dangling_links_go(self):
        self.codex.mkdir(parents=True)
        self.claude.mkdir(parents=True)
        (self.codex / "claude-delegate").symlink_to(ROOT / "codex-skills" / "claude-delegate")
        (self.codex / "foreign").symlink_to(self.home)
        (self.claude / "moved").symlink_to(ROOT / "skills" / "moved")
        self.run_install()
        self.assertEqual(self.linked(self.codex), {"foreign": str(self.home)})
        self.assertNotIn("moved", self.linked(self.claude))

    def test_a_file_that_is_not_our_link_stays(self):
        mine = self.agents / "kde-compliance"
        mine.mkdir(parents=True)
        out = self.run_install()
        self.assertTrue(mine.is_dir() and not mine.is_symlink())
        self.assertIn(f"skipped {mine}", out.stderr)


if __name__ == "__main__":
    unittest.main()
