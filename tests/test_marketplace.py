"""The plugin marketplace lists every skill on its own, and every path it names exists."""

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
        skills = sorted(d.name for d in (ROOT / "skills").iterdir() if (d / "SKILL.md").is_file())
        own = {p["name"]: p["skills"] for p in self.plugins}
        for name in skills:
            with self.subTest(skill=name):
                self.assertEqual(own.get(name), [f"./skills/{name}"])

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
