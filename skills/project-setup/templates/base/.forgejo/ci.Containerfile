# why: one image for the CI job and the dev toolbox (scripts/dev/box), so both run the same tools.
# scripts/ci/image.sh builds it on the runner's host; bump the image tag in .forgejo/workflows/ci.yml with any change here.
# With toolkit frontends (frontends in .standard.toml) it has stages: base (no toolkit), one per frontend FROM base, and a
# last one for the box; each CI job names its stage as localhost/<name>-ci-<stage>:<n> (scripts/ci/image.sh).
# standard:begin base
FROM registry.fedoraproject.org/fedora-toolbox:45 AS base
RUN dnf install -y --setopt=install_weak_deps=False git gitleaks && dnf clean all
# standard:end base
{{include:blocks/containerfile}}
