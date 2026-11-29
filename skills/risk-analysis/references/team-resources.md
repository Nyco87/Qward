# Team resources

Read this when loading the team resources, or when writing the "To update in the resources" block.

Three Markdown files, versioned by the team and adapted to its context. **The skill works without them**: it then asks about the zone state and the coverage, and applies no criticality adjustment. Starting points are in `templates/`.

Where to look: repository root, then `.qa/`, then `docs/`; outside a repository, the files attached to the conversation. The config key `resources` can give other paths. Column names can be in the team's language; match them by meaning.

Each file carries a last review date on its first lines (`Last review: YYYY-MM-DD`). A file without that date is reported under "To update in the resources" ("add a review date").

## 1. Feature criticality — `features-criticality.md`

| Feature | Criticality |
| --- | --- |
| Checkout / payment | Critical |
| Profile / settings | Low |

- Criticality from Trivial to Critical, same scale as the levels.
- Use: impact adjustment (Trivial / Low −1, Medium 0, High / Critical +1).
- A feature absent from the list: no adjustment; report it with a proposed value.

## 2. Code zones — `code-zones.md`

| Zone | State | Automated coverage | Why |
| --- | --- | --- | --- |
| `billing/` | stable | good, run in CI | no regression for a year |
| `sync/` | new | partial | rewritten, "new" since 2026-09-20 |

- **State** holds only the value: `stable`, `fragile`, `legacy` or `new`. Context goes in **Why**, including the date a zone became "new".
- **Automated coverage**: `good`, `partial` or `none`, and whether it is run in CI. Good coverage that is disabled or not run counts as 0.
- **new** means less than X months old (default 3, config key `new_zone_months`). After that the team reclassifies the zone as stable or fragile. Until it does, the skill keeps applying +1 and reports the zone as expired.
- Use: risk adjustments (fragile, legacy or new +1; coverage good and run in CI −1).
- A zone absent from the map: ask the two questions; no answer → 0; report it.

## 3. Team examples — `team-examples.md`

| Process | Example | Why |
| --- | --- | --- |
| Dev test | Add a new tracking event on an existing button | new event: its trigger and properties must be right, the dev checks it in the debug console |

- Past tickets of the team, with the process chosen and the reason. The list grows over time and calibrates the skill.
- Use: when a ticket resembles an example, cite it in "Why". If the computed verdict differs from the example, keep the computed verdict and say so.

## The skill never edits these files

Report, at the end of the analysis, under "To update in the resources", only what concerns the lines used for this ticket, plus a whole file out of date. An expired "new" zone that this ticket does not touch is not reported here; the next ticket that touches it will.

| Situation | What to write |
| --- | --- |
| Resource not reviewed for longer than `resource_review_months` (default 3) | file, last review date, "to review" |
| "new" zone past its duration | zone, date read in "Why", "reclassify as stable or fragile" |
| Feature absent from the criticality list | feature, proposed criticality |
| Zone absent from the map | zone, proposed line if the user answered the questions |
| Contradiction between a resource and the ticket | for example a zone marked stable while the ticket fixes a regression in it: "to check" |

If the user asks to update a resource, give the exact line to change and let them do it. Nothing to report → leave the block out (in batch mode write "nothing").
