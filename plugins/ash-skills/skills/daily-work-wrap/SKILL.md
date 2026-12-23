---
name: daily-work-wrap
description: Quick daily catch-up for the Obsidian weekly log — drafts the day's entry from git, GitHub, Slack, Jira (and Sunsama, if available) when you forgot to track during the day, then fills in that day's Sunsama calendar from the same evidence. Takes an optional day (`yesterday`, a weekday or `YYYY-MM-DD`).
---

End-of-day catch-up for the weekly work log in the user's Obsidian vault. This is the lightweight, single-day version of the `weekly-work-wrap` skill — use it any day you forgot to log as you went, not just Friday.

It wraps today unless the user names a day (`yesterday`, a weekday such as `monday`, or `YYYY-MM-DD`). Below, "today" and `{date}` mean that day. Run late at night, "yesterday" still means the calendar day before, so check `date` before resolving it.

## Configuration

Read `${CLAUDE_PLUGIN_ROOT}/reference/config.md` once at the start of the run: it gives the resolution order (stored value, else convention, else ask once and suggest `/ash-skills:setup`). Paths are vault-relative.

- Vault: `${user_config.vault_path}` (`vault_path`; else Obsidian's vault registry). `{VAULT_NAME}` is its last path segment
- Weekly logs: `${user_config.weekly_log_folder}/` (`weekly_log_folder`; else `10 - Meetings/Weekly Work Logs/{YEAR}/`, `{YEAR}` = four-digit year)
- File naming: `${user_config.log_filename_format}` (`log_filename_format`; else inferred from existing logs, `MM-DD-YY.md` if none), dated by the week's Monday

## Environment

Resolved at runtime, not plugin config:

- Author: `git config user.name`, run inside the repo
- Jira: the Atlassian MCP (see config.md), for get issue (e.g. `getJiraIssue`) and JQL search. `{JIRA_SERVER}` is `https://` plus `${user_config.jira_site}` and `{PROJECT_KEY}` is `${user_config.jira_project}`; if unset, take them from the MCP. If the MCP isn't connected, say so and skip the Jira steps
- Repos: the repo in the current directory; for another repo, look beside it or ask where it lives
- GitHub: `gh`, signed in; skip PR and review lookups if it isn't available. The login is `gh api user --jq .login`
- Slack: used only if its MCP tools are available (`slack_search_public_and_private`); the user's own ID comes from that tool's description
- Timezone: the user's local timezone (`date +%Z`). GitHub and Slack return UTC, so convert every timestamp before deciding what falls on "today"
- Sunsama: used only if its MCP tools are available

## Step 1 — Locate today's entry

Calculate the Monday of the week that holds today (the target day), derive the log file path from the weekly logs folder and file naming above, and read it via the Obsidian CLI.

If the file doesn't exist, tell the user and stop — this skill assumes the week's log was already seeded (by the `weekly-work-wrap` skill the prior week).

Identify today's day name (Mon–Fri) and look at its section. If it already has real content (not just a placeholder `- `), show the user what's there and ask whether to leave it alone, append to it, or replace it — don't silently overwrite existing notes.

## Step 2 — Gather today's signal

1. If the Sunsama MCP is available, pull today's calendar events and tasks from it (`sunsama://calendar/events/{date}` and `sunsama://tasks/{date}`).
2. Build the ticket list per config.md's **Ticket discovery**: keys from task titles, subtask titles, notes and the log (items 8 and 9 below are its Jira cross-check and log pass). A key named only in a subtask is its own ticket.
3. For each ticket found, search the relevant repo's git log (the current repo, or one beside it) for today's commits authored by the user: `git log --all --since="{date} 00:00" --until="{date+1} 00:00" --author="$(git config user.name)"`.
4. PRs add outcome-level wording for what shipped: `gh pr list --author @me --state all --search "updated:>={date}"` (title and description summarise the work better than individual commits).
5. **Reviews of other people's PRs.** These leave no commits or authored PRs, so they are otherwise missed:
   `gh api graphql -f query='query{search(query:"is:pr reviewed-by:{login} -author:{login} updated:>={date-1}",type:ISSUE,first:30){nodes{... on PullRequest{number title url state author{login} reviews(first:50,author:"{login}"){nodes{state submittedAt}}}}}}'`
   Keep only reviews whose `submittedAt`, converted to local time, falls on today (the `date-1` in the query covers the UTC offset). Log `APPROVED` and `COMMENTED`/`CHANGES_REQUESTED` reviews. Do not log `DISMISSED` ones, list them in Step 5 instead. Cover repos other than the current one (e.g. a sibling e2e repo); the search is org-wide, so no per-repo loop is needed.
6. **State of the user's own PRs** (from the `gh pr list` in item 4): note review decision and approvals (`gh pr view {n} --json reviewDecision,reviews`) so the bullet can say "approved by X" or "moved to QA" rather than just "worked on".
7. **Slack.** Search `from:<@{slack_user_id}> on:{date}` (sorted by timestamp) and skim for work outcomes: decisions, issues raised with other teams, unblocking someone, cross-team coordination. Skip chatter, reactions and social messages. Ambiguous DMs (a decision is implied but the outcome isn't clear) are not drafted, list them in Step 5.
8. **Jira.** JQL search `assignee = currentUser() AND updated >= "{date}"` plus the keys from item 2, to catch tickets that moved today even if there were no commits.
9. Also check the **This Weeks Tickets** table in the log for tickets already in flight this week, in case today's work touched one without a Sunsama task logged.

If a ticket/task has no matching commits, no PR or review activity, no relevant Slack thread, and no notes/detail beyond a generic title, the source is too vague to draft from — stop and ask the user what was actually done rather than guessing. Same applies to non-ticket support roles (e.g. a release-support rotation) — ask whether it was rostered/scheduled vs. an ad-hoc pull-in if that's not already clear, since it matters for how the day reads later.

## Step 3 — Draft today's entry

Draft dot-point bullets grouped by ticket, following the same conventions as the weekly skill:

- Consolidate — group related commits into a small number of high-level outcome bullets, not one per commit. Aim for ~3 per ticket.
- Write generic outcome statements, not implementation blow-by-blow (e.g. "Reworked auth session handling", not which header/prop changed).
- Exclude standing ceremonies (standup, planning, refinement, retro) — only call out notable one-off meetings.
- **Ticket heading**: each ticket opens with `- **[{PROJECT_KEY}-XXXX]({JIRA_SERVER}/browse/{PROJECT_KEY}-XXXX)** | {ticket title}`, the title being the Jira summary without its `FE:`/`BE:` prefix, so the day reads at a glance. Cap the title at about 45 characters (the length of "Add Interconnect Ports to an existing LAG"): drop a trailing parenthetical first, then cut at a word boundary, drop a dangling "the"/"and"/"for"-style word, and end with `…`. The work goes in indented sub-bullets under it, even when there's only one.
- Every ticket reference must be a markdown link: `[{PROJECT_KEY}-XXXX]({JIRA_SERVER}/browse/{PROJECT_KEY}-XXXX)`.
- **Code reviews** go in one plain `Code reviews` bullet with a nested line per PR: `Approved {author}'s [#N](url) (**KEY**, short outcome)`. A review is not a commit, so don't fold it under a ticket heading unless it is the user's own ticket.
- **Slack** items become a single short outcome bullet (e.g. "Raised X with the team in #channel"), never a transcript.

Write the drafted bullets into today's section (respecting the Step 1 append/replace choice) and show the user what was added.

## Step 4 — Quick ticket status sync (today's tickets only)

For only the tickets touched today (not the whole table), check current status via get issue (e.g. `getJiraIssue`). If it differs from the **This Weeks Tickets** table, update the table and mention the change. Skip tickets not touched today — full sync is the weekly skill's job.

## Step 5 — Fill in the day in Sunsama

Skip this step if the Sunsama MCP isn't connected, and say so in the summary.

Run the `ash-skills:sunsama` skill's `--day {date}` mode with the evidence already gathered in Step 2; don't fetch it again. That skill owns the task format, the ladder ticks and the calendar rules, so follow it over anything here. The request to wrap the day is the go-ahead to apply its changes, including blocks in the past. In short:

- Every block of work the evidence shows gets a timebox on that day's calendar, mapped to its ticket task. Create a task for work that had none (a bug raised that day, a ticket picked up from someone else).
- Reviews become ticked subtasks on that day's `Code Reviews` task, one per PR.
- Move lunch and other personal blocks to where the evidence puts them. Meetings keep their slot.
- Tick ladder subtasks the evidence proves. Complete a task only when its work is finished; unfinished tickets stay open on today's list (the real today, not the wrapped day) with their blocks left on the wrapped day.

Then read the day back (`sunsama://tasks/{date}` and `sunsama://calendar/events/{date}`) and check that every unfinished ticket is still open.

## Step 6 — Summary

Briefly confirm to the user:

- What was written into today's entry
- Any ticket status changes made
- The Sunsama day as a table (time, block, evidence), the tasks created, and anything left alone and why
- Reviews logged, and anything skipped: dismissed reviews, ambiguous Slack/DM threads, so the user can confirm or add them
- Any items left unresolved because they were too vague to draft (so they know what to clarify before Friday's wrap-up)

## Guidelines

- **Humanize prose** — run drafted prose through `ash-skills:humanizer` (embedded mode) before showing or writing it. Keep names, numbers, links and this skill's format.
- **Obsidian CLI first** for vault reads/writes (`obsidian vault='{VAULT_NAME}' ...`) — fall back to Read/Edit only if CLI fails
- **Do not fabricate detail** — if there's no commit/note to support a bullet, ask rather than invent one
- **Don't touch other sections** — this skill only writes today's daily entry (and, narrowly, today's ticket statuses) in the log, plus that day's Sunsama tasks and calendar. Leave Achievements, Goals, Brain Dump, AI-free Reflection, and next week's seeding alone; that's the `weekly-work-wrap` skill's job
- **Formatting** — no blank lines between list items, no trailing `-` after a ticket subheading
