"""Two roads from the same office to the same cloud: one wanders through strangers' equipment, one is a straight pipe."""
import parts
from svglib import Diagram, text

NAME = "example-private-link.svg"
LABEL = (
    "Two ways from one office to one cloud. Over the internet, the route winds through six other companies' networks. "
    "Over a private link, it runs straight from the office to the cloud with no stops."
)
CSS = parts.CSS + """
  .pipe { fill:none; stroke:var(--product); stroke-width:16; }
"""


def build():
    d = Diagram(860, 350, LABEL, css=CSS)
    # Both roads go in first, so the buildings cover their ends.
    d.add(parts.winding([(120, 150), (190, 92), (262, 168), (340, 88), (418, 172), (496, 90), (574, 166), (680, 150)]))
    d.add('<path class="pipe" d="M120,248 H720"/>')
    d.add(parts.office(30, 306, 110, 11), parts.cloud(620, 118, 224))
    d.add(text(168, 34, "Over the internet: six networks in between", "h1 t-danger"), text(168, 56, "Each one is shared, so the speed comes and goes", "m"))
    d.add(text(168, 222, "Private link: nothing in between", "h1 t-product"))
    d.add(text(85, 332, "Your office", "h2", "middle"), text(734, 212, "Your cloud", "h2", "middle"))
    return d
