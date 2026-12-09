# Contributing

Thanks for helping with claude-dev-skills. Bugs and ideas go in the [issues](https://github.com/marcosfariasdevops/claude-dev-skills/issues); security problems go through [SECURITY.md](SECURITY.md). Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Before you start

For anything beyond a small fix, open an issue first and say what you plan, so we can agree on the approach before you spend time on it. A compliance skill keeps its rules in `references/` in the shape its `references/FORMAT.md` gives: every rule quotes its source and keeps its ID for good. A new skill follows the layout in the [README](README.md#layout) and gets its own entry in [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json). [AGENTS.md](AGENTS.md) holds the full rules; this page is the short version.

## Building and checking

The host needs Python 3 (the scripts use the standard library only) and Claude Code to try a skill.

```sh
sh scripts/test.sh                         # every test, what CI runs
cd skills/kde-compliance && python3 -m unittest discover -s tests -t tests   # one skill's tests
sh scripts/install.sh                      # link the skills from this clone into ~/.claude to try them
claude plugin validate .                   # check the marketplace manifest
```

## Commits and pull requests

- Branch from `dev` as `<type>/<n>-<slug>` (`feat/3-device-list`), and open the pull request into `dev`, not `main`.
- Commit headers follow [Conventional Commits](https://www.conventionalcommits.org/): `fix(core): keep comments when a layer moves`.
- Keep a pull request to one change, and say in its description which issue it closes (`Closes #12`).
- CI runs on the pull request and has to pass before it is merged. Don't rebase a branch after review starts; to catch up with `dev`, merge `dev` into it.

## Licence

By contributing you agree that your contribution is licensed under the same licences as the rest of the project: [GPL v3 or later](LICENSE) for code (scripts, tests, templates) and [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) for the skill text (`SKILL.md`, `references/`).
