# Examples

Worked sections from two real reviews, one whole page from a third, and one invented flow, kept as references for shape, density and tone. They're guides, not templates: borrow how a section is built and how much it says, then write the picture, headings and words for the PR in front of you. Copying one wholesale gives the wrong picture for a different PR.

The reviews:

| PR | Scenario | What made it hard to review |
|---|---|---|
| [#4137](https://github.com/megaport/web-monorepo/pull/4137) | A CI pipeline fix: the Slack plan card's text limit, in `tools/i18n` | An unfamiliar area (a bot, a released package, Slack's API), and proof that lives in failing runs |
| [#4138](https://github.com/megaport/web-monorepo/pull/4138) | A one-file Portal UI fix: a missing gap in a shared selector | Small, but shown on six pages, with a screenshot and claims to check |
| [#4355](https://github.com/megaport/web-monorepo/pull/4355) | A widget UI fix: a selected map pin keeps its ring of provider logos | A finding that is a code trace, and a description that fell behind the branch |

## Files

| File | Section | Use it when |
|---|---|---|
| [`terminal-summary.md`](terminal-summary.md) | The terminal output | Outside T3. Both scenarios, to show how short it stays |
| [`chat-page.html`](chat-page.html) | The whole page as shown in a T3 Code thread | In T3 Code, as the starting point for the page and for the section order |
| [`page-base.html`](page-base.html) | Tokens, hero, tally, section pattern | Outside T3, as the starting point for the Artifact page |
| [`header-pipeline.html`](header-pipeline.html) | Header with a runs timeline | The proof is failing runs or an incident over time |
| [`header-ui.html`](header-ui.html) | Header with a before/after drawing | A visible UI change |
| [`change-chart-flow-diff.html`](change-chart-flow-diff.html) | A chart, a flow and a short diff | Limits or sizes changed, or a flow that is new in the PR. For a flow that changed, use `flow-before-after.html` |
| [`flow-before-after.html`](flow-before-after.html) | Before and after flows with branches, and a path that goes wrong | Any change to a flow, and a finding about a path |
| [`claims-checked.html`](claims-checked.html) | A condensed diff and the claims checked | The PR description states causes, sizes or "same as X" |
| [`findings.html`](findings.html) | AC cards and finding cards | Always. Shows should-fix with an Ask:, notes, and runs folded away |
| [`approval.html`](approval.html) | Approval comment with a Copy button | Nothing blocks |

`chat-page.html` is a complete page. The other HTML files are fragments from Artifact pages: each starts with a comment on its scenario, then its own CSS on top of `page-base.html`, its markup and any script. They still show how a section is built, so in T3 borrow the structure and take the styling from `chat-page.html`. Links in them point at real PRs, runs and files at the reviewed head SHA, so treat their content as an illustration of that review, not as facts about yours.
