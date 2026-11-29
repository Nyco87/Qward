# Team examples

Last review: YYYY-MM-DD

Past tickets of the team, with the test process chosen and the reason. Used by the `risk-analysis` skill to calibrate its judgment: when a new ticket resembles an example, the skill cites it. Add a line each time a verdict was discussed in refinement. Replace the example lines with your own; keep internal names and links out of it.

| Process | Example | Why |
| --- | --- | --- |
| Study | Compare two image cache libraries, deliverable: a document | no code merged in the app |
| No test | Create a feature flag and the skeleton of the module | nothing reachable by a user, flag closed |
| No test | Apply the new mock-up to the cards of an editorial screen | styles only; Design-Check done by the designer |
| Dev test | Add a new tracking event on an existing button | new event feeding product decisions; the dev checks its trigger and properties in the debug console |
| No test | Rename a property of an existing tracking event | same trigger; build and nominal path checked by the dev in passing |
| Dev test | Fix a rounding error on a covered payment screen | localized fix, non-regression test added, zone covered in CI |
| QA test | Rewrite the offline download queue | fragile zone, core journey, interruptions to explore |
| QA test | First opening of a flag on the main feature (Critical) | first exposure in production of a critical feature (core journey, final impact Critical) |

Rules of upkeep:

- Keep the process labels identical to those of your ticket tool (see `risk-analysis.config.yml`).
- An example does not override the matrices: if the skill computes another verdict, it says so and you decide which one to fix.
- The skill never edits this file.
