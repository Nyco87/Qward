# Team examples — online bookstore

Last review: 2026-11-03

Past tickets of the team, with the test process chosen and the reason. Used by the `risk-analysis` skill to calibrate its judgment: when a new ticket resembles an example, the skill cites it. Add a line each time a verdict was discussed in refinement.

| Process | Example | Why |
| --- | --- | --- |
| Study | Compare two EPUB rendering libraries, deliverable: a document | no code merged in the app |
| No test | Create the `reading_sync` flag and the empty module behind it | nothing reachable by a user, flag closed |
| No test | Apply the new mock-up to the "New releases" cards | styles only; Design-Check done by the designer |
| No test | Rename the `origin` property of the `book_opened` event | same trigger; build and nominal path checked by the dev in passing |
| Dev test | Add a `wishlist_shared` tracking event on the share button | new event feeding product decisions; the dev checks it in the debug console |
| Dev test | Fix the rounding of the VAT on the cart summary | localized fix, non-regression test added, `checkout/` covered in CI |
| QA test | Rewrite the offline download of books in the reader | fragile zone, reader (Critical), offline cases to explore |
| QA test | First opening of `reading_sync` to 5 % of readers | new logic inside the reader (Critical), fragile `reader/` zone |

Rules of upkeep:

- Keep the process labels identical to those of your ticket tool (see `risk-analysis.config.yml`).
- An example does not override the matrices: if the skill computes another verdict, it says so and you decide which one to fix.
- The skill never edits this file.
