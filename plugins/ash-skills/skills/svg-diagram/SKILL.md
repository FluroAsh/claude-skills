---
name: svg-diagram
description: Shared helper for building hand-laid, accessible, theme-aware SVG diagrams (light and dark) with svglib, and checking them in a headless browser. Not invoked directly. Other skills (doc-artefact, dev-note, and any future one) load it whenever a note or document needs a diagram, a flow, an architecture picture or a state diagram. Never use Mermaid in vault notes, use this instead.
user-invocable: false
---

# SVG diagram

The one home for diagram generation. Diagrams are hand-laid SVG at explicit coordinates, so the source reads like the picture. They carry their own light and dark palette, `role="img"`, `aria-label` and `<title>`, and read in Obsidian and in HTML artefacts alike.

Callers: `doc-artefact` (inlines the SVGs into an HTML page with its own `scripts/inline_svgs.py`), `dev-note` (embeds `![[name.svg]]` in a note), and anything later. This skill only makes and checks the `.svg`; where it ends up is the caller's job.

## Files

| Path (under `${CLAUDE_PLUGIN_ROOT}/skills/svg-diagram/`) | What |
| --- | --- |
| `scripts/svglib.py` | Palette (semantic classes, light and dark), `box`, `edge`, `label`, `frame`, `text`, `legend`, `grid` and `panel` for small multiples, text-fit check, a11y wrapper |
| `<diagrams>/<collection>/<name>.py` | One diagram: `NAME` (the `.svg` file name), `LABEL`, `build()`. `<diagrams>` is the `diagrams_dir` config value (your own definitions, kept outside the plugin), else `scripts/diagrams/`, which holds only the examples |
| `<diagrams>/<collection>/_config.py` | `OUT_DIR`, where that collection's SVGs are written |
| `scripts/build.py` | Runs the definitions and writes the SVGs |
| `scripts/render_check.sh` / `.js` | A dark screenshot (light too with `--light`) plus overflow, overlap and contrast checks (headless Chromium) |
| `references/guide.md` | Full how-to: add a diagram, colour classes, regenerate, render-check |

Point a collection's `OUT_DIR` at the vault's attachments folder, so a note embeds with `![[name.svg]]` and an artefact inlines the same file. Add a new collection folder with its own `_config.py` for a different destination.

## Two forms

Choose the form before laying anything out.

| Form | Use it when | Model to copy |
| --- | --- | --- |
| Standard | The diagram has one subject: a structure, a flow, a set of states | `scripts/diagrams/examples/example-request-flow.py` |
| Small multiples | Three or more diagrams would share most of their parts, and the reader's job is to compare them: variations of one architecture, options side by side, the same system in different states | `scripts/diagrams/examples/example-cache-options.py` |

Small multiples put every variation in one SVG as a grid of equal panels. Use them instead of a run of near-identical standard diagrams (eight near-identical figures read better as one grid). Two variations fit side by side in a standard diagram. The layout rules are in `references/guide.md` under "Small multiples".

## Making a diagram

1. Copy the closest definition (yours in `<diagrams>`, or an example) to `<diagrams>/<collection>/<name>.py`, set `NAME = "<name>.svg"` and write `LABEL`: the full text alternative saying what connects to what (it becomes `aria-label` and `<title>`).
2. Lay it out with `box`, `edge`, `label`, `frame`, `text`, `legend`. Colour by meaning (`owned`, `product`, `external`, `neutral`, `warning`, `danger`, `planned`; the table is in `references/guide.md`). Give it its own legend when colour carries meaning. Don't name a class after a Tailwind utility.
3. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/svg-diagram/scripts/build.py --diagrams <diagrams> <name>` writes the SVG into the collection's `OUT_DIR` (or `--out DIR`). Exit status 2 means text-fit warnings: fix them.
4. `${CLAUDE_PLUGIN_ROOT}/skills/svg-diagram/scripts/render_check.sh --png <dir> <file.svg>` renders the dark theme and reports `VIEWBOX`, `OVERFLOW`, `OVERLAP`, `CONTRAST`. Look at the PNG too; the checks don't see arrows through labels. If node or Chromium isn't found, say so rather than claiming it was checked (paths are overridable: `SVG_NODE`, `PLAYWRIGHT_CORE`, `CHROMIUM`).
5. Hand back the path. The caller embeds or inlines it.

Dark values follow the Soft Dark style guide (in the `doc-artefact` skill, where installed); keep `svglib`'s dark palette in step with it.

## Rules

- **Review in dark only.** Render, check and show me the dark PNG. Add `--light` (and show the light PNG) only when I ask for light. The SVG keeps both palettes, so it still reads in a light theme.

- SVG only for vault notes. Never Mermaid source, not even in a `%%` comment.
- Save diagrams as self-contained `.svg` files, never inline in a note.
- One idea per diagram; skip a diagram when a table or two lines of prose say it. In small multiples the one idea is the comparison.
- Keep the technical detail the prose beside the diagram uses (tag names, speeds, limits, type codes), and label each thing exactly.
- Every fact appears once: the diagram shows structure, the note's prose doesn't repeat it.
