# SVG diagrams

Hand-built diagrams as accessible, theme-aware SVG, shared between Obsidian notes and the HTML
artefacts. Diagrams change rarely, so each one is laid out by hand at explicit coordinates: the
source should read like the picture.

| File | What it does |
|---|---|
| `svglib.py` | Palette (semantic colour classes, light and dark), boxes, arrows, label pills, legends, `grid` and `panel` for small multiples, a rough text-fit check and the a11y wrapper |
| `parts.py` | Ready-drawn parts to pass to `d.add()`: `browser`, `server`, `rack`, `data_centre`, `office`, `cloud`, `drum`, `socket`, `wire`, `winding` |
| `<diagrams>/<collection>/<name>.py` | One diagram: `NAME` (the .svg file name) and `build()`. `<diagrams>` is `--diagrams DIR` or `DIAGRAMS_DIR`, else `diagrams/` beside `build.py` (examples only) |
| `<diagrams>/<collection>/_config.py` | `OUT_DIR`, where the collection's SVGs live |
| `build.py` | Runs the definitions and writes the SVGs |
| `render_check.sh` / `render_check.js` | A dark screenshot (light too with `--light`) plus overflow, overlap and contrast checks in headless Chromium |

Point a collection's `OUT_DIR` at the vault's attachments folder, so a note embeds a diagram with
`![[name.svg]]` and an artefact inlines the same file.

## Add a diagram

1. Write the plan ("Making a diagram" in `SKILL.md`) as the docstring of `<diagrams>/<collection>/<name>.py`, then set `NAME = "<name>.svg"`. The files in `diagrams/examples/` show the API.
2. Write `LABEL`: the full text alternative, saying what connects to what. It becomes the
   `aria-label` and `<title>`.
3. Place things with `box`, `edge`, `label`, `frame`, `text` and `legend`, or pass any SVG markup to `d.add()` for shapes they don't cover. Use the palette variables in your own markup. Colour by meaning (table below).

   `icon("<set>/<name>", x, y, size, colour)` inlines `<diagrams>/icons/<set>/<name>.svg`, so the finished SVG stays self-contained. `colour` is a palette name. Pass `weight` (line thickness in px) for a line icon drawn larger than about 32px, or its lines come out heavy. When to use one is in `style-guide.md`.

   | Class | Meaning |
   |---|---|
   | `owned` | your team's area |
   | `product` | core product, customer-facing app |
   | `external` | third party, cloud, finance |
   | `neutral` | backend, network, other squads |
   | `warning` | waiting, conditional, override |
   | `danger` | cost, ending, failure, legacy |
   | `planned` | not built yet (dashed, product colour) |

   Modifiers: `dashed`, `surface`, `strong`, `ghost` (a `<g>`), `solid` (frames). Don't name a
   class after a Tailwind utility (`outline`, `border`, `hidden`…): Tailwind's browser build styles
   any such class it finds in the page.

   `import parts` gives you ready-drawn buildings, racks and clouds (`references/parts.png`). Pass `css=parts.CSS` to `Diagram`, with your own rules added after it: it colours the parts, sets the larger text sizes (`h1`, `h2`, `cap`, `m`) and has the classes to match your own shapes to them. `example-private-link.py` shows it. When a second diagram needs a drawing of yours, move it to a helper module in the collection whose name starts with `_`.
4. Label colours in place. Add a legend for a colour you can't label there.

## Small multiples

For three or more variations that share most of their parts (see "Two forms" in `SKILL.md`). Copy `diagrams/examples/example-cache-options.py`.

1. Write the variations as data: one spec per panel (a dict) in a helper module whose name starts with `_`, so `build.py` skips it. What differs between panels should be readable from the specs alone.
2. Write one `panel(d, spec, x, y)` function in the helper that draws any spec. Every kind of element gets a fixed offset from the panel's top, so the same part sits at the same height in every panel. A panel with fewer parts centres its drawing; a panel with more fills the width symmetrically.
3. In the diagram file, `cells, (w, h) = grid(n, cols, pw, ph)` gives each panel's corner and the canvas size, and `panel(x, y, pw, ph, title)` draws the frame and the centred title (two lines at most).
4. Label every kind of element inside the panels, at least in the first one and wherever space allows. The legend only confirms what the colours mean. No fine-print line that decodes shapes.
5. Give each panel one line saying what sets it apart, in the words the table or prose beside it uses ("survives: a chassis failing").
6. Text stays at the house sizes. If a label doesn't fit, widen the canvas (up to about 1200 px) or drop detail. The page shows the SVG narrower than its canvas, so check the PNG at the width the page will use.
7. `LABEL` walks through every panel in order.

## Regenerate

```bash
cd ${CLAUDE_PLUGIN_ROOT}/skills/svg-diagram/scripts
python3 build.py --diagrams <diagrams>                 # everything
python3 build.py --diagrams <diagrams> request-flow    # one diagram (any part of the file name)
python3 build.py --out /tmp/svg-test    # somewhere else, e.g. to compare before overwriting
```

`build.py` prints estimated text-fit warnings and exits 2 if there were any.

## Render-check

```bash
./render_check.sh --png /tmp/svg-png "$OUT_DIR"/example-request-flow.svg
xmllint --noout "$OUT_DIR"/example-request-flow.svg
```

It reports `VIEWBOX`, `OVERFLOW`, `OVERLAP` and `CONTRAST` problems and exits 1 on any. Then look
at the dark PNG (pass `--light` for a light one too, only when asked): the checks don't see arrows running through labels or a cramped layout.

Paths are configurable: `SVG_NODE` (node binary), `PLAYWRIGHT_CORE` (the playwright-core package)
and `CHROMIUM` (a Chromium or chrome-headless-shell executable). Without them it uses `node` on
the `PATH`, a `playwright-core` it can resolve from the current folder (pnpm store included) or a global install, and the ms-playwright cache.

## Inline into an artefact

That is the `doc-artefact` skill's job (its `scripts/inline_svgs.py`, markup in its `references/components.md`). This skill stops at the `.svg` file.
