#!/usr/bin/env python3
"""Render annotated PR screenshots from a spec file.

Keep this file small.

Usage: python3 render.py <specs.json>

<specs.json> is a list of objects. Paths are relative to the spec file's folder:
  {"out": "out-before-title.png", "img": "before-title.png", "kind": "bad",
   "stripHeight": 82, "stripWidth": 945, "contentTop": 178,
   "boxes": [{"x": 124, "y": 4, "w": 240, "h": 34}],
   "labels": [{"x": 380, "y": 9, "text": "Tab title doesn't match the page", "kind": "note"}]}

Width comes from the image; height is the image height minus the cropped band
(contentTop - stripHeight). Needs playwright-cli on PATH; uses only the standard library.
"""

import functools
import http.server
import json
import struct
import subprocess
import sys
import threading
import urllib.parse
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / 'assets'


def png_size(path: Path) -> tuple[int, int]:
    with path.open('rb') as f:
        header = f.read(24)
    if header[:8] != b'\x89PNG\r\n\x1a\n':
        sys.exit(f'{path} is not a PNG')
    return struct.unpack('>II', header[16:24])


class Handler(http.server.SimpleHTTPRequestHandler):
    """Serves compose.html from the skill and everything else from the spec folder."""

    def translate_path(self, path):
        if urllib.parse.urlsplit(path).path == '/compose.html':
            return str(ASSETS / 'compose.html')
        return super().translate_path(path)

    def log_message(self, *args):
        pass


def cli(session: str, *args: str) -> str:
    result = subprocess.run(['playwright-cli', f'-s={session}', *args], capture_output=True, text=True)
    if result.returncode != 0 or '### Error' in result.stdout:
        sys.exit(f'playwright-cli {" ".join(args)} failed:\n{result.stdout}{result.stderr}')
    return result.stdout


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    spec_file = Path(sys.argv[1]).resolve()
    folder = spec_file.parent
    specs = json.loads(spec_file.read_text())

    # Bound to loopback on a free port: playwright-cli refuses file:// URLs.
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_address[1]}/compose.html'
    session = f'pr-shots-{server.server_address[1]}'

    try:
        cli(session, 'open', 'about:blank')
        for spec in specs:
            width, image_height = png_size(folder / spec['img'])
            spec = {**spec, 'width': width, 'height': image_height - spec.get('contentTop', 0) + spec.get('stripHeight', 0)}
            cli(session, 'resize', str(spec['width']), str(spec['height']))
            cli(session, 'goto', f'{base}?spec={urllib.parse.quote(json.dumps(spec))}')
            out = folder / spec['out']
            cli(session, 'screenshot', f'--filename={out}')
            print(f'{out}  {spec["width"]}x{spec["height"]}')
    finally:
        subprocess.run(['playwright-cli', f'-s={session}', 'close'], capture_output=True)
        server.shutdown()


if __name__ == '__main__':
    main()
