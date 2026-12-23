---
name: guided-code-review
description: Guided review of a GitHub PR from its URL. Shows the whole review as one trimmed HTML page, in the thread in T3 Code or as a private Artifact page elsewhere (verdict, the fix before and after, PR screenshots, findings from Matt Pocock's two-axis code-review with their asks, comments ready to post, how the change works with condensed diffs, and the claims checked). Every reference is a link. Use only when the user, or the prompt that started the thread, asks for it by name ("guided code review", "/guided-code-review"). A plain "review this PR" isn't a request for it.
argument-hint: "<GitHub PR URL>"
---

# Guided code review

Input: a PR URL (`https://github.com/<owner>/<repo>/pull/<n>`). Output: **the review page**, one HTML page holding the whole review.

- **In T3 Code** (its `mcp__t3-code__*` tools are present) the page is shown in the thread with `html_render`, so I read it without opening a browser.
- **Anywhere else** it is a private Artifact page, followed by a terminal summary that gives me the verdict and the link. Shape: [`examples/terminal-summary.md`](examples/terminal-summary.md).

This is read-only. Leave the PR alone: no comments, reviews, labels or pushes. I post the approval comment myself. Never check out a branch in any working checkout either. The one exception is the review worktree T3 makes for this thread (step 1).

**Examples.** [`examples/`](examples/README.md) holds worked sections from real reviews (a CI-pipeline fix and a small UI fix) and one whole page as shown in a T3 thread, with invented content. Read the ones that match the PR before writing. They're a guide to shape, density and tone. Don't copy them: every PR needs its own picture, headings and words.

## Rules for the output

**Write for a newcomer.** The reader hasn't seen the ticket and may never have worked in this area. Every domain noun the review leans on (a "card", a "cycle", a "watermark", a product or workflow name) is explained in a few words where it first appears, not in a glossary at the end. Use one name for each thing throughout: a "popup" doesn't become a "card" two sections later. If the review can't be read without the ticket, it isn't finished.

**Trim.** Every section, sentence and table row has to help me decide whether to approve or what to ask for. How the area works in general and how the change ships are context: give them a line where a finding needs them, or fold them into a collapsed block. Never give them a section of their own. Trimming keeps each finding's cause, its numbers and its caveats.

**Link everything.** The review is a jumping-off point, so every reference I might open is a link, in prose and in table cells. Keep the link text short (`ENG-39784`, `#4097`, `planNotify.mjs:397`) and put the URL behind it.

| Reference | Link to |
|---|---|
| Ticket key, PR number, commit SHA | its Jira, PR or `…/commit/<sha>` URL, including ones mentioned in passing |
| `file` or `file:line` in a file the PR touches, even a line outside the changed blocks | the PR's Files changed anchor: `…/pull/<N>/files#diff-<sha256 of the path>R<a>-R<b>` (`L` for a removed line). Hash the path as data, quoted, never expanded by the shell: `printf '%s' "$path" \| shasum -a 256`. Leave off `R<a>-R<b>` for the whole file. In T3 it opens the PR view at those lines, and unfolds the diff to reach a line outside a changed block. Check the path against `gh pr diff --name-only`, not by eye |
| `file` or `file:line` in a file the PR doesn't touch | `…/blob/<head sha>/<path>#L<a>-L<b>`, pinned to the head SHA so lines don't drift |
| Endpoint | its operation in the OpenAPI spec (`…/operations.yaml#L<n>`, pinned to a SHA), or the client code that calls it when there is no spec. Write the method and full path every time |
| Function, type, component or flag named in the text | its definition: the PR anchor when the PR touches that file, otherwise the blob. "Has a test" links to the test |
| Check, job or run | its URL from `gh pr checks` or `gh run list` |
| Workflow | its file at the head SHA, and its runs page (`…/actions/workflows/<file>`) |
| A count of runs ("six runs failed") | the runs themselves, plus the workflow's runs page filtered to them (`?query=is%3Afailure+event%3Apush`) |
| Confluence, docs, specs | the page URL |

Don't invent a URL. If one couldn't be resolved, leave the reference plain and list it in the not-checked line.

**Severity**: one legend everywhere:

| Mark | Meaning |
|---|---|
| 🔴 | blocking: must change before merge |
| 🟠 | should fix: wrong or misleading, but not unsafe to merge |
| 🟡 | nit: optional |
| 🔵 | note: context for the reviewer, or future work |

AC and check status use ✅ met or passing · ⚠️ partly, or unproven until later · ❌ not met or failing · ⏳ pending.

**Fit the size of the PR.** A one-concern PR gets a sentence where a big one gets a table: no numbered steps for one change, no empty Standards table. A section with nothing in it becomes one line saying why ("No app route: runs in CI"), never an empty table.

## 1. Gather

**Review worktree (T3 Code only).** A review thread gets its own worktree at the PR's head, so the local file links match the code under review and the PR can be run. Do this before anything else. Skip it as a subagent, because the worktree belongs to the parent thread.

1. Call `t3_worktree_status`. If `attached` is true, stay in that worktree and go to step 3.
2. If `attached` is false, call `t3_worktree_handoff` with `branch: "t3/review-pr-<N>"`, `baseRef: "<the PR's base branch>"`, `startFromOrigin: true` and a `continuationPrompt` that names this skill and the PR URL and repeats any limits the first prompt set. End the turn there: the review starts when the thread resumes. If the handoff fails, say so in one line and review from the current checkout.
3. On a `t3/review-pr-<N>` branch, compare `git rev-parse HEAD` with the PR's `headRefOid`. A project setup script may have moved it already. If it differs and `git status --porcelain` is empty, run `git fetch origin pull/<N>/head && git reset --hard FETCH_HEAD`. Never reset any other branch: someone may be working there.

**Shell.** Keep refs in a variable and always write `"${H}:<path>"`, with braces. In zsh, `$H:t`, `$H:l` and `$H:a` are path modifiers and silently mangle the ref. Call git as `/usr/bin/git` or with `GIT_DIR` set if a shell wrapper intercepts `git`.

**PR.** `gh pr view <url> --json title,body,headRefName,headRefOid,baseRefName,commits,files,additions,deletions,author,reviews`. Save `gh pr diff <url>` to the scratchpad and read it in parts. `headRefOid` is the SHA that file links pin to.

**T3 thread.** In T3 Code (its `mcp__t3-code__*` tools are present), link the PR to this thread with `link_pull_request`, and once the ticket is known rename the thread to `Code review | <ticket key> | <short title>` with `t3_thread_update`. A review-only thread needs the link too: it's how I comment on the PR from T3, and it's thread metadata, so the PR itself stays untouched.

**Git refs.** Fetch into a bare repo under a private namespace, so no working tree or branch is touched. Use an existing bare mirror if there is one (eg `~/workspaces/.mirrors/<repo>.git`). Otherwise make a blobless bare clone in the scratchpad (`git clone --bare --filter=blob:none`).

```bash
git -C $M fetch -q origin +refs/heads/<base>:refs/review/<N>/base +refs/pull/<N>/head:refs/review/<N>/head
B=$(git -C $M rev-parse refs/review/<N>/base); H=$(git -C $M rev-parse refs/review/<N>/head); echo "$B $H"
```

`H` must equal `headRefOid`; if it doesn't, the author has pushed, so gather the PR again. From here on use those two SHAs, not the refs: another review of the same PR can move the refs while this one runs.

Diff `${B}...${H}`, and check that its file count matches `gh`'s `files`. A stale base pulls in other people's merged work.

**Screenshots.** If the PR body has images, fetch them so the page can show them. The plain `github.com/user-attachments/…` links answer a script with a sign-in page, so read the signed links from the rendered body instead and download them straight away, because they expire within minutes:

```bash
gh api -H "Accept: application/vnd.github.html+json" repos/<owner>/<repo>/pulls/<N> --jq .body_html \
  | grep -oE 'https://private-user-images\.githubusercontent\.com/[^"]+' | sed 's/&amp;/\&/g'
```

Save each with `curl -sSL -o <scratchpad>/shots/pr-<i>.png "<url>"`, check it's an image (`file`), and look at it so you can caption it and say which page and state it shows. The page can't load them from GitHub later, so they travel with it (step 3). Note which affected views have no screenshot.

**Checks and pipelines.** `gh pr checks <url> --json name,state,link,workflow`. If the change runs inside a pipeline (a workflow, script or tool), `git grep` the changed paths or package under `.github/workflows` to find the workflows that run it. Note whether each one runs the code from source or from a released package: that decides when the change goes live.

**Evidence.** Only for a change whose proof lives outside the PR: failing CI or workflow runs, a production incident, an external system's behaviour. When it applies, list the runs with `gh run list -w <file> --json databaseId,conclusion,event,createdAt,displayTitle,url`. Find each run's failed step with `gh run view <id> --json jobs`, and confirm the error with `gh run view <id> --log-failed | grep`. Recount: if the number has moved on since the ticket was written, say so. Do the same for PRs the body cites (`gh pr view <n> --json title,state,mergedAt`).

**Ticket.** Take the Jira key from the PR title, branch or body. Fetch it through the Atlassian MCP (v2 connector, `view: "evidence"`) for the description, ACs, labels, parent epic and links, then fetch the epic's summary.

**QA label.** Leave it alone. The dev chose it, often because the change sits behind a feature flag or QA tests it later under a test plan. Don't raise it as a finding, note or ask; it can appear as a plain fact in Reference.

**Area docs.** Read what the repo says about the area the diff touches, so the review explains the area in the repo's own terms: docs the changed files or the PR body link to, a `documentation/` or `docs/` folder or README beside them, and the area rule in `.agents/rules/` or `.claude/rules/`. `git grep` the changed module's main nouns in `*.md` at the head ref to find them.

**Routes and environments.** For an app change, trace each changed component up to the page files that render it, and learn the routing convention from the repo's `AGENTS.md` or router setup. Take environment URLs and the PR preview pattern from the team note. The page spends one line on this: where to open the change and what to click.

**Confluence.** One CQL search on the feature's nouns, the epic's theme and "test plan". Keep only pages a reviewer would open: design or spike pages, the epic's plan, test plans for the same area.

## 2. Code review

Use `mattpocock-skills:code-review` with the fixed point and spec you already have:

- **Diff**: `${B}...${H}` in the mirror. Read files with `git show "${H}:<path>"`.
- **Spec**: the Jira ticket.
- **Standards**: root and per-app or per-lib `AGENTS.md` and `CLAUDE.md`, plus `.claude/rules/*`. These may exist only on disk in a local checkout. If so, read them there and say so.

For a diff under about 300 changed lines, do both axes inline. For a larger one, give Standards to one background agent with the full brief, and do Spec yourself while it runs.

**Claims.** List the factual claims in the PR description (a cause, a size, "same as X", "also affects Y") and check each against the code, the history or a run. Show them on the page under What was checked, leaving out any an AC row already covers. A claim the code or a workflow contradicts becomes a 🟠 Spec finding instead.

## 3. Write the page

Base every statement on the diff, the PR body, the ticket, a run or a doc, and keep every link. Run the prose (not code, paths, URLs, keys or table data) through this plugin's `humanizer` skill in embedded mode, or read `../humanizer/SKILL.md` if it isn't loaded.

The page runs script, so HTML-escape everything that comes from the PR, the ticket, the code or a run (`&`, `<`, `>`, and quotes inside an attribute), and link only to `https://` URLs. Quoted code and comments are where markup slips in.

### The page

A page can show what plain text can't, so use a picture wherever a reviewer would otherwise have to read a paragraph to work it out, and none for decoration. A PR that changes a flow always gets one: a function's or page's control flow, the order of requests, a user's path through pages, or a state and its guards. Mark the steps the PR adds, changes or removes. When it only adds a branch or a step, one drawing with the new part marked shows both versions. When it changes or removes one, draw before and after. Order the page by what I do with it: decide, ask, post, then check the working. Keep the five section names in the table. The headings under them state their point ("The text now stops at 3,000 characters", not "Limit change"). Leave out a section that doesn't apply.

| Section | Answers | What goes in it | Example |
|---|---|---|---|
| Header | Can I approve? | The PR's title in plain words. A lede of one or two sentences on what it does, which also explains the area's main noun. A verdict band with the verdict, the one thing to decide first, and the severity tally. A row of facts: PR and author, ticket and its title, size, CI, head commit | [chat page](examples/chat-page.html) |
| What to ask and post | What do I ask for, and what do I post? | One block per 🔴 and 🟠 finding: severity, axis and location, a heading that states the problem, its cause, a drawing when it saves a paragraph (always for a finding about a path, such as a dead end or a skipped step), how to reproduce it when it wasn't run, the **Ask**, and the optional comment to post, as GitHub markdown. Then 🟡 nits in one block, and the approval comment, or "Approve with no comment" | [chat page](examples/chat-page.html) · [findings](examples/findings.html) · [approval](examples/approval.html) |
| What changed | Is the change right? | Numbered steps. Each has a heading that states its point, a sentence or two, its drawing, and a condensed diff folded under "Show the code" when the code says it best. For a UI change, draw the component before and after. For a change to a flow, draw the flow, with a sequence when the order of requests matters and a state drawing for a new state or guard. For limits or sizes, a chart. For a pipeline fix, the runs as a timeline | [chat page](examples/chat-page.html) · [UI](examples/header-ui.html) · [pipeline](examples/header-pipeline.html) · [chart](examples/change-chart-flow-diff.html) |
| What was checked | What is the proof? | One table of the ticket's requirements or ACs: result and evidence. A second table for claims in the PR description that no AC covers. The PR's own screenshots, cropped to the part that changed, each with a caption. Then **Not checked**: the one place for everything unproven, including states no capture shows and the standards that were read | [chat page](examples/chat-page.html) · [claims](examples/claims-checked.html) |
| Background | Where next? | Collapsed blocks: the 🔵 notes, including how the change ships when it matters, and `link: what it is` for tickets, specs and pages not linked above | [chat page](examples/chat-page.html) |

Page rules:

- Say each fact once, in the section it belongs to. No "see the drawing above", and no caveats in grey notes around the page: they go under Not checked.
- Prose, tables and drawings share one width. Don't cap the line length of paragraphs on their own.
- Keep the styling quiet, so what matters stands out: only the verdict and the finding cards have a coloured edge. A card has a header strip with its severity, axis and location, and its comment to post sits inside it.
- An endpoint is always the `.ep` style from `chat-page.html`: a method badge and the path, linked. A file, function or type is linked code. Plain code is only for values and field names.
- On the page, show severity as a word with its colour, and leave the emoji marks for the terminal summary. The tally's four counts are centred in columns of equal width.
- Findings are cards, not a `Severity | Where | Finding` table.
- Never put two wide tables side by side. Text columns must wrap.
- A diff marks added and removed lines with `+` and `-` as well as colour, and wraps long lines.
- Anything collapsed is a `<details>`, so it opens without a script.
- Draw in HTML and CSS or inline SVG, so a drawing follows the theme and reads without a script. Not Mermaid or ASCII art.
- Build a flow from the flow styles in `chat-page.html`, whose opening comment says how. When a flow needs both a before and an after drawing (see above), stack them at full width. Draw each choice as a fork with a label on every branch.
- Every box edge and arrow in a drawing must stand out from the background in light and dark. `--border` is too faint for them. Mark what the PR added, changed or removed with a word as well as a colour, and leave unchanged steps plain.
- Label every drawing or figure that isn't a capture or a measured run: "A drawing based on the diff", "Figures marked 'about' come from the ticket".
- PR screenshots are evidence of what the author saw. Caption each with the page and the state it shows.

### Check before showing

- The tally matches the findings, nits and notes on the page.
- Search the page for code that isn't a link, outside diffs (their header links to the lines). Each one is a value or a field name, not a file, function, type or endpoint.
- The PR's `headRefOid` is still the head the page was built from. PR diff anchors open the PR's current diff, so if the author pushed since, gather again and rebuild the page.
- No fact appears in two sections, and each comment to post sits with its finding.
- Each finding still says why it happens, with every number, link and caveat it had before trimming.
- Each thing has one name, and no term appears before its few-word explanation.
- Every flow the diff changes has a drawing, with the PR's steps marked: added, reordered or removed steps, and changed guards and branches. If a paragraph walks through steps in order, draw them instead.
- Look at each drawing in the preview: the boxes, arrows and marked steps are clear at a glance, in light and dark, and no step sits on a branch it doesn't belong to.
- Nothing is on the page only because it was gathered.

### In T3 Code: show it in the thread

Start from [`examples/chat-page.html`](examples/chat-page.html): its CSS uses the theme variables `html_render` asks for and holds every pattern above. Check the page with `html_preview`, then show it with `html_render`.

First find out whether the thread is full-access: send a one-image test page to `html_preview`, inline, with an `<img>` that points at one of the downloaded screenshots by absolute path. If the image loads, the thread is full-access. If the tool refuses ("only full-access threads may pass a local image path"), it isn't. The answer decides how the page and its screenshots travel:

| | Full-access thread | Any other thread |
|---|---|---|
| The page | Write it to a file in the scratchpad and pass `path` to both tools, so you never retype it and the 512,000-character inline limit doesn't apply | Pass it inline as `html`: `path` is refused too. If the page passes the 512,000-character limit, trim the What changed drawings to the steps the PR changes |
| Screenshots | Crop each to the part that changed, save it as its own file at full resolution, and put it in the page by absolute path, as in the example | Tile them into one or two PNGs with headless Chrome and put those in the reply as markdown images with absolute paths. Say on the page that the captures are under it |
| The reply | The file links below, and nothing the page already says | Those images and the file links below |

Don't embed screenshots as base64 in an inline page. A size that's safe to type comes out blurry, and one mistyped character breaks the image. When the thread isn't full-access, say so once in the reply: switching it to full access gives a sharper page.

- **Comments to post.** Each is a `.post` block with a **Copy** button and a `<pre>` with `user-select: all`. The script in `chat-page.html` copies the text, and leaves it selected if the frame blocks the clipboard, so a click on the text still works without it.
- **File links.** T3 hands a link clicked on the page to its chat link handler. A PR Files changed anchor (see Link everything) opens T3's PR view at the file and lines, as long as Settings › Integrations › "Open pull requests in T3 Code" is on, which is the default. Any other link opens in a browser: the page passes only `http(s)` links to T3, and no link from it reaches the file viewer. So in the reply, give each line the page links in a file the PR doesn't touch (a 🔴 or 🟠 finding, or a line a nit points at) as a markdown link to the absolute path in the local checkout, with the line after a colon: `[useDiagramHostedPorts.ts:90](/Users/me/repo/apps/portal/src/composables/useDiagramHostedPorts.ts:90)`. T3 opens those in its file viewer. Use the review worktree's path. If the thread has no review worktree, leave its checkout where it is, and when that isn't at the head SHA, say which commit it's at and that the line numbers may be off.
- **The reply** under the page holds only what the page couldn't, as in the table above. No summary.

### Anywhere else: publish an Artifact

Load the `artifact-design` guidance as the Artifact tool asks, and start from [`examples/page-base.html`](examples/page-base.html) for the tokens, the hero, the tally and the section pattern. Publish the page private, with any screenshots in `files`, and give each comment a **Copy** button that copies it as GitHub markdown.

Then print the terminal summary. It points me to the page and doesn't repeat it: the at-a-glance table, one line on what the PR does, the 🔴 and 🟠 findings with their asks (only a count of 🟡 and 🔵), the approval comment when there is one, the page link, and the not-checked line. Shape: [`examples/terminal-summary.md`](examples/terminal-summary.md).

## Approval comment

Default to a blank approval. When there's nothing for the author to act on, write no comment and say "Approve with no comment" on the page and in the terminal summary.

Write one only when nothing is 🔴 and there's something the author can use: a 🟡 nit worth fixing, or a follow-up they need to do. Keep it to `LGTM.` and one plain sentence, linked to the line. Don't praise the work, describe the author's own change back to them, or list what the tests cover. For example:

> LGTM. Non-blocking: [`payment.ts:9`](…) still says a gift card can't be refunded.

A 🟠 finding worth passing on gets its own optional comment, inside its finding card and not in the approval comment: say what happens and ask a question. If anything is 🔴, replace the approval comment with one line saying what blocks it.
