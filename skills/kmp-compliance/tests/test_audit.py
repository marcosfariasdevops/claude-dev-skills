import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def audit(*args):
    return subprocess.check_output([sys.executable, SKILL / "scripts/audit.py", *args], text=True)


class AuditTest(unittest.TestCase):
    def test_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            for source in ("src/commonMain", "src/commonTest", "src/androidMain", "build/src/commonMain", "nested/src/commonMain"):
                file = Path(folder, source, "kotlin/File.kt")
                file.parent.mkdir(parents=True)
                if source.startswith("nested/"):
                    Path(folder, "nested/.git").touch()
                file.write_text("// import java.net.URI\nimport kotlin.time.Clock\nimport java.io.File as F\n")
            output = audit(folder)
            self.assertEqual(output.count("KMP-01"), 2)
            self.assertIn("commonTest/kotlin/File.kt:3", output)
            self.assertNotIn("androidMain", output)
            self.assertNotIn("build/", output)

    def test_coverage(self):
        table = audit("--coverage").strip()
        self.assertIn(table, (SKILL / "SKILL.md").read_text())
        self.assertIn("| KMP-01 |", table)
        self.assertIn("| KMP-02 |", table)
