"""Print common-source import candidates without loading the project's build."""
import argparse
import os
import re
from pathlib import Path

IMPORT = re.compile(r"^\s*import\s+(?:java|javax|android|platform|kotlin\.(?:jvm|js|native))\.")


def coverage():
    rules = Path(__file__).resolve().parents[1] / "references/rules.md"
    print("| Rule | Check |\n| --- | --- |")
    for section in rules.read_text(encoding="utf-8").split("### ")[1:]:
        rule = section.split(":")[0]
        check = section.split("- Check: `")[1].split("`")[0]
        print(f"| {rule} | {check} |")


def fail(error):
    raise error


def scan(root):
    for folder, dirs, files in os.walk(root, onerror=fail):
        if Path(folder) != root and (".git" in dirs or ".git" in files):
            dirs.clear()
            continue
        dirs[:] = sorted(set(dirs) - {".git", ".gradle", ".kotlin", "build", "node_modules"})
        relative = Path(folder).relative_to(root)
        if not re.search(r"(?:^|/)src/common(?:Main|Test)/kotlin(?:/|$)", relative.as_posix()):
            continue
        for name in sorted(files):
            path = Path(folder, name)
            if path.suffix != ".kt" or path.is_symlink():
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                if IMPORT.match(line):
                    print(f"{relative / name}:{number} KMP-01 review {line.strip()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    if args.coverage:
        coverage()
    else:
        scan(args.root)
