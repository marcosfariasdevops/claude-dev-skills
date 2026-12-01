#!/bin/sh
# Link this repo's skills and agents into ~/.claude (or $CLAUDE_HOME).
# Re-run after adding a skill or agent. An existing file that is not one of
# our links is left alone and reported.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
home=${CLAUDE_HOME:-$HOME/.claude}
mkdir -p "$home/skills" "$home/agents"

link() { # source target
  if [ -L "$2" ] || [ ! -e "$2" ]; then
    ln -sfn "$1" "$2"
    echo "linked $2"
  else
    echo "skipped $2: exists and is not a link" >&2
  fi
}

for d in "$repo"/skills/*/; do
  [ -f "$d/SKILL.md" ] || continue
  name=$(basename "$d")
  link "${d%/}" "$home/skills/$name"
done
for f in "$repo"/agents/*.md; do
  [ -f "$f" ] || continue
  link "$f" "$home/agents/$(basename "$f")"
done
