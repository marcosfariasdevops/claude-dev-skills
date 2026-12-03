#!/usr/bin/env python3
"""Print the text of a page the rules quote.

    gnomepage.py https://developer.gnome.org/hig/patterns/feedback/tooltips.html
    gnomepage.py hig/guidelines/writing-style
    gnomepage.py https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html
    gnomepage.py [--cache DIR] URL

developer.gnome.org (the HIG and the developer documentation) is built with
Sphinx, which publishes each page's reStructuredText source under
`_sources/<page>.rst.txt`; that source is printed. Any other page (libadwaita,
GTK, Flathub) is fetched as HTML and printed as plain text. `--cache DIR`
keeps each page in DIR and reads it from there next time.

Exit 1 when the page cannot be fetched.
"""

import hashlib
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

SPHINX = re.compile(r"https://developer\.gnome\.org/(hig|documentation)/(.*)$")


def resolve(url):
    """(fetch URL, is_html) for a page URL or a short `hig/...` path."""
    if not url.startswith("http"):
        url = "https://developer.gnome.org/" + url.lstrip("/")
    url = url.split("#", 1)[0]
    m = SPHINX.match(url)
    if m:
        page = m.group(2)
        page = re.sub(r"\.html$", "", page).strip("/") or "index"
        return f"https://developer.gnome.org/{m.group(1)}/_sources/{page}.rst.txt", False
    return url, True


class Text(HTMLParser):
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "pre", "tr", "br", "div", "dt", "dd", "section", "table"}
    SKIP = {"script", "style", "nav", "header", "footer"}

    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3", "h4", "h5"):
            self.out.append("#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("- ")
        elif tag == "code":
            self.out.append("`")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag == "code":
            self.out.append("`")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_text(html):
    p = Text()
    p.feed(html)
    text = re.sub(r"[ \t]+\n", "\n", "".join(p.out))
    return re.sub(r"\n{3,}", "\n\n", text)


def fetch(url, cache=None):
    """The page's text (reST source or HTML as text); None when it cannot be fetched."""
    src, is_html = resolve(url)
    path = None
    if cache:
        os.makedirs(cache, exist_ok=True)
        path = os.path.join(cache, hashlib.sha1(src.encode()).hexdigest()[:16] + ".txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return f.read()
    try:
        with urllib.request.urlopen(src, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError):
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
        print(f"gnomepage.py: cannot fetch {argv[0]}", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
