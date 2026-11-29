# Sorting acceptance criteria: unit level or not

Read when the ticket has a description or acceptance criteria. Sort each criterion **before** comparing it with the tests.

## Testable at unit level (look for a matching test)

- calculation or business rule (amount, discount, eligibility, rounding);
- input validation (format, required, range);
- state transition of a business object;
- data transformation or formatting (sort, filter, mapping);
- error handling of a component (message, code, exception), business refusals included.

## Not at unit level (listed apart, "not checked by this review")

- user journey across screens, visual rendering, accessibility;
- exchange between services or with an external system;
- real persistence, data migration;
- rights and roles enforced by another layer;
- performance, load, response time;
- behaviour specific to a platform or device.

## Mixed criterion

Split it. "A premium reader sees a 20 % discount on the cart summary": the rule (20 % for premium) is expected at unit level; the display belongs to another level.

## Doubtful criterion

A criterion you cannot sort with certainty (concurrency, for example) is treated as unit level, but it **only produces a suggestion**. A sorting mistake never produces a finding.

## What it produces

- Unit criterion with a matching test: nothing to report (name the test only if asked).
- Unit criterion with no matching test: a **suggestion**, never a finding, unless it is one of the unit tests recommended by a `risk-analysis` report (then 🟠, `references/ticket-comparison.md`, rule b).
- Criteria outside unit level: one folded line in the comment, "Ticket criteria outside unit level, not checked by this review: …".

## Example (the online bookshop)

Ticket `BOOK-214`, bug: "Expired gift cards are still accepted at checkout."

1. An expired gift card is refused. → unit (business refusal): look for a test.
2. A card that expires today is still accepted. → unit (boundary): look for a test.
3. The error message appears under the gift card field. → not unit (rendering).
4. The refusal is logged in the payment service. → not unit (another service).
5. Two orders using the same card at the same moment spend it once. → doubtful (concurrency): suggestion only.
