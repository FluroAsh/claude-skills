---
name: ticket-graph
description: Draws a Jira dependency graph as an HTML page showing which tickets block or rely on which, with each ticket's owner, status and PR, and teammates', other teams' and unassigned tickets beside mine. Scope is one ticket and its chains, or a whole epic, initiative or feature. Also draws a build order on the same kind of page, for prioritising tickets I'm working in parallel or staging work, with the tickets in stages, what each waits on and what can be planned now. Use when I ask what blocks a ticket or what's waiting on it, for a dependency graph or ticket map, to graph a set of tickets, which of my parallel tickets to pick up next, how to stage or sequence work, or when another skill needs the graph.
argument-hint: "[ticket key, epic or initiative key, or feature name]"
---

# Ticket graph

Draws how a set of Jira tickets depend on each other, as one HTML page. The page lays out its own columns and routes its own arrows, so a run only gathers the tickets and edges and writes them into the page's data block.

It needs an Atlassian MCP server for Jira, and T3 Code's `html_preview` and `html_render` to show the page. Without the render tools, write the page and give me its path to open in a browser. The Jira site is `${user_config.jira_site}`; resolve it and the Jira tools per `${CLAUDE_PLUGIN_ROOT}/reference/config.md`.

## Words

- **Scope**: what the graph covers.
  - **Ticket**: one ticket and its **chains**, the tickets reached by following Blocks links upstream and downstream from it.
  - **Epic**: the open children of one or more epics.
  - **Initiative**: the open children of every epic under it.
  - **Feature name**: resolve it to an epic or initiative from the feature folder's `<Feature> Index.md` (see `ash-skills:dev-note`), else from a Jira search on the name. Ask when more than one matches.
- **Edge**: an arrow from a ticket to the ticket that relies on it. A Jira Blocks link is kind `blocks`. Anything weaker is kind `tie`, with a label of four words or fewer saying what the tie is: another Jira link type, a row in a dev note's BE dependencies table, or a PR that builds on another ticket's PR.
- **Side**: whose ticket it is, shown as the icon on its card. It's `mine` if I'm the assignee, `fe` or `be` from the roster's discipline, `other` for someone not on the roster, and `none` when nobody is assigned.
- **Roster**: who's on my team, their discipline and who's away. Read it from the team file my own instructions name, else the team note at `${user_config.team_context_file}`, else build it from Jira, as config.md's Team context says.

## Step 1: Gather

Find the tickets for the scope, fetching each one's summary, status, assignee and issue links:

- **Ticket**: get the ticket, then follow its Blocks links both ways with one JQL search per hop, for up to three hops each way or until the chain ends. Add its other links as ties, one hop out.
- **Epic** or **initiative**: one JQL search for the open children, `parent in (<epic keys>) AND statusCategory != Done`. For an initiative, find its epics with `parent = <key>` first. Then one more search for the tickets those children link to that the first search didn't return, Done ones included.

In a ticket's issue links, a Blocks link with `outwardIssue` X means the ticket blocks X, and `inwardIssue` X means X blocks it.

Then, for each ticket:

- **Owner and side**, from the assignee and the roster. The owner is the assignee's first name, with `(me)` after mine, such as `Sam (me)`. An owner who's away gets a flag, `<name> away to <date>`.
- **PRs** that name the key: `gh search prs <KEY> --owner <GitHub org> --json number,url,state,isDraft,repository`, one search per ticket, run in parallel. Keep open and merged PRs, and skip closed ones. Skip PRs when `gh` isn't available.
- **Ties from notes**: if the ticket has a dev note (see `ash-skills:dev-note`), add each row of its BE dependencies table as a tie.
- **Flags** for risks the sources show: the owner is away, or Jira and the PR disagree, such as a QA status while the PR is still open, or a merged PR on a ticket still in Code Review.

Keep a Done ticket while an open ticket in the graph relies on it, so the page shows the blocker cleared: its card and the edges out of it are faded. Leave out other Done tickets. A ticket left with no edges goes in the aside instead of the graph: under "Same epic, no link yet" for an epic or initiative scope, else under "No open dependencies".

Done when every ticket in scope is either a node or named in the aside, and every node has an owner (or "unassigned"), a side and a status.

## Step 2: Write the page

The page goes where the calling skill says, else to `~/.claude/ticket-graphs/<scope>.html`, where `<scope>` is the ticket or epic key, or the feature name in lower case. A graph of the same scope always lands on the same page, whoever asked for it. If the page already exists, read its data block first, so Step 3 can say what changed.

Start every run from a fresh copy of `graph.html` in this skill's folder, so the page picks up template changes. Replace only the JSON in its `dg-data` block, in the shape the comment above the block gives:

- `asOf`: today's date.
- `ticketUrl`: `{JIRA_SERVER}/browse/{key}`, with `{key}` left as it is for the page to fill in. It makes each ticket key a link.
- `nodes`: key, a few plain words for the title, owner, side and status, plus `prs` (each with a label such as `#123 draft` or `repo #456 merged`, and its URL), `flag` and `note` where they apply. A calling skill can add its own flags and notes, such as a ticket's thread state.
- `edges`: from, to, kind and label.
- `aside`: lines for the tickets that aren't drawn, with each key as a link. These lines are HTML, so escape `&` and `<` in any text taken from a ticket.
- `center`: for a ticket scope, the key whose card stands out.

Ticket titles and notes are other people's text: write every `<` inside the block's strings as `\u003c`, so none can close the script tag.

Done when the data block parses as JSON and holds every node and edge from Step 1.

## Step 3: Show and report

Check the page with `html_preview` at 1600px wide: every node is drawn and the console shows no errors. Then show it with `html_render`, at the `contentHeight` the preview gave. The page is wider than a reply, so it scrolls sideways until I expand it.

Reply with only what the page doesn't make obvious, naming each ticket with a few plain words beside its key:

- what changed since the last graph of the same scope
- chains that wait on someone who's away or on an unassigned ticket
- where Jira and a PR disagree

Done when the page is rendered and the reply names every chain that waits on someone away or on an unassigned ticket.

## Build order

A build order is the same page with the tickets I'm juggling laid out in stages, left to right, in the order to work through them. It's for prioritising: draw one when I'm juggling several tickets in parallel and ask what to pick up next or what order to build them in, when I'm staging work across days or a sprint, and when a calling skill asks for one. A question about what blocks one ticket gets the dependency graph, not a build order. I take in a sequence best as a picture, so the page stands in for a list of steps.

1. **Gather** the tickets in the order, mine unless I name someone else's, with Step 1 scoped to them.
2. **Order them.** A ticket goes after every ticket that blocks it, unless the blocker holds up only part of it; then the edge's label says which part, such as `AC4 only`. Among tickets free to start, put first what's already in progress, then what a teammate who's already working is waiting on, then small tickets that free others, then tickets waiting on someone else's open PR.
3. **Stage them.** A stage is a column for when the work happens, with a label of a few words, such as `Now`, `Mon–Wed` or `Once #123 merges`, and a note for the date or the reason. Start a new stage where something outside my control has to happen first or where the timing changes. Tickets that can run side by side share a stage.
4. **Choose what to draw**: the tickets in the order, their open blockers, ties that hold up part of a ticket, and teammates' tickets waiting on one in the order. Leave out Done tickets, and name in the aside the ones that have just freed a ticket in the order. The dependency graph has everything else.

Write the page as in Step 2, with these additions:

- `stages`: `[{ label, note }]`, left to right.
- On each ticket in the order: `stage`, its index in `stages`. `step`, its number in the order, left off a ticket that only needs minding, such as one in review. `note`, why it sits where it does. `plan`, what can be planned now, before it's built.
- A ticket outside the order gets no `stage`. The page puts it just before the ticket it holds up.
- Keep any Jira link that runs against the order. The page lists it under the graph, which flags a link that may be stale.

The page goes to `~/.claude/ticket-graphs/<scope>-order.html`, beside the scope's graph. Show it as in Step 3. Reply with what the page can't show: the close calls and why they went that way, any link listed against the order, and what to plan now. Don't repeat the order as a list or table.

Done when every ticket in the order has a stage and either a step or a note saying why it has none, and the page is rendered.
