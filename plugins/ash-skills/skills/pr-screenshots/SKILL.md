---
name: pr-screenshots
description: Capture annotated Before (main) / After screenshots of a web app change and write them into the PR description as a table. Shoots both builds in a new window of my real Chrome work profile through chrome-devtools-mcp, takes whole-window captures when the browser tab title or URL is part of the change, crops out personal browser chrome, draws red/green/blue boxes and labels, uploads to GitHub's CDN and replaces only the Screenshots section of the PR body. Use when a PR description would be clearer with visual evidence — a UI change, a page title, a redirect or URL, an empty/error state — or when the user says "/pr-screenshots", "add screenshots to the PR", "before and after screenshots", "annotate the screenshots", or create-pr reaches its screenshot phase. Not for test, type, config or docs-only changes.
argument-hint: "[PR number] [what to show]"
---

# PR screenshots

A reviewer should see what changed without running the branch. One row per behaviour, `main` on the left, the branch on the right, each box pointing at the thing that differs. Rendering is mechanical; the judgement is in choosing the rows and placing the boxes.

## 1. Decide what earns a row

Read the diff and the ticket, then pick the **fewest pairs that prove the change**:

- One row per distinct behaviour, not per file. Three tweaks to one panel is one row.
- Show the **defect state** on `main` exactly as the ticket reproduces it: same path, same clicks. A bug reached by a side-menu click must be shot after that click, not by loading the URL.
- **Tab title or URL matters** (titles, redirects, query/hash, trailing slashes): whole-window capture, so the tab strip and address bar are in the shot. A page screenshot cannot show either.
- **In-page only**: a page or element screenshot (`take_screenshot` with a `uid`) is enough; skip the strip.
- Behaviour with no visible difference (a query param surviving, a request payload) gets a line in the PR's test steps, not a screenshot.

Say the planned rows to the user in one line before shooting when they weren't specified.

## 2. Run both builds

| Build | Where | Port |
|---|---|---|
| After | the branch, started with the repo's own dev command against a test environment | the app's primary dev port |
| Before | `git worktree add <scratchpad>/base-main origin/main --detach`, install with the lockfile frozen, then the same dev command on a second port (strict, so it fails rather than moving) | the app's secondary dev port |

Use only ports the app's sign-in allows (often a primary and one secondary per app); never invent another. The repo's instructions or my memory say which. Poll with `curl` until each answers. Never stash or switch the branch's own checkout to get `main`.

## 3. Drive a fresh window of the real profile

Use chrome-devtools-mcp (`--autoConnect`, the real work profile; a fresh profile fails Google's device check). Never take over a window the user is using:

```bash
open -na "Google Chrome" --args --new-window "http://localhost:<port>/<path>"
osascript -e 'tell application "Google Chrome" to get {id, URL of active tab} of every window'   # find yours by URL
osascript -e 'tell application "Google Chrome"' -e 'set bounds of window id <ID> to {0, 30, 1440, 930}' \
          -e 'set index of window id <ID> to 1' -e 'activate' -e 'end tell'
```

`list_pages` → `select_page` the new page. Drive it with `click` on snapshot uids or `evaluate_script`; wait for data (disabled tabs, "Loading") before acting. Before each capture, clear the link-hover bubble in the bottom-left: `evaluate_script` `() => document.activeElement?.blur()`, and move on only once the page has settled.

If SSO lands on a login page, ask the user to sign in in that window. Never drive SSO yourself.

## 4. Capture

```bash
SHOTS=<scratchpad>/shots && mkdir -p "$SHOTS"
osascript -e 'tell application "Google Chrome" to set index of window id <ID> to 1' -e 'tell application "Google Chrome" to activate'
sleep 1 && screencapture -x -R0,30,1440,900 "$SHOTS/before-<slug>.png"
```

Name the raw files `before-<slug>.png` / `after-<slug>.png`. A black image means the terminal lacks Screen Recording permission; tell the user where to grant it. If `sips -g pixelWidth` reports 2880, the display is Retina and every coordinate below doubles.

**Crop every image to the part that proves the change.** A reviewer reads a component, a modal or a section, not the whole window: cut away the sidebar, header, details panel and empty page below. Keep enough surrounding UI (the section heading, the field label) to say where it sits, and never scale down, so the text stays readable at its original size.

**The smaller the change, the tighter the crop.** GitHub shows an image at most about 900 px wide, and about 440 px in each cell of a two-column Before | After table. A 3,000 px capture shrinks to a third of that, and a changed icon, colour, badge or accent bar becomes a few unreadable pixels. Size the crop to the change, not the page. Widths here are page (CSS) pixels: on a Retina capture, double them for the crop.

| The change is | Crop to | Width |
| --- | --- | --- |
| An icon, colour, badge, accent bar or one label | That element plus its row's name or label, so it's clear which row it is | Under 600 px |
| One row, field or table cell | That row plus its column headings | Under 900 px |
| A component, modal or form section | The component plus its heading | Under 900 px |
| A layout or a whole page | The content area, without browser chrome | Up to 1,440 px |

Test each crop at the width it will actually show at (900 px alone, 440 px in a two-column table): would the change still be the first thing a reader sees? If not, crop tighter, or stack the pair (Before above After) so each image gets the full 900 px. Set the `<img>` `width` to the crop's page width (half its pixel width on Retina), never wider, so GitHub doesn't scale a small crop up.

Crop with `scripts/crop.swift` (CoreGraphics; there's no PIL or ImageMagick on this Mac). Don't use `sips --cropOffset`: it ignores the offset and crops from the centre. The script exits non-zero with a message when an argument is wrong, the rectangle falls outside the image, or the file can't be read or written. Then Read the result and adjust:

```bash
swift ${CLAUDE_PLUGIN_ROOT}/skills/pr-screenshots/scripts/crop.swift raw.png crop.png <x> <y> <w> <h>
```

**Reused captures follow the same rule.** A screenshot from manual testing (a `dev-note --test` run note, say) was taken for a different reader and may come from a wider window. Crop it as if you'd just taken it. When it came from a wider window and the change needs context from across the row (its other columns), re-shoot in a 1,440 px window: a wide viewport stretches rows and tables, so no crop can bring the change and that context close together.

A whole-window capture is the exception, kept only when the tab title or URL is part of the change, and even then it loses the empty page below the content.

**Look at every raw capture** (Read the PNG) before annotating. Re-shoot if it shows a spinner, a hover bubble, a toast, or the wrong state.

## 5. Annotate

Write `$SHOTS/specs.json`, one entry per output image, then run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/pr-screenshots/scripts/render.py "$SHOTS/specs.json"
```

| Field | Meaning |
|---|---|
| `out`, `img` | output and raw file names, relative to the spec file |
| `kind` | default style for the image's boxes and labels: `bad` (red, the defect), `good` (green, the fix), `note` (blue, neutral context), `redact` (solid black box) |
| `stripHeight`, `stripWidth` | keep the tab strip and address bar: the top `stripHeight` px, cut at `stripWidth` so extensions and the profile chip never show. `82` and `945` at 1440 wide on this Mac; `0` for a page-only shot |
| `contentTop` | where the page starts in the raw capture, skipping the bookmarks bar and the "controlled by automated test software" banner. `178` here |
| `boxes`, `labels` | `{x, y, w, h}` and `{x, y, text}`, in output-image pixels; either may override `kind` |

**Place boxes from the page, not by eye.** For an element, `evaluate_script` returns `getBoundingClientRect()`. In the output image, `x = rect.left` and `y = rect.top + stripHeight`. When `img` is a crop, subtract the crop's offset (in page pixels) from every box and label: `x = rect.left - cropX`, `y = rect.top + stripHeight - cropY`, so highlights and redactions still land on their targets. Confirm `contentTop` once per session as `outerHeight - innerHeight`. Browser chrome has no DOM: in a single-tab window the tab sits at about `x 124, y 4, w 240, h 34` and the address bar at about `x 122, y 44, w 400, h 36`. Check these against the capture.

Style rules:

- Red only marks what is wrong, and green only what the fix changed. Use blue for context that is the same on both sides ("Page is Exchange Rates").
- Labels are short facts: "Tab title doesn't match the page", "Redirects to the pricebook". Never write "Bug!" or "Fixed!".
- Put the same boxes in the same places on both images of a pair, so the eye compares like with like.
- **Redact** customer names, emails, company UIDs and anything personal with `redact` boxes. Prefer QA data and pages that show configuration over customers.

Read every rendered image before uploading.

## 6. Upload and write the description

Upload each rendered PNG to GitHub's attachment store (undocumented, but it's what drag-and-drop uses; on a 404 or 422, ask the user to drag the files into the PR instead):

```bash
REPO_ID=$(gh api repos/<owner>/<repo> --jq .id)
RESP=$(curl -sS --fail-with-body -X POST \
  "https://uploads.github.com/user-attachments/assets?name=$NAME&content_type=image/png&repository_id=$REPO_ID" \
  -H "Authorization: Bearer $(gh auth token)" -H "Accept: application/json" --data-binary "@$FILE")
URL=$(jq -r .url <<<"$RESP")
```

Keep `curl` and `jq` as two steps, so a failed upload can't turn into a `null` link, and never paste an empty or `null` URL. Then edit **only** the Screenshots section of the existing body:

```bash
gh pr view <PR> --json body -q .body > "$SHOTS/body-current.md"   # edit from this, never from memory
```

```markdown
### The tab title follows the selected pricebook tab

Pricebook → MCR tab → Exchange Rates. Whole-window captures, so the browser tab title is visible.

| Before (`main`) | After |
| --- | --- |
| ![Before: the stale tab title on Exchange Rates](URL) | ![After: the tab title reads Exchange Rates](URL) |
```

- **Every table gets its own `###` subheading that states the behaviour it shows** ("Partner discounts offer Interconnect Port but not Hosted Port"), even when there is only one. A reader skimming several tables should know what each proves without studying the images. Under the heading, give the path to the screen and any flag or data state it needs, then the table.
- The alt text says what the image shows, never the file name.
- Add one sentence under the table only for what the images can't say (for example, why `main`'s wrong title differs from the ticket's).
- **Keep it minimal and readable top-down.** Cropped images (§4) do most of this; a table of full-window shots is too tall to review. Choose the layout to suit the content:
  - Use a table when images compare (Before | After, Port | Interconnect Port), so they sit side by side instead of stacked, unless a crop can't stay readable at 440 px; then stack them (section 4).
  - When a change touches one of two scenarios (Port vs Interconnect Port, partner vs direct, flag on vs off), shoot both and show them side by side, with the untouched one labelled "(unchanged)" in its column header. The pair shows the change and proves the other scenario hasn't regressed.
  - Use a subheading, one line of context and the image only for a single shot with no second scenario to compare.
  - Keep the context under a heading to one line at most.
- **Fold later rounds into this section.** Follow-up QA fixes go under Screenshots as their own subheadings ("Feature: …", "QA fix: …"), so the feature and the QA changes read apart. They never go in a separate "QA updates" section.
- **No accordions** (`<details>`). Every image shows inline.
- **Leave out the noise:** re-test steps, rebase notes, environment blockers and how a screenshot was made. Flag a mocked image in its label, for example "(mocked)" in the column header. Describe the change, nothing else.
- `gh pr edit <PR> --body-file`, then read the body back and confirm every `user-attachments` URL landed. You can't fetch the images from the CLI, so ask the user to check they render.

## 7. Clean up

Stop the `main` server (`lsof -tiTCP:<secondary> -sTCP:LISTEN | xargs kill`), `git worktree remove --force <scratchpad>/base-main`, close only the window you opened (`close_page`), and leave the branch's server running if the user is still testing. Never commit an image.
