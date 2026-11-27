# Qward

**The Quality toolkit your AI agent was missing.**

Qward is a pack of ready-to-use skills for AI coding agents (Claude Code first), covering the Quality activities of a product team: refinement and risks, test design, automation and defects. Each skill comes with its templates and a page that explains when to use it.

Site: https://nyco87.github.io/Qward/ (French and English).

## Install

In Claude Code:

```text
/plugin marketplace add Nyco87/Qward
/plugin install qward@qward
```

Then, in your app repository, fill the templates of the skill you use (see its page) and ask, for example, "add test selectors to the Notifications screen".

Without the plugin: copy `skills/<name>/` into the `.claude/skills/` folder of your repository.

## Skills

| Skill | Activity | What it does |
| --- | --- | --- |
| [`testability-locators`](skills/testability-locators/SKILL.md) | Automation | Adds, fixes and audits test identifiers in app code following the team naming convention, so UI automation gets stable selectors |

## Repository layout

```text
skills/<name>/                  SKILL.md, references/, templates/
site/                           the Astro site
site/src/content/skills/<name>/ the page of each skill (FR, EN) and its filled templates
scripts/lint_skills.py          structural lint of the skills
.claude-plugin/                 plugin and marketplace manifests
```

`skills/`, `site/src/content/skills/` and `scripts/lint_skills.py` are synced automatically from the authoring workspace, through pull requests. Do not edit them by hand in this repository.

## Feedback

Feedback goes through the [feedback form](https://github.com/Nyco87/Qward/issues/new?template=feedback.yml) (GitHub issue). It is public: remove any confidential data first.

## License

[MIT](LICENSE)
