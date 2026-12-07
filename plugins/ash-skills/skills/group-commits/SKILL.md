---
name: group-commits
description: Split a large set of changes into a series of logical commits grouped by concern (sdk → ui → auth → app, tests with the code they cover), each in the repo's commit format, so a reviewer can read the PR commit by commit. Proposes the grouping first, waits for approval, stages whole files or individual hunks, then proves the commits add up to exactly the original change. Never pushes. Use when the user says "group commits", "group these into commits", "split this into commits", "commit this by context", or before create-pr on a big AI-generated change. Also regroups unpushed commits on the branch.
argument-hint: "[--regroup] [--typecheck]"
---

# Group commits

Turn one big uncommitted change into a short series of commits a reviewer can read one at a time. Our repos squash-merge, so this is for reading the PR, not for `main`'s history. Aim for one commit per layer or concern, in build order.

Run it from inside the repo (`<slot>/<repo>`), after implementing and before `/clear` → `create-pr --with-review`. `create-pr` skips its own commit step when everything is already committed.

Grouping is for a PR that's still a draft. Once it's out of draft (ready for review), don't group: each round of iterative or refactoring changes after that, such as review fixes or follow-up tweaks, goes in **one** commit (e.g. `fix(portal): ENG-12345 address review feedback`, with a short body naming each fix), so reviewers read one diff per round.

`scripts/hunks.py` (in this skill's directory) does the mechanics: `snapshot`, `show <file>`, `stage <file> <ids>`, `verify`. Run it with `python3 -I`.

## Workflow

1. **Load the conventions.** Invoke `engineering-software:frontend-git-conventions`. It is the team's source of truth and wins if it disagrees with the summary under [Commit format](#commit-format). Read `git log --oneline -15` for local scope names.

2. **Check the starting point.**
   - Something already staged → ask whether to keep that as the first group or unstage it (`git reset -q`).
   - `--regroup`, or the change is already in unpushed commits (e.g. loop-ticket's single implementation commit): only commits on no remote can be regrouped (`git log --oneline @{u}..` or `origin/main..HEAD` with nothing pushed). Show the commits, confirm, then `git reset --mixed <base>` after step 3's snapshot. Never rewrite pushed commits.

3. **Snapshot.** `hunks.py snapshot` records the full working tree, untracked files included. This is what `verify` checks against at the end.

4. **Inventory.** `git status --short`, `git diff --stat`, then read the diff itself. Leave out files that must never be committed: `.env*`, credentials, screenshots, stray scratch files. List them in the plan as "not committed".

5. **Propose the groups.** Rules of thumb:
   - Group by concern, not by file type. A component, its story and its test go together.
   - Order by dependency: shared libs before the apps that use them (`sdk` → `ui` → `auth` → `portal`/`cma`), types and API clients before callers, refactors that make room before the feature that uses the room.
   - Each group gets its own type and scope (`feat(sdk)`, `refactor(ui)`, `test(portal)`) per [Commit format](#commit-format), with the ticket in every message.
   - 2–6 groups is normal. Don't split below what a reviewer would want to read on its own: renames, lockfile changes and formatting ride with the change that caused them.
   - Run `hunks.py show <file>` on any file whose diff spans two concerns, and assign its hunks to groups by number. Call these **mixed files** out in the plan.

   Present the plan as a table and wait for approval:

   | # | Commit message | Files (hunks) |
   | --- | --- | --- |
   | 1 | `feat(sdk): ENG-12345 add default company query` | `libs/sdk/…/company.ts`, `…/company.spec.ts` |
   | 2 | `feat(portal): ENG-12345 star the default company` | `apps/portal/…/Switcher.vue`, `apps/portal/…/routes.ts` (hunks 2,4) |

   Then list "not committed" files and anything you were unsure about.

6. **Commit, group by group, in order.**
   - Whole files: `git add -- <paths>` (deletions: `git rm --cached -q -- <path>` if already gone from disk, or `git add -- <path>`).
   - Mixed files: `hunks.py stage <file> <ids>`. Hunk numbers shift after each commit, so run `show` again before staging the same file for a later group.
   - Check `git diff --cached --stat` matches the plan, then commit with a HEREDOC message.
   - Pre-commit hook fails → fix the cause, re-stage, commit again. Never `--no-verify`, never amend a commit from an earlier group.
   - With `--typecheck`, run the affected project's typecheck after each commit (e.g. `pnpm nx typecheck <project>`) and report any commit that doesn't build on its own. Off by default: it is slow on the monorepo.

7. **Verify.** `hunks.py verify` must print `OK`, or differ only by the files listed as "not committed". Anything else means a change was dropped or altered: stop and show it. `git status --short` should show only the excluded files.

8. **Report.** `git log --oneline <base>..HEAD` and the excluded files. Don't push. Suggest the next step: `/clear`, then `create-pr --with-review`.

## Commit format

The team's conventional commits, from `engineering-software:frontend-git-conventions`:

```
<type>(<scope>): <ticket> <summary>
```

- **type**: one of `feat`, `fix`, `build`, `ci`, `docs`, `perf`, `refactor`, `test`, `chore`. Nothing else (no `style`, no `wip`).
- **scope**: the Nx project the group touches (`portal`, `cma`, `ui`, `sdk`, `auth`, `quoting-tool`, …). Use comma-separated scopes (`feat(portal,ui): …`) only when a group really spans both. Omit the scope for repo-wide changes.
- **ticket**: the Jira key, always (`ENG-12345`).
- **summary**: present tense, not capitalised, no full stop.
- **Breaking change**: add a `BREAKING CHANGE: <description>` footer in the body.
- **Authorship**: the user's git identity. No AI attribution of any kind: no `Co-authored-by: Claude`, no "Generated with" footers.

```
feat(sdk): ENG-12345 add default company query and update
test(portal): ENG-12345 cover the flag-off company switcher
fix: ENG-12345 handle empty responses across the api clients
```

A group whose only change is formatting goes in with the change that caused it, not as its own commit. There is no type for formatting-only commits.
