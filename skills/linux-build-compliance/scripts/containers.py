#!/usr/bin/env python3
"""Podman use that is not rootless, not pinned or not confined.

  PODMAN-01  `sudo podman`, or Docker (`docker run|build|...`) where Podman does it rootless
  PODMAN-02  an image named by a short name (`debian:trixie`): no registry
  PODMAN-03  a base image not pinned by digest (`@sha256:`)
  PODMAN-04  `--privileged`
  PODMAN-05  the Podman or Docker socket mounted into a container
  PODMAN-06  a bind mount of a host path without the `z` or `Z` SELinux label
  PODMAN-07  SELinux separation or seccomp turned off (`label=disable`, `seccomp=unconfined`, `unmask=ALL`)
  PODMAN-08  the host network (`--network=host`)
  PODMAN-09  a broad capability added (`--cap-add=ALL`, `SYS_ADMIN`)

Images are read from `FROM` in Containerfiles, `image:`/`container:` in
workflows, and `podman run|create|pull`. An image named by a variable cannot
be judged and passes; so does a `localhost/` image for PODMAN-03, since it is
built locally.

    containers.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

ENGINES = ("podman", "docker")
SUBCOMMANDS = {"run", "create", "build", "pull", "push", "exec", "start", "compose", "buildx", "image", "container", "load", "save", "tag", "login"}
# options of podman run/create/pull that take a separate value
VALUE_OPTS = {
    "-v", "--volume", "-e", "--env", "--platform", "--arch", "--os", "--variant", "--name", "-w", "--workdir", "-u", "--user",
    "--userns", "--network", "--net", "--security-opt", "--cap-add", "--cap-drop", "--mount", "--tmpfs", "--entrypoint",
    "--env-file", "--label", "-l", "--memory", "-m", "--cpus", "--pull", "--device", "--hostname", "-h", "--shm-size",
    "--ulimit", "--secret", "--annotation", "--pod", "--volumes-from", "--uidmap", "--gidmap", "--log-driver", "--log-opt",
    "--tz", "--stop-signal", "--stop-timeout", "--timeout", "--group-add", "-p", "--publish", "--add-host", "--dns", "--ipc",
    "--pid", "--uts", "--cgroupns", "--restart", "--umask", "--authfile", "--cert-dir", "--creds", "--decryption-key",
    "--cidfile", "--conmon-pidfile", "--memory-swap", "--cpuset-cpus", "--health-cmd", "--sdnotify", "--expose", "--label-file",
}
IMAGE = re.compile(r"^[a-z0-9][a-z0-9._/-]*(?::[\w][\w.-]*)?(?:@sha256:[0-9a-f]{64})?$")
SYSTEM = ("/proc", "/sys", "/dev", "/run", "/usr", "/etc", "/var/run", "/var/lib", "/boot")
SOCKET = re.compile(r"(?:docker|podman)\.sock\b")


def qualified(image):
    first = image.split("/", 1)[0]
    return "/" in image and ("." in first or ":" in first or first == "localhost")


def judge_image(report, src, line, image, base):
    """PODMAN-02/03 for a literal image reference."""
    if not image or "$" in image or "{" in image or image == "scratch" or not IMAGE.match(image) or src.documented(line):
        return
    if not qualified(image):
        report.add(src.path, line, "PODMAN-02", f'image "{image}" is a short name; name its registry (e.g. "docker.io/library/{image}")')
    elif base and "@sha256:" not in image and not image.startswith("localhost/"):
        report.add(src.path, line, "PODMAN-03", f'image "{image}" is not pinned by digest; append "@sha256:<digest>"')


def run_image(words):
    """The image argument of `podman run|create|pull ...` words (after the subcommand), or None."""
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--":
            return words[i + 1] if i + 1 < len(words) else None
        if w.startswith("-"):
            if "=" not in w and w in VALUE_OPTS:
                i += 1
            i += 1
            continue
        return w
    return None


def option_values(words, names):
    """Values of the options `names` in words, both `--opt value` and `--opt=value`."""
    out = []
    for i, w in enumerate(words):
        for n in names:
            if w == n and i + 1 < len(words):
                out.append(words[i + 1])
            elif w.startswith(n + "="):
                out.append(w[len(n) + 1:])
    return out


def host_path(src):
    return src.startswith(("/", "./", "../", "~", "$PWD", "${PWD}", "$HOME", "${HOME}", "$(pwd)", "$(pwd -P)")) or bool(re.match(r"^\$\{?\w+\}?/", src))


def check_engine(report, src, line, words, prefix):
    engine, rest = os.path.basename(words[0]), words[1:]
    sub = next((w for w in rest if not w.startswith("-")), None)
    if sub not in SUBCOMMANDS:
        return
    if not src.documented(line):
        if engine == "docker":
            report.add(src.path, line, "PODMAN-01", f"docker {sub}: use rootless podman (no root daemon)")
        elif "sudo" in prefix:
            report.add(src.path, line, "PODMAN-01", "sudo podman: run podman rootless, as your user")
    args = rest[rest.index(sub) + 1:]
    if sub in ("run", "create", "pull"):
        judge_image(report, src, line, run_image(args), base=True)
    check_options(report, src, line, args)
    if sub in ("run", "create") and engine == "podman" and not src.documented(line):
        for v in option_values(args, ("-v", "--volume")):
            parts = v.split(":")
            if len(parts) < 2 or not host_path(parts[0]) or parts[0].startswith(SYSTEM) or SOCKET.search(v):
                continue
            opts = parts[2].split(",") if len(parts) > 2 else []
            if "z" not in opts and "Z" not in opts:
                report.add(src.path, line, "PODMAN-06", f'bind mount "{v}" has no SELinux label; add ":z" (shared) or ":Z" (private)')
        for v in option_values(args, ("--mount",)):
            if "type=bind" in v and "relabel=" not in v and not SOCKET.search(v):
                report.add(src.path, line, "PODMAN-06", f'bind mount "{v}" has no SELinux label; add "relabel=shared" or "relabel=private"')


def check_options(report, src, line, words):
    """PODMAN-04/05/07/08/09 over option words (of a podman command or a workflow's `options:`)."""
    if src.documented(line):
        return
    joined = " ".join(words)
    if any(w == "--privileged" or w == "--privileged=true" for w in words):
        report.add(src.path, line, "PODMAN-04", "--privileged: give the build only what it needs (a device, a capability)")
    for v in option_values(words, ("-v", "--volume", "--mount")):
        if SOCKET.search(v):
            report.add(src.path, line, "PODMAN-05", f'"{v}" mounts the container engine socket: whoever reaches it is root on the host')
    for v in option_values(words, ("--security-opt",)):
        if re.match(r"(?:label[=:]disable|seccomp[=:]unconfined|apparmor[=:]unconfined|unmask[=:]ALL)$", v):
            report.add(src.path, line, "PODMAN-07", f'--security-opt {v} turns off confinement; label bind mounts with ":z" instead')
    if re.search(r"--net(?:work)?[= ]host\b", joined):
        report.add(src.path, line, "PODMAN-08", "--network=host: use the default network, or --network=none for the compile step")
    for v in option_values(words, ("--cap-add",)):
        if v.upper() in ("ALL", "SYS_ADMIN", "CAP_SYS_ADMIN"):
            report.add(src.path, line, "PODMAN-09", f"--cap-add={v}: add only the one capability the build needs")


def scan(paths):
    report = common.Report()
    for src in common.sources(paths, {"shell", "container", "workflow"}):
        stages = set()
        for line, cmd in src.commands:
            if src.kind == "container":
                m = re.match(r"(?i)FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", cmd)
                if m:
                    image = m.group(1)
                    if image.lower() not in stages:
                        judge_image(report, src, line, image, base=True)
                    if m.group(2):
                        stages.add(m.group(2).lower())
                    continue
            if src.kind == "workflow":
                m = re.match(r"^-?\s*(?:image|container):\s*['\"]?([^\s'\"#]+)", cmd)
                if m and m.group(1) not in ("|", ">"):
                    judge_image(report, src, line, m.group(1), base=True)
                m = re.match(r"^options:\s*(.*)$", cmd)
                if m:
                    check_options(report, src, line, common.tokens(m.group(1)))
                if re.match(r"^-\s*['\"]?/(?:var/)?run/.*(?:docker|podman)\.sock", cmd) and not src.documented(line):
                    report.add(src.path, line, "PODMAN-05", "the container engine socket is mounted into the job: whoever reaches it is root on the host")
        for line, cmd in src.shell():
            for engine in ENGINES:
                for words, prefix in common.invocations(cmd, engine):
                    check_engine(report, src, line, words, prefix)
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
