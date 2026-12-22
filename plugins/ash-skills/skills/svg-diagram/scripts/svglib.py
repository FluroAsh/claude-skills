"""svglib: hand-built diagrams as accessible, theme-aware SVG.

Each diagram is a short Python file under diagrams/<collection>/ that places boxes, arrows and
labels by hand on a fixed grid. Coordinates are explicit on purpose: the diagrams change rarely and
a reader of the source should see exactly where everything sits. build.py runs the definitions.

What every SVG gets from here:
- one palette with semantic colour classes, light and dark (the dark block follows the OS in
  Obsidian; inline_svgs.py rewrites it to follow a doc's theme toggle);
- role="img", an aria-label and a matching <title> (svg() refuses an empty or short label);
- an arrowhead marker per edge colour;
- a rough text-fit check: box(), label() and legend() estimate text width and warn when a line
  will not fit. render_check.js does the exact check in a real browser.

Semantic classes (use where colour carries meaning):
    owned     your team's area          product   core product, customer-facing app
    external  third party, cloud, finance        neutral   backend, network, other squads
    warning   waiting, conditional, override     danger    cost, ending, failure, legacy
    planned   not built yet (dashed, product colour)
Modifiers: dashed (dashed outline), surface (surface fill, coloured stroke), strong (thicker
stroke), ghost (dimmed group), solid (solid frame).

Class names must not match a Tailwind utility (outline, border, ring, shadow, hidden, flex…): the
HTML artefacts load Tailwind's browser build, which generates page-wide rules for any utility class
it finds in the DOM, inline SVG included.
"""
import re
import sys
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

SEMANTIC = ("owned", "product", "external", "neutral", "warning", "danger")
ALIASES = {"warn": "warning"}

PALETTE = {
    "light": {
        "fg": "#1a1a18", "muted": "#646460", "surface": "#f6f3e8",
        "owned": "#3b7500", "owned-soft": "#e6f4d7",
        "product": "#0061c4", "product-soft": "#ddf0ff",
        "external": "#7a3db8", "external-soft": "#f1e8fd",
        "neutral": "#5b6b80", "neutral-soft": "#eef1f5",
        "warning": "#995c00", "warning-soft": "#fdf0d5",
        "danger": "#c2002d", "danger-soft": "#fde2e7",
    },
    "dark": {
        "fg": "#dcdce1", "muted": "#a1a1aa", "surface": "#18181b",
        "owned": "#8dbb63", "owned-soft": "#1d2c15",
        "product": "#6ba8e0", "product-soft": "#14283c",
        "external": "#a98ad6", "external-soft": "#272038",
        "neutral": "#9aa3b2", "neutral-soft": "#23262d",
        "warning": "#dba94f", "warning-soft": "#33290f",
        "danger": "#e3808f", "danger-soft": "#331a20",
    },
}

FONT = 'system-ui,-apple-system,"Segoe UI",sans-serif'
MONO = '"SF Mono",Menlo,Consolas,monospace'


def _vars(mode):
    return "".join(f"--{k}:{v};" for k, v in PALETTE[mode].items())


def _css():
    s = SEMANTIC
    rules = [
        f"svg {{ {_vars('light')} color:var(--fg); font-family:{FONT}; }}",
        f"@media (prefers-color-scheme: dark) {{ svg {{ {_vars('dark')} }} }}",
        "text { fill:currentColor; font-size:13px; }",
        ".t-b { font-weight:600; }",
        ".t-sm { font-size:11px; fill:var(--muted); }",
        ".t-msg { font-size:12px; }",
        f".t-mono {{ font-family:{MONO}; font-size:12px; }}",
        ".t-head { font-weight:600; font-size:11px; letter-spacing:.06em; text-transform:uppercase; fill:var(--muted); }",
        " ".join(f".head.{c} {{ fill:var(--{c}); }}" for c in s),
        " ".join(f".band.{c} {{ fill:var(--{c}-soft); }}" for c in s),
        ".band { stroke:none; }",
        ".box { fill:var(--surface); stroke:currentColor; stroke-opacity:.45; stroke-width:1.2; }",
        " ".join(f".box.{c} {{ fill:var(--{c}-soft); stroke:var(--{c}); stroke-opacity:1; }}" for c in s),
        ".box.planned { fill:var(--surface); stroke:var(--product); stroke-opacity:1; stroke-dasharray:5 4; }",
        ".box.surface { fill:var(--surface); }",
        ".box.strong { stroke-width:1.8; }",
        ".box.dashed, .frame.dashed { stroke-dasharray:5 4; }",
        ".ghost { opacity:.6; }",
        ".frame { fill:none; stroke:currentColor; stroke-opacity:.3; stroke-dasharray:3 4; }",
        ".frame.solid { stroke-dasharray:none; }",
        " ".join(f".frame.{c} {{ stroke:var(--{c}); stroke-opacity:.8; }}" for c in s),
        ".note { fill:var(--warning-soft); stroke:var(--warning); stroke-width:1.2; }",
        ".life { stroke:currentColor; stroke-opacity:.55; stroke-dasharray:3 4; }",
        ".edge { stroke:currentColor; stroke-opacity:.7; stroke-width:1.4; fill:none; marker-end:url(#ah); }",
        " ".join(f".edge.{c} {{ stroke:var(--{c}); stroke-opacity:1; marker-end:url(#ah-{c}); }}" for c in s),
        ".edge.dash { stroke-dasharray:5 4; }",
        ".edge.plain { marker-end:none; }",
        ".lbl-bg { fill:var(--surface); stroke:currentColor; stroke-opacity:.2; }",
        ".arrowhead { fill:currentColor; fill-opacity:.8; }",
        " ".join(f".arrowhead.{c} {{ fill:var(--{c}); fill-opacity:1; }}" for c in s),
        ".chip { stroke-width:1.5; }",
    ]
    return "\n".join("  " + r for r in rules)


def _marker(mid, cls):
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path class="{cls}" d="M0,0 L10,5 L0,10 z"/></marker>')


# --------------------------------------------------------------------------- text fit

_WARNINGS = []

_NARROW = set("il.,:;'|!()[]{} ")
_SEMI = set("fjtrI1/-\"")
_WIDE = set("mwMW@%")


def text_width(s, size=13, bold=False, mono=False, caps=False, spacing=0.0):
    """Estimate rendered width in px for system-ui (or a monospace font). Good to about ±8%."""
    if mono:
        w = len(s) * 0.6 * size
    else:
        em = 0.0
        for ch in (s.upper() if caps else s):
            if ch in _NARROW:
                em += 0.28
            elif ch in _SEMI:
                em += 0.36
            elif ch in _WIDE:
                em += 0.86
            elif ch.isupper():
                em += 0.66
            elif ch.isdigit():
                em += 0.58
            else:
                em += 0.53
        w = em * size * (1.06 if bold else 1.0)
    return w + len(s) * spacing * size


def _width_for(cls, s):
    c = cls.split()
    mono = "t-mono" in c
    if "t-head" in c:
        return text_width(s, 11, bold=True, caps=True, spacing=0.06)
    size = 11 if "t-sm" in c else 12 if ("t-msg" in c or mono) else 13
    return text_width(s, size, bold="t-b" in c, mono=mono)


def fit(s, cls, avail, where=""):
    """Record a warning when text of class cls will not fit in avail px."""
    need = _width_for(cls, s)
    if need > avail:
        _WARNINGS.append(f'fit: "{s}" needs ~{need:.0f}px, has {avail:.0f}px {where}'.rstrip())
    return need


# --------------------------------------------------------------------------- primitives


def e(s):
    return escape(str(s), {'"': "&quot;"})


def _cls(cls):
    return " ".join(ALIASES.get(t, t) for t in cls.split())


def text(x, y, s, cls="t-sm", anchor="start", style=""):
    st = f' style="{style}"' if style else ""
    # Keep leading spaces (e.g. indented code); SVG strips them otherwise.
    sp = ' xml:space="preserve"' if s != s.lstrip(" ") else ""
    return f'<text class="{_cls(cls)}" x="{x:g}" y="{y:g}" text-anchor="{anchor}"{st}{sp}>{e(s)}</text>'


def rich(x, y, parts, cls="", anchor="start"):
    """One line of mixed styles: parts is a list of (text, class or None)."""
    spans = "".join(f'<tspan class="{c}">{e(t)}</tspan>' if c else e(t) for t, c in parts)
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}">{spans}</text>'


def rect(x, y, w, h, cls="box", rx=8, style=""):
    st = f' style="{style}"' if style else ""
    return f'<rect class="{_cls(cls)}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"{st}/>'


def box(x, y, w, h, cls, title, lines=(), rx=8, anchor="middle", title_cls="t-b", extra="", pad=6):
    """A rounded box with a vertically centred title and muted sub-lines. cls: semantic + modifiers."""
    out = [f'<rect class="box {_cls(cls)}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"{extra}/>']
    n = len(lines)
    block = 13 + (n * 14 + 2 if n else 0)
    if block > h - 4:
        _WARNINGS.append(f'fit: box "{title}" holds {n + 1} lines in {h}px height')
    ty = y + (h - block) / 2 + 11
    tx = x + w / 2 if anchor == "middle" else x + 12
    avail = w - 2 * pad if anchor == "middle" else w - 12 - pad
    where = f'(box "{title}")'
    fit(title, title_cls, avail, where)
    out.append(f'<text class="{title_cls}" x="{tx:g}" y="{ty:g}" text-anchor="{anchor}">{e(title)}</text>')
    for i, ln in enumerate(lines):
        fit(ln, "t-sm", avail, where)
        out.append(f'<text class="t-sm" x="{tx:g}" y="{ty + 16 + i * 14:g}" text-anchor="{anchor}">{e(ln)}</text>')
    return "\n".join(out)


def path(points):
    """'M x,y L x,y …' from a list of (x, y) points."""
    return "M" + " L".join(f"{x:g},{y:g}" for x, y in points)


def edge(d, cls=""):
    """An arrow. d is an SVG path string or a list of points. cls: dash, plain or a semantic colour."""
    if not isinstance(d, str):
        d = path(d)
    c = ("edge " + _cls(cls)).strip()
    return f'<path class="{c}" d="{d}"/>'


ICONS = None  # <diagrams>/icons, set by build.py


def icon(name, x, y, size=24, colour="fg", weight=None):
    """A real icon, inlined from <diagrams>/icons/<name>.svg with its top-left at x, y.

    colour is a palette name (fg, muted, or a semantic class) and replaces the file's currentColor.
    weight is the line thickness in px, for a line icon drawn large.
    """
    src = Path(ICONS or "icons") / f"{name}.svg"
    if not src.is_file():
        raise FileNotFoundError(f"No icon at {src}. List what there is with: find -L {src.parent} -name '*.svg'")
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE[^>]*>|<!--.*?-->|<title>.*?</title>", "", src.read_text(encoding="utf-8"), flags=re.S)
    root, body = re.search(r"<svg\b([^>]*)>(.*)</svg>", s, re.S).groups()
    attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', root))
    attrs.setdefault("viewBox", f'0 0 {attrs.get("width", 24)} {attrs.get("height", 24)}')
    keep = "".join(f' {k}="{v}"' for k, v in attrs.items()
                   if k == "viewBox" or k == "fill" or k.startswith("stroke"))
    if weight:
        scale = float(attrs["viewBox"].split()[2]) / size
        keep = re.sub(r' stroke-width="[^"]*"', "", keep) + f' stroke-width="{weight * scale:g}"'
    # ids are page-wide, so the same icon twice (or two exports) would share a clip path or gradient.
    ns = re.sub(r"\W", "-", f"{name}-{x:g}-{y:g}-")
    body = re.sub(r'(\bid="|url\(#|href="#)', lambda m: m[1] + ns, body.replace("xlink:href", "href"))
    if "<style" in body:  # its rules are page-wide too, so rename the classes they use
        for c in {c for v in re.findall(r'\bclass="([^"]*)"', body) for c in v.split()}:
            body = re.sub(rf"(?<![\w-]){re.escape(c)}(?![\w-])", ns + c, body)
    return (f'<svg class="icon" x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}"{keep} '
            f'style="color:var(--{ALIASES.get(colour, colour)})">{body.strip()}</svg>')


def label(x, y, s, w=None, cls="t-sm"):
    """Text on a small background pill, centred at x with its baseline at y."""
    need = _width_for(cls, s)
    w = w or round(need * 1.08 + 14)
    if need > w - 6:
        _WARNINGS.append(f'fit: label "{s}" needs ~{need:.0f}px, pill is {w}px')
    h = 17 if "t-sm" in cls else 18
    return (f'<rect class="lbl-bg" x="{x - w / 2:g}" y="{y - h + 5:g}" width="{w:g}" height="{h}" rx="4"/>'
            f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="middle">{e(s)}</text>')


def frame(x, y, w, h, cls="", rx=12):
    c = ("frame " + _cls(cls)).strip()
    return f'<rect class="{c}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>'


def grid(n, cols, pw, ph, margin=16, gap=16):
    """Small multiples: the top-left corner of each of n equal panels, row by row, and the (width, height) they fill."""
    cells = [(margin + (i % cols) * (pw + gap), margin + (i // cols) * (ph + gap)) for i in range(n)]
    rows = -(-n // cols)
    return cells, (cols * pw + (cols - 1) * gap + 2 * margin, rows * ph + (rows - 1) * gap + 2 * margin)


def panel(x, y, w, h, title, wrap=32):
    """Small multiples: one panel's frame and its centred title, which starts at the same height in every panel."""
    lines = textwrap.wrap(title, wrap)
    if len(lines) > 2:
        _WARNINGS.append(f'fit: panel title "{title}" wraps to {len(lines)} lines; two is the limit')
    for ln in lines:
        fit(ln, "t-b", w - 12, f'(panel "{title}")')
    return "\n".join([rect(x, y, w, h, "box surface", rx=10)]
                     + [text(x + w / 2, y + 22 + 16 * k, ln, "t-b", "middle") for k, ln in enumerate(lines)])


def legend(x, y, items, gap=22):
    """A colour key. items: (kind, label). kind is a semantic class, 'dashed' or 'planned'."""
    out = []
    for kind, name in items:
        kind = ALIASES.get(kind, kind)
        if kind == "dashed":
            st = "fill:none;stroke:currentColor;stroke-opacity:.6;stroke-dasharray:3 2"
        elif kind == "planned":
            st = "fill:none;stroke:var(--product);stroke-dasharray:3 2"
        else:
            st = f"fill:var(--{kind}-soft);stroke:var(--{kind})"
        out.append(f'<rect class="chip" x="{x:g}" y="{y:g}" width="12" height="12" rx="2" style="{st}"/>')
        out.append(f'<text class="t-sm" x="{x + 18:g}" y="{y + 10:g}">{e(name)}</text>')
        x += 18 + _width_for("t-sm", name) + gap
    return "\n".join(out)


# --------------------------------------------------------------------------- the document


class Diagram:
    """Collects markup, then wraps it with the a11y attributes, style and markers."""

    def __init__(self, width, height, label, css=""):
        if not label or len(label.strip()) < 40:
            raise ValueError("Give the diagram a full text alternative (40+ characters): what connects to what.")
        self.width, self.height, self.label, self.css = width, height, " ".join(label.split()), css
        self.parts = []

    def add(self, *markup):
        self.parts.extend(markup)
        return self

    def svg(self):
        body = "\n".join(self.parts)
        # One arrowhead per edge colour. All are emitted so every url(#…) in the style resolves.
        markers = [_marker("ah", "arrowhead")] + [_marker(f"ah-{c}", f"arrowhead {c}") for c in SEMANTIC]
        lab = e(self.label)
        css = _css() + ("\n" + self.css.strip("\n") if self.css else "")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
                f'width="{self.width}" height="{self.height}" role="img" aria-label="{lab}">\n'
                f"<title>{lab}</title>\n<style>\n{css}\n</style>\n"
                f"<defs>{''.join(markers)}</defs>\n{body}\n</svg>\n")

    def save(self, out_dir, name):
        content = self.svg()
        ET.fromstring(content)  # raises on malformed XML
        target = Path(out_dir) / name
        target.write_text(content, encoding="utf-8")
        warnings = _WARNINGS[:]
        _WARNINGS.clear()
        for w in warnings:
            print(f"  {name}: {w}", file=sys.stderr)
        return target, warnings
