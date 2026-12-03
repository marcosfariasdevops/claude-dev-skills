# why: one image for the CI job and the dev toolbox (scripts/dev/box), so both run the same tools.
# scripts/ci/image.sh builds it on the runner's host; bump the image tag in .forgejo/workflows/ci.yml with any change here.
# With toolkit frontends (frontends in .standard.toml) it has stages: base (no toolkit), one per frontend FROM base, and a
# last one for the box; each CI job names its stage as localhost/<name>-ci-<stage>:<n> (scripts/ci/image.sh).
# standard:begin base
# why: pinned by digest, so the CI image (and GitHub's rebuild of it) does not drift; to take a newer base, look up the digest of the
# tag (skopeo inspect --format '{{.Digest}}' docker://registry.fedoraproject.org/fedora-toolbox:45) and bump the image tag in ci.yml
FROM registry.fedoraproject.org/fedora-toolbox:45@sha256:d408ac24e4ebeae03bd842b9714782d5419201119f83f089a5bfe119cc6db672 AS base
# why: a pipe in a RUN fails when any command in it fails, not only the last (hadolint DL4006)
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
# why: gitleaks, and the lint of scripts/check/lint.sh: ShellCheck, hadolint and codespell from the distro
RUN dnf install -y --setopt=install_weak_deps=False git gitleaks ShellCheck hadolint codespell python3-pip curl && dnf clean all
# why: actionlint (a release binary, checked against its sha256) and zizmor (a wheel, pinned with its hash) are not packaged
RUN curl -fsSL -o /tmp/actionlint.tar.gz https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz \
 && echo '8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8  /tmp/actionlint.tar.gz' | sha256sum -c - \
 && tar -xzf /tmp/actionlint.tar.gz -C /usr/local/bin actionlint && rm /tmp/actionlint.tar.gz \
 && echo 'zizmor==1.33.1 --hash=sha256:49eb92a95347e7da58c3123e4d5b297dbb6fe8ecc328e9db68df14c08e25e151' \
      | pip install --quiet --no-cache-dir --no-deps --break-system-packages --require-hashes -r /dev/stdin
# standard:end base
{{include:blocks/containerfile}}
