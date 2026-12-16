# Testing notes

What the agent needs to know to test in my environments: which site, which account, how to drive the browser, what test data exists. Skills read this before any browser check, screenshot, or API call, and add to it as they learn. Procedures (how to run a call, plan a write, take a screenshot) live in the skills; this file holds only facts about my setup. Date each line you add (YYYY-MM-DD) and delete lines that go stale.

## Environment

<!-- The site to test against by default, how to run the app locally against it, ports that sign-in accepts, how to load a PR's build. -->

## Role

<!-- The account or company to act as, the role needed for writes, and how to switch to it. -->

## Browser

<!-- Which browser and profile is signed in, how the agent attaches to it, and what to do on a login page. -->

## Screenshots

<!-- How to capture and crop, what to leave out (personal browser chrome), where to save them. -->

## Test data

<!-- Records that exist for testing, what resets and when, how to rebuild what a reset removes, and what writes are allowed without asking. -->

## API testing

<!-- Hosts that work for each environment (token endpoint and API base), hosts that don't, how to get credentials for each account, and how long tokens last. -->

## Evidence

<!-- Anything a result must state beyond the defaults (build, company, flags), e.g. where run notes go. -->
