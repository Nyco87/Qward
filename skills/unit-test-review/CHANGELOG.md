# Changelog of unit-test-review

## 1.0.0 — 2026-11-29

- First release in Qward, status `beta`. Workshop version 0.1.0 was never published; its content is below.


First draft (workshop): review grid with levels, evidence labels and classification rules, delta rules and equal-strength rewrites, cross-cutting error-case rule, simulated mutation, ISTQB techniques with triggers, acceptance-criteria sorting, ticket comparison, later runs with groups and bypasses. Stack references for TS/JS, Python, Java/Kotlin. Templates: PR comment, findings JSON schema, team config, GitHub Actions workflow and its deterministic script (bypasses, icon, check). Fixed technique names and comment wording per language (English, French).

Hardened CI after the cold review: the workflow runs the script, the skill, the config and `.claude/` of the base branch, never those of the PR; the script's files live outside the folder the model writes to and are checked by hash before the decision; a comment no longer cancels a review, and a bypass is applied only to the review of the current head (bypasses posted during a review are read again before deciding); `allow_self_bypass` reads `False`, `no` or any unknown value as false.

Stabler output after the cold review: new 🟠 `weak-oracle` rule; `expected-exception-removed` is INFERRED; one gap gets one finding, with an order between the gap rules; return values that changed code depends on are checked; a changed branch with an observable effect and no test is always a finding, and suggestions have a closed list; ❓ is only for the scope or intent of the PR; singular and plural count phrases in English and French.

CI as an example to adapt: the workflow and its script moved to `templates/ci/`, with a README (why, setup, what to add: ticket fetch, tooled mutation, other CI platforms). The script keeps the previous findings and reviewed commit on an invalid output, takes the run number from its own state, puts back findings the model left out, rejects duplicate ids, and writes the bypass block on bypass-only runs; a failed review still gets a comment and a check. Locally, the skill uses the session's ticket connector and runs an installed mutation tool after asking.

Smaller fixes: bypass lines read in any case and with `:`, unreadable lines reported; `fail_on` read in any case; invalid `max_findings` falls back to 10; deleting a bypass re-runs the decision; strict tool list and `id-token: write` in the CI example; config read only from `.github/`; whole PR reviewed again when the previous commit is gone; one error-guessing list; `case → expected result` everywhere; bookshop examples; new rule ids `environment-dependent` and `risk-recommended-test-missing`. Ticket found by its link too (description, commits, PR comments), recognized by `ticket.base_url` or a key in the URL, with a fixed priority when several are found.

Level of the never-check rules judged on the whole test: `constant-assertion`, `cannot-fail` and `swallowed-assertion` are 🔴 only when no other check of the test can fail on the behaviour its name states; otherwise the useless assertion joins the `weak-oracle` finding of the test. New output case C7 (Swift, generic grid).
