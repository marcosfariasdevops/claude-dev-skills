#!/usr/bin/env python3
"""Build steps that run unverified code, skip verification or leak secrets.

  SEC-01  a download piped into a shell (`curl ... | sh`, `bash <(curl ...)`)
  SEC-02  signature or TLS verification turned off (`--nogpgcheck`,
          `gpgcheck=0`, `--allow-unauthenticated`, `[trusted=yes]`,
          `SigLevel = Never`, `--skippgpcheck`, `curl -k`,
          `--no-check-certificate`, `--tls-verify=false`)
  SEC-03  a secret on a command line or in an image: `--build-arg`, `ARG`,
          `ENV` or `-e NAME=value` whose name says token, secret, password
          or key

    security.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import common

FETCH = r"(?:curl|wget)\b[^|;&]*"
PIPE_SH = re.compile(FETCH + r"\|\s*(?:sudo\s+(?:-\S+\s+)*)?(?:env\s+)?(?:/(?:usr/)?bin/)?(?:ba|z|da|k)?sh\b")
SUBST_SH = re.compile(r"\b(?:ba|z|da|k)?sh\s+(?:-c\s+)?(?:<\(|[\"']?\$\()\s*(?:curl|wget)\b")
OFF = [
    (re.compile(r"--no-?gpgcheck\b"), "--nogpgcheck"),
    (re.compile(r"\bgpgcheck\s*=\s*(?:0|false|no)\b", re.I), "gpgcheck=0"),
    (re.compile(r"\brepo_gpgcheck\s*=\s*(?:0|false|no)\b", re.I), "repo_gpgcheck=0"),
    (re.compile(r"\bsslverify\s*=\s*(?:0|false|no)\b", re.I), "sslverify=0"),
    (re.compile(r"--allow-unauthenticated\b|AllowUnauthenticated\s+\"?(?:true|1)"), "--allow-unauthenticated"),
    (re.compile(r"\btrusted=yes\b"), "[trusted=yes]"),
    (re.compile(r"\bSigLevel\s*=\s*(?:Optional\s+TrustAll|Never)\b"), "SigLevel = Never"),
    (re.compile(r"--skippgpcheck\b|--skipinteg\b|--skipchecksums\b"), "makepkg --skippgpcheck/--skipinteg/--skipchecksums"),
    (re.compile(r"--no-check-certificate\b"), "--no-check-certificate"),
    (re.compile(r"--tls-verify=false\b"), "--tls-verify=false"),
    (re.compile(r"\bGIT_SSL_NO_VERIFY=\S"), "GIT_SSL_NO_VERIFY"),
    (re.compile(r"\bhttp\.sslVerify[= ]+false\b", re.I), "http.sslVerify=false"),
]
SECRET = re.compile(r"(?i)\w*(?:TOKEN|SECRET|PASSWORD|PASSWD|API_?KEY|PRIVATE_?KEY|CREDENTIAL)\w*")
CURL_BOOL = set("fsSLkvIOJgGilNqR#")


def curl_insecure(words):
    for w in words[1:]:
        if w == "--insecure" or w == "-k":
            return True
        if re.fullmatch(r"-[A-Za-z#]{2,}", w) and "k" in w and set(w[1:]) <= CURL_BOOL:
            return True
    return False


def scan(paths):
    report = common.Report()
    for src in common.sources(paths):
        for line, cmd in src.commands:
            if src.documented(line):
                continue
            if PIPE_SH.search(cmd) or SUBST_SH.search(cmd):
                report.add(src.path, line, "SEC-01", "a download runs unverified; save it, check its checksum or signature, then run it")
            for pattern, what in OFF:
                if pattern.search(cmd):
                    report.add(src.path, line, "SEC-02", f"{what} turns off verification")
            for words, _ in common.invocations(re.sub(r"^(?i:RUN)\s+", "", cmd), "curl"):
                if curl_insecure(words):
                    report.add(src.path, line, "SEC-02", "curl -k/--insecure turns off TLS verification")
            if src.kind == "container":
                m = re.match(r"(?i)(ARG|ENV)\s+(\w+)", cmd)
                if m and SECRET.fullmatch(m.group(2)):
                    report.add(src.path, line, "SEC-03", f"{m.group(1).upper()} {m.group(2)} stays in the image's history; use RUN --mount=type=secret")
                continue
            words = common.tokens(cmd)
            for i, w in enumerate(words):
                if w == "--build-arg" and i + 1 < len(words):
                    val = words[i + 1]
                elif w.startswith("--build-arg="):
                    val = w.split("=", 1)[1]
                elif w in ("-e", "--env") and i + 1 < len(words) and "=" in words[i + 1]:
                    val = words[i + 1]
                elif w.startswith("--env=") and w.count("=") >= 2:
                    val = w.split("=", 1)[1]
                else:
                    continue
                name = val.split("=", 1)[0]
                if SECRET.fullmatch(name):
                    report.add(src.path, line, "SEC-03", f'"{w.split("=")[0]} {name}=..." puts a secret on the command line; use --secret')
    return report


def main(argv):
    return scan(common.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
