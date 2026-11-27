# CLAUDE.md snippet

Offer this snippet once the convention file exists in the repository. It makes every new or modified screen get its test identifiers without an explicit request.

```markdown
## Test identifiers

This app follows the selector convention in `selectors-convention.yml`.
When you create or modify a screen or a UI component, set its test identifiers
with the `testability-locators` skill before finishing, and include its report.
Never use accessibility labels (contentDescription, accessibilityLabel, aria-label) as test identifiers.
```
