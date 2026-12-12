#!/bin/sh
# Link this repo's skills and agents where each agent reads them:
#   skills/         any agent: ~/.agents/skills (Codex and other Agent Skills readers) and ~/.claude/skills
#   claude-skills/  Claude Code only: ~/.claude/skills
#   codex-skills/   Codex only: ~/.agents/skills
#   agents/         Claude Code subagents: ~/.claude/agents
# CLAUDE_HOME and AGENTS_HOME move the targets. Re-run after adding, moving or
# removing a skill: links of ours whose target is gone are removed, and so are
# our old links in ~/.codex/skills (CODEX_HOME), so that Codex does not list a
# skill twice. An existing file that is not one of our links is left alone and
# reported.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
claude=${CLAUDE_HOME:-$HOME/.claude}
agents=${AGENTS_HOME:-$HOME/.agents}
codex=${CODEX_HOME:-$HOME/.codex}
mkdir -p "$claude/skills" "$claude/agents" "$agents/skills"

ours() { # path: true when it is a link into this repo
  [ -L "$1" ] || return 1
  case $(readlink "$1") in "$repo"/*) return 0 ;; *) return 1 ;; esac
}

link() { # source target
  if [ -L "$2" ] || [ ! -e "$2" ]; then
    ln -sfn "$1" "$2"
    echo "linked $2"
  else
    echo "skipped $2: exists and is not a link" >&2
  fi
}

skills() { # folder target...
  folder=$1
  shift
  for d in "$repo/$folder"/*/; do
    [ -f "$d/SKILL.md" ] || continue
    for target in "$@"; do
      link "${d%/}" "$target/$(basename "$d")"
    done
  done
}

# why: Codex skills used to be linked here; Codex also reads ~/.agents/skills and lists a skill found twice twice
for l in "$codex"/skills/*; do
  if ours "$l"; then
    rm "$l"
    echo "removed $l: Codex skills now go in $agents/skills"
  fi
done
for l in "$claude"/skills/* "$claude"/agents/* "$agents"/skills/*; do
  if ours "$l" && [ ! -e "$l" ]; then
    rm "$l"
    echo "removed $l: its target is gone"
  fi
done

skills skills "$agents/skills" "$claude/skills"
skills claude-skills "$claude/skills"
skills codex-skills "$agents/skills"
for f in "$repo"/agents/*.md; do
  [ -f "$f" ] || continue
  link "$f" "$claude/agents/$(basename "$f")"
done
