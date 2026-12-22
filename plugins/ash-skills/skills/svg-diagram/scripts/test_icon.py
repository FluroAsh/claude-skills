"""Self-check for svglib.icon(). Run: python3 test_icon.py"""
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import svglib

SOURCE = """<?xml version="1.0"?><svg id="Layer_1" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 48 48" stroke-width="2">
<style>.cls-1 { fill: url(#g2) } .cls-10 { fill: currentColor }</style>
<linearGradient id="g1"/><linearGradient id="g2" xlink:href="#g1"/>
<path class="cls-1" d="M0 0h9"/><path class="cls-10" d="M0 9h9"/></svg>"""

with tempfile.TemporaryDirectory() as tmp:
    svglib.ICONS = Path(tmp)
    (Path(tmp) / "a.svg").write_text(SOURCE, encoding="utf-8")
    one, two = svglib.icon("a", 1, 2, 24, "product"), svglib.icon("a", 50, 2, 24, weight=1.5)

    ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{one}{two}</svg>')  # raises if malformed
    assert 'viewBox="0 0 48 48"' in one and "color:var(--product)" in one
    assert 'stroke-width="3"' in two  # 1.5px on screen, at half size
    for own in ('id="a-1-2-g1"', 'href="#a-1-2-g1"', "url(#a-1-2-g2)", ".a-1-2-cls-1 {", 'class="a-1-2-cls-10"'):
        assert own in one, own
        assert own not in two, own

    try:
        svglib.icon("missing", 0, 0)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("a missing icon must fail the build")
print("ok")
