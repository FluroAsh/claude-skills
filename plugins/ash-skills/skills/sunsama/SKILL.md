---
name: sunsama
description: Add, tidy or reconcile Sunsama tasks in one consistent format. Ticket tasks are titled `ENG-12345 | short summary` and carry the Plan · Dev · Code Review · Merged ladder; detail goes only on follow-ups the user has to chase. `--day [date]` rebuilds a day's calendar from what actually happened (Slack, GitHub, Jira, Google Calendar, Claude session timestamps). Use when the user says "/sunsama", "add a Sunsama task", "tidy my tasks", "organise my tasks", "organise my day", "what did I work on today", or when any other skill (dev-note included) creates or renames a Sunsama task.
argument-hint: "[add <what> | tidy | --day [YYYY-MM-DD]]"
---

# Sunsama

Three modes share one format. `add` creates a task, `tidy` rewrites existing tasks into the format, and `--day` aligns a day's calendar with what was actually done. With no argument, ask which one.

## Configuration

Read `${CLAUDE_PLUGIN_ROOT}/reference/config.md` once at the start of the run for the resolution order.

- Sunsama channel for work tasks: `${user_config.sunsama_channel}` (`sunsama_channel`; else the channels the Sunsama MCP lists, else none)
- Jira: the Atlassian MCP. `{JIRA_SERVER}` is `https://` plus `${user_config.jira_site}` and `{PROJECT_KEY}` is `${user_config.jira_project}`; if unset, take them from the MCP
- PRs: `gh search prs "<KEY> in:title" --json number,state,url,repository` finds a ticket's PRs in any repo the user can see

Load the Sunsama tools with one ToolSearch (`+Sunsama`, max 40). Day data comes from the resources `sunsama://tasks/{date}` and `sunsama://calendar/events/{date}` via `read_resource`. Use the user's local time throughout; convert UTC timestamps before comparing.

## Format

This section is the single source of truth for task shape. Other skills that create Sunsama tasks follow it over their own rules.

| Kind | Title | Subtasks |
| --- | --- | --- |
| Ticket work | `ENG-12345 \| <short summary>` | The ladder, then follow-ups |
| Reviewing others' PRs | `Code Reviews` (one open task) | One per PR: `#4321 <short description> (<author>)` |
| Standalone follow-up | `ENG-12345 \| Follow up: <who> on <what>` | Only the concrete asks |
| Several tickets | `ENG-1 & ENG-2 \| <action>` | As needed |
| No ticket | `<Topic> \| <action>` | As needed |

**Title.** The Jira summary without `FE:` or `BE:`, cut to about six to eight words. Write the stage in the subtasks, so the title stays true as the ticket moves: `ENG-40159 | Hosted Port name and term in order summary`, never `ENG-40159 | Start: Show the Hosted Port's name and term in its order summary`.

**The ladder.** Every ticket task gets `Plan`, `Dev`, `Code Review`, `Merged`, in that order, as the first subtasks. Leave out `Plan` when the ticket is already shaped (approach settled, or a PR exists). Tick them from evidence:

- Plan: the approach is settled in the dev note, or Dev has started.
- Dev: the PR is out of draft, or Jira is in Code Review.
- Code Review: the PR is approved and its review threads are resolved. Count unresolved threads with `gh api graphql` (`pullRequest.reviewThreads`, `isResolved`), reading every page. If it's approved but threads are still open, leave Code Review unticked and add `Check: resolve <who>'s threads on #<n>`.
- Merged: the PR is merged. Complete the task too.

**Follow-ups.** After the ladder, add a subtask only for something the user has to chase. Write it short: `Ask <who>: <what>`, `Blocked: <what>`, `Check: <what>`. Before you name someone in an `Ask`, check they aren't away (the team note, or what the user has said). If they are, ask the user whether to ask the team or someone else. Put the reason and the links in the notes. A dependency on someone else's ticket is a line in the notes, since there is nothing to chase. When a follow-up needs real detail (the question, the options, the thread link), make it a standalone follow-up task; that is where long notes belong.

**Code Reviews.** All reviews share one `Code Reviews` task, so the user can timebox it several times a day and tick PRs off as they go. A new review becomes a subtask on the open task (create the task only when none is open), with its PR and Jira links added as a line in the notes (`- [#4321 <short description>](<PR URL>) (<author>, [ENG-12345](<Jira URL>))`). Tick the subtask when the approval or review comments are posted; complete the task when every subtask is ticked.

**Notes.** For ticket tasks: the Jira link, then the PR link, one line of current state, and the dev note path. Write every ticket key and PR number in the notes as a markdown link with readable text, such as `[ENG-12345]({JIRA_SERVER}/browse/ENG-12345)` or `[#4178 Hosted Port allocation](<PR URL>)`: Sunsama stores a bare URL as plain text. Prefer these links over `integrationUrl`, because Sunsama's own Jira and GitHub integrations often fail to load. Decisions and history live in the dev note.

**Fields.** Work tasks go in the configured channel with `timeEstimate: 0`, unless the user gives a time.

**Priority follows relevance.** Set `dailyPriority` from where the work stands today, never by default:

| Priority | When |
| --- | --- |
| `urgent` | The user says so. A Jira due date doesn't count: they are often stale |
| `important` | Moving now: Jira In Progress or Code Review and not blocked, or the `Code Reviews` task while a teammate waits on it |
| `normal` | Still in To Do or Open, or blocked on someone else |
| `low` | Nothing expected on it this week |

Daily priority lapses after its day, so `tidy` sets it again for the day it runs. Setting `normal` in Sunsama clears the priority, so the task then shows none. Say so in the report.

## add

A review goes onto the open `Code Reviews` task (see Format), not into a task of its own.

1. `search_tasks` on the ticket key. If a task exists, offer to fix it up or schedule it instead of creating a duplicate.
2. Read the ticket's summary and status (Jira) and its PRs (`gh search prs`, above), so the title and ladder ticks are right.
3. Create it on the day the user named (default today), then tick the ladder subtasks the evidence supports. Report the title.

## tidy

1. Collect open work tasks: today's list (`sunsama://tasks/{today}`) and the backlog (`get_backlog_tasks`), keeping work tasks only (`isWork`). Also list the user's unfinished tickets in open sprints (`project = {PROJECT_KEY} AND assignee = currentUser() AND sprint in openSprints() AND statusCategory != Done`, every page). Run `search_tasks` on each key, since a task can sit on a later day. Offer to add the ones with no task in the table, asking which day.
2. For every ticket key, read the Jira status and PR state: one JQL call for all keys, one `gh search prs` per key. Note tasks whose stage is stale (a "Start:" task with an open PR, a task whose ticket is Done).
3. Show a before/after table (ticket, new title, new subtasks with ticks, priority, notes change) and wait for the go-ahead.
4. Apply. Turn bare URLs and unlinked keys in the notes into links (Format, Notes). Sunsama appends new subtasks to the end, so keep the ladder first: rename an existing subtask to `Plan` where one fits, delete the detailed subtasks, then add the remaining ladder steps followed by the follow-ups. Complete a task whose ticket is Done.

Every open work task is accounted for in the table: changed, or listed as already in format.

## --day

Rebuilds one day (default today) from evidence. The request to organise the day is the go-ahead, so apply the changes and then report them.

1. **Plan on record.** Read the day's Sunsama tasks and calendar events, and the Google Calendar events if that MCP is connected (`list_events`). Skip meetings the user declined.
2. **Evidence.** Gather timestamps for the day from:
   - Slack: `from:<@me> on:<date>`, sorted ascending, every page.
   - GitHub: `gh search prs --author=@me --updated=<date>` and `--reviewed-by=@me`; review `submitted_at` times; commits in every local checkout of those repos (`git log --all --author=<git email> --since=<date>`).
   - Jira: tickets the user updated, commented on or moved that day.
   - Claude sessions: session journals, if the user keeps them (`~/.claude/journals/.log` has one line per session start or resume, and each journal's Goal and State say what it worked on). Without journals, the `timestamp` field on each line of the `~/.claude/projects/*/*.jsonl` transcripts gives the same timeline.
   A gap of about an hour around midday is usually lunch.
3. **Timeline.** Cluster the evidence into blocks of at least 15 minutes, rounded to 5. Meetings keep their slot, even when a Claude session ran during them. Map each block to an existing task, or to a new task in the Format above.
4. **Apply.**
   - Move personal blocks (lunch) to where the evidence puts them (`move_calendar_event`).
   - Timebox each work block to its task (`timebox_a_task_to_calendar`).
   - Create a task for finished work that had none, then complete it. A review is a ticked subtask on `Code Reviews`, and its block is a timebox of that task.
   - Tick ladder subtasks the evidence proves, and complete a task only when its work is finished. Unfinished work keeps its block and stays open.
   - On a past day, `timebox_a_task_to_calendar` moves the task to that day and marks it complete, and `create_task` may put a new task on today whatever `day` you pass. After timeboxing, read the day back: mark each unfinished task incomplete (`mark_task_as_incomplete`) and move it to today (`move_task_to_day`); its past blocks stay. Complete finished tasks with `mark_task_as_completed` and `finishedDay` set to the past day.
5. **Report.** A table of time, block and the evidence behind it, then what you left alone and why: tasks marked done that look like another day's, odd recurring instances, reviews started but not approved.

Leave personal recurring tasks (meditation, training, spaced repetition) as they are unless the evidence contradicts them.
