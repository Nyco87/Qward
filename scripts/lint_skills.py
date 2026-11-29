#!/usr/bin/env python3
"""Structural lint for the QA pack skills. Standard library only.

Checks, for every skills/<name>/SKILL.md:
  - frontmatter with `name` and `description`; name == folder name
  - `metadata.version` in SemVer (X.Y.Z); `metadata.status` (beta, stable, deprecated)
    absent below 1.0.0 (workshop versions) and required from 1.0.0 (published skills)
  - CHANGELOG.md in the skill folder, with a `## <version>` entry for the current version
  - description <= 1024 chars, says when to use it and what not to use it for
  - SKILL.md body under 300 lines
  - every referenced local file exists (references/, templates/, evals/, markdown links)
  - no obvious secret, no TODO / FIXME left
  - naming rule of the pack, for skills and agents (agents/<name>.md):
    English kebab-case of 2 or 3 words, equal to the folder (or file) name,
    no tool name, unique in the pack; warning (not blocking) when a skill name
    ends with a role suffix (-er, -or), which is the shape of an agent name
Exit code 1 on any error. Warnings do not change the exit code.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = re.compile(r"(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}", re.I)
REF = re.compile(r"`((?:references|templates|evals)/[^`\s]+)`")
LINK = re.compile(r"\]\(((?!https?://|#|mailto:)[^)\s]+)\)")
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+){1,2}$")
# Tool and product names that must not appear in a generic skill or agent name:
# the tool goes in an adapter or in the config.
TOOL_NAMES = {
    "appium", "playwright", "selenium", "cypress", "webdriverio", "wdio", "puppeteer",
    "espresso", "xcuitest", "detox", "maestro", "robotframework", "cucumber", "gherkin",
    "jest", "pytest", "junit", "testng", "postman", "k6", "jmeter", "gatling",
    "xray", "zephyr", "testrail", "qase", "jira", "confluence",
    "github", "gitlab", "bitbucket", "jenkins", "circleci", "browserstack", "saucelabs",
    "sentry", "figma", "slack", "claude", "chatgpt", "copilot", "qward",
}
ROLE_SUFFIX = re.compile(r"(?:er|or)$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
STATUSES = ("beta", "stable", "deprecated")


def check_name(name: str, owner: str, kind: str) -> tuple[list[str], list[str]]:
    """Naming rule. `owner` is the folder (skill) or file stem (agent). Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    if not KEBAB.match(name):
        errors.append(f"{kind} name '{name}' must be lowercase kebab-case of 2 or 3 words")
    if name != owner:
        errors.append(f"{kind} name '{name}' != {'folder' if kind == 'skill' else 'file'} '{owner}'")
    tools = sorted(w for w in name.split("-") if w in TOOL_NAMES)
    if tools:
        errors.append(f"{kind} name '{name}' contains a tool or brand name: {', '.join(tools)}")
    if kind == "skill" and ROLE_SUFFIX.search(name.split("-")[-1]):
        warnings.append(f"skill name '{name}' ends with a role suffix (-er/-or): "
                        "a skill is an activity (bug-report), an agent a role (failure-investigator)")
    return errors, warnings


def check_unique(names: list[tuple[str, str]]) -> list[str]:
    """names: (name, where). Error for each name used more than once in the pack."""
    seen: dict[str, list[str]] = {}
    for name, where in names:
        seen.setdefault(name, []).append(where)
    return [f"name '{n}' is not unique: {', '.join(w)}" for n, w in sorted(seen.items()) if len(w) > 1]


def read_front(text: str) -> tuple[dict[str, str], re.Match | None]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, None
    return dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M)), m


def read_metadata(text: str) -> dict[str, str]:
    """Keys of the `metadata:` block of a SKILL.md frontmatter, quotes removed."""
    m = re.match(r"^---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)
    if not m:
        return {}
    block = re.search(r"^metadata:[ \t]*\n((?:[ \t]+.*\n?)*)", m.group(1) + "\n", re.M)
    if not block:
        return {}
    pairs = re.findall(r"^[ \t]+([\w-]+):[ \t]*(.*?)[ \t]*$", block.group(1), re.M)
    return {k: v.strip("\"'") for k, v in pairs}


def check_version(skill_dir: Path, text: str) -> list[str]:
    """Version, status and CHANGELOG of a skill. Returns errors."""
    skill_md = skill_dir / "SKILL.md"
    meta = read_metadata(text)
    version, status = meta.get("version", ""), meta.get("status", "")
    errors: list[str] = []
    m = SEMVER.match(version)
    if not m:
        errors.append(f"{skill_md}: metadata.version '{version}' is not X.Y.Z" if version
                      else f"{skill_md}: metadata.version missing")
    elif m.group(1) == "0" and status:
        errors.append(f"{skill_md}: metadata.status '{status}' set on {version}: no status below 1.0.0")
    elif m.group(1) != "0" and status not in STATUSES:
        errors.append(f"{skill_md}: metadata.status must be one of {', '.join(STATUSES)} from 1.0.0"
                      + (f" (found '{status}')" if status else ""))
    changelog = skill_dir / "CHANGELOG.md"
    if not changelog.exists():
        errors.append(f"{changelog}: missing")
    elif m and not re.search(rf"^## \[?{re.escape(version)}\]?(?![\w.])",
                             changelog.read_text(encoding="utf-8"), re.M):
        errors.append(f"{changelog}: no '## {version}' entry for the current version")
    return errors


def lint_skill(skill_dir: Path, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    front, m = read_front(text)
    if not m:
        return [f"{skill_md}: missing frontmatter"]
    desc = front.get("description", "")
    # name == folder is part of the naming rule (lint_names)
    if not desc:
        errors.append(f"{skill_md}: empty description")
    if len(desc) > 1024:
        errors.append(f"{skill_md}: description is {len(desc)} chars (max 1024)")
    if "Use when" not in desc:
        errors.append(f"{skill_md}: description must say when to use it ('Use when')")
    if "Do NOT use" not in desc:
        errors.append(f"{skill_md}: description must say what not to use it for ('Do NOT use')")
    errors += check_version(skill_dir, text)
    body_lines = text[m.end():].count("\n")
    if body_lines >= 300:
        errors.append(f"{skill_md}: body has {body_lines} lines (max 299)")

    for md in skill_dir.rglob("*.md"):
        content = md.read_text(encoding="utf-8")
        for ref in REF.findall(content):
            if not (skill_dir / ref).exists():
                errors.append(f"{md.relative_to(root)}: broken reference `{ref}`")
        for link in LINK.findall(content):
            target = (md.parent / link.split("#")[0]).resolve()
            if not target.exists():
                errors.append(f"{md.relative_to(root)}: broken link ({link})")
    for f in skill_dir.rglob("*"):
        if f.is_file() and f.suffix in {".md", ".yml", ".yaml", ".sh", ".py"}:
            content = f.read_text(encoding="utf-8")
            if SECRET.search(content):
                errors.append(f"{f.relative_to(root)}: possible secret")
            if re.search(r"\b(TODO|FIXME)\b", content):
                errors.append(f"{f.relative_to(root)}: TODO/FIXME left")
    return errors


def lint_names(root: Path) -> tuple[list[str], list[str]]:
    """Naming rule for every skill (skills/<name>/SKILL.md) and agent (agents/<name>.md)."""
    errors: list[str] = []
    warnings: list[str] = []
    names: list[tuple[str, str]] = []
    entries = [(p, p.parent.name, "skill") for p in sorted((root / "skills").glob("*/SKILL.md"))]
    entries += [(p, p.stem, "agent") for p in sorted((root / "agents").glob("*.md"))
                if p.name.lower() != "readme.md"]
    for path, owner, kind in entries:
        front, _ = read_front(path.read_text(encoding="utf-8"))
        name = front.get("name", "").strip()
        where = str(path.relative_to(root))
        e, w = check_name(name, owner, kind)
        errors += [f"{where}: {x}" for x in e]
        warnings += [f"{where}: {x}" for x in w]
        names.append((name, where))
    errors += check_unique(names)
    return errors, warnings


def run(root: Path = ROOT) -> tuple[list[Path], list[str], list[str]]:
    """Lint every skill under <root>/skills. Returns (skills, errors, warnings)."""
    skills = sorted(p.parent for p in (root / "skills").glob("*/SKILL.md"))
    errors = [e for s in skills for e in lint_skill(s, root)]
    name_errors, warnings = lint_names(root)
    return skills, errors + name_errors, warnings


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT,
                    help="folder holding skills/ (default: this repository); used on the Qward copy")
    root = ap.parse_args(argv).root.resolve()
    skills, errors, warnings = run(root)
    if not skills:
        print("No skill found")
        return 1
    for s in skills:
        print(f"checked {s.relative_to(root)}")
    for w in warnings:
        print(f"WARNING {w}")
    for e in errors:
        print(f"ERROR {e}")
    print("Lint: " + ("OK" if not errors else f"{len(errors)} error(s)")
          + (f", {len(warnings)} warning(s)" if warnings else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
