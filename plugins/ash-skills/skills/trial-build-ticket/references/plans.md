# Plan shapes

There are two shapes. Use the headings exactly as written here, in this order. Write each section as the current state, in plain sentences, with a source for every claim and a table wherever one reads more easily. The skeletons below fix the structure only: the `<…>` placeholders show what goes in each spot, so fill them from the ticket and never copy them as content.

| Section | Short plan (M) | Full plan (L) | What it holds |
| --- | --- | --- | --- |
| Outcome | ✅ | ✅ | What's true for the user once it ships, in 1–3 sentences. Never the implementation |
| Today | | ✅ | Current behaviour, with sources |
| What's already true | | ✅ | A `Fact \| Source` table of what the plan relies on. Each row is checked, and environment facts are dated |
| Build phases | | ✅ | A `Phase \| Contains \| Covers` table. Order: foundation first, then the core change, then entry points, then integration tests and linked tickets |
| Commits | ✅ | ✅ | One `###` heading per commit, in the repo's commit format. Under each, the files, then bullets on what changes and why |
| Tests | ✅ | ✅ | A `Spec \| Cases` table, one row per spec file |
| Checking it by hand | ✅ | ✅ | A numbered list: where to go, what to do, what you should see. For anything a shared refactor touches, compare `main` and the branch |
| For your review | | ✅ | Numbered open questions, each with a recommendation and its source. Write "None" if there are none |

## Diagrams

Both shapes use Mermaid code blocks, placed under the text they explain: the Outcome, Today or a commit. Don't add a heading for one.

- **Draw one when** the reader would otherwise have to hold the flow in their head: a rule with more than two outcomes, data that passes through several places, calls between the user, the frontend and an API, or a status that changes over time.
- **Skip it** for a straight line of steps, a single condition, or anything a table already shows. A plan with nothing like this has no diagram.
- **Pick the type by the question:** `flowchart` for rules and data paths, `sequenceDiagram` for calls in order, `stateDiagram-v2` for statuses.
- **Keep it small:** about ten nodes, labelled in the user's terms, with an endpoint or status where it matters. Split a bigger one, one diagram per question.
- **Don't repeat it in prose.** Cut the sentences the diagram replaces, and keep sources in the text.
- **Render it before the Implement gate** (`npx -y @mermaid-js/mermaid-cli@12.2.0 -i <file>.mmd -o <file>.png`) and look at the result. Keep the version pinned, so a new release never runs unreviewed. A syntax error shows up as an error box in the plan.

This is for plans in `.ai/` only. Vault notes use SVGs from `svg-diagram`.

## What to leave out

Neither shape includes assumptions (link them by their vault id), history, a changelog, file lists for their own sake, or anything the ticket already says.

## Short plan (M)

```markdown
# Plan: <what changes, in user terms> (<KEY>)

## Outcome

<Who can now do what, and where. One to three sentences.>

## Commits

### 1. `<type>(<scope>): <KEY> <summary>`

`<file>`, `<file>`

- <What changes, and why it's done this way. Name the existing code it reuses, with a source.>
- <The loading, empty and error states, when the change shows data.>
- <New copy: the key, plus a note on wording or plurals where relevant.>

## Tests

| Spec | Cases |
| --- | --- |
| `<spec file>` | <the main case; the edge cases; the error case> |

## Checking it by hand

1. <Environment and starting point>: <action>. <What you should see.>
2. <An edge case>: <action>. <What you should see.>
```

## Full plan (L)

```markdown
# Plan: <what changes, in user terms> (<KEY>[ + <linked KEY>])

## Outcome

<Who can now do what, from which entry points, and what they see when it fails.>

## Today

<How it behaves now at each entry point, and where it falls short. Each claim has a source.>

<A Mermaid diagram, when the flow branches. See Diagrams above.>

## What's already true

| Fact | Source |
| --- | --- |
| <A behaviour the plan relies on> | <file:line> |
| <An environment or flag state> | <tool or environment, date> |

## Build phases

| Phase | Contains | Covers |
| --- | --- | --- |
| 1. Foundation | <What later phases build on: mocks, types, shared helpers, copy> | <commit numbers> |
| 2. <Core change> | <The behaviour at the centre of the ticket> | <commit numbers> |
| 3. <Entry points> | <Each place the user reaches it> | <commit numbers> |
| 4. <Integration / linked ticket> | <End-to-end tests; the linked ticket's slice> | <commit numbers> |

## Commits

### 1. `<type>(<scope>): <KEY> <summary>`

`<file>`, `<file>`

- <What changes and why. Note any behaviour change to existing code.>

### 2. `<type>(<scope>): <KEY> <summary>`

…

## Tests

| Spec | Cases |
| --- | --- |
| `<spec file>` | <the cases for this file> |

## Checking it by hand

1. <Environment, flags or mocks, starting point>: <action>. <What you should see.>
2. <Each entry point, and each flag state that changes the path>: <action>. <What you should see.>
3. <Shared code the change touches>: <the same action on `main` and on the branch>. <What should be the same on both.>

## For your review

1. **<The question>.** <Recommendation, with its source.>
```
