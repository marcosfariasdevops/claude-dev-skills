"""Shared helpers for the gnome-compliance checks: find files, read GtkBuilder
`.ui` and Blueprint `.blp` files into one widget tree, print findings.

A `Widget` has a normalized type (`GtkButton`, `AdwHeaderBar`, the parent type
for a template), its line, its properties, style classes, accessibility
properties, Pango attributes and children. Menu items are widgets of type
`menu-item` with `label` and `icon` properties."""

import os
import re
import sys
import xml.parsers.expat

SKIP_DIRS = {"build", "target", ".git", "node_modules", ".flatpak-builder", "_build", "builddir", "dist", "subprojects", "vendor", "third_party"}
CODE = (".c", ".h", ".rs", ".py", ".vala", ".js", ".ts", ".cpp", ".cc")


def files(paths, exts):
    for root in paths:
        if os.path.isfile(root):
            if root.endswith(exts):
                yield root
            continue
        for d, dirs, names in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith("."))
            for f in sorted(names):
                if f.endswith(exts):
                    yield os.path.join(d, f)


def is_test(path):
    p = "/" + path.replace(os.sep, "/")
    return bool(re.search(r"/(tests?|testsuite)/", p)) or os.path.basename(path).startswith("test_")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


class Prop:
    """A property value: `text` is the string literal (None for bindings,
    identifiers and numbers, which are in `raw`), `translatable` whether it is
    marked for translation."""

    def __init__(self, raw, line, text=None, translatable=False):
        self.raw, self.line, self.text, self.translatable = raw, line, text, translatable

    def number(self):
        try:
            return float(self.raw)
        except (TypeError, ValueError):
            return None


class Widget:
    def __init__(self, kind, line, parent=None, slot=None):
        self.type, self.line, self.parent, self.slot = kind, line, parent, slot
        self.props, self.a11y, self.attributes = {}, {}, {}
        self.classes = []  # (name, line)
        self.children = []
        if parent is not None:
            parent.children.append(self)

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    def text(self, name):
        p = self.props.get(name)
        return p.text if p else None

    def is_a(self, *suffixes):
        return any(self.type == s or self.type.endswith(s) for s in suffixes)


def norm_type(name):
    """`Gtk.Button` and `GtkButton` -> `GtkButton`; `$MyWidget` -> `MyWidget`."""
    name = name.lstrip("$")
    m = re.fullmatch(r"(Gtk|Adw|Gio|GLib|GObject|Pango)\.(\w+)", name)
    return m.group(1) + m.group(2) if m else name.replace(".", "")


def norm_prop(name):
    return name.replace("_", "-")


# ---------------------------------------------------------------- GtkBuilder

def parse_ui(text):
    """The widgets of a GtkBuilder file: a list of roots."""
    roots, stack = [], []  # stack of (tag, widget or None, child type)
    state = {"prop": None, "buf": [], "where": None}
    p = xml.parsers.expat.ParserCreate()

    def current():
        for _, w, _ in reversed(stack):
            if w is not None:
                return w
        return None

    def start(tag, attrs):
        line = p.CurrentLineNumber
        parent = current()
        w = None
        if tag in ("object", "template"):
            kind = attrs.get("parent", attrs.get("class", "")) if tag == "template" else attrs.get("class", "")
            slot = stack[-1][2] if stack and stack[-1][0] == "child" else None
            w = Widget(norm_type(kind), line, parent, slot)
            if parent is None:
                roots.append(w)
        elif tag in ("menu", "section", "submenu"):
            w = Widget(tag, line, parent)
            if parent is None:
                roots.append(w)
        elif tag == "item" and stack and stack[-1][0] in ("menu", "section", "submenu"):
            w = Widget("menu-item", line, parent)
        elif tag in ("property", "attribute", "item") and parent is not None:
            where = "props"
            if any(t == "accessibility" for t, *_ in stack):
                where = "a11y"
            if tag == "attribute" and any(t == "attributes" for t, *_ in stack):
                parent.attributes[attrs.get("name", "")] = Prop(attrs.get("value"), line)
                stack.append((tag, None, None))
                return
            state.update(prop=(where, norm_prop(attrs.get("name", "item")), line, attrs.get("translatable") in ("yes", "true", "1")), buf=[])
        elif tag == "class" and parent is not None and stack and stack[-1][0] == "style":
            parent.classes.append((attrs.get("name", ""), line))
        elif tag == "relation" and parent is not None:
            state.update(prop=("a11y", attrs.get("name", ""), line, False), buf=[])
        stack.append((tag, w, attrs.get("type")))

    def end(tag):
        stack.pop()
        if state["prop"] and tag in ("property", "attribute", "item", "relation"):
            where, name, line, tr = state["prop"]
            w = current()
            value = "".join(state["buf"])
            if w is not None:
                target = getattr(w, where)
                if tag == "item":  # GtkStringList items
                    name = f"item{len([k for k in target if k.startswith('item')])}"
                target[name] = Prop(value, line, value, tr)
            state["prop"] = None

    def data(d):
        if state["prop"]:
            state["buf"].append(d)

    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, data
    try:
        p.Parse(text, True)
    except xml.parsers.expat.ExpatError:
        pass
    return roots


# ---------------------------------------------------------------- Blueprint

TOKEN = re.compile(r"""
    (?P<ws>\s+) | (?P<comment>//[^\n]*|/\*.*?\*/) |
    (?P<string>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*') |
    (?P<num>-?\d+(?:\.\d+)?) |
    (?P<ident>\$?[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)*) |
    (?P<op>=>|[{}()\[\]:;,|.<>=!?+*/-]|.)""", re.X | re.S)


def tokens(text):
    out, line = [], 1
    for m in TOKEN.finditer(text):
        kind = m.lastgroup
        if kind not in ("ws", "comment"):
            out.append((kind, m.group(), line))
        line += m.group().count("\n")
    return out


def unquote(s):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s[1:-1])


def is_type(tok):
    kind, value, _ = tok
    return kind == "ident" and (value.startswith("$") or re.match(r"[A-Z]\w*(?:\.[A-Z]\w*)?$", value) is not None)


def blp_type(name):
    """Blueprint drops the `Gtk.` namespace: `Button` is `Gtk.Button`."""
    return norm_type(name if "." in name or name.startswith("$") else "Gtk." + name)


class Blp:
    def __init__(self, text):
        self.t = tokens(text)
        self.i = 0
        self.roots = []

    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ("eof", "", self.t[-1][2] if self.t else 1)

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def skip_balanced(self):
        """At an opening bracket: skip to after its match."""
        depth = 0
        while self.peek()[0] != "eof":
            v = self.next()[1]
            if v in "([{":
                depth += 1
            elif v in ")]}":
                depth -= 1
                if depth <= 0:
                    return

    def skip_statement(self):
        while self.peek()[0] != "eof" and self.peek()[1] not in (";", "}"):
            if self.peek()[1] in "([{":
                self.skip_balanced()
            else:
                self.next()
        if self.peek()[1] == ";":
            self.next()

    def parse(self):
        while self.peek()[0] != "eof":
            tok = self.peek()
            if tok[1] == "using":
                self.skip_statement()
            elif tok[1] == "template":
                self.next()
                line = tok[2]
                name = None
                while self.peek()[1] not in ("{", ":") and self.peek()[0] != "eof":
                    name = self.next()[1]
                if self.peek()[1] == ":":
                    self.next()
                    name = self.next()[1]
                w = Widget(blp_type(name or "Template"), line)
                self.roots.append(w)
                self.block(w)
            elif tok[1] == "menu":
                self.menu(None)
            elif is_type(tok):
                self.roots.append(self.obj(None, None))
            else:
                self.next()
        return self.roots

    def obj(self, parent, slot):
        _, kind, line = self.next()
        w = Widget(blp_type(kind), line, parent, slot)
        if self.peek()[0] == "ident" and self.peek(1)[1] == "{":
            self.next()  # id
        if self.peek()[1] == "{":
            self.block(w)
        return w

    def value(self):
        """A property value: returns Prop, or a Widget for an object value."""
        kind, v, line = self.peek()
        if kind == "ident" and v in ("_", "C_") and self.peek(1)[1] == "(":
            self.next()
            self.next()
            strings = []
            while self.peek()[1] != ")" and self.peek()[0] != "eof":
                k, s, _ = self.next()
                if k == "string":
                    strings.append(unquote(s))
            self.next()
            return Prop(strings[-1] if strings else "", line, strings[-1] if strings else "", True)
        if kind == "string":
            self.next()
            return Prop(v, line, unquote(v), False)
        if is_type(self.peek()) and (self.peek(1)[1] == "{" or (self.peek(1)[0] == "ident" and self.peek(2)[1] == "{")):
            return None  # an object; the caller parses it
        raw = []
        while self.peek()[1] not in (";", "}", ",", "]") and self.peek()[0] != "eof":
            if self.peek()[1] in "([{":
                start = self.i
                self.skip_balanced()
                raw.append(" ".join(t[1] for t in self.t[start:self.i]))
            else:
                raw.append(self.next()[1])
        return Prop(" ".join(raw), line)

    def block(self, w):
        self.next()  # {
        while self.peek()[0] != "eof" and self.peek()[1] != "}":
            tok = self.peek()
            nxt = self.peek(1)
            if tok[1] == "[":
                start = self.i
                self.skip_balanced()
                slot = " ".join(t[1] for t in self.t[start + 1:self.i - 1])
                if is_type(self.peek()):
                    self.obj(w, slot)
            elif is_type(tok):
                self.obj(w, None)
            elif tok[1] == "styles" and nxt[1] == "[":
                self.next()
                self.next()
                while self.peek()[1] != "]" and self.peek()[0] != "eof":
                    k, s, line = self.next()
                    if k == "string":
                        w.classes.append((unquote(s), line))
                self.next()
            elif tok[1] in ("accessibility", "attributes", "layout") and nxt[1] == "{":
                self.next()
                self.props_into(getattr(w, {"accessibility": "a11y", "attributes": "attributes", "layout": "props"}[tok[1]]))
            elif tok[1] == "menu":
                self.menu(w)
            elif tok[1] == "responses" and nxt[1] == "[":
                self.next()
                self.next()
                n = 0
                while self.peek()[1] != "]" and self.peek()[0] != "eof":
                    if self.peek()[0] == "ident" and self.peek(1)[1] == ":":
                        self.next()
                        self.next()
                        p = self.value()
                        if isinstance(p, Prop):
                            w.props[f"response{n}"] = p
                            n += 1
                    else:
                        self.next()
                self.next()
            elif tok[1] in ("strings", "items") and nxt[1] == "[":
                self.next()
                self.next()
                n = 0
                while self.peek()[1] != "]" and self.peek()[0] != "eof":
                    if self.peek()[1] == ",":
                        self.next()
                        continue
                    p = self.value()
                    if isinstance(p, Prop):
                        w.props[f"item{n}"] = p
                        n += 1
                    elif self.peek()[0] != "eof":
                        self.next()
                self.next()
            elif tok[0] == "ident" and nxt[1] == ":":
                self.next()
                self.next()
                p = self.value()
                if p is None:
                    self.obj(w, tok[1])
                else:
                    w.props[norm_prop(tok[1])] = p
                if self.peek()[1] == ";":
                    self.next()
            elif tok[0] == "ident" and nxt[1] == "{":
                self.next()
                self.block(Widget(tok[1], tok[2], w))  # setters, condition blocks, ...
            elif tok[0] == "ident" and nxt[1] == "=>":
                self.skip_statement()
            else:
                if tok[1] in "([":
                    self.skip_balanced()
                else:
                    self.next()
                if self.peek()[1] == ";":
                    self.next()
        self.next()  # }

    def props_into(self, target):
        self.next()  # {
        while self.peek()[0] != "eof" and self.peek()[1] != "}":
            tok = self.peek()
            if tok[0] == "ident" and self.peek(1)[1] == ":":
                self.next()
                self.next()
                p = self.value()
                if p is not None:
                    target[norm_prop(tok[1])] = p
                else:
                    self.skip_statement()
                if self.peek()[1] == ";":
                    self.next()
            elif tok[1] in "([{":
                self.skip_balanced()
            else:
                self.next()
        self.next()

    def menu(self, parent):
        _, _, line = self.next()  # menu / section / submenu
        if self.peek()[0] == "ident":
            self.next()
        w = Widget("menu", line, parent)
        if parent is None:
            self.roots.append(w)
        if self.peek()[1] == "{":
            self.menu_block(w)

    def menu_block(self, w):
        self.next()  # {
        while self.peek()[0] != "eof" and self.peek()[1] != "}":
            tok = self.peek()
            if tok[1] in ("section", "submenu") and self.peek(1)[1] in ("{",) or (tok[1] in ("section", "submenu") and self.peek(2)[1] == "{"):
                self.next()
                if self.peek()[0] == "ident":
                    self.next()
                self.menu_block(Widget(tok[1], tok[2], w))
            elif tok[1] == "item" and self.peek(1)[1] == "(":
                self.next()
                item = Widget("menu-item", tok[2], w)
                self.next()  # (
                args = []
                while self.peek()[1] != ")" and self.peek()[0] != "eof":
                    if self.peek()[1] == ",":
                        self.next()
                        continue
                    p = self.value()
                    if isinstance(p, Prop):
                        args.append(p)
                    else:
                        self.next()
                self.next()
                for name, p in zip(("label", "action", "icon"), args):
                    item.props[name] = p
            elif tok[1] == "item" and self.peek(1)[1] == "{":
                self.next()
                self.props_into(Widget("menu-item", tok[2], w).props)
            elif tok[0] == "ident" and self.peek(1)[1] == ":":
                self.next()
                self.next()
                p = self.value()
                if isinstance(p, Prop):
                    w.props[norm_prop(tok[1])] = p
                if self.peek()[1] == ";":
                    self.next()
            else:
                self.next()
        self.next()


def parse_blp(text):
    try:
        return Blp(text).parse()
    except IndexError:
        return []


# ---------------------------------------------------------------- sources

class Source:
    """A `.ui` or `.blp` file read once, with its widget tree."""

    def __init__(self, path):
        self.path = path
        self.raw = read(path)
        self.lines = self.raw.split("\n")
        self.roots = parse_blp(self.raw) if path.endswith(".blp") else parse_ui(self.raw)

    def widgets(self):
        for r in self.roots:
            yield from r.walk()

    def documented(self, line):
        """True when the line, or the comment lines directly above it, say `why:`."""
        return documented(self.lines, line)


WHY = re.compile(r"(?://|/\*|<!--|#).*\bwhy:")


def documented(lines, line):
    n = line
    if 0 < n <= len(lines) and WHY.search(lines[n - 1]):
        return True
    while n > 1 and re.match(r"\s*(?://|/\*|\*|<!--|#)", lines[n - 2]):
        n -= 1
        if WHY.search(lines[n - 1]):
            return True
    return False


def ui_files(paths):
    for path in files(paths, (".ui", ".blp")):
        if not is_test(path):
            yield path


def sources(paths):
    for path in ui_files(paths):
        yield Source(path)


def code_files(paths):
    for path in files(paths, CODE):
        if not is_test(path):
            yield path


def strip_code(text):
    """Blank out comments (keeping strings and line numbers) in C-like and Python code."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("//", i) or (text[i] == "#" and (i == 0 or text[i - 1] in "\n \t")):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif text[i] in "\"'":
            q = text[i]
            j = i + 1
            while j < n and text[j] != q and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(text[i:j])
            i = j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


class Report:
    def __init__(self):
        self.findings = []

    def add(self, path, line, rule, message):
        """`path` "" is a finding about the project as a whole (no file, no line)."""
        self.findings.append((path, line, rule, message))

    def emit(self, out=None):
        out = out or sys.stdout
        for path, line, rule, message in sorted(set(self.findings)):
            where = f"{path}:{line}" if path else "(project)"
            print(f"{where}: {rule} {message}", file=out)
        return 1 if self.findings else 0


def main_paths(argv):
    return argv or ["."]
