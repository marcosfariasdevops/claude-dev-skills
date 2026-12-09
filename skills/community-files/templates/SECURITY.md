# Security

{{title}} TODO(community): one or two sentences on what the project can touch (privileged helpers, files, network, data it reads), so a reporter sees why a flaw matters. Please report one privately.

## Reporting a vulnerability

Use GitHub's [private vulnerability reporting](https://github.com/{{owner}}/{{repo}}/security/advisories/new) (the repository's Security tab, "Report a vulnerability"). Do not open a public issue or pull request for it.

Say what an attacker can do, on which version, and how to reproduce it. The fix and the advisory are published together, and you are credited unless you ask not to be. Expect an answer within a week; this is a one-person project, so a fix takes as long as its size asks for, and the advisory says when one is out.

These are in scope:
- TODO(community): each part an attacker could abuse, with what abusing it means (a privileged helper and its polkit actions, a local server, files the program writes, the release artefacts and their signatures).

TODO(community): where a flaw in an upstream the project drives goes (its security page), or delete this line.

## Supported versions

The project is before 1.0. Only the latest release gets security fixes.
