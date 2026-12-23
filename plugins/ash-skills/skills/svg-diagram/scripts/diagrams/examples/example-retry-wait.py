"""A ball that bounces twice as far each time: retries on a clock, drawn to scale."""
import parts
from svglib import Diagram, text

NAME = "example-retry-wait.svg"
LABEL = (
    "Five tries at a failing server on a 15 second timeline. The waits between them are 1, 2, 4 and 8 seconds. The server is down "
    "for the first 9 seconds, so the tries at 0, 1, 3 and 7 seconds fail and the one at 15 seconds works."
)
CSS = parts.CSS + """
  .hop { fill:none; stroke:var(--product); stroke-width:3.5; } .x { stroke:var(--danger); stroke-width:3.5; stroke-linecap:round; }
"""
X, S, BASE = 50, 50, 250  # left edge, px per second, ground


def build():
    d = Diagram(850, 306, LABEL, css=CSS)
    d.add(text(30, 36, "Each wait is twice the last, so four failures still leave time to recover", "h1"))
    d.add(f'<rect class="on-danger" x="{X}" y="{BASE}" width="{9 * S}" height="12"/><rect class="on-owned" x="{X + 9 * S}" y="{BASE}" width="{6 * S + 30}" height="12"/>')
    t = 0
    for wait in (1, 2, 4, 8):
        a, b, r = X + t * S, X + (t + wait) * S, wait * S / 2
        d.add(f'<path class="hop" d="M{a},{BASE - 12} A{r},{r * .8} 0 0 1 {b},{BASE - 12}"/>', text((a + b) / 2, BASE - 22 - r * .8, f"{wait} s", "h2 t-product", "middle"))
        t += wait
    for t in (0, 1, 3, 7):
        x = X + t * S
        d.add(f'<path class="x" d="M{x - 7},{BASE - 7} l14,-14 m0,14 l-14,-14"/>')
    d.add(f'<circle class="on-owned" cx="{X + 15 * S}" cy="{BASE - 12}" r="10"/>', text(X + 15 * S, BASE + 36, "Works", "cap t-owned", "middle"))
    d.add(text(X, BASE + 36, "Server down for 9 seconds: four tries fail", "cap t-danger"), text(X + 9 * S, BASE + 36, "Server back", "cap t-owned"))
    return d
