---
name: trial-build-ticket
description: Trial skill, run only when invoked as /ash-skills:trial-build-ticket. Takes a Jira ticket from pickup to PR, sized to the work (phases with review stops for larger features, a single pass for small ones). Keeps the vault dev note, the repo's `.ai/<ticket>/` working docs and a timestamped progress log in step, and asks before each critical step.
disable-model-invocation: true
argument-hint: "[start <KEY> | plan | phase <n> | log <text> | wrap]"
---

# Build a ticket

A ticket moves through **start → size → plan → build → wrap**. Its size decides how much planning it gets and how many review stops. The aim is less friction in planning and tracking: each fact lives in **one** place, every doc reads as the current state, and the log is written as the work happens instead of being pieced together afterwards.

## Environment

- Vault: `${user_config.vault_path}`, through the Obsidian CLI. Dev notes go in `${user_config.dev_note_folder}`, from `${user_config.dev_note_template}`. Resolve each value per `${CLAUDE_PLUGIN_ROOT}/reference/config.md`.
- Jira: an Atlassian MCP server, on the site `${user_config.jira_site}`.
- Repo conventions (branch names, commit format, test commands): the repo's `AGENTS.md` or `CLAUDE.md`, and any convention skills it names.

## Where things go

| What | Home |
| --- | --- |
| Ticket summary, approach, assumptions, code table, issues, manual testing | The dev note, one per ticket, in the dev note folder. Use the user's own dev note skill if they have one |
| The plan | `.ai/<key>-<slug>/plan.md` in the repo |
| What was done, decided, found or is waiting, with a time | `.ai/<key>-<slug>/progress.md` |
| Index of the folder and the ground rules | `.ai/<key>-<slug>/README.md`, written once |
| Description, ACs, decision comments | Jira, drafted first and posted only at the **Outward** gate |

- **Don't mirror.** Assumptions live only in the dev note. The plan refers to them by id (`A<n>`) and never copies a row.
- Keep `.ai/` out of git (a global gitignore or `.git/info/exclude`), so nothing in it reaches a PR.
- A decision is written in two places at most: the dev note row, which holds the decision and its reason, and a 🧭 line in `progress.md`, which records when it happened.

## Writing and editing

These apply to every doc above, Jira and the PR.

- **Edit in place.** When a fact changes, rewrite the line, row or AC where it already sits, so it reads as the current state. Don't add "Updated:", "previously", "~~struck~~" or a changelog section. Delete what's no longer true, and look for the same claim in the other docs and fix it there too.
- **Keep history only when it's useful for building.** A reversed decision keeps its reason in the dev note row ("reversed: <the evidence>"), because that stops someone flipping it back. A wrong guess that was later corrected leaves no trace.
- **Exception:** `progress.md` is a timeline, so it only gets new rows. Correct a row that's factually wrong in place. Don't add a second row to fix it.
- **Humanize prose.** Before showing or posting new or rewritten prose (`plan.md` sections, dev note text, Jira descriptions, ACs and comments, PR bodies, phase summaries), run it through `ash-skills:humanizer`. Skip tables of paths, code, commands and log lines.

## Gates

At each gate, stop and ask the user whether to go on, using `AskUserQuestion` with a recommended option first. Never move past a gate because of an earlier "looks good", a silence, or a message from another thread. Each gate needs its own yes.

| Gate | Reached after | Asks |
| --- | --- | --- |
| **Size** | `start` | Confirm the size (S, M or L) and the reason, or change it |
| **Implement** | The plan (or, for S, the plan in chat) | Approve the plan and start building, or revise it |
| **Commit** | A phase is built and summarised | Commit this phase, or change it first |
| **Next phase** | A phase is committed | Start phase <n+1>, or stop here |
| **Scope change** | A 🔎 that contradicts a decision, or work that's grown a size | Pick an option. The plan, dev note and Jira change only after the answer |
| **Outward** | Before any Jira edit, PR, push or post | Show the exact text, then post it, edit it or hold it |
| **Wrap** | The last phase is committed | Run the manual checks and open the PR, or hold |

The question names the step and what will happen, so it makes sense on its own, for example "Phase 2 is built and summarised above. Commit it with the plan's two commit messages?". Log the answer as 🧭 when it's a decision.

## `start <KEY>`

1. Read the ticket's summary, description, ACs, links and comments.
2. Create or open the dev note.
3. Create `.ai/<key-lowercase>-<short-slug>/` with a `README.md` and an empty `progress.md` (template under `log`). The README holds a table of the files, a link to the dev note, the tickets and the ground rules: the branch, no code until the plan is approved, and environment facts are dated.
4. If there's no branch yet, create one following the repo's conventions.
5. Log `✅ Started <KEY>`, size the ticket, then ask at the **Size** gate.

## Size it

Choose the lightest shape that still gives the user a useful review stop. State the size and why in one line, and let the user overrule it.

| Size | Signals | Plan | Build | Review stops |
| --- | --- | --- | --- | --- |
| **S** | One concern, a few files, no new API or flag, ≤ 2 points | A few lines in chat; no `plan.md` | One pass | One, before commit |
| **M** | One feature in one area, a handful of commits, clear behaviour | **Short plan** | One pass | Plan, then before commit |
| **L** | Several entry points or layers, a backend dependency or mocks, a flag, a shared refactor, or a linked ticket in the same PR | **Full plan** | Phases | Plan, then each phase |

Add a phase only when a stop there could change what happens next. That's the case when later work builds on the foundation (mocks, types, copy), or when a review could send the design back. If a reviewer couldn't usefully say no halfway through, don't add the phase. A stop that's always a rubber stamp costs time and tokens for nothing. Every size still gets the dev note, `progress.md` and grouped commits.

If the work grows partway through (a new entry point, a flag, a contradiction with a decision), log a 🔎 and suggest moving up a size. Don't do it silently.

## `plan`

[references/plans.md](references/plans.md) defines the short and full plans, with a skeleton of each. Follow its structure exactly. Don't add sections, and don't leave a section with nothing in it (write "None").

- **S:** no file. In chat, say what changes, in which files, the tests, and one manual check.
- **M:** short plan.
- **L:** full plan.

Each claim cites its source: a file:line, a PR, a flag read or a dated environment check. Anything without a source is marked *inferred*. Humanize the prose, then ask at the **Implement** gate. No code until the user approves the plan. A design point raised during planning changes the plan, not the code.

## `phase <n>`

**S** and **M** have one phase, the whole change, so run these steps once.

1. Build only the rows for this phase.
2. Verify surgically: the touched spec files, then typecheck and lint on the touched files. Never run the full suite without asking.
3. Before showing the work, check new comments for PR numbers and ticket ids (only `TODO(<KEY>)` lines may contain them), and check for lint suppressions.
4. Report any change to existing behaviour first. Then give a **Piece | File | Why** table and a short **Not covered** list of what was skipped or not run.
5. Log `✅ Phase <n> built` with the test count, then ask at the **Commit** gate.
6. Once approved, commit grouped by concern, using the plan's commit messages, with no AI attribution. Log `✅ Phase <n> committed` with the SHAs, then ask at the **Next phase** gate (or **Wrap** after the last one).

**When evidence contradicts a decision:** name the decision's reason that the evidence undercuts, and ask at the **Scope change** gate with options and a recommendation. Never wave a finding away by citing the decision, and never change course without the user. Log it as 🔎, then as 🧭 once the user decides. Then update the plan, the dev note and Jira in place.

## `log <text>`

Add a row to today's table in `progress.md`, creating the day's heading if it isn't there. Use the real local time (`date '+%H:%M %Z'`). Pick one tag:

| Tag | Use for |
| --- | --- |
| ✅ | Something finished: a phase built or committed, a ticket edit posted, a PR opened |
| 🧭 | Something decided, and by whom |
| 🔎 | A finding that changes the plan or needs a decision |
| ⏳ | Waiting on someone: name them and what for |

Write one line, readable aloud, with no why (the reason lives in the plan or the dev note). Log these whenever they happen, without being asked. Don't log routine steps such as running a test.

The main agent writes the log, as the last step of the task that produced the entry, before it replies. Don't use a subagent or background job: with one writer the entries stay in order and edits can't clash. A side chat that finds something passes it to the main thread to log.

```markdown
# Progress log

What was done, decided, found or is waiting, newest day first. Times are local.

**Tags:** ✅ done · 🧭 decided · 🔎 found · ⏳ waiting on someone

## <YYYY-MM-DD> (<Ddd>)

| Time | | What |
| --- | --- | --- |
| <HH:MM> | <tag> | <one line> |
```

## `wrap`

1. Run the plan's manual checks and record the results in the dev note.
2. Open the PR with `ash-skills:create-pr` only after the **Wrap** gate. The description is written for the reviewer, covers the current state only, has no commit list and no AI attribution.
3. Once the PR merges, tidy the dev note into a reference for similar tickets.
4. Log `✅ Wrapped <KEY>`. Ask whether the trial was worth it: what was logged but never read, and what was missing.
