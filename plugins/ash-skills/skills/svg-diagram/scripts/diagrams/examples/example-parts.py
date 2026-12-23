"""Every ready-drawn part, on one shelf, with the call that draws it."""
import parts
from svglib import Diagram, text

NAME = "example-parts.svg"
LABEL = (
    "The ready-drawn parts standing on a shelf, each with its call: a browser window, a server, a rack of servers, a data centre, an office, "
    "a cloud, a storage drum, a network socket, a cable and a winding route."
)


def build():
    d = Diagram(1330, 190, LABEL, css=parts.CSS)
    d.add('<path class="road road-neutral" d="M10,140 H1320"/>')
    d.add(parts.browser(20, 49, 130, 90, "app"), '<g transform="translate(160)">')
    d.add(parts.server(20, 64, 130), parts.rack(190, 44, 60, 6, part="app", at=2), parts.data_centre(290, 139, 100, 4), parts.office(430, 139, 64, 5))
    d.add(parts.cloud(526, 46, 140), parts.drum(700, 48, 80, 90), parts.winding([(1000, 110), (1026, 60), (1056, 116), (1088, 58), (1120, 112), (1158, 76)]))
    d.add(parts.socket(822, 58, lit=True), parts.socket(862, 58), parts.wire("M822,80 V112", "neutral"), parts.wire("M910,56 H980"), parts.wire("M910,102 H980", "danger", cut=(945, 102)))
    d.add("</g>", text(85, 168, "browser", "cap", "middle"))
    for x, s in ((85, "server"), (220, "rack"), (340, "data_centre"), (462, "office"), (596, "cloud"), (740, "drum"), (842, "socket"), (945, "wire"), (1080, "winding")):
        d.add(text(x + 160, 168, s, "cap", "middle"))
    return d
