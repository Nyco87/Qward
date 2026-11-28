#!/usr/bin/env python3
"""Build the assets of a Qward release. Standard library only.

Usage:
    python scripts/build_release.py <out-dir>

Reads the pack version in .claude-plugin/plugin.json and writes into <out-dir>:
    <name>-<version>.zip         one per skill, a single folder <name>/ with
                                 SKILL.md, CHANGELOG.md, references/, templates/
    qward-skills-v<version>.zip  every skill folder, same layout (unzip into .claude/skills/)
    notes.md                     the CHANGELOG.md entry of the pack version
    version.txt                  the pack version
Exit code 1 if the version, a skill version or the changelog entry is missing.
Called by .github/workflows/release.yml; can be run locally to check the assets.
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ("SKILL.md", "CHANGELOG.md", "references", "templates")
FIXED_TIME = (2020, 1, 1, 0, 0, 0)  # same bytes for the same files


def skill_version(skill_md: Path) -> str:
    front = re.match(r"^---\n(.*?)\n---\n", skill_md.read_text(encoding="utf-8").replace("\r\n", "\n"), re.S)
    block = re.search(r"^metadata:[ \t]*\n((?:[ \t]+.*\n?)*)", front.group(1) + "\n", re.M) if front else None
    v = re.search(r"^[ \t]+version:[ \t]*[\"']?([^\"'\s]+)", block.group(1), re.M) if block else None
    return v.group(1) if v else ""


def skill_files(skill_dir: Path) -> list[Path]:
    files = []
    for part in PARTS:
        p = skill_dir / part
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and "__pycache__" not in f.parts)
    return files


def add(zf: zipfile.ZipFile, path: Path, arcname: str) -> None:
    info = zipfile.ZipInfo(arcname, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, path.read_bytes())


def changelog_entry(text: str, version: str) -> str:
    m = re.search(rf"^## \[?{re.escape(version)}\]?(?![\w.]).*$", text, re.M)
    if not m:
        return ""
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end():m.end() + nxt.start()].strip() if nxt else text[m.end():].strip()


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 1
    out = Path(argv[0]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "")
    if not re.match(r"^\d+\.\d+\.\d+$", version):
        print(f"ERROR pack version '{version}' in .claude-plugin/plugin.json is not X.Y.Z")
        return 1
    skills = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        print("ERROR no skill in skills/")
        return 1
    errors = []
    global_zip = out / f"qward-skills-v{version}.zip"
    with zipfile.ZipFile(global_zip, "w") as gz:
        for skill in skills:
            name, v = skill.name, skill_version(skill / "SKILL.md")
            if not v:
                errors.append(f"skills/{name}/SKILL.md: metadata.version missing")
                continue
            with zipfile.ZipFile(out / f"{name}-{v}.zip", "w") as sz:
                for f in skill_files(skill):
                    arc = f"{name}/{f.relative_to(skill).as_posix()}"
                    add(sz, f, arc)
                    add(gz, f, arc)
            print(f"{name}-{v}.zip")
    notes = changelog_entry((ROOT / "CHANGELOG.md").read_text(encoding="utf-8").replace("\r\n", "\n"), version)
    if not notes:
        errors.append(f"CHANGELOG.md: no entry for {version}")
    for e in errors:
        print(f"ERROR {e}")
    if errors:
        return 1
    (out / "notes.md").write_text(notes + "\n", encoding="utf-8", newline="\n")
    (out / "version.txt").write_text(version + "\n", encoding="utf-8", newline="\n")
    print(global_zip.name)
    print(f"Release v{version}: {len(skills)} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
