# Testing notes

What the agent needs to know to test in my environments: which site, which account, how to drive the browser, what test data exists. Skills read this before any browser check, screenshot, or API call, and add to it as they learn. Browser, Screenshots and Evidence come with defaults that suit most setups: edit them if yours differs. The other sections are specific to me, so they start empty and get filled as the skills work or when I'm asked. Date each line you add (YYYY-MM-DD) and delete lines that go stale.

## Environment

<!-- The site to test against by default, how to run the app locally against it, ports that sign-in accepts, how to load a PR's build. -->

## Role

<!-- The account or company to act as, the role needed for writes, and how to switch to it. -->

## Browser

- Drive my already-open, signed-in Chrome, so the agent uses tabs and sessions I already have. A browser the tool starts itself (headless, or with its own profile) has no session.
- Never use an incognito tab: sign-in doesn't carry over.
- List the open pages first and reuse a tab I point you at. Open new tabs for your own work and close them when done.
- On a login page, stop and tell me which tab and environment to sign in to. Never drive an SSO or MFA login yourself.
- If the CLI shows only `about:blank`, it started its own browser: run `chrome-devtools start --autoConnect` to attach to mine.

## Screenshots

- Use the Chrome DevTools CLI (the `chrome-devtools-cli` skill) for screenshots and browser checks. Fall back to the Chrome DevTools MCP only when the CLI isn't working.
- When a screenshot needs authentication (signing in, an environment, an account, a role), stop and say exactly what's needed and in which tab, then wait. Never skip it or write "N/A".
- Crop out personal browser chrome (bookmarks, profile, other tabs) unless the tab title or URL is part of what's shown.
- Save to the session's scratchpad, and note the build, account and date each one came from.

## Test data

<!-- Records that exist for testing, what resets and when, how to rebuild what a reset removes, and what writes are allowed without asking. -->

## API testing

<!-- Hosts that work for each environment (token endpoint and API base), hosts that don't, how to get credentials for each account, and how long tokens last. -->

## Evidence

- Say what you actually saw (a screenshot, snapshot or response), not what the code implies.
- Say which build, account and flags the result came from.
