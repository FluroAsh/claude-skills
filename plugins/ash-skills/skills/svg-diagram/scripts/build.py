#!/usr/bin/env python3
"""Generate SVG diagrams from their definitions in diagrams/<collection>/<name>.py.

Usage:
    build.py                         every diagram, each into its collection's default folder
    build.py examples                one collection
    build.py request-flow            one diagram (any part of the file name works)
    build.py --diagrams DIR …        read definitions from DIR instead of diagrams/ (or set DIAGRAMS_DIR)
    build.py --out DIR …             write somewhere else (e.g. a scratch folder to compare)
    build.py --list                  list the definitions and where they write

Definitions live in diagrams/<collection>/ beside this script, or under --diagrams / DIAGRAMS_DIR.
A definition file sets NAME (the .svg file name) and build() -> svglib.Diagram. A collection's
default output folder is OUT_DIR in diagrams/<collection>/_config.py, overridden by --out or the
DIAGRAM_OUT_DIR environment variable. Exit status 2 when any text-fit warning was printed.
"""
import argparse
import importlib.util
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import svglib  # noqa: E402


def load(path):
    sys.path.insert(1, str(path.parent))  # so a definition can import its collection's _helper.py
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def definitions(root):
    for coll in sorted(p for p in root.iterdir() if p.is_dir()):
        for f in sorted(coll.glob("*.py")):
            if not f.name.startswith("_"):
                yield coll, f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="collection names or parts of diagram file names")
    ap.add_argument("--out", help="output folder (overrides the collection default)")
    ap.add_argument("--diagrams", help="folder of collections to read (default: diagrams/ beside this script)")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    out_override = args.out or os.environ.get("DIAGRAM_OUT_DIR")
    root = Path(args.diagrams or os.environ.get("DIAGRAMS_DIR") or HERE / "diagrams").expanduser()
    if not root.is_dir():
        sys.exit(f"No diagrams folder at {root}")
    svglib.ICONS = root / "icons"
    picked = [(c, f) for c, f in definitions(root)
              if not args.names or any(n == c.name or n in f.stem for n in args.names)]
    if not picked:
        sys.exit("No diagram definitions match " + " ".join(args.names))

    warned = False
    for coll, f in picked:
        cfg = coll / "_config.py"
        out = Path(out_override or (load(cfg).OUT_DIR if cfg.exists() else "")).expanduser()
        if not str(out) or str(out) == ".":
            sys.exit(f"No output folder for {coll.name}: pass --out or set OUT_DIR in {cfg}")
        if args.list:
            print(f"{coll.name}/{f.name} -> {out}")
            continue
        mod = load(f)
        if not hasattr(mod, "build"):
            print(f"skipped {f}: only a plan so far")
            continue
        out.mkdir(parents=True, exist_ok=True)
        target, warnings = mod.build().save(out, mod.NAME)
        warned |= bool(warnings)
        print(f"wrote {target}" + (f"  ({len(warnings)} fit warnings)" if warnings else ""))
    sys.exit(2 if warned else 0)


if __name__ == "__main__":
    main()
