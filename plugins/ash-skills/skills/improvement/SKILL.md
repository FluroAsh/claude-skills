---
name: improvement
description: Manage the Improvements Backlog note in the Obsidian vault, the running list of small changes and enhancements worth raising with the team. Adds a row, re-ranks by value, edits a row, writes a row up as an RFC and promotes it to a TIP, moves one to Taken forward (with its ticket) or Dropped (with the reason), and lists or tidies the backlog. Use when the user says "/improvement", "add an improvement", "log this improvement", "add this to the improvements backlog", "improvement idea", "we should raise this with the team", "take I3 forward", "write up I10", "RFC for I4", "brief for I4", "promote I10 to a TIP", "drop I5", "re-rank the improvements", or "what's in the improvements backlog".
argument-hint: "[--add|--edit|--rank|--rfc|--tip|--forward|--drop|--list|--tidy] [id | text]"
---

# Improvement

Keeps one note current: `Improvements Backlog.md` at the root of the vault (`vault_path`, resolved as `${CLAUDE_PLUGIN_ROOT}/reference/config.md` describes). Read it first, every time. Its intro paragraph owns the rules; the layout below is a snapshot, so follow the note if they differ.

Each row is a problem I've seen plus a first idea to start the conversation, not a decided fix. Follow the vault style in `~/.claude/AGENTS.md` (first-person voice, `[[wikilinks]]`, frontmatter links as short captioned links).

## Layout

| Section | Columns |
| --- | --- |
| **Open** | `#` · Improvement · Value · App · area · Kind · Idea to start with · Source |
| **One-shot** | `#` · Why it's one-shot · Done when |
| **Taken forward** | Improvement · Ticket · Notes |
| **Dropped** | Improvement · Why |

- **Id:** `I<n>`, one more than the highest id in any section. Ids never change and are never reused, even when the order does.
- **Improvement:** the problem as a bold one-line statement, not the fix. Code identifiers in backticks.
- **Value:** 🔴 High, 🟡 Medium, 🔵 Low. A loose, subjective call on how much users or the team gain. Open rows are sorted High → Low; a new row goes at the top of its tier.
- **App · area:** `Portal · <composable/component/route>`, `Monorepo · <tool>`, and so on. Name the real thing, checked in the code when I haven't.
- **Kind:** one emoji and word: 🐞 Bug, ♿ Accessibility, 🎨 UX, 🧰 Tooling, 🧹 Code. Reuse these; add another (e.g. ⚡ Performance) only when none fits.
- **Idea to start with:** the first thing to try, one or two sentences, in the style of the existing rows. Mark uncertainty ("check whether…") rather than asserting a cause.
- **One-shot:** an index of the Open rows an agent could finish in a single run. A row qualifies when the fix is already known (no design decision left), the change is mechanical, and a check (tests, lint, typecheck) proves it's done; size doesn't disqualify it. The row stays in Open and One-shot points at it by id, so the problem is written once. **Why it's one-shot** says what makes it mechanical; **Done when** names the check. Keep One-shot in the same order as Open.
- **Source:** where I saw it, as `[[Note#Heading|label]]` or `[ENG-123](https://<jira-site>/browse/ENG-123)`, with the date as `(MM-DD-YYYY)` when the source is a run or review rather than a note. Never guess a link or key. When the problem lives in code, add `; code:` and GitHub permalinks pinned to a commit SHA (`blob/<sha>/path#L<n>`, captioned `File.ext:<n>`) for only the core lines, so it can be found again after the code moves: where it happens in our repo, plus the origin in the owning repo (e.g. megalith) when the cause is there. Two to four links, not every call site. When the problem came with a screenshot, save it to the vault's `00 - System/Attachments` as `I<n>-<slug>.png` and embed it after the label: `label<br><br>![[I<n>-<slug>.png\|300]]`.

## Modes

With no flag, infer from the request. Say which row ids you touched.

### `--add` (default)
1. **Validate it doesn't already exist** before writing anything, in three places:
   - the backlog: every row in all three sections (a dropped one may be the same idea);
   - Jira: a `searchJiraIssuesUsingJql` text search in ENG for the distinctive words, quoted strings or code names;
   - TIPs, since an improvement may be its own TIP or one part of a broader one: a `searchConfluence` CQL search of the engineering space's pages titled `TIP` for the same words, and the vault's RFC and TIP drafts in `40 - Reference/Proposals/`;
   - the code, when a repo is in scope: `git grep` on `origin/main` to confirm the problem is still there (not already fixed).

   On a match, show it and ask whether to extend that row, link the ticket or TIP, or stop. If nothing matches, report what was searched and that nothing was found (a near miss gets one line on why it differs), then add the row.
2. Verify any file, composable or ticket I named exists before writing it (`git grep` in the repo if one is in scope, `getJiraIssue` for a key). If I can't be checked, leave it out of the row and say so.
3. Draft the row from what I said, pick Value and Kind, and write it without asking. A vague one-liner still gets a row: fill what is known, keep the idea modest, and report anything you left thin.
4. Judge whether the row is a one-shot. If it is, add it to **One-shot**; if it's close but a decision is still open, say which one.
5. Show the new row in the reply as a one-line summary (id, title, value, one-shot or not).

### `--edit <id>`
Change only the named cells. If the new information changes the value, say so and move the row to its new tier.

### `--one-shot <id>`
Add the row to **One-shot**, or remove it with `--one-shot <id> --remove`. Check the three conditions against the code first, and refuse with the reason when one fails.

### `--rank`
Re-sort Open by value. Propose any Value changes first as a short table (id, old → new, why) and apply only those I accept. Don't renumber.

### `--forward <id> [ticket]`
Move the row from Open to **Taken forward** as `| <Improvement text without the id> | [ENG-123](url) | <notes> |`. Take the ticket from me; if none is given, ask rather than create one (drafting it goes through `jira-ticket`, which needs my confirmation). Verify the key with `getJiraIssue`.

Write-ups go in two stages, because a doc can sit for weeks before anyone picks it up. Both live in `40 - Reference/Proposals/`, and each template's `%%` comments hold its rules.

### `--rfc <id>`
Write the row up as an RFC (Request for Comments) when it needs more than a row holds (evidence, options, who to ask). Use `00 - System/Templates/RFC Template.md`. Keep only what stays true while it waits: the problem and its evidence, who's involved, what already exists (reuse comes first), ideas, success, risks, and questions. Drop optional sections that have nothing real in them, and aim for under ~1,000 words. No effort estimate, no chosen option, no code findings pinned to a commit. Save it as `<short title>.md`, set `backlog` to the row, and add `; write-up: [[<note>]]` to the row's Source cell. The row stays in Open.

### `--tip <id>`
Promote the row's RFC to a full proposal using `00 - System/Templates/TIP Template.md` (a mirror of the engineering space's TIP template). If there's no RFC, write one first and ask before going further. Re-check every piece of evidence in the RFC, since it may be weeks old. Then switch to the TIP frontmatter, set `type` to `tip` or `bau` from Process fit (most rows are `bau`), choose one option, and fill the TIP-only sections, with code findings read at a fresh `checked-at`. Edit the same note in place so its links still work. Only when I ask to publish it does it go to Confluence.

### `--drop <id> [reason]`
Move the row to **Dropped** as `| <Improvement> | <why> |`. Ask for the reason if not given; one line, who decided and why when I say so.

### `--list`
Read-only. Print Open as a compact table (id, improvement, value, kind), grouped by value, plus counts for Taken forward and Dropped.

### `--tidy`
Read-only audit, then propose fixes: duplicate or overlapping rows, rows whose Source link is dead, rows whose code reference no longer exists on `origin/main`, ids out of order or reused, tiers out of order, a missing blank line before a table. Apply nothing until I agree.

## Rules
- Edit rows in place with `Edit`; don't rewrite the whole file or re-pad columns on rows you didn't touch.
- On every change set the frontmatter `updated:` to today's date (`date +%Y-%m-%d`), never from memory.
- Never create or change anything in Jira or post to Slack from here; `--forward` only records a ticket that exists.
- Leave a blank line before every table whenever text precedes it, or Obsidian won't render it. No blank lines at the top or bottom of the file.
- When a row leaves Open (`--forward`, `--drop`), remove its One-shot entry too. `--list` marks one-shot rows, and `--tidy` checks that every One-shot id is still in Open.
- Keep the **Related** line at the foot.
