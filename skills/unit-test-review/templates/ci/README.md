# Unit test review in CI: an example to adapt

The skill works on its own, locally: a developer asks for a review of their PR or diff and gets the comment. This folder shows one way to run it on every PR in GitHub Actions. It is an example, not part of the skill: every team has its own CI, secrets, branch rules and tools, so copy it and adapt it.

Owner: the Quality team, with the developer team.

## Why run it in CI

- **Every PR is reviewed**, not only those whose author thinks of asking.
- **Optional blocking** (`fail_on`) and a **bypass circuit** (`bypass-utr` comments) that leaves a trace in the PR.
- **The model never decides blocking nor the validity of a bypass.** `utr_gate.py`, a deterministic script, does both:
  - `prepare`, before the skill: finds the previous review, judges the `bypass-utr` comments (author, reason, `bypass.allowed`) and writes `bypasses.json` and `state.json`;
  - the skill reviews the tests and writes `utr-comment.md` and `utr-findings.json` (`../findings.schema.json`);
  - `finalize`, after the skill: decides the icon (✅ ⚠️ ⛔) and the check (success, neutral, failure) from the JSON and `fail_on`, then the workflow posts the comment, the line comments and the check.

Locally, none of this applies: the skill applies the bypass rules itself and never shows ⛔.

## Files

| File | Role |
| --- | --- |
| `unit-test-review.yml` | GitHub Actions workflow. Copy to `.github/workflows/` |
| `utr_gate.py` | the deterministic script (Python 3.9+, standard library only) |

## How to set it up (GitHub Actions)

1. **Put the skill in the repository** at `.claude/skills/unit-test-review/` (from the release zip of the pack), or change `SKILL_DIR` in the workflow. **Merge it into the base branch first**: the workflow only runs the skill, the script and the config of the base branch, never those of the PR.
2. **Add the secret** `ANTHROPIC_API_KEY`.
3. **Optional config**: `.github/unit-test-review.config.yml`, from `../unit-test-review.config.yml`. With no file, every key takes its default (advisory, nothing blocks).
4. **Optional secret** `UTR_ORG_TOKEN` (read:org), when `bypass.allowed` lists teams (`my-org/qa`). Without it, team members cannot be checked and their bypasses are ignored, with the reason.
5. **Protect the review with CODEOWNERS** on `.github/` and `.claude/`, reviewed by the Quality team, and make the check required if you block. On `pull_request`, GitHub runs the workflow file of the PR itself: only a required review of these folders stops a PR from changing the workflow that judges it.
6. **Permissions** used by the workflow: `contents: read`, `pull-requests: write`, `issues: write`, `checks: write`, and `id-token: write`, which the action's documentation asks for its token exchange. Nothing else.

## What the example protects against

- **A PR cannot judge itself**: the script, the skill, the config and the whole `.claude/` folder (settings, hooks) come from the base branch.
- **The model cannot rewrite the script's inputs**: they live in `$RUNNER_TEMP`, outside the folder the model writes to, and are checked by hash before the decision. The model only gets copies.
- **No token for the model to read**: checkout with `persist-credentials: false`.
- **The model only has the tools it needs** (Skill, Read, Glob, Grep, Write), as a strict list: `--permission-mode default`, because the action's default mode can allow other tool calls.
- **A comment never cancels a review**, and a bypass applies only to the review of the current head. A review in progress reads the bypasses again before deciding.
- **A failed or invalid review is never a success**: the check is neutral (or failure when the team blocks), and the previous findings and reviewed commit are kept.

## What you would have to add

The example does not do these. Locally, the skill uses what the developer already has.

| Need | Locally | In CI, to add yourself |
| --- | --- | --- |
| Read the linked ticket (Jira, GitHub issue) | the connector the developer already uses (Atlassian MCP, for example), or a token | a step before the review that fetches the ticket into `.utr/ticket.md`, with its own secret; then name the file in the prompt. Without it, the comment says the ticket was not read and the findings that depend on it stay INFERRED |
| Tooled mutation (`mutation.tool`: Stryker, mutmut, PIT) | the tool installed in the project; the skill runs it on the changed lines only, after asking | a step that installs the project and runs the tool on the changed lines, writing its report into `.utr/`; then name the report in the prompt |
| Another CI (GitLab CI, Jenkins, Azure DevOps…) | — | the same three stages: `prepare`, the skill in non-interactive mode, `finalize`; then post the comment and the status with your platform's API. `utr_gate.py` only reads and writes files, except the GitHub team lookup of `bypass.allowed` |
| PRs from forks | — | not reviewed by the example (no secret, read-only token). Running them needs a design of your own: never run the PR's code with secrets |

## Known limits

- The workflow has not been run in this pack's own CI: the script is tested (`utr_gate.py`), the workflow conditions are not.
- `anthropics/claude-code-action@v1`: `id-token: write` and `--permission-mode default` follow its documentation (read on 29/11/2026, not run). Check it again when you set up the workflow: inputs and defaults change between versions.
