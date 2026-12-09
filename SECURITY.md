# Security

claude-dev-skills gives Claude Code instructions and scripts that run in your projects: they read your code, run `git`, `gh` and `tea`, and some change branches, worktrees, issues and pull requests. A flaw in a skill can make Claude run something you did not ask for or touch data it should not. Please report one privately.

## Reporting a vulnerability

Use GitHub's [private vulnerability reporting](https://github.com/marcosfariasdevops/claude-dev-skills/security/advisories/new) (the repository's Security tab, "Report a vulnerability"). Do not open a public issue or pull request for it.

Say what an attacker can do, on which version, and how to reproduce it. The fix and the advisory are published together, and you are credited unless you ask not to be. Expect an answer within a week; this is a one-person project, so a fix takes as long as its size asks for, and the advisory says when one is out.

These are in scope:
- the scripts in `skills/*/scripts/`: input from a repository, a remote URL, an issue or a pull request that makes one run a command, or read or write outside the project it was pointed at;
- `project-cleanup` and `parallel-issues`: a way to make them delete a branch, a worktree or an issue that is not merged or done, or act on another repository;
- the skill text: an instruction that leads Claude to leak secrets or run a destructive command without asking;
- `scripts/install.sh`: links written outside `~/.claude` (or `$CLAUDE_HOME`).

A flaw in Claude Code itself goes to [Anthropic](https://www.anthropic.com/responsible-disclosure-policy).

## Supported versions

The project has no releases: fixes go to `dev` and then `main`. Only the latest `main` gets security fixes.
