"""Shared helpers for the kde-compliance checks: find QML files, strip
comments (and strings), walk QML objects and their attributes, print findings."""

import os
import re
import sys

SKIP_DIRS = {"build", "target", ".git", "node_modules", ".flatpak-builder", "_build", "dist"}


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
    return bool(re.search(r"/(tests?|autotests)/", p)) or os.path.basename(path).startswith("tst_")


def qml_files(paths):
    for path in files(paths, (".qml",)):
        if not is_test(path):
            yield path


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def strip(text, keep_strings=False):
    """Blank out comments (and string contents unless keep_strings), keeping
    offsets and line numbers so findings point at the real line."""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif c in "\"'`":
            j = i + 1
            while j < n and text[j] != c and (c == "`" or text[j] != "\n"):
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            seg = text[i:j]
            out.append(seg if keep_strings else c + re.sub(r"[^\n]", " ", seg[1:-1]) + (c if len(seg) > 1 else ""))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def balanced(text, open_at):
    """Given the index of an opening bracket, return the index after its match."""
    depth = 0
    for j in range(open_at, len(text)):
        if text[j] in "([{":
            depth += 1
        elif text[j] in ")]}":
            depth -= 1
            if depth == 0:
                return j + 1
    return len(text)


def split_args(inner):
    """Split top-level comma-separated arguments; yields (start, arg)."""
    depth, start = 0, 0
    for j, c in enumerate(inner + ","):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            arg = inner[start:j]
            if arg.strip():
                yield start + (len(arg) - len(arg.lstrip())), arg.strip()
            start = j + 1


OBJ = re.compile(r"(?<![\w.])([A-Z]\w*(?:\.[A-Z]\w*)*)\s*\{")
ATTR = re.compile(r"[ \t]*((?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*)[ \t]*:(?!:)")


class Obj:
    """A QML object `Type { ... }`: its type, offsets and direct attributes."""

    def __init__(self, code, kind, start, open_at, end):
        self.code, self.type, self.start, self.open, self.end = code, kind, start, open_at, end
        self.attrs = {}  # name -> (value_start, value_end)
        self.order = []  # attribute names in source order
        self.children = []  # (start, open) of objects directly in the body
        depth, i, line_start = 0, open_at + 1, True
        while i < end - 1:
            c = code[i]
            if depth == 0 and line_start:
                m = ATTR.match(code, i)
                if m and not re.match(r"(?:property|signal|function|required|readonly|default|import|on)$", m.group(1)) and not code[m.end():m.end() + 1] == "=":
                    v = m.end()
                    j = v
                    while j < end - 1 and code[j] not in "\n;":
                        if code[j] in "([{":
                            j = balanced(code, j)
                        else:
                            j += 1
                    if m.group(1) not in self.attrs:
                        self.order.append(m.group(1))
                    self.attrs[m.group(1)] = (v, j)
                    i, line_start = j, False
                    continue
                m = re.match(r"[ \t]*(?:readonly\s+|required\s+|default\s+)*property\s+[\w<>.]+\s+(\w+)\s*:", code[i:end])
                if m:
                    self.order.append("property " + m.group(1))
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth -= 1
            if c in "\n;{":
                line_start = True
            elif not c.isspace():
                line_start = False
            i += 1

    def value(self, name, text=None):
        """The attribute's value text (from `text`, e.g. the copy with strings kept)."""
        if name not in self.attrs:
            return None
        a, b = self.attrs[name]
        return (text or self.code)[a:b].strip()

    def has(self, *names):
        return any(n in self.attrs for n in names)

    def short(self):
        return self.type.rsplit(".", 1)[-1]


def objects(code):
    """Every QML object in `code` (comments and strings blanked), outermost first."""
    out = []
    for m in OBJ.finditer(code):
        k = m.start() - 1
        while k >= 0 and code[k] in " \t":
            k -= 1
        if k >= 0 and code[k] not in ":{};[,\n":
            continue
        if re.search(r"\b(?:function|if|else|for|while|switch|return|=>)\s*[\w.()]*\s*$", code[max(0, m.start() - 40):m.start()]):
            continue
        open_at = m.end() - 1
        out.append(Obj(code, m.group(1), m.start(), open_at, balanced(code, open_at)))
    return out


class Source:
    """A QML file read once: raw text, code (no comments/strings), and the
    copy that keeps strings but not comments, all with the same offsets."""

    def __init__(self, path):
        self.path = path
        self.raw = read(path)
        self.code = strip(self.raw)
        self.text = strip(self.raw, keep_strings=True)
        self.lines = self.raw.split("\n")
        self._objects = None

    @property
    def objects(self):
        if self._objects is None:
            self._objects = objects(self.code)
        return self._objects

    def line(self, offset):
        return line_of(self.code, offset)


WHY = re.compile(r"//.*\bwhy:")


def documented(src, offset):
    """True when the line, or the comment lines directly above it, say `why:`."""
    n = src.line(offset)
    if WHY.search(src.lines[n - 1]):
        return True
    while n > 1 and src.lines[n - 2].lstrip().startswith("//"):
        n -= 1
        if WHY.search(src.lines[n - 1]):
            return True
    return False


STRING = re.compile(r"\"((?:[^\"\\\n]|\\.)*)\"|'((?:[^'\\\n]|\\.)*)'")


def literal(arg):
    """The content of a lone string literal argument, else None."""
    m = STRING.fullmatch(arg.strip())
    return None if not m else (m.group(1) if m.group(1) is not None else m.group(2))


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
