#!/usr/bin/env python3
"""AppStream metainfo quality, per metainfo file (`*.metainfo.xml`,
`*.appdata.xml` and their `.in` templates):

  META-01  no `<screenshots>` with a `<screenshot>`
  META-02  no `<branding>` with a primary colour for both the light and the
           dark scheme
  META-03  no `<content_rating>`
  META-04  no `<releases>` with a `<release>` (`type="external"` passes)
  META-05  no `<developer>` with a `<name>` (`<developer_name>` is the
           deprecated form)
  META-06  the summary ends with a full stop, starts with the app name, or is
           longer than 35 characters
  META-07  no `<launchable type="desktop-id">`
  META-08  no `<url type="homepage">`, `bugtracker` or `vcs-browser`

Findings point at the `<component>` line, or at the element at fault.

    metainfo.py [paths...]
"""

import os
import re
import sys
import xml.parsers.expat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui


def parse(text):
    """[(path of tags, attrs, text, line)] for every element, in order."""
    out, stack = [], []
    p = xml.parsers.expat.ParserCreate()

    def start(tag, attrs):
        tag = tag.lstrip("_")  # <_name> in old intltool templates
        stack.append([tag, attrs, [], p.CurrentLineNumber])

    def end(tag):
        tag_, attrs, buf, line = stack.pop()
        out.append(("/".join([s[0] for s in stack] + [tag_]), attrs, "".join(buf).strip(), line))

    def data(d):
        if stack:
            stack[-1][2].append(d)

    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, data
    try:
        p.Parse(text, True)
    except xml.parsers.expat.ExpatError:
        return None
    return out


def metainfo_files(paths):
    for path in ui.files(paths, (".xml", ".in")):
        if re.search(r"\.(?:metainfo|appdata)\.xml(?:\.in)*$", os.path.basename(path)) and not ui.is_test(path):
            yield path


def scan(paths):
    report = ui.Report()
    for path in metainfo_files(paths):
        els = parse(ui.read(path))
        if not els:
            continue
        comp = next((e for e in els if e[0] == "component"), None)
        if comp is None:
            continue
        top = comp[3]

        def find(tag, **attrs):
            return [e for e in els if e[0] == "component/" + tag and all(e[1].get(k) == v for k, v in attrs.items())]

        def add(rule, msg, line=top):
            report.add(path, line, rule, msg)

        if not find("screenshots/screenshot"):
            add("META-01", "no <screenshot>; add at least one")
        schemes = {e[1].get("scheme_preference") for e in find("branding/color") if e[1].get("type") == "primary"}
        if not {"light", "dark"} <= schemes:
            add("META-02", "no light and dark primary brand colours (<branding><color type=\"primary\" scheme_preference=...>)")
        if not find("content_rating"):
            add("META-03", "no <content_rating type=\"oars-1.1\">")
        if not find("releases/release") and not any(e[1].get("type") == "external" for e in find("releases")):
            add("META-04", "no <release> in <releases>")
        if not find("developer/name"):
            old = find("developer_name")
            add("META-05", "<developer_name> is deprecated; use <developer id=...><name>" if old else "no <developer> with a <name>",
                old[0][3] if old else top)
        names = [e[2] for e in find("name") if not e[1].get("xml:lang")]
        for e in find("summary"):
            if e[1].get("xml:lang"):
                continue
            s = e[2]
            if s.endswith("."):
                add("META-06", f"summary \"{s}\" ends with a full stop", e[3])
            if names and names[0] and s.lower().startswith(names[0].lower()):
                add("META-06", f"summary \"{s}\" repeats the app name", e[3])
            if len(s) > 35:
                add("META-06", f"summary is {len(s)} characters; keep it under 35", e[3])
        if not find("launchable", type="desktop-id"):
            add("META-07", "no <launchable type=\"desktop-id\">")
        urls = {e[1].get("type") for e in find("url")}
        lacking = [t for t in ("homepage", "bugtracker", "vcs-browser") if t not in urls]
        if lacking:
            add("META-08", "no <url type=...> for " + ", ".join(lacking))
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
