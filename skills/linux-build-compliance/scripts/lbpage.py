#!/usr/bin/env python3
"""Print the text of a page the rules quote.

    lbpage.py https://reproducible-builds.org/docs/source-date-epoch/
    lbpage.py https://github.com/containers/podman/blob/main/docs/tutorials/rootless_tutorial.md
    lbpage.py [--cache DIR] URL

A github.com `blob` URL is fetched raw from raw.githubusercontent.com; a URL
ending in `.txt`, `.md` or `.rst` is printed as it is; any other page is
fetched as HTML and printed as plain text. `--cache DIR` keeps each page in
DIR and reads it from there next time.

Exit 1 when the page cannot be fetched.
"""

import hashlib
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

BLOB = re.compile(r"https://github\.com/([^/]+)/([^/]+)/blob/(.+)$")
RAW = re.compile(r"\.(?:txt|md|rst)$")
AGENT = "linux-build-compliance/1 (quote checker)"  # why: a browser-like agent gets an Anubis challenge on docs.fedoraproject.org


def resolve(url):
    """(fetch URL, is_html) for a page URL."""
    url = url.split("#", 1)[0]
    m = BLOB.match(url)
    if m:
        return f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}/{m.group(3)}", False
    return url, not RAW.search(url)


class Text(HTMLParser):
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "tr", "br", "div", "dt", "dd", "section", "table", "td", "th"}
    SKIP = {"script", "style", "nav", "footer", "noscript"}

    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.out.append("#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("- ")
        elif tag == "td":
            self.out.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_text(html):
    p = Text()
    p.feed(html)
    text = re.sub(r"[ \t]+\n", "\n", "".join(p.out))
    return re.sub(r"\n{3,}", "\n\n", text)


def fetch(url, cache=None):
    """The page's text; None when it cannot be fetched."""
    src, is_html = resolve(url)
    path = None
    if cache:
        os.makedirs(cache, exist_ok=True)
        path = os.path.join(cache, hashlib.sha1(src.encode()).hexdigest()[:16] + ".txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return f.read()
    try:
        req = urllib.request.Request(src, headers={"User-Agent": AGENT})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None
    text = html_text(body) if is_html else body
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return text


def main(argv):
    cache = None
    if len(argv) == 3 and argv[0] == "--cache":
        cache, argv = argv[1], argv[2:]
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    text = fetch(argv[0], cache)
    if text is None:
        print(f"lbpage.py: cannot fetch {argv[0]}", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
