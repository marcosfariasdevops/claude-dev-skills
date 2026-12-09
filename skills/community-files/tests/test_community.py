import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import community  # noqa: E402

VALUES = {"owner": "someone", "repo": "demo", "title": "Demo", "maintainer": "someone", "default_branch": "main"}
FAKE_GPL = "GNU GENERAL PUBLIC LICENSE\nCopyright (C) [year] [fullname]\n"


class CommunityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def new(self, spdx="GPL-3.0-or-later"):
        return community.new(self.repo, dict(VALUES), spdx, fetch=lambda key: FAKE_GPL)

    def test_new_writes_every_file_and_fills_values(self):
        written, skipped = self.new()
        self.assertEqual(sorted(written), sorted(community.FILES + ["LICENSE"]))
        self.assertEqual(skipped, [])
        coc = (self.repo / "CODE_OF_CONDUCT.md").read_text()
        self.assertIn("https://github.com/someone", coc)
        self.assertIn("version 2.1", coc)
        self.assertIn("GPL v3 or later", (self.repo / "CONTRIBUTING.md").read_text())
        self.assertIn("someone/demo/security/advisories/new",
                      (self.repo / ".github/ISSUE_TEMPLATE/config.yml").read_text())
        self.assertNotIn("[fullname]", (self.repo / "LICENSE").read_text())
        for rel in community.FILES:
            self.assertNotRegex((self.repo / rel).read_text(), r"\{\{[a-z_]+\}\}", rel)

    def test_new_never_overwrites(self):
        (self.repo / "SECURITY.md").write_text("mine")
        (self.repo / "COPYING").write_text("mine")
        written, skipped = self.new()
        self.assertIn("SECURITY.md", skipped)
        self.assertIn("LICENSE", skipped)
        self.assertEqual((self.repo / "SECURITY.md").read_text(), "mine")
        self.assertFalse((self.repo / "LICENSE").exists())

    def test_check_flags_todo_markers_and_readme_links(self):
        self.new()
        (self.repo / "README.md").write_text("# Demo\n")
        findings = community.check_files(self.repo, "someone", "demo")
        self.assertTrue(any(f.startswith("unfilled SECURITY.md") for f in findings))
        self.assertIn("README.md does not link CONTRIBUTING.md", findings)

    def test_check_clean_repo(self):
        for rel in community.FILES + ["LICENSE"]:
            path = self.repo / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("see https://github.com/someone/demo/issues\n")
        (self.repo / "README.md").write_text(
            "[a](CONTRIBUTING.md) [b](CODE_OF_CONDUCT.md) [c](SECURITY.md) [d](LICENSE)\n")
        self.assertEqual(community.check_files(self.repo, "someone", "demo"), [])

    def test_check_flags_link_to_a_sibling_repo(self):
        self.new()
        (self.repo / "SECURITY.md").write_text("https://github.com/someone/other-app/security\n")
        findings = community.check_files(self.repo, "someone", "demo")
        self.assertIn("foreign link SECURITY.md:1: someone/other-app", findings)

    def test_check_reports_missing(self):
        self.assertIn("missing CODE_OF_CONDUCT.md", community.check_files(self.repo))


if __name__ == "__main__":
    unittest.main()
