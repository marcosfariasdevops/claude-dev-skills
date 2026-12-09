# Contributing

Thanks for helping with {{title}}. Bugs and ideas go in the [issues](https://github.com/{{owner}}/{{repo}}/issues); security problems go through [SECURITY.md](SECURITY.md). Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Before you start

For anything beyond a small fix, open an issue first and say what you plan, so we can agree on the approach before you spend time on it. TODO(community): the decisions a contributor must read first (ADRs, the design rules of the project, the UI guidelines it follows), or delete this sentence. [AGENTS.md](AGENTS.md) holds the full rules; this page is the short version.

## Building and checking

TODO(community): what the host needs, then the commands to set up, run the app and run the checks CI runs, in one block, each with a comment.

```sh
```

## Commits and pull requests

- Branch from `dev` as `<type>/<n>-<slug>` (`feat/3-device-list`), and open the pull request into `dev`, not `{{default_branch}}`.
- Commit headers follow [Conventional Commits](https://www.conventionalcommits.org/): `fix(core): keep comments when a layer moves`.
- Keep a pull request to one change, and say in its description which issue it closes (`Closes #12`).
- CI runs on the pull request and has to pass before it is merged. Don't rebase a branch after review starts; to catch up with `dev`, merge `dev` into it.

## Licence

By contributing you agree that your contribution is licensed under the [{{license_name}}](LICENSE), like the rest of the project.
