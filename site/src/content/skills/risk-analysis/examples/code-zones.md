# Code zones — online bookstore

Last review: 2026-11-03

State and automated coverage of each zone of the code. Used by the `risk-analysis` skill to adjust the risk of a ticket (fragile, legacy or new +1; coverage good and run in CI −1).

- **State**: only one value — `stable`, `fragile`, `legacy` or `new`. Put the context in **Why**.
- **Automated coverage**: `good`, `partial` or `none`, and whether the tests are run in CI. Good tests that are disabled count for nothing.
- **new**: write the date in **Why** ("new since YYYY-MM-DD"). After 3 months, reclassify the zone as stable or fragile.

| Zone | State | Automated coverage | Why |
| --- | --- | --- | --- |
| `checkout/` | stable | good, run in CI | no regression for a year |
| `reader/` | fragile | partial | frequent regressions on offline reading and page sync |
| `search/` | new | partial | new search engine, new since 2026-09-15 |
| `catalog/` | stable | good, run in CI | |
| `wishlist/` | stable | good, E2E suite disabled in CI since 2026-08 | |
| `settings/` | stable | good, run in CI | rarely changed |
| `legacy-payments/` | legacy | none | old gift card module, no owner |
| `editorial/` | stable | partial | |

Rules of upkeep:

- A zone is a folder, a module or a service: use the granularity your team talks about.
- Review the map at least every 3 months and update the date above.
- The skill never edits this file: it reports missing zones, expired "new" zones and contradictions with a ticket.
