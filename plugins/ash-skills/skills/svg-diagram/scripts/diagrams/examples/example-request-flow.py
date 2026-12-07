"""Standard form: one subject, a request flowing through a web app's layers."""
from svglib import Diagram, box, edge, frame, label, legend, text

NAME = "example-request-flow.svg"

LABEL = (
    "A page request in a web app. The browser calls the API gateway, which checks the session with the auth service "
    "and then forwards the request to the orders service. The orders service reads from a cache first and falls back "
    "to the database on a miss. A payment provider outside the system is called only when an order is placed."
)


def build():
    d = Diagram(820, 300, LABEL)
    d.add(box(20, 110, 140, 64, "product", "Browser", ["the web app"]))
    d.add(frame(200, 20, 420, 236, "solid"))
    d.add(text(216, 44, "Our system", "t-b"))
    d.add(box(220, 110, 150, 64, "owned", "API gateway", ["routes and checks"]))
    d.add(box(420, 60, 180, 56, "neutral", "Auth service", ["validates the session"]))
    d.add(box(420, 140, 180, 56, "owned strong", "Orders service", ["builds the response"]))
    d.add(box(420, 210, 84, 36, "neutral", "Cache"))
    d.add(box(516, 210, 84, 36, "neutral", "Database"))
    d.add(box(660, 140, 140, 56, "external", "Payments", ["third party"]))
    d.add(edge([(160, 142), (218, 142)]))
    d.add(edge([(370, 130), (395, 130), (395, 88), (418, 88)]))
    d.add(edge([(370, 154), (395, 154), (395, 168), (418, 168)]))
    d.add(edge([(462, 196), (462, 208)]))
    d.add(edge([(558, 196), (558, 208)], "dash"))
    d.add(edge([(600, 168), (658, 168)], "dash"))
    d.add(label(629, 158, "on order"))
    d.add(legend(20, 276, [("product", "client"), ("owned", "our services"), ("neutral", "shared infrastructure"),
                           ("external", "third party")]))
    return d
