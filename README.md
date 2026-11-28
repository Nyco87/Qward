<p align="center">
  <img src="site/public/favicon.svg" alt="Qward logo" width="96" height="96">
</p>

<h1 align="center">Qward</h1>

<p align="center"><strong>The Quality toolkit your AI agent was missing.</strong></p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/github/license/Nyco87/Qward?color=DDBEF5&labelColor=231930"></a>
  <a href="https://github.com/Nyco87/Qward/actions/workflows/deploy-site.yml"><img alt="Site deployment" src="https://img.shields.io/github/actions/workflow/status/Nyco87/Qward/deploy-site.yml?branch=main&label=site&labelColor=231930"></a>
  <a href="https://github.com/Nyco87/Qward/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Nyco87/Qward/ci.yml?branch=main&label=CI&labelColor=231930"></a>
  <a href="https://github.com/Nyco87/Qward/commits/main"><img alt="Last update" src="https://img.shields.io/github/last-commit/Nyco87/Qward?label=last%20update&color=DDBEF5&labelColor=231930"></a>
  <a href="#install"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-DDBEF5?labelColor=231930"></a>
</p>

---

Qward is a pack of ready-to-use skills for AI coding agents (Claude Code first), covering the Quality activities of a product team: refinement and risks, test design, automation and defects. Each skill comes with its templates and a page that explains when to use it.

🌐 https://nyco87.github.io/Qward/

## Install

In Claude Code:

```text
/plugin marketplace add Nyco87/Qward
/plugin install qward@qward
```

Then, in your app repository, fill the templates of the skill you use (see its page) and ask, for example, "add test selectors to the Notifications screen".

Without the plugin: copy `skills/<name>/` into the `.claude/skills/` folder of your repository.

## Skills

<!-- BEGIN skills (written by the workshop sync, do not edit by hand) -->
| Skill | Version | Activity | What it does |
| --- | --- | --- | --- |
| [`testability-locators`](skills/testability-locators/SKILL.md) | 0.2.0 | Automation | Stable, consistent test identifiers, set while the screen is being coded |
<!-- END skills -->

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
