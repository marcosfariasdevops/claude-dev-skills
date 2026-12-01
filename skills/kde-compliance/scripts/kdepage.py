#!/usr/bin/env python3
"""Print the Markdown source of a develop.kde.org page (the HIG or the docs),
which is what the rules quote.

    kdepage.py https://develop.kde.org/hig/icons/
    kdepage.py hig/text_and_labels

The site is built from https://invent.kde.org/documentation/develop-kde-org;
a page `<path>/` is `content/<path>.md`, `content/<path>/_index.md` or
`content/<path>/index.md` there. Exit 1 when none of them exists.
"""

import sys
import urllib.error
import urllib.request

RAW = "https://invent.kde.org/documentation/develop-kde-org/-/raw/master/content/"


def candidates(url):
    path = url.split("develop.kde.org", 1)[-1].split("#", 1)[0].strip("/")
    return [f"{path}.md", f"{path}/_index.md", f"{path}/index.md"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    for c in candidates(argv[0]):
        try:
            with urllib.request.urlopen(RAW + c, timeout=30) as r:
                sys.stdout.write(r.read().decode("utf-8", "replace"))
                return 0
        except urllib.error.HTTPError:
            continue
    print(f"kdepage.py: no source for {argv[0]}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
