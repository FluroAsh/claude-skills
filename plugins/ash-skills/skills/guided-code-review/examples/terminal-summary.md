# Terminal summary examples

The terminal summary is a pointer to the review page, not a copy of it. It answers "can I approve, what do I need to ask, and where's the detail", in this order: the at-a-glance table, one line on what the PR does, how to see it (for an app change), the 🔴 and 🟠 findings with their asks, the approval comment, the page link, and what wasn't checked. Notes and nits appear only as a count.

Two examples follow. They're a guide to length and tone, not text to reuse.

---

## A pipeline fix with findings in the PR description (#4137)

# 🧭 PR #4137: approve with changes

| | |
|---|---|
| **Verdict** | 🟠 Approve with changes (PR description only; the code is fine) |
| **Findings** | 🔴 0 · 🟠 1 · 🟡 1 · 🔵 3 |
| **PR** | [#4137](https://github.com/megaport/web-monorepo/pull/4137) by `oli-megaport` · 4 files +187/−41 · [ENG-39784](https://megaportcloud.atlassian.net/browse/ENG-39784) |
| **CI** | ✅ 38 passing · ❌ 0 · ⏳ 1 (policy-bot) |
| **Live when** | Closing a cycle: on merge. Merge runs: after an `i18n-tools` release and the step 2 version bump |

**In one line:** The translation bot's Slack card now keeps its text to 3,000 characters and retries once at 1,500, so Portal merge runs stop going red on `msg_too_long` ([seven runs](https://github.com/megaport/web-monorepo/actions/workflows/i18n-translate-portal.yml?query=is%3Afailure+event%3Apush) since 2.8.0).

**To raise**

| | Where | Ask |
|---|---|---|
| 🟠 | PR description, step table | Step 2 says 2.8.1, but `tools/i18n` is at 2.10.0 on main. Correct the version, and note that step 2 also brings in 2.9.0 and 2.10.0 |

Plus 1 nit and 3 notes on the page.

**Approval comment**

> Nice fix. Threading a budget through `fitText` rather than adding a second renderer kept the retry to a few lines, and the second-refusal spec pins down that nothing gets saved on a double failure. LGTM 👍

📄 **Full review:** https://claude.ai/artifact/TYkz1conJjgQhmecGZTkdC (background on the plan card, the failing runs, the retry flow, and every finding)

_Not checked: tests not run locally, CI logs opened only for the failing translate runs, Slack docs not opened._

---

## A small UI fix with a process finding (#4138)

# 🧭 PR #4138: approve, ask about the QA label

| | |
|---|---|
| **Verdict** | 🟠 Approve with changes (to the ticket's QA label, not the code) |
| **Findings** | 🔴 0 · 🟠 1 · 🟡 0 · 🔵 2 |
| **PR** | [#4138](https://github.com/megaport/web-monorepo/pull/4138) by `mateo2708` · 1 file +38/−36 · [ENG-39816](https://megaportcloud.atlassian.net/browse/ENG-39816) |
| **CI** | ✅ 35 passing · ❌ 0 · ⏳ 0 |
| **Live when** | The next Portal release after merge · preview: [portal-qa3/?pr=4138](https://portal-qa3.megaport.com/?pr=4138) |

**In one line:** Puts back the 8px gap between the Diversity Zone label and its "All" button, which [#3935](https://github.com/megaport/web-monorepo/pull/3935) dropped. It shows on Move connections and five create pages.

**How to see it**

| | |
|---|---|
| **Route** | [`/create-connection`](https://portal-qa3.megaport.com/create-connection?pr=4138) (and Move connections from a VXC's menu) |
| **Steps** | Pick a Port, open the B-End location step; the gap is between "Diversity Zone" and "All" |
| **As** | `qa3`, any company with a Port · a role that can order (Company Admin or Technical Admin) |

**To raise**

| | Where | Ask |
|---|---|---|
| 🟠 | [ENG-39816](https://megaportcloud.atlassian.net/browse/ENG-39816) labels | `dev-verified` skips QA, but this change is customer-visible in six flows. Swap it to `no-additional-qa`, or say who agreed to it |

Plus 2 notes on the page.

**Approval comment**

> Nice catch tracing it back to #3935. Swapping the flex `div` for `MpHStack` fixes the gap and follows the design-system rule in one go, and matching `LocationModeSelect`'s shape keeps the two selectors consistent. LGTM 👍

📄 **Full review:** https://claude.ai/artifact/FmXLodRN4vTRVJ9TTB3Rts (before/after, the PR's screenshot, routes to check, claims checked)

_Not checked: preview and Chromatic not opened, tests not run locally, Create Interconnect Port not confirmed._
