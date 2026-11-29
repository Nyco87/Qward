# PR comment format

One comment per PR, updated at each run. Write it in the language of `language` (default English); the title, the `UTR-xx` ids and `bypass-utr` stay in English. Sections without content are left out. Placeholders are in `<angle brackets>`.

## Run #1

```markdown
## Unit Test Review - run #1 <✅ | ⚠️>

<one line when needed: scope note, ticket that could not be read, other language, UI tests not reviewed>

### New findings
🔴 **UTR-01 · STATIC** · `<test name>` (<file>:<line>) · <what is wrong>, <why the test no longer protects anything>.
🟠 **UTR-02 · INFERRED** · <location> · <hedged statement or question>.
❓ **UTR-03 · INFERRED** · <question to the author>

<details><summary><n> 🟡 / 🟢 findings</summary>

🟡 **UTR-04 · STATIC** · <…>
</details>

<when the cap hides findings: "<k> more findings in the JSON report.">

### Suggestions
- **<Technique>**: <case in plain words> → <expected result>.
- **<Technique>**: <…>

<details><summary>Ticket criteria outside unit level</summary>
<criteria, not checked by this review>
</details>

To bypass: `bypass-utr` then one line `- <id> / <reason>` per finding
```

## Run #2 and after

```markdown
## Unit Test Review - run #<n> <✅ | ⚠️>

### Previous findings
| Id | Finding | Status |
|---|---|---|
| UTR-01 | <short label> | ✅ 3/5 fixed, `<test>` and `<test>` left |
| UTR-02 | <short label> | ✅ fixed |
| UTR-03 | <short label> | ❌ not fixed (bypass by the PR author ignored) |
| UTR-04 | <short label> | 🟦 bypassed by @<login>: "<reason>" |

### New findings
🔴 **UTR-10 · STATIC** · <…>

To bypass: `bypass-utr` then one line `- <id> / <reason>` per finding (not by the PR author)
```

## Clean PR

```markdown
## Unit Test Review - run #1 ✅

No finding. <one sentence on why: "equal-strength rewrite of the assertions (…)", or the justification found for a changed expectation; no list of what was checked>.
```

## Fixed wording per language

Use these lines word for word; translate nothing else of the structure differently from one run to the next.

| Element | English | Français |
| --- | --- | --- |
| New findings heading | `### New findings` | `### Nouveaux constats` |
| Previous findings heading | `### Previous findings` | `### Constats précédents` |
| Table header | `\| Id \| Finding \| Status \|` | `\| Id \| Constat \| Statut \|` |
| Suggestions heading | `### Suggestions` | `### Suggestions d'amélioration` |
| Folded moderate and debt, 1 finding | `1 🟡 / 🟢 finding` | `1 constat 🟡 / 🟢` |
| Folded moderate and debt, 2 or more | `<n> 🟡 / 🟢 findings` | `<n> constats 🟡 / 🟢` |
| Cap, 1 hidden | `1 more finding in the JSON report.` | `1 autre constat dans le rapport JSON.` |
| Cap, 2 or more hidden | `<k> more findings in the JSON report.` | `<k> autres constats dans le rapport JSON.` |
| Group partly fixed, 1 fixed | ``✅ 1/<n> fixed`` | ``✅ 1/<n> corrigé`` |
| Group partly fixed, 2 or more fixed | ``✅ <k>/<n> fixed`` | ``✅ <k>/<n> corrigés`` |
| Tests left, 1 | ``, `<a>` left`` | ``, reste `<a>` `` |
| Tests left, 2 or more | ``, `<a>` and `<b>` left`` | ``, restent `<a>` et `<b>` `` |
| Outside unit level | `Ticket criteria outside unit level` | `Critères du ticket hors niveau unitaire` |
| Clean PR | `No finding.` | `Aucun constat.` |
| Bypass line | ``To bypass: `bypass-utr` then one line `- <id> / <reason>` per finding`` | ``Pour déroger : `bypass-utr` puis une ligne `- <id> / <motif>` par constat`` |
| Bypass line, run #2 and after, `allow_self_bypass: false` | add ` (not by the PR author)` | ajouter ` (pas par l'auteur de la PR)` |
| Labels | STATIC, EXECUTED, INFERRED | STATIQUE, EXÉCUTÉ, INFÉRÉ |

Technique names: the table of `references/istqb-techniques.md`.

## Rules

- Finding line: `<level> **<id> · <LABEL>** · <test or location> · <text>`. Labels in French: STATIQUE, EXÉCUTÉ, INFÉRÉ.
- INFERRED findings are hedged ("seems", "no test appears to") or asked as a question. ❓ replaces the level for a pure question.
- At most `max_findings` findings shown, 🔴 then 🟠 first. Same rule on several tests: one line, one id, the tests listed. A single test is not a group: no count.
- Counts: the singular line of the table when the count is 1, the plural line from 2. Never "1 findings" nor "1 constats".
- Suggestions: no code, literal values, technique in bold first, error cases first; grouped by function or technique when many.
- No "strengths" section. No praise.
- In CI the workflow script may replace the icon of the title (⚠️ → ⛔) and appends a hidden data block: do not write one yourself. On a bypass comment with no new commit, the script also adds a `### Bypasses` block (`### Dérogations` in French) listing the valid and ignored bypasses.

## Example (the online bookshop)

```markdown
## Unit Test Review - run #1 ⚠️

### New findings
🔴 **UTR-01 · STATIC** · 3 tests with a constant assertion `expect(true).toBe(true)`: `applies the loyalty discount`, `rounds to the cent`, `ignores expired coupons` (cart.test.ts:41, 58, 77). Their names promise a behaviour they do not check.
🟠 **UTR-02 · INFERRED** · `GiftCard.redeem` throws `ExpiredGiftCard` (giftCard.ts:52); no test seems to reach this path.

### Suggestions
- **Error guessing**: gift card that expired yesterday → refused, the cart total is unchanged.
- **Boundary value analysis**: gift card that expires today → accepted; tomorrow → accepted.
- **Equivalence partitioning**: cart of only e-books, only paper books, mixed → the loyalty discount applies to each.

To bypass: `bypass-utr` then one line `- <id> / <reason>` per finding
```
