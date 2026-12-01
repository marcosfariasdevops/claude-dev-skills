# why: one image for the CI job and the dev toolbox (scripts/dev/box), so both run the same tools.
# scripts/ci/image.sh builds it on the runner's host; bump the image tag in .forgejo/workflows/ci.yml with any change here.
# standard:begin base
FROM registry.fedoraproject.org/fedora-toolbox:45
RUN dnf install -y --setopt=install_weak_deps=False git gitleaks && dnf clean all
# standard:end base
{{include:blocks/containerfile}}
