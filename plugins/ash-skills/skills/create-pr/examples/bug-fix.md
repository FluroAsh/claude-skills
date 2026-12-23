### [BOOK-412](https://example.atlassian.net/browse/BOOK-412)

The cancellation banner on the booking summary said "Fees may apply" even when the booking was free to cancel. It now shows only when a cancellation fee applies, matching the confirmation email.

- **The banner reads the booking's fee, not the room type's default.** That's the whole change, in the summary page's banner component.

<details>
<summary>Acceptance criteria</summary>

From [BOOK-412](https://example.atlassian.net/browse/BOOK-412).

#### AC1: Banner Shows Only When a Fee Applies

- **Given** a booking that is free to cancel
- **When** the guest opens the booking summary
- **Then** no cancellation banner shows.

</details>

<!--
Why this shape: a fix this small needs a sentence of problem and a sentence of result. No Worth a close look, no tables, no Decisions. The ticket's ACs still go in, collapsed and as the ticket words them. Testing goes in the template's testing section in one line. It still gets screenshots, in the template's screenshots section: the summary page before (banner on a free booking) and after (no banner), each with a one-line caption. They're the evidence the fix works.
-->
