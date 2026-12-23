---
name: dev-note
description: Draft and maintain a dev note for a Jira ticket in the Obsidian vault (one folder per ticket under the dev notes folder), in the tracker shape set by the Development Template (Ticket · Approach · Assumptions · Code · API flow · Manual testing · Issues), with companion files for settled detail, diagrams, API evidence and test runs. Records decisions, assumptions and issues as single rows that move or change status as the work goes through planning, build and review. --test runs the manual testing scenarios into a run note with steps and screenshots. --open prints what is still open on a ticket (open issues and assumptions, manual checks not run, follow-ups), taking the key from the branch when none is given; with --all it lists settled rows too. --after cleans the finished note into a reference. Tickets that share a feature are grouped in a feature folder with one shared diagrams note; --diagrams adds to it, refreshes it after an edit, and settles entries. Use when the user says "dev note", "new dev note", "tracker", "draft a note for ENG-12345", "/dev-note", "/dev-note --after", "/dev-note --test", "/dev-note --list", "/dev-note --open", "what's still open", "open issues", "outstanding questions", "what tickets am I in the middle of", "list my dev notes", "log this decision", "add an issue", "manual testing scenarios", "run the manual tests", "test our assumptions", "feature folder", "diagrams note", "add a diagram", "refresh the diagrams", "/dev-note --diagrams", or when the conversation makes a call, states an assumption, raises or resolves an issue or question, or takes review feedback that changes the approach on a ticket that has a dev note, including "update the note", "update the tracker", "we decided", "that's answered", "this is unblocked" or "keep the note in sync".
argument-hint: "[ENG-12345 | note name] [--log] [--test] [--after] [--list [--all]] [--open [--all]] [--diagrams add <topic> | refresh | settle <entry>]"
---

# Dev note

One folder per ticket in the vault. The **dev note** is the way in: the working record while I build, and the reference for similar tickets later. Detail that would bury its tables goes in **companion files** beside it, linked by row id.

## Paths

Vault root: `vault_path`, resolved as `${CLAUDE_PLUGIN_ROOT}/reference/config.md` describes. `{DEV}` below is the dev notes folder inside it: `dev_notes_folder`, else the vault's existing `20 - Projects/<team>/Dev/`.

| What | Path |
| --- | --- |
| Ticket folder (from the vault root) | `{DEV}/<KEY> - <short name>/`, or inside its feature folder when it belongs to one (`{DEV}/<Area>/<Feature>/<KEY> - <short name>/`, see Feature folders). An existing folder named by key alone is fine. Always create it, even before there's a run note: it's the ticket's entry point |
| Dev note (in the ticket folder) | `<KEY> - <Jira summary without FE:/BE:>.md`. No area, no date |
| Companion files (in the ticket folder) | `<KEY> - Settled.md`, `<KEY> - Diagrams.md`, `<KEY> - API testing evidence.md`, `<KEY> - Manual testing.md`, `<KEY> - Known issues.md`. Each is created when it has something to hold (see Companion files) |
| Ticket index (from the vault root) | `{DEV}/../Dev Tickets.base`, a Bases table of every dev note, read from its frontmatter. Every note links it from its intro line |
| Feature files (in the feature folder) | `<Feature> Index.md`; `Diagrams/<Feature> Diagrams.md`, with its mock-ups and screenshots beside it; `<Feature> API Testing Evidence.md` |
| Templates (in `00 - System/Templates` from the vault root) | `Development`, `Settled`, `API Testing Evidence`, `Manual Testing`, `Known Issues` and `Feature Diagrams` (tickets' own diagrams too), each ending ` Template.md` |
| Screenshots and diagrams (from the vault root) | `00 - System/Attachments`, named `<KEY>-…` so a ticket's files can be found and pruned together. SVG diagrams shared by a feature are `<area>-<feature prefix>-<topic>.svg` there too (`nni-hp-checkout-split.svg`), so two features' diagrams never share a name; its mock-ups and screenshots live in its `Diagrams/` folder |

**The templates own the structure**: sections, columns, legends, frontmatter keys and formatting rules are in their `%%` comments, which I edit in Obsidian. This skill owns the process. If the two disagree, follow the template. Strip every `%%` comment and `{…}` placeholder from what you write.

**FIXED and DEFAULT.** What a template marks FIXED is a contract other skills read, so keep it exactly. Everything else is a DEFAULT: a good starting layout, there to be bent when this ticket's content reads better another way. Judge the rendered note: if a section comes out as a stack of one-line blocks, a wall of text or a mostly empty table, change the layout, and say what you changed and why in one line with the draft.

Vault style is in `~/.claude/AGENTS.md`. Tags: `dev`, the app or lib (never in the title) and 2–4 topic tags, as on sibling notes. Before moving or renaming a note, `grep -rlF` the vault for its file name, plain and `%20`-encoded, so you know which notes link to it. After a move, run the link script on the moved notes and on those notes (Links, below). After a rename, edit the file name in each of those links yourself, then run the script: it follows a file that moved, not one that changed name, and lists that link as broken.

## Companion files

A row's id is its address: `AC` acceptance criteria · `A` assumptions · `C` code · `E` API calls · `D` BE dependencies · `M` manual tests · `I` issues. The dev note keeps every row, and a companion file holds the detail under a heading starting with the same id.

| File | Holds | The dev note keeps |
| --- | --- | --- |
| Settled | Decided, Closed and Resolved rows too long for a table | The row, its outcome in a sentence, and a `Detail` link |
| Diagrams | This ticket's diagrams and mock-ups | A link where the picture helps |
| API testing evidence | Calls, results, trimmed JSON, the DTO fields the ticket uses | The API flow row, linked by its `E` id |
| Manual testing | Steps, observations, screenshots | The result row, linked by its `M` id |
| Known issues | Follow-ups with no home (`--after` offers it) | The Follow-up row |

- **Settle a row.** If its reason, not counting source links, fits in about two sentences with no screenshot, table or list, shorten it in place and stop: the table is its only home. Otherwise move the detail to Settled, in the entry shape its template sets (plain answer first, then labelled sections, code and steps collapsed), and leave the outcome and the link. The link holds the whole heading, `KEY-000%20-%20Settled.md#A9%20%C2%B7%20Short%20title`.
- **Reopen a row.** Move its entry back into the dev note's table whole, under the same id, and delete it from Settled.
- **Ticket or feature?** What only this ticket needs stays in its folder. It moves up to the feature's file when a second ticket needs it, or when it answers how the product behaves for anyone. Move it, and leave a link.
- **Moving detail between files:** write it to its new home and check it's there before shortening or deleting the original.
- **After creating a companion file**, add it to the dev note's Files line.
- **Pulling rows for another skill or a chat answer:** read the dev note's row first, and follow its link only when the detail is needed. Name a row as its ticket and id (ENG-12345 A9).

**Older notes** have bare issue numbers (`issue 3`), `Basis`, `Cost if wrong` and `Notes` columns, and JSON in the API flow callout. Read those as `I3`, `Detail` and evidence. When converting, `Basis` and `Notes` become `Detail`, an open row's `Cost if wrong` joins it, and a settled row's date (and who decided, if it wasn't me) goes in `Status`. A settled row's cost is kept only in Settled. Leave the layout alone for a small edit; when real work resumes on one, or at `--after`, offer to convert it: keep every number (issue 3 becomes I3), check that no fact, row or screenshot is lost, and fix citations in the notes that link to it.

## Links

**Body links are standard Markdown with a path relative to the note**, so a note navigates in any Markdown viewer (an editor preview, a coding agent's file panel) as well as in Obsidian. This replaces the vault style's wikilinks in every note this skill writes; notes I write by hand keep wikilinks.

| What | Form |
| --- | --- |
| Another note | `[Title](../Folder/Title.md)`, spaces as `%20` |
| A heading in a note | `[Title](Title.md#Heading%20text)`; in this note, `[Heading](#Heading%20text)` |
| An image or SVG | `![name](../../Attachments/name.svg)` |
| Frontmatter (`note`, `resources`) | `"[[Title]]"`: the only form Obsidian links in properties |

A width goes after the name, `![name|560](…)`, with the pipe escaped inside a table: `![name\|560](…)`.

After every write, edit, move or rename, run the link script on what changed: the note, or after a move the moved notes and the notes that linked to them. Leave out a note I wrote by hand: its wikilinks survive a move, and the script would convert them. Single-quote each path, with any `'` in it written `'\''`, since a ticket title can carry `$(…)`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/dev-note/scripts/note_links.py" --write '<note or folder>'
```

It converts any `[[wikilink]]` or `![[embed]]` still in the body (the templates' placeholders included), re-points links a move broke, and lists what it left: unresolved names, broken links, non-image embeds, names more than one file shares (it never picks one: write that link's path yourself) and notes edited while it ran. It also lists links to a heading that doesn't exist. After changing a linked heading, or converting a note, run it on the ticket folder and on every note that links in. Done when everything it lists is something you meant to leave.

## Feature folders

Several tickets about one feature share a **feature folder** (not "project", which means a Jira project or initiative here): a folder under `{DEV}` holding `<Feature> Index.md`, one folder per ticket, and `Diagrams/<Feature> Diagrams.md`. A ticket folder whose parent holds an Index is in a feature folder.

- **Create one** when a second ticket joins a topic that already has a ticket folder, or when I ask. On confirmation, move the ticket folders in, write the Index and the diagrams note from the Feature Diagrams Template, move in any diagram or mock-up the tickets already share, and update links. If the vault has no Feature Diagrams Template, stop and say so rather than inventing a layout.
- **The feature's diagrams note** holds the diagrams, mental models and mock-ups two or more tickets share, each once. One ticket's own go in its `<KEY> - Diagrams.md`. A ticket links its own as `[<Entry>](<KEY>%20-%20Diagrams.md#<Entry>)`. The template owns the layout (index, status callouts, captions); this skill owns when entries are added, refreshed and settled (`--diagrams`).
- **Ticket notes link to a shared entry** (`[<Entry>](../Diagrams/<Feature>%20Diagrams.md#<Entry>)`, every space in `<Feature>` and `<Entry>` as `%20`) and never copy or redraw it. Folding one in means embedding the same file, so an edit still reaches every note. Every ticket note in the folder has `[[<Feature> Diagrams]]` in `resources`.
- **Settled entries are context**, like a Decided assumption: read the Index and diagrams note before planning a ticket in the folder.

## Every invocation

1. **Find the note** by its ticket line: `grep -rlE '^ticket: "\[<KEY>\]' "20 - Projects" | grep -vE ' - (Settled|Diagrams|API testing evidence|Manual testing|Known issues)\.md$'`. The companion files carry the same line, so the second `grep` drops them (a bare key search also hits indexes and sibling notes). If it isn't in a ticket folder, move it into one without asking, and update links to it. If it's in an older shape (see Older notes), or was promoted from Unallocated with other frontmatter keys (`related-tickets`, `prs`, `code`, `environments`), offer to restructure it.
2. **Fresh epic.** `epic` is labelled `"[<EPIC> <Jira summary>](…)"`, since Dev Tickets groups by that label. If it's a bare key or the summary has changed in Jira, fix it.
3. **Merged check.** If `pr` is set, run `gh pr view <n> --json state`. If it's merged or closed and `status` isn't `done`, say so in one line and offer `--after`.
4. **Re-read before each edit.** Another session may have changed the note since you last read it.
5. **Fresh BE dependencies.** If the note has a BE dependencies table, re-check each row's Jira state and whether it's on our test env, update its checked date, and drop or replace rows whose ticket was closed as won't do or superseded.
6. **Fresh diagrams.** If the ticket is in a feature folder, check each Settled entry built on a PR: if that PR has closed unmerged or changed what the entry shows, say so in one line and offer to move it back to In flight, or `--diagrams refresh` if only the picture needs updating.

## New note

1. **Create the Sunsama task first**, before reading anything else, so the work shows on my day while I plan. Use the `sunsama` skill's `add` mode, which owns the title, ladder and notes format. Asking for the dev note covers it, so don't wait for the draft to be confirmed. If a task for the ticket exists, use it.
2. **Read the ticket** with the Atlassian connector: summary, description, ACs, epic, linked issues, comments and attachments, then its Confluence and Figma links. Find siblings via the epic and `gh pr list --state all --search "<KEY>"`. Every doc read goes in `resources`.
3. **Read the template, then the code** the ticket touches, so Code and Approach point at real lines.
   **Main is never the end state.** Before planning against the code, find the BE work the ticket builds on: the epic's children, linked tickets, JQL searches on the product's names and on the endpoint paths the ticket calls (`summary ~ "\"BE:\"" AND text ~ "<term>"`), and open FE PRs it touches. Read each BE ticket's description and ACs (and its PR or spec when the contract matters) so you know what it changes, then plan against it as if it had shipped. Record each in API flow's **BE dependencies** table, one row per ticket key, with its state from Jira and whether it's deployed to our test env: the env the testing notes (`testing_notes`) name for this work, verified with a read-only call where you can; if the env is unclear, ask rather than guess. A call the FE needs that no ticket covers is a ⚙️ BE Issues row asking for one. An in-flight change the FE can't be finished or tested without is an Issues row naming the env and who deploys it.
4. **Fill the template so nobody reopens the ticket to start work.** ACs added later in comments go in, attributed, with disputed or TBC ones marked. Seed at least one Decided Assumptions row (the approach), an Assumed row for anything built on without a source, and an Issues row for every open question or gap against the ACs or an existing PR. Leave Manual testing out; `--test` adds it. Seed the Glossary callout after Ticket with the terms I'd otherwise have to look up or re-derive: domain words I don't use daily (re-term, rack rate), and anything the ticket, code and backend name differently (`costCentre` vs `serviceLevelReference`). It's my reference: two columns, Term and Meaning here, defined as this ticket uses it. Cite a source inline only when it's genuinely worth following (the schema behind a code value, say), not on every row. Link the vault Glossary for anything already defined there rather than repeating it. List Jira attachments (filename, author, date) and embed an image only if it downloads (`downloadJiraIssueAttachment` via `discover` and `executeRead`).
5. **Draw only where a picture beats a table**, with the `svg-diagram` skill, named `<area>-<topic>.svg`. Run its render check. It goes in the ticket's Diagrams file, or the feature's when more than one ticket needs it (`--diagrams add`), and the dev note links it.
6. **Show the draft and wait for confirmation**, then write the folder, note and any diagrams, and report the note as a link to its absolute path, `[<note title>](</absolute/path/to/note.md>)`. Add the `obsidian://open?vault={VAULT_NAME}&file=…` link only where the client opens custom URL schemes (a terminal does, T3 Code doesn't).
7. **Finish the Sunsama task**: add the note's path to its notes, and any action items the note documents as follow-ups. Report its title with the note link.

## Logging (`--log`, and during the work)

At every stage, record what a later reader would otherwise have to re-derive or re-ask. Log directly when I've asked or just given the call; otherwise offer. Skip chatter.

**One fact, one home.** Settling something changes its row (Companion files says where the detail goes); it never copies it.

| When | Do |
| --- | --- |
| A call is made | An Assumptions row with Status `Decided MM-DD-YYYY` (name who decided if it wasn't me), or set an open row to Decided. `A` ids are per note: take the next free one in this note and never reuse one it has held, even if that row has moved to another note |
| Something is built on without a source | An Assumptions row with Status Assumed |
| An assumption is confirmed | By a ticket or doc: Status Closed, with Detail saying what settled it. By our own call: Status Decided |
| An assumption turns out wrong, or a decision is challenged | Back to Open with the new facts, plus an Issues row for anything built on it |
| A question, bug, gap or review finding comes up | An Issues row, ⚪ Open |
| An issue is real but doesn't need fixing for this ticket to ship | ↪️ Follow-up, with where it goes in Detail (a ticket, an unallocated note, or an owner). Not ✅ Resolved |
| An issue is answered or fixed | ✅ Resolved, with how in Detail (PR, `A` id, ticket, or won't fix and why). A call we made is also a Decided Assumptions row, which Detail cites |
| A domain fact turns out to hold beyond this ticket | Offer a `30 - Knowledge` note for it, add it to `resources`, and keep only the ticket-specific part here |
| A term comes up that I'd have to look up, or one word turns out to mean two things | A Glossary row. If a word was misused, fix it in every row that used it, and recheck any assumption built on the wrong meaning |
| An API call is run to answer an issue, an assumption or a manual check | Record it in the ticket's API testing evidence note, or the feature's when it answers how the product behaves, the way `api-notes --test` says, even when nobody asked for `--test`. A re-run updates that section in place, with the date and time it ran. The row that asked (the issue, assumption or manual check) links the section and keeps only what the result means for the ticket, never the calls, statuses or trace IDs |
| The UI itself is the evidence (a label, a layout, a state) | Save a screenshot to Attachments and embed it in the row or section it supports. When nothing cites it any more, delete the embed and the file |
| A new doc or source is read | Add it to `resources` |
| A call changes what a shared diagram or mock-up shows, or settles it | Offer `--diagrams refresh` or `--diagrams settle`. The Assumptions row holds the decision; the diagram only shows the result |
| A BE ticket the work depends on appears, changes state or reaches our test env | Add or update its row in BE dependencies, with the date checked. A newly needed call with no ticket is an Issues row |
| Something gates the work | `status: "🚩 blocked: I3"`; set it back when the row settles |
| A discussion settles a call that changes the scope, ACs or approach | Once it has settled, not per row: offer to refresh the PR description, and `update-ticket` if the ACs moved |

There is no to-do list. Open Issues rows and ⏳ Manual testing rows are what's outstanding.

After every edit: open Issues rows first, by priority (🔴 → 🔵), then ↪️ Follow-up rows, then resolved rows by id; Assumptions: open rows by priority, then settled rows by id. Close only what is clearly settled; a partial answer stays open with what remains in Detail. If the Sunsama task exists, add a subtask for a new blocker and tick it when it clears. Set `updated` and end with one line: `Closed: … · Still open: …`.

## Prose

Applies to every row or paragraph added, edited, moved or resolved.

- **Concise.** Each point once, in the fewest words that keep its reason, source, owner and date. Cite another row, the ticket or the PR (I3, A16, ENG-…) instead of restating it.
- **One point per paragraph**: current state, then the reason, then the pointer. In a table cell, separate paragraphs with `<br><br>`. A row's bold lead is one sentence; the rest goes in Detail.
- **No blank line under a heading or label.** The paragraph or list under a heading or bold label starts on the next line, and so does a list after a lead-in ending in a colon. Tables still need the blank line.
- **Present tense, nothing stale.** Rewrite the whole row as it stands now, not just the changed clause. Drop superseded states, dated "**MM-DD-YYYY:** …" updates, how a settled finding was reached (intermediate commits, review rounds, rebase mechanics), caveats since answered, and context that no longer touches the work. Keep why a call was made, the evidence for an open issue, who agreed and when, and how a row was resolved. Git, the PR and Jira hold the history.
- **"AC" or "AC3"**, or "acceptance criteria", never "criterion": I hate the word.
- **Nothing ephemeral.** No scratchpad or `/tmp` paths, unpushed-commit counts or draft locations; they're gone next session.

## Manual testing (`--test`)

The first regression pass once dev is complete and the decisions have settled, so wrong assumptions surface before peer review or QA. Not during the build.

1. **Draft scenarios from the note.** Every Decision, assumption, AC or resolved issue whose truth depends on runtime behaviour (a flag, a role, a backend response, a redirect, real data) gets one. Skip what a unit test proves and say so. Show the draft and wait for confirmation.
2. **Check prerequisites before running**: the VPN, Chrome DevTools MCP (`list_pages`), auth, and that the test data still exists (shared test environments change daily). Ask me for anything missing rather than recording ⏳ Not run for a reason I could fix in a minute.
3. **Run each scenario into the run note** (from the Manual Testing Template; fill `build` with the branch and short SHA or the deployed URL, `environment` and `updated`), using the browser rules in the testing notes (`testing_notes`, see `${CLAUDE_PLUGIN_ROOT}/reference/config.md`), and offering to save anything new you learn there. As you go, record the steps someone could repeat (URL, clicks, inputs, flag changes), what you observed, and a screenshot wherever the visual is the evidence, named `<KEY>-M<n>-<slug>.png` and annotated if it helps. When a scenario runs against both mocks and the live API, keep the runs apart: a results table with one row per run (Mocks, Live API), then its screenshots in a two-column table (`Mocks | Live API`), matching shots side by side on the same row with a short caption above each (`Preview<br>![…](…)`) and an empty cell where one run has no counterpart. A scenario with screenshots from only one run gets no table, just the embeds under a "Mocks:" or "Live API:" label. Writes are fine on the shared test environment within the ticket's scope; anywhere else, ask first.
4. **Can't test it ourselves?** (no data in a state we can reach, a write we mustn't make, a BE dependency not deployed, a role we don't hold). Stop on that scenario, tell me the specific reason, and confirm before deferring it. A confirmed one becomes 🧪 QA (reason) and goes in the run note's QA handoff with the setup and steps QA needs, ready to paste into the ticket.
5. **Record the result on the dev note's row**, with the date: ✅ Pass, ❌ Fail (I3), 🧪 QA (reason) or ⏳ Not run (why, only for one we'll run ourselves later). A failure opens an Issues row linking its run-note section; one that contradicts an assumption moves it back to Open. A rerun replaces the scenario's section and screenshots; delete the old files.
6. **Reuse the evidence**: screenshots for `pr-screenshots`, which crops them again for the PR, and a link to the run note plus the QA handoff in the PR's testing section.

## Diagrams (`--diagrams`)

Works on the ticket's `<KEY> - Diagrams.md`, or the feature's diagrams note when more than one ticket needs the picture. Follow the Feature Diagrams Template's `%%` rules for layout, statuses and captions.

- **`add <topic>`**: draw the diagram with `svg-diagram`, or the mock-up from a real Portal screenshot (mock-up HTML plus a PNG shot from it with headless Chrome at 2x, both beside the note). Add an index row and an In flight entry (or update the entry if one for the topic exists), and link it from the ticket notes it serves. Show it and wait before writing.
- **`refresh`**, after I edit a definition or a mock-up's HTML:
  1. Rebuild the changed SVGs with `svg-diagram`'s `build.py` and run its render check. Re-shoot only the PNGs whose HTML is newer than the PNG.
  2. List everywhere each changed file shows: vault notes (`grep -rlF` for the file name, and for `<Feature>%20Diagrams.md#`) and HTML artefacts that inline it. Re-inline those artefacts with `doc-artefact`'s `inline_svgs.py`; an inlined copy doesn't update by itself. If `doc-artefact` isn't installed, list them as not refreshed.
  3. Re-read the caption and any ticket-note prose next to each embed, and offer edits where they now disagree with the picture. Don't write them unasked.
- **`settle <entry>`**: move it to Settled once it matches built code or the team agreed it, and set its status (Built with the PR links, or Agreed). The reverse when code or a decision moves away from it. Who agreed and where goes in the ticket's Assumptions row, not the diagrams note.

## `--after`: cleanup pass

When the ticket is merged (the merged check offers it) or in final review. Draft every change, show a summary, and write only on confirmation. Never drop an Assumptions or Issues row. Convert an older note first (see Older notes). Keep anything added in conversation outside the template (a Verifying paragraph, a reference section, a caveat); if it's long or clutters the main read, move it into a collapsed `> [!note]-` callout rather than cutting it.

1. **Structure.** Remove empty tables and sections, stubs, `%%` comments and placeholders. Every frontmatter key stays; drop any the template doesn't list. Set `status: done`, `branch` and `pr`. Check the note shows correctly in Dev Tickets: tagged `dev`, `ticket` set, `status` one of the template's five values, `updated` a `YYYY-MM-DD` date, and the intro line links the Dev Tickets base. Rename it to the naming rule if it isn't already.
2. **Approach.** Past about 15 lines of prose or 8 bullets, run `compact-notes --section "Approach"` with "keep the durable points and the review outcomes; remove dead ends unless one explains an Assumptions row". Fold any decision or question it finds into its table first. Never run it on the tables.
3. **Settle the rows** as Companion files says, and check none is left claiming work that has since shipped. Each Manual testing row is ✅, ❌ with its issue, or 🧪 QA with a reason; no ⏳ left. Each Issues row is ✅ Resolved with how, ↪️ Follow-up with where it goes, or ⚪ Open with an owner. A follow-up with no home (no ticket, no owner action) is offered for `<KEY> - Known issues.md` in the ticket folder, built from the Known Issues Template (columns and Reproduction format are in its `%%` comment); create it only on confirmation, and skip it when nothing qualifies. The dev-note row stays, and its Detail says "Tracked in [<KEY> - Known issues](<KEY>%20-%20Known%20issues.md)". A follow-up that's an action someone owns (tell Tech Pubs, raise a ticket) stays only in the dev note. Each open assumption becomes Decided or Closed, or names who still has to align.
4. **Prose and tables.** Apply Prose everywhere. Every table has a blank line before it (inside a callout, a line holding only `>`), the header's column count on every row, and the ordering from Logging.
5. **References.** Ticket keys and PRs linked (with the base branch if stacked). Code paths exist on `main`, lines and the version note refreshed. API curls re-run and the note fixed if a response changed. `repos` matches what was touched. Diagrams match what shipped, shared ones included; offer to settle diagrams-note entries this ticket built. Every `resources` and `specs` item resolves, and `specs` lists every API flow call that has a spec, and every doc the body cites is in `resources`. Don't invent a link; leave it plain and say so.
6. **Screenshots.** Delete any in the dev note or Settled that nothing cites. The run note keeps its own as the test record.
7. **Promote.** Suggest answers for the vault-wide `General Q&A Log.md` and facts for `30 - Knowledge` that aren't there yet. Offer Glossary terms that hold across the company (not just this ticket) for the root `Glossary.md`, one line each, company terms only. Keep the root row deliberately generic: what the term means at a high level, with no field names, API versions, product-specific rules or ticket context. Code names and generic terms stay out. Once promoted, the note's row keeps only the ticket-specific part and links the Glossary.
8. Set `updated` and report what changed in a short list, with the note's path link.

## List (`--list`)

Read-only, and skips "Every invocation". Find every dev note: `grep -rlE '^ticket: ' "{DEV}"`, dropping companion files as Every invocation's step 1 does. From each note's frontmatter read `ticket`, `epic`, `status`, `pr`, `branch` and `updated`. Show in-flight notes (`status` not `done`) as a table sorted by `updated`, newest first, grouped by feature folder where there is one, with the columns Ticket (key and short title), Status, Epic, PR, Updated, plus the number of open Issues rows and Assumed rows when it's cheap to count. `--all` includes `done`. Put `🚩 blocked` first. Flag a note with no recent update (over 14 days) as stale, and one whose PR is merged or closed but whose status isn't `done` (`gh pr view <n> --json state`) as ready for `--after`. End with the counts per status.

## Open items (`--open`)

Read-only. Prints what's still outstanding on one ticket, so nobody has to scroll the note's tables to find it. Of "Every invocation" it runs only step 1, to find the note.

1. **Pick the ticket.** Use the key if one is given. Otherwise take it from the current work: the branch name (`git rev-parse --abbrev-ref HEAD`, the first `[A-Z]+-[0-9]+` in it), then the ticket the conversation is about. If the two disagree, or neither gives a key, ask.
2. **Read the note fresh**, since another session may have changed it, plus its run note if there is one.
3. **Print these groups in order**, leaving out any that's empty. The dev note's tables are enough: open a companion file only when a row's outcome isn't clear without it.

   | Group | Rows | Columns |
   | --- | --- | --- |
   | Open issues | Issues rows that are ⚪ Open, by priority | # · Issue · Priority · What's left (the next action and its owner, from Detail, in one line) |
   | Open assumptions | Assumptions rows that are Assumed or Open | # · Assumption · Who has to agree |
   | Manual checks not run | Manual testing rows with ⏳ or ❌ in any result column | # · Scenario · Waiting on |
   | Follow-ups | Issues rows that are ↪️ Follow-up | # · Issue · Belongs to (a ticket or an owner) |

   Take each Issue or Assumption from the row's bold lead, cut to its point. Give every ticket key a short plain-English description beside it, and name the endpoint beside every API field, as the note does. Keys, PRs and SHAs are links, as Rules says.
4. **End** with one line of counts (`3 open · 1 assumed · 1 check waiting · 4 follow-ups`) and the note as a path link. If nothing is outstanding, say that in one line instead.

`--open --all` lists everything on the ticket, settled rows included. After the four groups above it adds:

| Group | Rows | Columns |
| --- | --- | --- |
| Resolved issues | Issues rows that are ✅ Resolved | # · Issue · How (from Detail, in one line) |
| Settled assumptions | Assumptions rows that are Decided or Closed, one row each | # · Assumption · Status · Settled by (a Decided row: who and when; a Closed row: the check, ticket or doc that confirmed it, with its date) |
| Manual checks passed | Manual testing rows that are ✅ or 🧪 QA | # · Scenario · Result |

Its count line covers every group.

Don't edit the note. If a row looks stale (its next action has already happened, or a PR it waits on has merged), say so under its table and offer `--log`.

## Rules

- **Every ticket key, PR number and commit SHA is a link**, every time it appears: in the note's body, tables and callouts, and in anything this skill prints in chat (`--open`, `--list`, drafts, summaries). `[ENG-12345](https://<jira-site>/browse/ENG-12345)`, `[#3950](https://github.com/<org>/<main-repo>/pull/3950)` (name the repo for any other, `[backend #3774](…)`), ``[`ba1aaf7`](https://github.com/<org>/<repo>/commit/<full sha>)`` (the full SHA from `git rev-parse`, shown as 7 characters). Never a bare key or SHA, which has to be copied into a browser to trace. A PR or SHA whose repo isn't known stays plain and gets said so. In chat, these are always `https://` links, since the chat opens only `http(s)` URLs and file paths; code links there go to GitHub or a file path, not `zed://`.
- **Code links** open in Zed: [`File.ts:143`](zed://file/<absolute path>/File.ts:143), always the full absolute path, checked with `ls` and `grep -n` first. No line when there isn't a specific one. A repo with no local checkout stays plain text. A link in a message to someone else uses GitHub, since `zed://` only opens on this Mac.
- **API calls**, for the API flow table and its evidence:
  - **Mark new vs existing** in the BE and FE columns (🆕 new for this feature · 🔀 existing, gains support for this product · ♻️ existing, unchanged), and the same in the Code table's last column. Check BE against the PR's file list (`gh api repos/<org>/<repo>/pulls/<n>/files`: added vs modified) and FE with a grep for callers. Call out legacy endpoints the feature stops using, so incoming APIs stand apart from existing ones.
  - **Follow `api-notes`' API conventions** for copying the real request, running calls (credentials, read-only first, planned writes), pretty-printing bodies and redaction. A response that disagrees with the code's types or the ticket is an Issues row. A question about what the API allows, or a check on an issue or assumption, goes through `api-notes --test`: the evidence note holds the calls, JSON, statuses and trace IDs, and the row links its section and says what the result means for the ticket.
  - **Can't run it?** Build the response from the schema in the code, link that schema, and use `…` for unknown values.
  - **Link the contract** as `api-notes` says, and put every operation with a spec in the `specs` frontmatter key, captioned with its method and path, so the contracts sit together in Properties. For an endpoint not built yet, link its RFC, ticket or PR. With no spec, write "no spec yet", add the assumed shape as an Assumed row and a ❓ Issues row naming the owner.
- **Confirm first** before creating a note, restructuring one, or writing `--after` changes. Logging a call I've just given, and moving a note into its ticket folder, need no confirmation.
