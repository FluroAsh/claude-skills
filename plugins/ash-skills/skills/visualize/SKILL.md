---
name: visualize
description: Turn the discussion so far into one inline visual in the thread, on any topic, from what the conversation has already established. Covers before/after changes (ticket scope, requirements, behaviour), technical requirements or architecture, a product or domain concept, a process or workflow, and comparing options. Use when the user says "/visualize", "visualize this", "visualise this", "explain this visually", "show me before vs after", "draw this out", or asks to see the impact of something just discussed.
argument-hint: "[what to show, e.g. 'scope before vs after the review comment']"
---

# Visualize

One picture of something the conversation has just worked through, shown inline above the reply. The discussion is the research; this skill turns its *findings* into a page the user can take in at a glance. Pictures and tables carry the content, and prose is only captions.

The style guide, `${CLAUDE_PLUGIN_ROOT}/skills/svg-diagram/references/style-guide.md`, says how to design the picture. Read it before step 3. It's shared with `svg-diagram`. The real icons it describes are in `${user_config.diagrams_dir}/icons`.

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

   When sources disagree, show the higher-trust one and name the conflict on the page in a line, rather than silently picking one. Re-check anything that can have moved since it was established (ticket status, PR state, comments newer than a note's `updated` date): a review comment that changed the scope can be newer than the dev note. Done when every planned cell traces to a source, and every conflict is either resolved or shown.

   Note the full URL and a short description of every ticket, PR, Slack thread and doc the page will name, ready to link when you build.

3. **Find the form.** Follow "Find the form" in the style guide for this question and these findings. One picture or block per idea; drop any that repeats another.

   When the question is who owns, contains or connects to what, and a skill that draws story scenes for this product is installed, use it for the main picture. Draw the relationship as the scene. Put exact values, such as limits or permissions, in a table under it, with the same care as a table on its own: coloured chips for states, and the rows that prove the heading highlighted. Save the scene as an SVG or PNG file in the session scratchpad and add it with `<img src="<absolute path>" alt="<what connects to what>">` at `width:100%`. T3 copies the file into the page. A scene keeps its own colours in light and dark. Request flows, code, ticket status and data keep the forms in the style guide.

4. **Build** one self-contained HTML page (inline `<style>`, no external assets except a scene file from step 3), following the style guide and the render rules below. Keep the source in the session scratchpad.

5. **Preview and check.** Run `html_preview` with the HTML inline, then read the screenshot. Check every label and cell against its source from step 2 (a PR marked merged may still be open). Check that text fits its boxes, that every ticket, PR, thread and doc is a link with its description, that nothing is cut off, and run "Check it" in the style guide. Fix and preview again. Done when every cell is sourced and nothing clips.

6. **Render** with `html_render` at the preview's `contentHeight`, with a title naming the subject.

7. **Reply** with only what the page doesn't say: the takeaway in one or two sentences, your recommendation, and at most one question the user needs to answer. The page stays the single source; describe it in no more than a line.

## Content rules

- **Before / after:** keep the same items in both states, so the eye sees only the difference. Say what a count measures ("counts criteria, not effort").
- **Requirements or architecture:** mark what exists, what's new and what's blocked.
- **Product or domain concept:** use the terms from the vault's glossary, defined once, with exact names, type codes, speeds and limits.
- **Options or a decision:** the recommendation must follow from what the picture shows.
- **Vault SVGs** are sources for facts. Redraw them for this frame instead of inlining them.

HTML/CSS and inline `<svg>` both work here, together or alone. The frame is 728px wide and scrolls. Below 560px, stack the columns or let a wide drawing scroll sideways.

## Motion

Add motion when the picture's point is movement and a still frame makes the reader work it out: which way something flows, or something travelling a route. One moving idea per page; everything else stays still. Numbers carry the order of steps.

| Shows | Technique |
| --- | --- |
| Direction of flow along a connector | CSS `stroke-dashoffset` animation on a dashed SVG `path`, or an animated `background-position` on an HTML connector drawn with `repeating-linear-gradient` |
| Something travelling a route | SVG `<animateMotion>` with an `<mpath>`, on one small dot. It keeps running under the reduced-motion setting, so hide the dot there |

Both run in `html_preview` and in the thread with no script (checked 12-16-2026); patterns are in `examples/motion-flow.html` and `examples/motion-route.html`.

- **Motion rides the connectors.** Rows, cards and chips that hold text stay still, so the eye stays on the content: in a stage strip the motion is the dashes flowing down the spine.
- **Frame 0 is the whole picture.** The preview screenshot is taken within about 100ms, and that still is what you check. Every label, arrowhead and colour is already in place, and the motion repeats what a static arrow or number says.
- **Slow and looping**: 1–2s a loop, `infinite`.
- **Reduced motion**: wrap CSS animation in `@media (prefers-reduced-motion: no-preference)`, and hide an `<animateMotion>` dot in `@media (prefers-reduced-motion: reduce)`. The arrowhead still shows the direction.

## Render rules (T3 `html_render`)

- Set no background, outer card, border or side padding on `html`, `body` or the outer element. Use the theme variables on `:root` (`--foreground`, `--muted-foreground`, `--card`, `--border`, `--secondary`, `--warning`, `--success`, `--chart-1`…`--chart-6`, `--code-background`, `--radius`, `--font-sans`, `--font-mono`) so the page reads in light and dark.
- Use fluid widths and fixed pixel heights for bars and charts. Never use `vh` or `height:100%`.
- A box with its own background gets 16px padding and `var(--radius)` corners.
- Pass the HTML inline to `html_preview` and `html_render`: they refuse a file `path` outside full-access threads.
- Link every ticket key, PR number, Slack thread and doc each time it appears, in captions and card headers too, with `<a href="<full URL>" target="_blank" rel="noopener">`. Put a short description next to it, such as "PROJ-412 (saved carts)" or "#128 (checkout page)".
- Colour carries meaning: one hue for the original or unchanged, one for added or changed, a muted or dashed style for other owners, and `--warning` text only for what changed.
- Outside T3 (no `html_render`), give the same frame as markdown tables and a Mermaid block in the reply.
