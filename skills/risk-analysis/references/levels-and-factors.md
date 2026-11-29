# Levels and factors

Read this when a base level is hard to place, or when the user asks how a level was chosen.

## Definitions

- **Risk** — *How likely is it to break?* Probability that the change introduces a defect or a regression.
- **Impact** — *If it breaks, how bad is it?* Severity of the consequences for the users and for the company if the change causes a defect in production.

## The 6 reference questions

They are used twice: to place the base levels, and to count what is unknown (see the "no opinion" threshold in `SKILL.md`).

| Axis | Question |
| --- | --- |
| Risk 1 | Does the change touch more than one component, or fragile or legacy code? |
| Risk 2 | Does it depend on something external (another team, a third party, an SDK)? |
| Risk 3 | Is the zone poorly covered by automated tests? |
| Impact 1 | Is a core journey touched? |
| Impact 2 | Is a large share of the users concerned? |
| Impact 3 | Would a bug be hard to fix quickly? |

The zone state (part of Risk 1) and the coverage (Risk 3) are answered by the code-zone map when the team has one. They feed the **adjustments**, not the base level.

## Factors

| Risk factors | Impact factors |
| --- | --- |
| code zone | business |
| size of the change | reversibility |
| clarity of the requirements | criticality of the journey |
| dependencies | brand image |
| automated coverage | legal |
| complexity | users concerned |

Name the 2 or 3 decisive factors in the "Why" line of the report. Every charter and every recommendation is tied to one of them.

## Level definitions

The same five levels for both axes. The base risk describes **the change itself**.

| Level | Risk (base) | Impact |
| --- | --- | --- |
| Trivial | isolated change, no logic, no dependency (styles, wording, a constant) | cosmetic, unnoticed by most users, no functional effect |
| Low | small logic change in a single component | secondary function degraded, easy workaround, few users |
| Medium | several components, or business logic changed; server configuration or feature-flag rules (widening: see the flag rules) | visible function degraded for a segment, without blocking a core journey; tracking or analytics data wrong |
| High | refactoring; scope shared with another team (it delivers part of the change: an API, a component, a configuration, as the ticket says) or a new or changed third-party contract; code that differs per platform (one shared code base shipped on several platforms is not enough); concurrency, cache or offline-sync logic itself changed (an ordinary network call is not enough) | important journey blocked for a segment, or visible degradation for a large share of users; accessibility regression on a core journey |
| Critical | architecture change, data migration, major SDK or framework upgrade, technology new to the team | core journey broken for everyone, revenue loss, legal issue or data loss; no immediate fix possible |

Study has no level: risk and impact are 0 because no code reaches the app.

## Placing a level: common hesitations

- **Legacy or fragile code.** Do not raise the base risk for it. A refactoring of a legacy module is High (refactoring) + 1 (legacy zone), never + 2.
- **Good tests.** Do not lower the base risk for them. They count as −1 only through the coverage adjustment, and only if they run in CI.
- **"Small" in the title.** Ignore the qualifier. A one-line change in a rounding function is still a business logic change (Medium).
- **Impact of a change behind a closed flag.** Rate it as if the flag were open; the flag bonus is an adjustment.
- **Impact and feature criticality.** The base impact is what breaks if *this change* fails. The criticality of the feature is an adjustment. A secondary piece of information on a critical feature is Low + 1, not Critical.
- **Opening a flag.** A first opening is a flag-rule change (base risk at least Medium, or the base risk of the exposed code if higher) that exposes the code for the first time, so zone adjustments apply. Its impact is rated as if the flag were fully open, whatever the first percentage. A later widening with no incident and no code change is Trivial.
- **Base impact and rollout.** Rate the base impact on all the users the feature targets, never on the current rollout percentage.
- **Dependency.** A third-party dependency is a service, API or SDK the team does not control. Opening a link or handing over to the operating system's share sheet is not one. Count a dependency only when the ticket names it or the change cannot work without it; a possible SDK the ticket does not mention goes under "What would flip it".
- **Business logic.** The rules that make the product's core activity (for an online bookstore: the catalog, the cart, prices, orders, the reader of purchased books and articles; elsewhere: bookings, accounts), plus money and rights. Input validation and display formatting are secondary logic: Low, not Medium.
- **New logic inside a core journey.** Rate its impact on the journey the code runs in, not on the option that turns it on: a bug in a new reading-position sync can stop a book from opening, not only reopen it on the wrong page. Position sync in the reader → impact High (reading), even if reading still works when the option is off.
- **Size.** One field on one screen, with its validation and a call to an existing endpoint, is one component (Low), not three.

Typical base levels:

| Change | Base level |
| --- | --- |
| Calculation, rounding, conversion or business rule changed, even one line | risk Medium |
| Input validation (length, format) or display formatting on one screen | risk Low |
| New tracking event: when it fires and which properties it sends | risk Low (impact of wrong tracking data: Medium, no feature-criticality adjustment) → Dev test |
| Renaming a property of an existing event, same trigger | risk Trivial (impact Medium, no feature-criticality adjustment) → No test |
| Amount or price wrong in a payment journey, even for a segment | impact High (legal, trust) |
| Filter or option failing on a visible feature, with a workaround | impact Medium |
| User-editable field or setting failing on a visible screen (cannot save, wrong error, data not kept) | impact Medium |
| New logic running inside a core journey (reader, checkout, sign-in) | impact High (the journey can break) |
| Secondary information displayed wrong (size, counter, label other than an amount) | impact Low |
| Entry added to a list of targets (share, export) through the operating system | risk Low |
| Same entry through a third-party SDK | risk High |

- **Which feature, which zone.** Use the feature and the zone the ticket names or plainly describes (the Settings screen → the settings zone; the last page read → the reader). Do not ask about them. A screen that shows another zone's data with **new logic on it** (a total, a count or a filter that does not exist yet) touches both zones: the least favorable one gives the adjustments. Showing a value that already exists touches only the screen's zone. Never attach a ticket to a feature it does not name: a table migration that does not say who reads the table leaves the impact unknown (no opinion). A cross-cutting change (library upgrade, image cache, shared utility, network layer) is different: its consumers are the whole app, so rate the impact on the widest plausible one (for a network library, the core journey), mark the opinion provisional and ask which features really use it.

## Adjustments in detail

Applied to the base levels, listed one by one in the calculation detail, cumulated, clamped between Trivial and Critical.

| Source | Criterion | Axis | Adjustment |
| --- | --- | --- | --- |
| Feature criticality | Trivial / Low | impact | −1 |
| | Medium | impact | 0 |
| | High / Critical | impact | +1 |
| Zone state | fragile, legacy or new | risk | +1 |
| | stable | risk | 0 |
| Automated coverage | good and run in CI | risk | −1 |
| | partial, none, or good but not run | risk | 0 |
| Closed feature flag | closed in production, no code outside the flag | impact | −1 |

The amplitude is ±1 by default and can be changed in the config. Adjustments cumulate: a critical feature (+1) behind a closed flag (−1) gives 0, and both lines stay visible in the calculation detail. An adjustment that would go past Trivial or Critical is clamped; say "(clamped)".

When a change touches several zones, use the least favorable zone for each adjustment and name it.

## Evidence labels

Every rating carries its source:

| Label | Meaning |
| --- | --- |
| INFERRED | deduced from the ticket text |
| DECLARED | stated by the user in the conversation, including arguments given to challenge a verdict |
| resource name | read in a team resource, cited by file and line content (for example "code-zones: `billing/` stable") |

If you also read the code or a diff, say so and cite the file. Never present an INFERRED rating as a fact.
