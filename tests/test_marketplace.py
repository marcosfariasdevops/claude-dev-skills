"""The plugin marketplace lists every Claude Code skill on its own, no Codex skill, and every path it names exists."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / ".claude-plugin" / "marketplace.json"


class Marketplace(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(MANIFEST.read_text())
        self.plugins = self.data["plugins"]

    def test_names_are_unique(self):
        names = [p["name"] for p in self.plugins]
        self.assertEqual(len(names), len(set(names)))

    def test_every_skill_has_a_plugin_of_its_own(self):
        own = {p["name"]: p["skills"] for p in self.plugins}
        for folder in ("skills", "claude-skills"):
            for d in sorted((ROOT / folder).iterdir()):
                if (d / "SKILL.md").is_file():
                    with self.subTest(skill=d.name):
                        self.assertEqual(own.get(d.name), [f"./{folder}/{d.name}"])

    def test_no_codex_skill_is_listed(self):
        listed = [path for p in self.plugins for path in p["skills"]]
        self.assertFalse([path for path in listed if path.startswith("./codex-skills/")])

    def test_every_listed_skill_exists(self):
        for p in self.plugins:
            for path in p["skills"]:
                with self.subTest(plugin=p["name"], skill=path):
                    self.assertTrue((ROOT / path / "SKILL.md").is_file())

    def test_plugins_need_no_manifest_of_their_own(self):
        # why: they share the repo root as source, so the entry is the whole definition
        for p in self.plugins:
            with self.subTest(plugin=p["name"]):
                self.assertEqual((p["source"], p["strict"]), ("./", False))


if __name__ == "__main__":
    unittest.main()
