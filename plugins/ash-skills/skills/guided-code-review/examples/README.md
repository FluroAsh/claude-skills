# Examples

Worked sections from two real reviews, kept as references for shape, density and tone. They're guides, not templates: borrow how a section is built and how much it says, then write the picture, headings and words for the PR in front of you. Copying one wholesale gives the wrong picture for a different PR.

The two reviews:

| PR | Scenario | What made it hard to review |
|---|---|---|
| [#4137](https://github.com/megaport/web-monorepo/pull/4137) | A CI pipeline fix: the Slack plan card's text limit, in `tools/i18n` | An unfamiliar area (a bot, a released package, Slack's API), and proof that lives in failing runs |
| [#4138](https://github.com/megaport/web-monorepo/pull/4138) | A one-file Portal UI fix: a missing gap in a shared selector | Small, but shown on six pages, with a screenshot and claims to check |

## Files

| File | Section | Use it when |
|---|---|---|
| [`terminal-summary.md`](terminal-summary.md) | The terminal output | Always. Both scenarios, to show how short it stays |
| [`page-base.html`](page-base.html) | Tokens, hero, tally, section pattern | Always, as the starting point for the page |
| [`header-pipeline.html`](header-pipeline.html) | Header with a runs timeline | The proof is failing runs or an incident over time |
| [`header-ui.html`](header-ui.html) | Header with a before/after drawing | A visible UI change |
| [`background-domain.html`](background-domain.html) | Background with a mock, terms and folded dependencies | The area is one a frontend dev rarely touches |
| [`where-to-see-it.html`](where-to-see-it.html) | Routes, PR screenshot, preview, path to production | An app change |
| [`live-lanes.html`](live-lanes.html) | Lanes from merge to live | Code that ships by more than one path, or from a pinned package |
| [`change-chart-flow-diff.html`](change-chart-flow-diff.html) | A chart, a flow and a short diff | Limits or sizes changed, or new control flow |
| [`claims-checked.html`](claims-checked.html) | A condensed diff and the claims checked | The PR description states causes, sizes or "same as X" |
| [`findings.html`](findings.html) | AC cards and finding cards | Always. Shows should-fix with an Ask:, notes, and runs folded away |
| [`approval.html`](approval.html) | Approval comment with a Copy button | Nothing blocks |

The HTML files are fragments: each starts with a comment on its scenario, then its own CSS on top of `page-base.html`, its markup and any script. Links in them point at real PRs, runs and files at the reviewed head SHA, so treat their content as an illustration of that review, not as facts about yours.
