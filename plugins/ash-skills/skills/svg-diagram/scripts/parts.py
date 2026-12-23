"""Ready-drawn parts, so the same building, rack or cloud looks the same in every diagram.

Each call returns SVG markup for d.add(). Pass css=parts.CSS (plus your own rules) to Diagram, or the parts have no colour.
`c` is a semantic class: owned, product, external, neutral, warning or danger. references/parts.png shows them all.

parts.CSS also has the text sizes for a large drawing (h1, h2, cap, m for muted) and the classes to draw your own
shapes to match: `wall c-<class>` is a soft fill with a coloured outline, `on-<class>` is the solid colour.
"""
from svglib import SEMANTIC, rect, text

CSS = """
  .h1 { font-size:20px; font-weight:700; } .h2 { font-size:16px; font-weight:700; } .cap { font-size:14px; } .m { font-size:14px; fill:var(--muted); }
  .wall { stroke-width:1.8; } .thin { stroke-width:1.1; } .part { font-size:14px; font-weight:700; fill:var(--surface); }
  .road { fill:none; stroke-width:3.5; stroke-linecap:round; } .wire { fill:none; stroke-width:10; stroke-linejoin:round; } .hollow { fill:none; stroke:var(--surface); stroke-width:6; }
""" + "".join(f"  .c-{c} {{ stroke:var(--{c}); fill:var(--{c}-soft); }} .on-{c} {{ stroke:var(--{c}); fill:var(--{c}); }} "
              f".road-{c} {{ stroke:var(--{c}); }} .t-{c} {{ fill:var(--{c}); font-weight:700; }}\n" for c in SEMANTIC)


def server(x, y, w=260, h=76, c="neutral"):
    """Any piece of equipment from the front, with a mounting screw in each corner. Draw what's inside it on top."""
    return rect(x, y, w, h, f"wall c-{c}", rx=5, style="fill:var(--surface)") + "".join(
        f'<circle class="on-{c}" cx="{cx:g}" cy="{cy:g}" r="1.5"/>' for cx in (x + 8, x + w - 8) for cy in (y + 12, y + h - 12))


def browser(x, y, w=210, h=140, title="", c="product"):
    """A web app: a browser window with three dots and a title in its 28px bar. Draw the page below the bar."""
    return (rect(x, y, w, h, f"wall c-{c}", rx=8, style="fill:var(--surface)") + f'<path class="wall c-{c}" d="M{x:g},{y + 28:g} h{w:g}"/>'
            + "".join(f'<circle class="on-{c}" cx="{x + 14 + i * 12:g}" cy="{y + 14:g}" r="3"/>' for i in range(3))
            + (text(x + 60, y + 19, title, f"cap t-{c}") if title else ""))


def rack(x, y, w=60, n=6, c="neutral", part=None, at=0):
    """A rack of n servers, n * 15 + 6 tall. `part` names what runs on a double-height one that starts at slot `at`."""
    out, i = [rect(x, y, w, n * 15 + 6, f"wall thin c-{c}", rx=3, style="fill:var(--surface)")], 0
    while i < n:
        yy = y + 5 + i * 15
        if part and i == at:
            out += [rect(x + 5, yy, w - 10, 26, f"on-{c}", rx=2), text(x + w / 2, yy + 18, part, "part", "middle")]
            i += 2
            continue
        out += [rect(x + 5, yy, w - 10, 11, f"thin c-{c}", rx=2), f'<circle class="on-{c}" cx="{x + 12:g}" cy="{yy + 5.5:g}" r="1.4"/>']
        i += 1
    return "".join(out)


def data_centre(x, base, w=88, n=3, c="neutral"):
    """A gabled building with two racks of n servers, standing on `base`."""
    top, r = base - (n * 15 + 24), (w - 22) / 2
    return (f'<path class="wall c-{c}" d="M{x:g},{base:g} V{top:g} L{x + w / 2:g},{top - w * .2:g} L{x + w:g},{top:g} V{base:g} Z"/>'
            + rack(x + 8, base - n * 15 - 12, r, n, c) + rack(x + 14 + r, base - n * 15 - 12, r, n, c))


def office(x, base, w=58, floors=4, c="neutral"):
    """A flat-roofed building with rows of windows and a door, floors * 18 + 24 tall, standing on `base`."""
    h, g = floors * 18 + 24, (w - 3 * 10) / 4
    win = "".join(rect(x + g + i * (10 + g), base - h + 9 + f * 18, 10, 10, f"on-{c}", rx=1) for f in range(floors) for i in range(3))
    return rect(x, base - h, w, h, f"wall c-{c}", rx=2) + win + rect(x + w / 2 - 6, base - 16, 12, 16, f"on-{c}", rx=0)


def cloud(x, y, w=180, c="external"):
    """A cloud w wide and two thirds as tall, with its top-left at x, y."""
    return (f'<g transform="translate({x:g},{y:g}) scale({w / 180:g})"><path class="wall c-{c}" vector-effect="non-scaling-stroke" '
            'd="M33,120 a37,37 0 0 1 -4,-73 a50,50 0 0 1 92,-24 a40,40 0 0 1 44,46 a27,27 0 0 1 -12,51 Z"/></g>')


def drum(x, y, w=80, h=90, c="neutral"):
    """Storage or a database: a cylinder."""
    return (f'<path class="wall c-{c}" d="M{x:g},{y + 8:g} V{y + h - 8:g} A{w / 2:g},8 0 0 0 {x + w:g},{y + h - 8:g} V{y + 8:g}"/>'
            f'<ellipse class="wall c-{c}" cx="{x + w / 2:g}" cy="{y + 8:g}" rx="{w / 2:g}" ry="8"/>')


def socket(cx, y, c="neutral", lit=False, w=30):
    """A network socket w wide and w * .8 tall, centred on cx with its top at y. `lit` fills it: something live is plugged in."""
    pins = "" if lit else "".join(f'<path class="thin c-{c}" d="M{cx + i * w * .15:g},{y + w * .14:g} v{w * .16:g}"/>' for i in (-1.5, -.5, .5, 1.5))
    return (f'<path class="wall {"on" if lit else "c"}-{c}" stroke-linejoin="round"{"" if lit else ' style="fill:var(--surface)"'} '
            f'd="M{cx - w / 2:g},{y:g} h{w:g} v{w * .58:g} h{-w * .23:g} v{w * .22:g} h{-w * .54:g} v{-w * .22:g} h{-w * .23:g} Z"/>' + pins)


def wire(path, c="product", cut=None):
    """A thick cable along an SVG path: solid while it works. Pass cut=(x, y) for a dead one, drawn hollow and crossed out there."""
    out = f'<path class="wire road-{c}" d="{path}"/>'
    if cut:
        x, y = cut
        out += (f'<path class="hollow" d="{path}"/><circle cx="{x:g}" cy="{y:g}" r="14" style="fill:var(--surface)"/>'
                f'<path class="road road-{c}" d="M{x - 7:g},{y - 7:g} l14,14 m0,-14 l-14,14"/>')
    return out


def winding(points, c="danger"):
    """A route that wanders, such as the public internet: a smooth line with a dot at every stop between its ends."""
    p = [points[0], *points, points[-1]]
    d = f"M{points[0][0]:g},{points[0][1]:g}"
    for a, b, q, z in zip(p, p[1:], p[2:], p[3:]):
        d += f" C{b[0] + (q[0] - a[0]) / 6:.1f},{b[1] + (q[1] - a[1]) / 6:.1f} {q[0] - (z[0] - b[0]) / 6:.1f},{q[1] - (z[1] - b[1]) / 6:.1f} {q[0]:g},{q[1]:g}"
    return f'<path class="road road-{c}" d="{d}"/>' + "".join(f'<circle class="on-{c}" cx="{x:g}" cy="{y:g}" r="5"/>' for x, y in points[1:-1])
