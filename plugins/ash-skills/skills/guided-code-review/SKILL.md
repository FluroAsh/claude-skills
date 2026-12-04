---
name: guided-code-review
description: Guided review of a GitHub PR from its URL. Prints an at-a-glance verdict, a plain summary with the evidence behind it (failing runs, cited PRs), a review map (routes, environments, pipelines, ticket and plans, files to read first), Matt Pocock's two-axis code-review (Standards and Spec), and a short approval comment when nothing blocks. Every reference is a link. Invoke it yourself; it never triggers on its own.
argument-hint: "<GitHub PR URL>"
disable-model-invocation: true
---

# Guided code review

Input: a PR URL (`https://github.com/<owner>/<repo>/pull/<n>`). Output: the terminal, in the shape of the [skeleton](#output-skeleton) below.

This is read-only. Leave the PR alone: no comments, reviews, labels or pushes. I post the approval comment myself. Never check out a branch in any working checkout either.

## Rules for the output

**Link everything.** The review is a jumping-off point, so every reference I might open is a link, in prose and in table cells. Keep the link text short (`ENG-39784`, `#4097`, `planNotify.mjs:397`) and put the URL behind it.

| Reference | Link to |
|---|---|
| Ticket key, PR number, commit SHA | its Jira, PR or `…/commit/<sha>` URL, including ones mentioned in passing |
| `file` or `file:line` | `…/blob/<head sha>/<path>#L<a>-L<b>`, pinned to the head SHA so lines don't drift |
| Check, job or run | its URL from `gh pr checks` or `gh run list` |
| Workflow | its file at the head SHA, and its runs page (`…/actions/workflows/<file>`) |
| A count of runs ("six runs failed") | the runs themselves in the Evidence table when there is one, otherwise one or two example runs; plus the workflow's runs page filtered to them (`?query=is%3Afailure+event%3Apush`) |
| Confluence, docs, specs | the page URL |

Don't invent a URL. If one couldn't be resolved, leave the reference plain and list it in the closing line.

**Severity**: one legend everywhere:

| Mark | Meaning |
|---|---|
| 🔴 | blocking: must change before merge |
| 🟠 | should fix: wrong or misleading, but not unsafe to merge |
| 🟡 | nit: optional |
| 🔵 | note: context for the reviewer, or future work |

AC and check status use ✅ met or passing · ⚠️ partly, or unproven until later · ❌ not met or failing · ⏳ pending.

**Tables over prose.** Anything with repeated attributes goes in a table. Prose is for reasoning that won't fit a cell, at most two sentences per paragraph. Caps: What changed ≤ 6 rows, Pipelines ≤ 8, Code to read ≤ 6, Evidence ≤ 10 (link the filtered list for the rest).

**Leave out what doesn't apply.** A section with nothing in it becomes one line saying why ("No app route: runs in CI"), never an empty table.

## 1. Gather

**PR.** `gh pr view <url> --json title,body,headRefName,headRefOid,baseRefName,commits,files,additions,deletions`. Save `gh pr diff <url>` to the scratchpad and read it in parts. `headRefOid` is the SHA that file links pin to.

**Git refs.** Fetch into a bare repo under a private namespace, so no working tree or branch is touched. Use an existing bare mirror if there is one (eg `~/workspaces/.mirrors/<repo>.git`). Otherwise make a blobless bare clone in the scratchpad (`git clone --bare --filter=blob:none`).

```bash
git -C $M fetch -q origin +refs/heads/<base>:refs/review/<N>/base +refs/pull/<N>/head:refs/review/<N>/head
```

Diff `refs/review/<N>/base...refs/review/<N>/head`, and check that its file count matches `gh`'s `files`. A stale base pulls in other people's merged work.

**Checks and pipelines.** `gh pr checks <url> --json name,state,link,workflow`. If the change runs inside a pipeline (a workflow, script or tool), `git grep` the changed paths or package under `.github/workflows` to find the workflows that run it. Note whether each one runs the code from source or from a released package: that decides when the change goes live.

**Evidence.** Only for a change whose proof lives outside the PR: failing CI or workflow runs, a production incident, an external system's behaviour. A change the diff and its tests can prove on their own gets no Evidence table. When it applies, list the runs with `gh run list -w <file> --json databaseId,conclusion,event,createdAt,displayTitle,url`. Find each run's failed step with `gh run view <id> --json jobs`. Recount: if the number has moved on since the ticket was written, say so. Do the same for PRs the body cites (`gh pr view <n> --json title,state,mergedAt`).

**Ticket.** Take the Jira key from the PR title, branch or body. Fetch it through the Atlassian MCP (v2 connector, `view: "evidence"`) for the description, ACs, parent epic and links, then fetch the epic's summary.

**Confluence.** One CQL search on the feature's nouns, the epic's theme and "test plan". Keep only pages a reviewer would open: design or spike pages, the epic's plan, test plans for the same area.

## 2. Code review

Use `mattpocock-skills:code-review` with the fixed point and spec you already have:

- **Diff**: `refs/review/<N>/base...refs/review/<N>/head` in the mirror. Read files with `git show "refs/review/<N>/head:<path>"`. In zsh, quote the ref, since `$H:t` is a path modifier.
- **Spec**: the Jira ticket.
- **Standards**: root and per-app or per-lib `AGENTS.md` and `CLAUDE.md`, plus `.claude/rules/*`. These may exist only on disk in a local checkout. If so, read them there and say so.

For a diff under about 300 changed lines, do both axes inline. For a larger one, give Standards to one background agent with the full brief, and do Spec yourself while it runs.

## 3. Write, humanize, print

Fill in the skeleton. Base every claim on the diff, the PR body, the ticket or a run. Where the PR body claims something the code or a workflow contradicts, raise it as a 🟠 Spec finding instead of repeating the claim.

Run the prose (not code, paths, URLs, keys or table data) through this plugin's `humanizer` skill in embedded mode. If it isn't loaded, read `../humanizer/SKILL.md`. Afterwards, check that no finding, link or number was lost.

Then offer once to publish the review as an Artifact page.

## Output skeleton

Keep the headings, separators and order. Placeholders are in `<…>`.

````markdown
# 🧭 At a glance

| | |
|---|---|
| **Verdict** | ✅ Approve · or 🟠 Approve with changes · or 🔴 Request changes |
| **Findings** | 🔴 <n> · 🟠 <n> · 🟡 <n> · 🔵 <n> |
| **PR** | [#<n>](<url>) by `<author>` · <files> files +<add>/−<del> · [ticket](<url>) |
| **CI** | ✅ <n> passing · ❌ <n> · ⏳ <n> (<name>) |
| **Live when** | on merge · or after <step / release / flag> |

---

# 📋 Summary

**In one line:** <what the PR achieves, and the epic or effort it belongs to>.

**What changed**

| # | Concern | Change | Files |
|---|---|---|---|

**What users notice:** <concrete behaviour change, or "nothing">.

**Why it matters:** <one or two sentences: what it fixes or unblocks, with links>.

**Evidence** (only when the proof lives outside the PR, such as CI runs or an incident; otherwise leave this block out)

| Run or PR | When | Trigger | What failed |
|---|---|---|---|

[All <n> failing runs](<filtered runs page URL>) · <any recount note>

---

# 🗺️ Review map

**Where to look**: routes `Route | Component | Endpoints | What to check`, or pipelines `Check or workflow | State | What it proves`. Use whichever applies, or both. List only checks that run the change, plus anything failing or pending, and one row for "<n> others passed or were skipped".

**Environments**: `Environment | URL | Code (old/new)`, from the team note (`team_context_file`, see `../../reference/config.md`). Include the PR preview if there is one.

**Ticket and plans**: `Link | What it is`: PR and commits, ticket (any QA label), epic, linked tickets, Confluence pages.

**API contract**: `Method and path or schema | Change | Docs`, from the code's `@see` links.

**Code to read first**: `File | Why it matters`. Include any shared default the change inherits silently.

---

# 🔍 Code review

## Standards

| | File:line | Finding |
|---|---|---|

**Summary:** <one line>

## Spec

| AC | Status | Evidence |
|---|---|---|

| | File:line | Finding |
|---|---|---|

**Summary:** <one line>

---

# ✅ Approval comment

> <one or two sentences naming one or two specific things done well>. LGTM 👍

Optional to pass on: <one non-blocking nit or note, if any>.

---

_Not checked: <tests not run, links not opened, steps skipped>._
````

**Approval comment.** Write it only when nothing is 🔴 and approval is a given. It replaces a bare "LGTM". Name something reused rather than rebuilt, an edge case the tests pin down, or a small diff for the job, with no findings or suggestions in the quote. For example:

> Nice and tidy. Reusing `multiSelect` kept this to a couple of lines, and the "No role" combo cases plus the lone-value URL test cover the edges I'd have checked. LGTM 👍

If anything is 🔴, replace the section with one line saying what blocks it.
