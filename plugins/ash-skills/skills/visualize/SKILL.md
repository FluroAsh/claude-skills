---
name: visualize
description: Turn the discussion so far into one inline visual in the thread, on any topic, from what the conversation has already established. Covers before/after changes (ticket scope, requirements, behaviour), technical requirements or architecture, a product or domain concept, a process or workflow, and comparing options. Use when the user says "/visualize", "visualize this", "visualise this", "explain this visually", "show me before vs after", "draw this out", or asks to see the impact of something just discussed.
argument-hint: "[what to show, e.g. 'scope before vs after the review comment']"
---

# Visualize

One picture of something the conversation has just worked through, shown inline above the reply. The discussion is the research; this skill turns its *findings* into a page the user can take in at a glance. Pictures and tables carry the content, and prose is only captions.

Example pages, one per pattern. Reuse their CSS and block techniques, but shape each new page around its own findings (step 3). A page on another subject that could pass for one of these has copied too much.

| Example | Shape |
| --- | --- |
| `examples/before-after-scope.html` | Table- and card-led. How a reviewer's comment changed a ticket's scope: lifecycle ownership strip, side-by-side criteria cards, a count bar, a "what else changes" table |
| `examples/concept-port.html` | Diagram-led. What a Megaport Port (a network product) is: an HTML/CSS anatomy diagram, a lifecycle strip redrawn from a vault SVG, a term table |
| `examples/process-stores.html` | Stage-led. One ticket through a workflow of steps: a vertical stage strip (stage · steps in order · what each writes), a store table, finding cards |
| `examples/motion-flow.html`, `examples/motion-route.html` | The two motion techniques from Motion below, one page each |

Other skills cover nearby work: a diagram for a vault note is `svg-diagram`, and a durable or shareable document is a documentation skill's job (such as `doc-artefact` or `change-explainer`, where installed). When the user wants this visual kept or shared, offer the matching one in a line.

## Steps

1. **Name the question.** Write one sentence saying what the picture answers and for whom, e.g. "How does the reviewer's comment change what PROJ-412 has to build?" If the request is ambiguous between two questions, pick the one the recent discussion was circling and say so in the reply. For an explainer ("what is a Port"), aim the picture at what the conversation kept circling (physical vs logical, how things attach, what owns what) rather than at the whole topic. Done when the sentence names the subject, the comparison or structure, and the reader.

2. **Collect the findings.** List every fact the page will show, each with its source: a message in this thread, a ticket, a PR, code, a note. Fill gaps in the discussion from the record before inventing a layout, and weigh each source by how far it can be trusted:

   | Trust | Source | Why |
   | --- | --- | --- |
   | Highest | The product's official documentation (the connected docs search) | Published and maintained as the product's record |
   | Highest, for current behaviour | Code on the main branch | It is what runs; docs and notes describe it second-hand |
   | Medium | The issue tracker (Jira): tickets, comments, linked PRs | Kept by other people, but not a reviewed record: descriptions lag behind decisions made in comments, and old tickets go stale |
   | Lower | The vault at `${user_config.vault_path}` (its glossary and knowledge notes) and the user's dev notes | Written once and updated by hand, so they drift. Check their `updated` date |
   | Lowest | Claims in this conversation that nothing above confirms | Mark them "unverified" on the page, or leave them off |

   When sources disagree, show the higher-trust one and name the conflict on the page in a line, rather than silently picking one. Re-check anything that can have moved since it was established (ticket status, PR state, comments newer than a note's `updated` date): in the before/after example, the comment that changed the scope was newer than the dev note. Note the full URL and a short description of every ticket, PR, Slack thread and doc the page will name. Each becomes an inline link when you build (Render rules). Done when every planned cell traces to a source, and every conflict is either resolved or shown.

3. **Pick the frame.** Choose 2–4 blocks from the table below that answer the question, in the order: picture → detail → consequences. One block per idea; drop any block that repeats another. The table suggests blocks; it doesn't fix a layout. Before building, write one line saying why your layout suits these findings better than the closest example's. If you can't write it, choose again: change the blocks, their order or the diagram form until the line holds. Every page still follows the Render rules (theme variables, legend, links, phone width); the layout is yours to choose.

4. **Build** one self-contained HTML page (inline `<style>`, no external assets), following the diagram and render rules below. Keep the source in the session scratchpad.

5. **Preview and check.** Run `html_preview` with the HTML inline, then read the screenshot. Check every label and cell against its source from step 2 (this is where the example caught a PR marked merged that was still open). Check that text fits its boxes, that the legend matches the colours, that every ticket, PR, thread and doc is a link with its description, and that nothing is cut off. Fix and preview again. Done when every cell is sourced and nothing clips.

6. **Render** with `html_render` at the preview's `contentHeight`, with a title naming the subject.

7. **Reply** with only what the page doesn't say: the takeaway in one or two sentences, your recommendation, and at most one question the user needs to answer. The page stays the single source; describe it in no more than a line.

## Frames

| Request | Blocks that work | Notes |
| --- | --- | --- |
| Before / after (scope, requirements, behaviour, config) | Ownership or state strip (rows Before / After, columns = states or stages, cells coloured by owner) · side-by-side cards with a tag per item (`SHIPPED`, `BUILD`, `ADDED`, `REMOVED`, another ticket's key) · a stacked count bar · a "what else changes" table, Area / Before / After, with changed cells highlighted | Keep the same columns or items in both states so the eye sees only the difference. Say what a count measures ("counts criteria, not effort") |
| Technical requirements or architecture | Box-and-arrow flow (HTML/CSS by default; see Diagram rules) · a requirement × component matrix with ✓ / partial / gap cells · a dependency list with state chips | Mark what exists, what's new and what's blocked, with one consistent colour each |
| Product or domain concept | Anatomy diagram (parts and how they connect) · lifecycle strip · a term table, one line per term | Use the terms from the vault's glossary, defined once |
| Options or a decision | Options × criteria table with the deciding cells highlighted · the recommendation called out | The recommendation must follow from the highlighted cells |
| Process, workflow or sequence | **Vertical stage strip**: one bordered row per stage, numbered, read top to bottom, with the same three columns in every row: stage · steps in order as mono chips joined by `→` · what the stage touches as coloured chips with a few words each. Then a table of the things touched, and a card per finding | Anything that happens at every stage is one dashed band under the strip. Colour the chips by the question being asked (opens or doesn't, exists or new, mine or theirs). Comparing two runs: the same stages in each, with the stage that changed highlighted. Steps of a word or two each can stay one horizontal strip |

## Diagram rules

A guide, not a hard rule; pick what serves the outcome.

| Where it will end up | Default |
| --- | --- |
| Here in T3 (the usual case) | **An HTML/CSS diagram**: boxes as `div`s laid out with grid or flex, connectors as solid or dashed borders, with cards or a table beside it explaining each part. Simple topics need only cards and tables. **Stack stages top to bottom**: the frame is 728px wide and scrolls, so more than four stages that each carry detail become rows (the stage strip in Frames). A lifecycle or state strip whose boxes hold a word or two stays horizontal (`examples/concept-port.html`) |
| Geometry HTML can't draw cleanly (diagonals, curves, many crossings) | An inline `<svg>` in the page, theme variables through `fill`/`stroke` |
| An Obsidian note, where HTML doesn't render | An SVG file built with the `svg-diagram` skill's pipeline |

**Existing vault SVGs** (the vault's attachments folder) are sources: take their facts and layout. Inline one only if it still reads at the 728px frame width. Most are 960px wide, so their labels shrink to about 8px. Their global CSS (`.box`, `.frame`, `text`) also clashes with page classes. The Port lifecycle in `examples/concept-port.html` is redrawn in HTML from a vault status diagram for these reasons.

For any diagram:
- **One idea per diagram.** For a product, that's what it is physically and what attaches to it, with the parts labelled exactly: the real names, type codes, speeds and limits from step 2.
- **Colour by meaning** (the product being explained, related services, the customer or third parties, physical vs virtual), with a legend whenever colour carries meaning.
- **Text fits its box at 728px.** Keep short labels on one line with `white-space: nowrap`, and check the preview for wrapped or squeezed labels.
- **Accessible:** `role="img"` and an `aria-label` saying what connects to what, on the wrapper of a drawn diagram (an SVG, or boxes and connectors). A strip or table whose rows are text gets neither: the role would hide the rows from a screen reader.
- **Phone width:** a `@media (max-width: 560px)` rule stacks the columns.

## Motion

Add motion when the picture's point is movement and a still frame makes the reader work it out: which way something flows, or something travelling a route. One moving idea per page; everything else stays still. Numbers carry the order of steps.

| Shows | Technique |
| --- | --- |
| Direction of flow along a connector | CSS `stroke-dashoffset` animation on a dashed SVG `path`, or an animated `background-position` on an HTML connector drawn with `repeating-linear-gradient` |
| Something travelling a route | SVG `<animateMotion>` with an `<mpath>`, on one small dot. It keeps running under the reduced-motion setting, so hide the dot there |

Both run in `html_preview` and in the thread with no script (checked 12-16-2026); patterns are in `examples/motion-flow.html` and `examples/motion-route.html`.

- **Motion rides the connectors.** Rows, cards and chips that hold text stay still, so the eye stays on the content: in a stage strip the motion is the dashes flowing down the spine (`examples/process-stores.html`).
- **Frame 0 is the whole picture.** The preview screenshot is taken within about 100ms, and that still is what you check. Every label, arrowhead and colour is already in place, and the motion repeats what a static arrow or number says.
- **Slow and looping**: 1–2s a loop, `infinite`.
- **Reduced motion**: wrap CSS animation in `@media (prefers-reduced-motion: no-preference)`, and hide an `<animateMotion>` dot in `@media (prefers-reduced-motion: reduce)`. The arrowhead still shows the direction.

## Render rules (T3 `html_render`)

- Set no background, outer card, border or side padding on `html`, `body` or the outer element. Use the theme variables on `:root` (`--foreground`, `--muted-foreground`, `--card`, `--border`, `--secondary`, `--warning`, `--success`, `--chart-1`…`--chart-6`, `--code-background`, `--radius`, `--font-sans`, `--font-mono`) so the page reads in light and dark.
- Use fluid widths and fixed pixel heights for bars and charts. Never use `vh` or `height:100%`.
- A box with its own background gets 16px padding and `var(--radius)` corners.
- Pass the HTML inline to `html_preview` and `html_render`: they refuse a file `path` outside full-access threads.
- Link every ticket key, PR number, Slack thread and doc each time it appears, in captions and card headers too, with `<a href="<full URL>" target="_blank" rel="noopener">`. Put a short description next to it, such as "ENG-33065 (bought Hosted Port row)" or "#4281 (checkout from its own cart)". A bare key or number in a chip fails step 5.
- Colour carries meaning: one hue for the original or unchanged, one for added or changed, a muted or dashed style for other owners, and `--warning` text only for the cells that changed. Always include a legend.
- Outside T3 (no `html_render`), give the same frame as markdown tables and a Mermaid block in the reply.
