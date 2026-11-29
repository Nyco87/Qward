# Changelog — risk-analysis

## 1.0.0 — 2026-11-28

- First release in Qward, status `beta`. Workshop version 0.1.0 was never published; its content is below.
- First version: ticket-level risk-based testing. Entry gate (title-only ticket, incomplete minimum), six reference questions, base levels and adjustments (feature criticality, zone state, coverage run in CI, closed flag), two risk × impact matrices for the process and the overall level, outcomes (verdict, provisional opinion, no opinion), feature-flag rules, depth by level, single-ticket and batch reports, optional team resources (feature criticality, code zones, team examples) and config.
- Test process on request: config key `test_process` (`off` by default) shows who tests (Study, No test, Dev test, QA test) only when the user asks for it; `on` shows it in every report. Examples of other labels in the config template.
- Second cold review: cross-cutting changes give a provisional opinion; wrong tracking data gets no feature-criticality adjustment; flag examples follow the final impact; several features → the most critical one; impact landmarks in the level table (a visible filter, option or field failing → Medium; new logic inside a core journey → High).
