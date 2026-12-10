---
name: guided-code-review
description: Guided review of a GitHub PR from its URL. Publishes the full review as a private Artifact page (background for a newcomer, PR screenshots, where to see it, what the diff does, the claims checked, Matt Pocock's two-axis code-review, and a copyable approval comment when nothing blocks) and prints a compact summary that links to it. Every reference is a link. Invoke it yourself; it never triggers on its own.
argument-hint: "<GitHub PR URL>"
disable-model-invocation: true
---

# Guided code review

Input: a PR URL (`https://github.com/<owner>/<repo>/pull/<n>`). Output, in this order:

1. **The review page**: a private Artifact page holding the full review. It's where I read the review.
2. **A terminal summary**: a few lines that give me the verdict and send me to the page. Shape: [`examples/terminal-summary.md`](examples/terminal-summary.md).

This is read-only. Leave the PR alone: no comments, reviews, labels or pushes. I post the approval comment myself. Never check out a branch in any working checkout either.

**Examples.** [`examples/`](examples/README.md) holds worked sections from real reviews, one scenario each: a CI-pipeline fix and a small UI fix. Read the ones that match the PR before writing. They're a guide to shape, density and tone. Don't copy them: every PR needs its own picture, headings and words.

## Rules for the output

**Write for a newcomer.** The reader hasn't seen the ticket and may never have worked in this area. Every domain noun the review leans on (a "card", a "cycle", a "watermark", a product or workflow name) is defined in Background before any section uses it. If the review can't be read without the ticket, it isn't finished.

**Link everything.** The review is a jumping-off point, so every reference I might open is a link, in prose and in table cells. Keep the link text short (`ENG-39784`, `#4097`, `planNotify.mjs:397`) and put the URL behind it.

| Reference | Link to |
|---|---|
| Ticket key, PR number, commit SHA | its Jira, PR or `…/commit/<sha>` URL, including ones mentioned in passing |
| `file` or `file:line` | `…/blob/<head sha>/<path>#L<a>-L<b>`, pinned to the head SHA so lines don't drift |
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

**Fit the size of the PR.** A one-concern PR gets a sentence where a big one gets a table: no "What changed" table for one change, no Background terms table for well-known code, no empty Standards table. A section with nothing in it becomes one line saying why ("No app route: runs in CI"), never an empty table.

## 1. Gather

**Shell.** Keep refs in a variable and always write `"${H}:<path>"`, with braces. In zsh, `$H:t`, `$H:l` and `$H:a` are path modifiers and silently mangle the ref. Call git as `/usr/bin/git` or with `GIT_DIR` set if a shell wrapper intercepts `git`.

**PR.** `gh pr view <url> --json title,body,headRefName,headRefOid,baseRefName,commits,files,additions,deletions,author,reviews`. Save `gh pr diff <url>` to the scratchpad and read it in parts. `headRefOid` is the SHA that file links pin to.

**Git refs.** Fetch into a bare repo under a private namespace, so no working tree or branch is touched. Use an existing bare mirror if there is one (eg `~/workspaces/.mirrors/<repo>.git`). Otherwise make a blobless bare clone in the scratchpad (`git clone --bare --filter=blob:none`).

```bash
H=refs/review/<N>/head
git -C $M fetch -q origin +refs/heads/<base>:refs/review/<N>/base +refs/pull/<N>/head:${H}
```

Diff `refs/review/<N>/base...${H}`, and check that its file count matches `gh`'s `files`. A stale base pulls in other people's merged work.

**Screenshots.** If the PR body has images, fetch them so the page can show them. The plain `github.com/user-attachments/…` links answer a script with a sign-in page, so read the signed links from the rendered body instead and download them straight away, because they expire within minutes:

```bash
gh api -H "Accept: application/vnd.github.html+json" repos/<owner>/<repo>/pulls/<N> --jq .body_html \
  | grep -oE 'https://private-user-images\.githubusercontent\.com/[^"]+' | sed 's/&amp;/\&/g'
```

Save each with `curl -sSL -o <scratchpad>/shots/pr-<i>.png "<url>"`, check it's an image (`file`), and look at it so you can caption it and say which page and state it shows. An Artifact page can't load remote images, so publish them beside the page through `files`. Note which affected views have no screenshot.

**Checks and pipelines.** `gh pr checks <url> --json name,state,link,workflow`. If the change runs inside a pipeline (a workflow, script or tool), `git grep` the changed paths or package under `.github/workflows` to find the workflows that run it. Note whether each one runs the code from source or from a released package: that decides when the change goes live.

**Evidence.** Only for a change whose proof lives outside the PR: failing CI or workflow runs, a production incident, an external system's behaviour. When it applies, list the runs with `gh run list -w <file> --json databaseId,conclusion,event,createdAt,displayTitle,url`. Find each run's failed step with `gh run view <id> --json jobs`, and confirm the error with `gh run view <id> --log-failed | grep`. Recount: if the number has moved on since the ticket was written, say so. Do the same for PRs the body cites (`gh pr view <n> --json title,state,mergedAt`).

**Ticket.** Take the Jira key from the PR title, branch or body. Fetch it through the Atlassian MCP (v2 connector, `view: "evidence"`) for the description, ACs, labels, parent epic and links, then fetch the epic's summary.

**QA label.** Check the ticket's QA label against what the change touches, using the team note's QA section (`team_context_file`, see `../../reference/config.md`). A label that skips QA (`dev-verified`) on a change customers can see is a 🟠 Spec finding that asks for the label to change or for who agreed to it.

**Area docs.** Read what the repo says about the area the diff touches, so Background explains it in the repo's own terms: docs the changed files or the PR body link to, a `documentation/` or `docs/` folder or README beside them, and the area rule in `.agents/rules/` or `.claude/rules/`. `git grep` the changed module's main nouns in `*.md` at the head ref to find them.

**Routes and environments.** For an app change, trace each changed component up to the page files that render it, and learn the routing convention from the repo's `AGENTS.md` or router setup. Take environment URLs and the PR preview pattern from the team note.

**How to see it.** For an app change, also work out what a reviewer needs to reach the change: the clicks or input that bring it up, the role or permission the route or component checks (`git grep` its guards, `v-if`s on permissions, and the API's role rules), any feature flag and its state per environment, and the account data it needs (a company that owns an IX, a service in a given state). Take the environment and company from the team note or `TESTING.md` when one fits, and say when nothing on record does. To see an error or edge state, give the trigger (block a request in DevTools, use a company with no services).

**Confluence.** One CQL search on the feature's nouns, the epic's theme and "test plan". Keep only pages a reviewer would open: design or spike pages, the epic's plan, test plans for the same area.

## 2. Code review

Use `mattpocock-skills:code-review` with the fixed point and spec you already have:

- **Diff**: `refs/review/<N>/base...${H}` in the mirror. Read files with `git show "${H}:<path>"`.
- **Spec**: the Jira ticket.
- **Standards**: root and per-app or per-lib `AGENTS.md` and `CLAUDE.md`, plus `.claude/rules/*`. These may exist only on disk in a local checkout. If so, read them there and say so.

For a diff under about 300 changed lines, do both axes inline. For a larger one, give Standards to one background agent with the full brief, and do Spec yourself while it runs.

**Claims.** List the factual claims in the PR description (a cause, a size, "same as X", "also affects Y") and check each against the code, the history or a run. Show the ones that hold in a "Claims checked" table on the page. A claim the code or a workflow contradicts becomes a 🟠 Spec finding instead.

## 3. Write the page, then the summary

Load the `artifact-design` guidance as the Artifact tool asks, then build the page. Base every statement on the diff, the PR body, the ticket, a run or a doc, and keep every link. Run the prose (not code, paths, URLs, keys or table data) through this plugin's `humanizer` skill in embedded mode, or read `../humanizer/SKILL.md` if it isn't loaded, and check that no finding, link or number was lost.

Publish the page with the Artifact tool (private by default), with any screenshots in `files`. Then print the terminal summary with the page's link.

### The page

A page can show what the terminal can't, so use a picture wherever a reviewer would otherwise have to read a paragraph to work it out, and none for decoration. Order the page as a reader works through it, one section per question. The heading states the section's point ("The text now stops at 3,000 characters", not "Summary"), with one muted line under it saying what the section answers. Leave out a section that doesn't apply.

| Section | Answers | What goes in it | Example |
|---|---|---|---|
| Header | Can I approve? | Verdict, a lede of two or three sentences, severity tally, links to each section. The picture: the runs as a timeline for a pipeline fix; for a UI change, the component before and after, drawn from the diff | [pipeline](examples/header-pipeline.html) · [UI](examples/header-ui.html) |
| Background | What is the thing this PR changes? | One or two sentences on what this part of the system is for. For unfamiliar areas, a mock of what people actually see (a Slack message, a page, a log) with the part the PR touches called out, a `Term \| What it is` table of 3–6 rows from the area docs, and **Key dependencies** in a collapsed `<details>` whose summary names them. Key dependencies are the systems a frontend dev doesn't touch day to day: bots, third-party services, released packages and their pinned versions, shared workflows, external APIs. Leave out the everyday stack. For well-known code, just the sentence | [domain](examples/background-domain.html) |
| Where to see it | Where do I open it, and when does it ship? | Routes table (`Route \| Rendered by \| What to check`), the PR's screenshots with captions saying what each shows and which views have none, the preview and an old-code environment to compare, and how the change reaches production. For a pipeline change, the workflows that run it and whether each runs from source or a pinned package | [UI](examples/where-to-see-it.html) · [pipeline](examples/live-lanes.html) |
| What the diff does | What changed, and why it's right | A condensed diff of the key lines; a before/after chart for limits or sizes; a flow for new control flow; the Claims checked table. "What users notice" and "Why it matters" (what it fixes or unblocks, and the cost of leaving it) go here as sentences | [chart, flow, diff](examples/change-chart-flow-diff.html) · [claims](examples/claims-checked.html) |
| Review | Spec and Standards | AC status cards, then one card per finding with severity, axis, location, the finding and an **Ask:** line for 🔴 and 🟠. A clean axis gets one line. Long lists such as failing runs go in a `<details>` | [findings](examples/findings.html) |
| Approval comment | What do I post? | Only when nothing is 🔴. The quote block, with a **Copy comment** button that copies it as GitHub markdown | [approval](examples/approval.html) |
| Links and files | Where next? | `Link \| What it is` (PR and head commit, ticket with its status and labels, epic, linked tickets, Confluence pages, CI), `File \| Why` to read first, the API contract from `@see` links when there is one, and the not-checked line | — |

Page rules:

- Start from [`examples/page-base.html`](examples/page-base.html) for the tokens, the hero, the tally and the section pattern, and change the look only when the subject calls for it.
- Never put two wide tables side by side. Text columns must wrap.
- Findings are cards, not a `Severity | Where | Finding` table.
- Label every drawing or figure that isn't a capture or a measured run: "A drawing based on the diff", "Figures marked 'about' come from the ticket".
- PR screenshots are evidence of what the author saw. Caption each with the page and the state it shows.

### The terminal summary

The terminal summary points me to the page; it doesn't repeat it. It holds the at-a-glance table, one line on what the PR does, an optional **How to see it** block, the 🔴 and 🟠 findings with their asks (only a count of 🟡 and 🔵), the approval comment when there is one, the page link, and the not-checked line. Shape: [`examples/terminal-summary.md`](examples/terminal-summary.md).

**How to see it** comes straight after the one-liner, for a change someone can open in an app. It's a short table: `Route` (linked to the preview), `Steps` (what to click or type to reach the change), `As` (environment, company and role or permission), plus `Flag` and `Edge state` rows only when they apply. Leave it out for a change nobody can open (CI, tooling, a library with no app caller yet), or replace it with one line saying so.

## Approval comment

Write it only when nothing is 🔴 and approval is a given. It replaces a bare "LGTM": one or two sentences, then `LGTM 👍`. Name something reused rather than rebuilt, an edge case the tests pin down, or a small diff for the job, with no findings or suggestions in it. For example:

> Nice and tidy. Reusing `multiSelect` kept this to a couple of lines, and the "No role" combo cases plus the lone-value URL test cover the edges I'd have checked. LGTM 👍

If a non-blocking point is worth passing on, offer it as a separate optional line, outside the quote. If anything is 🔴, replace the comment with one line saying what blocks it.
