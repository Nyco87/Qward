---
activity: refinement-risks
type: skill
version: 1.0.0
audience: QA, PO, Dev
platforms: [Any app, Any ticket tool]
tagline: The risk level of each ticket and how deeply to test it, right from refinement
templates:
  - file: features-criticality.md
    summary: how critical each feature is
    who: Written by the PO, with the Quality team, reviewed every three months
  - file: code-zones.md
    summary: state and coverage of each code zone
    who: Written by the developer team, with the Quality team, reviewed every three months
  - file: team-examples.md
    summary: past tickets and the verdict chosen
    who: Completed by the Quality team, after each refinement where a verdict was discussed
  - file: risk-analysis.config.yml
    summary: the configuration, optional
    who: Written by the Quality team, only to change the labels or the matrices, or to always show who tests
---

## The problem

How deeply to test a ticket is decided on gut feeling, or not at all. QA covers everything for lack of a way to sort, or risky areas are covered by nobody. When a risk × impact grid exists, it is applied by hand, unevenly from one person to the next, and nobody can say why one ticket got deep testing and another did not.

## When to use it

### Triggers on

- "Analyze the risk of this story"
- "Rate the risk and the impact of this change"
- "What should we focus on when testing this story?"
- "This small fix on the payment screen, can we skip testing it?"
- "We're opening the reading sync flag to 5 %, what should we test?"
- "Who should test this ticket?" or "We're in refinement: for these three tickets, dev or QA?"
- "This ticket was set to No test and I disagree: the cache is shared with the reader"

### Not for

- Writing the test cases, or the tests it recommends
- Raising the ambiguities of a requirement with the PO: the skill only says what is missing to judge the risk
- Ordering the tickets of a sprint when test time is short, or choosing which regression tests to rerun
- Bug severity, release go / no-go or project risk

## What it does

- **It gives a justified risk level**: from two questions, how likely it is to break and how bad it is if it breaks, it reads the overall level (Trivial to Critical) in a matrix, cites the two or three decisive factors and says what would flip the verdict. The calculation detail is shown on request.
- **It says how deeply to test and where to look**: the intensity follows the level, adapted to the ticket, with one to three exploratory charters drawn from the risk factors and up to three recommendations (targeted unit tests, progressive rollout, monitoring), with no made-up effort percentage or case count.
- **It refuses to guess**: it deduces what it can from the ticket and asks all its questions at once. With one or two gaps the opinion is provisional; beyond that, or on a ticket reduced to a title, it gives no opinion and says what to add.
- **It builds on your resources**: feature criticality, the code-zone map and your examples adjust the verdict when they exist. It never edits them, but reports lines that are out of date, missing or contradicted by the ticket.
- **It says who tests, when you ask**: Study, No test, Dev test or QA test, with the labels of your ticket tool. One line of config shows it in every report.

## Example

A QA prepares the refinement of an online bookstore and pastes a ticket: sort the wishlist by date added or by title, client-side sorting, order kept on reopening. The zone map says that `wishlist/` is stable and well covered, but its E2E suite is disabled in CI; the feature is of medium criticality.

> ### 🟡 Risk Medium
>
> **Why**: client-side sorting logic and persistence of the order, on a feature of medium criticality. The zone is stable, but its E2E suite is disabled in CI.
>
> **What to test**: nominal path, edge and error cases; bounded regression on the wishlist screen; performance on a very long wishlist, since sorting is done on the client.
>
> **Where to look**
> 1. Explore sorting by title with accents and capital letters, to check that the order is consistent.
> 2. Explore sorting by date with several books added at the same moment, to check that the order stays stable.
>
> **Recommendations**: re-enable the wishlist E2E suite in CI (*factor: coverage not run*); write unit tests on the sort function (*factor: sorting logic changed*).

If the QA then asks "who should test it?", the title becomes `🟡 Risk Medium — Dev test`: the developer tests, and QA adds no value on this ticket.
