"""Small multiples: three caching options side by side, so the reader compares where the cache sits."""
from svglib import Diagram, box, edge, grid, legend, panel, text

NAME = "example-cache-options.svg"

LABEL = (
    "Three ways to cache a service's reads, drawn side by side. 1, No cache: the service reads the database on every "
    "request. 2, A cache inside the service: each instance keeps its own copy and falls back to the database. "
    "3, A shared cache: every instance reads one cache, which falls back to the database."
)
PW, PH, M, GAP = 240, 220, 16, 16
OPTIONS = [
    ("1. No cache", None, "every read hits the database"),
    ("2. In-process cache", "inside", "fast, but each instance differs"),
    ("3. Shared cache", "shared", "one copy for every instance"),
]


def build():
    cells, (w, h) = grid(len(OPTIONS), 3, PW, PH, M, GAP)
    d = Diagram(w, h + 36, LABEL)
    for (title, cache, note), (x, y) in zip(OPTIONS, cells):
        d.add(panel(x, y, PW, PH, title))
        d.add(box(x + 40, y + 48, 160, 44, "owned", "Service" + (" + cache" if cache == "inside" else "")))
        if cache == "shared":
            d.add(box(x + 60, y + 106, 120, 32, "neutral", "Cache"))
            d.add(edge([(x + 120, y + 92), (x + 120, y + 104)]))
            d.add(edge([(x + 120, y + 138), (x + 120, y + 150)], "dash"))
        else:
            d.add(edge([(x + 120, y + 92), (x + 120, y + 150)], "dash" if cache else ""))
        d.add(box(x + 60, y + 152, 120, 32, "neutral", "Database"))
        d.add(text(x + PW / 2, y + 206, note, "t-sm", "middle"))
    d.add(legend(M, h + 10, [("owned", "our service"), ("neutral", "storage"), ("dashed", "only on a cache miss")]))
    return d
