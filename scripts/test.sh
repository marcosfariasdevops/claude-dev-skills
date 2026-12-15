#!/bin/sh
# Runs the repo's own tests, then every skill's (Python standard library only). What CI runs.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo"
python3 -m unittest discover -s tests -t tests
for d in skills/*/ claude-skills/*/ codex-skills/*/; do
  [ -d "$d/tests" ] || continue
  echo "== $d"
  (cd "$d" && python3 -m unittest discover -s tests -t tests)
done
