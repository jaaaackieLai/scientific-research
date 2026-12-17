"""Compile explicitly marked math into editable PowerPoint Office Math."""
import re
from copy import deepcopy

from lxml import etree as ET
from pptx.oxml.ns import qn

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
A14 = "{http://schemas.microsoft.com/office/drawing/2010/main}"
TOKENS = re.compile(r"\\[a-zA-Z]+|\\\\|\\.|[^\s]")
FUNCTIONS = {"sin", "cos", "log", "exp", "max", "min", "ln", "softmax"}
SYMBOLS = dict(alpha="α", beta="β", epsilon="ε", theta="θ", pi="π", sigma="σ",
               times="×", cdot="·", infty="∞", approx="≈", le="≤", ge="≥",
               neq="≠", to="→", in_="∈", ldots="…", pm="±", partial="∂")
SYMBOLS["in"] = SYMBOLS.pop("in_")


def node(tag, *children, val=None):
    e = ET.Element(M + tag)
    if val is not None:
        e.set(M + "val", val)
    e.extend(children)
    return e


class Formula:
    def __init__(self, source, size, color):
        self.tokens = list(reversed(TOKENS.findall(source)))
        self.props = ET.Element(qn("a:rPr"))
        if size is not None:
            self.props.set("sz", str(round(size * 100)))
        if color is not None:
            fill = ET.SubElement(self.props, qn("a:solidFill"))
            ET.SubElement(fill, qn("a:srgbClr"), val=color)
        ET.SubElement(self.props, qn("a:latin"), typeface="Cambria Math")

    def peek(self):
        return self.tokens[-1] if self.tokens else None

    def take(self, expected=None):
        token = self.peek()
        if token is None or (expected and token != expected):
            raise ValueError(f"Expected {expected or 'math token'}, got {token!r}")
        return self.tokens.pop()

    def run(self, text, normal=False):
        r = node("r")
        if normal:
            r.append(node("rPr", node("nor")))
        r.append(deepcopy(self.props))
        ET.SubElement(r, M + "t").text = text
        return r

    def structure(self, tag, *children, props=()):
        control = node("ctrlPr", deepcopy(self.props))
        return node(tag, node(tag + "Pr", *props, control), *children)

    def argument(self):
        if self.peek() != "{":
            return self.atom()
        self.take()
        children = self.sequence({"}"})
        self.take("}")
        return children

    def scripts(self):
        scripts = {}
        while self.peek() in ("_", "^"):
            key = self.take()
            if key in scripts:
                raise ValueError("Duplicate math script")
            scripts[key] = self.argument()
        return scripts

    def sequence(self, stop):
        items = []
        while self.peek() is not None and self.peek() not in stop:
            base = self.atom()
            scripts = self.scripts()
            if scripts:
                tag = "s" + ("Sub" if "_" in scripts else "") + ("Sup" if "^" in scripts else "")
                parts = [node("e", *base)]
                for key, name in (("_", "sub"), ("^", "sup")):
                    if key in scripts:
                        parts.append(node(name, *scripts[key]))
                base = [self.structure(tag, *parts)]
            items.extend(base)
        if not items:
            raise ValueError("Empty math expression")
        return items

    def atom(self):
        token = self.take()
        if token == "{":
            self.tokens.append(token)
            return self.argument()
        if token in ("(", "["):
            end = ")" if token == "(" else "]"
            body = self.sequence({end})
            self.take(end)
            return [self.structure("d", node("e", *body), props=(
                node("begChr", val=token), node("endChr", val=end)))]
        if token in ("}", ")", "]", "^", "_", "&", "\\\\"):
            raise ValueError(f"Unexpected math token {token!r}")
        if not token.startswith("\\"):
            return [self.run(token)]
        cmd = token[1:]
        if cmd in ("sum", "int"):
            limits = self.scripts()
            props = [node("chr", val="∑" if cmd == "sum" else "∫"),
                     node("limLoc", val="undOvr" if cmd == "sum" else "subSup"),
                     node("subHide", val=str(int("_" not in limits))),
                     node("supHide", val=str(int("^" not in limits)))]
            return [self.structure("nary", node("sub", *limits.get("_", [])),
                                   node("sup", *limits.get("^", [])),
                                   node("e", *self.argument()), props=props)]
        if cmd == "matrix":
            self.take("{")
            rows, cells = [], []
            while True:
                cells.append(node("e", *self.sequence({"&", "\\\\", "}"})))
                sep = self.take()
                if sep == "&":
                    continue
                if rows and len(cells) != len(rows[0]):
                    raise ValueError("Matrix rows must have equal length")
                rows.append(node("mr", *cells))
                cells = []
                if sep == "}":
                    break
            return [self.structure("m", *rows)]
        if cmd == "frac":
            return [self.structure("f", node("num", *self.argument()), node("den", *self.argument()))]
        if cmd == "sqrt":
            return [self.structure("rad", node("deg"), node("e", *self.argument()),
                                   props=(node("degHide", val="1"),))]
        if cmd in ("mathrm", "operatorname"):
            self.take("{")
            parts = []
            while self.peek() != "}":
                char = self.take()
                if not char.isalnum():
                    raise ValueError("Use a plain name inside " + token)
                parts.append(char)
            self.take("}")
            if not parts:
                raise ValueError("Missing function name")
            return [self.run("".join(parts), True)]
        if cmd in FUNCTIONS:
            return [self.run(cmd, True)]
        if cmd in SYMBOLS:
            return [self.run(SYMBOLS[cmd])]
        if cmd == ",":
            return [self.run("\u2009")]
        raise ValueError(f"Unsupported math command {token}")

    def build(self):
        wrapper = ET.Element(A14 + "m", nsmap={"a14": A14[1:-1], "m": M[1:-1]})
        wrapper.append(node("oMath", *self.sequence(set())))
        return wrapper


def convert_math(paragraph, size=None, color=None):
    """Replace marked spans in ordinary runs, retaining surrounding prose styles."""
    for run in list(paragraph.runs):
        parts = re.split(r"(\\[()])", run.text)
        if len(parts) == 1:
            continue
        if len(parts) % 4 != 1 or parts[1::4] != [r"\("] * (len(parts) // 4) or any(
            token != r"\)" for token in parts[3::4]
        ):
            raise ValueError("Unbalanced equation markers")
        original = run._r
        for i in range(0, len(parts), 2):
            if i % 4:
                item = Formula(parts[i], size, color).build()
            elif parts[i]:
                item = deepcopy(original)
                item.find(qn("a:t")).text = parts[i]
            else:
                continue
            original.addprevious(item)
        original.getparent().remove(original)
