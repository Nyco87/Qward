#!/usr/bin/env python3
"""Deterministic part of the unit test review in CI. Python 3.9+, standard library only.

The model never decides blocking nor the validity of a bypass: this script does.

  prepare   before the skill. Reads the PR comments (GitHub API JSON), finds the previous
            review comment, extracts its hidden data block, and judges every `bypass-utr`
            comment. Writes to --out-dir:
              previous-comment.md, previous-findings.json (when a previous run exists),
              bypasses.json  {"valid": [...], "ignored": [...]},
              state.json     {"run": n, "previous_sha": ..., "previous_comment_id": ...}
  finalize  after the skill. Reads utr-findings.json, bypasses.json and the config, decides
            the icon and the check conclusion, rewrites the icon of the title, appends the
            hidden data block. With --previous-dir (the out-dir of prepare), the run number
            comes from state.json, previous findings missing from the JSON are put back, and
            an invalid output keeps the previous findings and the previous reviewed commit.
            --mode bypass (a bypass comment, no new review) keeps the previous run number
            and writes the bypass block of the comment. Writes to --out-dir:
              comment.md (to post), review.json (line comments), gate.json
            and prints the conclusion (success, neutral, failure); also sets the
            `conclusion` output when GITHUB_OUTPUT is defined.

Usage:
  python utr_gate.py prepare  --comments comments.json --pr-author LOGIN --config FILE --out-dir DIR
  python utr_gate.py finalize --findings utr-findings.json --comment utr-comment.md
                              --bypasses bypasses.json --config FILE --head-sha SHA --out-dir DIR
                              [--previous-dir DIR] [--mode review|bypass]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import re
import sys
import urllib.request

TITLE = re.compile(r"^## Unit Test Review - run #(\d+)[ \t]*(✅|⚠️|⚠|⛔)?[ \t]*$", re.M)
DATA = re.compile(r"\n?<!-- utr-data:([A-Za-z0-9+/=]+) -->\s*$")
BYPASS_LINE = re.compile(r"^\s*[-*]\s*UTR-(\d+)\s*(?:[/:]\s*(.*?))?\s*$", re.I)
LIST_ITEM = re.compile(r"^\s*[-*]\s*\S")
DEFAULTS = {
    "fail_on": "none", "max_findings": 10, "language": "en",
    "bypass": {"allowed": []}, "allow_self_bypass": False,
    "istqb": {"coverage_criterion": "decision", "mcdc_min_conditions": 3,
              "cyclomatic_threshold": 10, "boundary_values": 3},
    "mutation": {"tool": "none"},
    "ticket": {"key_pattern": r"[A-Z][A-Z0-9]+-\d+", "provider": "none", "base_url": "",
               "acceptance_criteria_field": "", "token_env": "UTR_TICKET_TOKEN"},
}
BLOCKING = {"none": set(), "critical": {"critical"}, "high": {"critical", "high"}}
SEVERITIES = {"critical", "high", "moderate", "debt", "question"}
LABELS = {"STATIC", "EXECUTED", "INFERRED"}
STATUSES = {"open", "fixed", "partial", "bypassed"}


# --- config: the small YAML subset of templates/unit-test-review.config.yml -------------

def _scalar(v: str):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [_scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        inner = v[1:-1]
        return inner.replace("\\\\", "\\") if v[0] == '"' else inner
    if v in ("true", "false"):
        return v == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def parse_config(text: str) -> dict:
    """Maps nested by indentation, scalars, inline lists and `- item` lists. Comments ignored."""
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    last_key: tuple[dict, str] | None = None
    for raw in text.splitlines():
        line = re.sub(r"\s+#.*$", "", raw) if not raw.lstrip().startswith("#") else ""
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        item = re.match(r"^\s*-\s+(.*)$", line)
        if item and last_key:
            parent, key = last_key
            if not isinstance(parent.get(key), list):
                parent[key] = []
            parent[key].append(_scalar(item.group(1)))
            continue
        m = re.match(r"^\s*([A-Za-z_][\w-]*):\s*(.*)$", line)
        if not m:
            continue
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        key, value = m.group(1), m.group(2)
        if value == "":
            parent[key] = {}
            stack.append((indent, parent[key]))
        else:
            parent[key] = _scalar(value)
        last_key = (parent, key)
    return root


TRUE_WORDS = {"true", "yes", "on"}
FALSE_WORDS = {"false", "no", "off", ""}


def _strict_bool(value, default: bool) -> tuple[bool, bool]:
    """(value, understood). YAML spellings of a boolean, any case; anything else: the default."""
    if isinstance(value, bool):
        return value, True
    word = str(value).strip().lower()
    if word in TRUE_WORDS:
        return True, True
    if word in FALSE_WORDS:
        return False, True
    return default, False


def load_config(path: str | None) -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))
    warnings: list[str] = []
    if path and pathlib.Path(path).is_file():
        user = parse_config(pathlib.Path(path).read_text(encoding="utf-8"))
        for k, v in user.items():
            if isinstance(cfg.get(k), dict):
                if isinstance(v, dict):
                    cfg[k].update({kk: vv for kk, vv in v.items() if vv != {}})
                elif v != {}:
                    warnings.append(f"{k}: a section is expected, defaults used")
            elif v != {}:
                cfg[k] = v
    fail_on = str(cfg["fail_on"]).strip().lower()
    if fail_on not in BLOCKING:
        warnings.append(f"fail_on: {cfg['fail_on']!r} not understood, default none used")
        fail_on = "none"
    cfg["fail_on"] = fail_on
    if not isinstance(cfg["max_findings"], int) or isinstance(cfg["max_findings"], bool) or cfg["max_findings"] < 1:
        warnings.append(f"max_findings: {cfg['max_findings']!r} not understood, default 10 used")
        cfg["max_findings"] = DEFAULTS["max_findings"]
    if not isinstance(cfg["bypass"].get("allowed"), list):
        cfg["bypass"]["allowed"] = []
    # A boolean that is not understood keeps its default: `allow_self_bypass: False` or `no`
    # must never let the PR author bypass their own findings.
    for key, default in DEFAULTS.items():
        if isinstance(default, bool):
            cfg[key], understood = _strict_bool(cfg[key], default)
            if not understood:
                warnings.append(f"{key}: value not understood, default {str(default).lower()} used")
    cfg["warnings"] = warnings
    return cfg


# --- hidden data block -------------------------------------------------------------------

def encode_data(findings: dict, head_sha: str) -> str:
    payload = json.dumps({"head_sha": head_sha, "findings": findings}, ensure_ascii=False,
                         separators=(",", ":")).encode("utf-8")
    return "\n<!-- utr-data:" + base64.b64encode(payload).decode("ascii") + " -->\n"


def decode_data(body: str) -> dict | None:
    m = DATA.search(body)
    if not m:
        return None
    try:
        return json.loads(base64.b64decode(m.group(1)).decode("utf-8"))
    except ValueError:
        return None


def strip_data(body: str) -> str:
    return DATA.sub("\n", body).rstrip() + "\n"


# --- prepare -----------------------------------------------------------------------------

def team_members(slug: str, token_env: str = "UTR_ORG_TOKEN") -> set[str] | None:
    """Logins of an org/team, or None when they cannot be read (no token, API error)."""
    token = os.environ.get(token_env, "")
    if not token:
        return None
    org, team = slug.split("/", 1)
    members, page = set(), 1
    while True:
        req = urllib.request.Request(
            f"https://api.github.com/orgs/{org}/teams/{team}/members?per_page=100&page={page}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                batch = json.loads(r.read().decode("utf-8"))
        except (OSError, ValueError):
            return None
        members |= {m["login"].lower() for m in batch}
        if len(batch) < 100:
            return members
        page += 1


def is_allowed(login: str, allowed: list, resolve=team_members) -> tuple[bool, str]:
    if not allowed:
        return True, ""
    login_l = login.lower()
    unresolved = False
    for entry in allowed:
        entry = str(entry).lstrip("@")
        if "/" in entry:
            members = resolve(entry)
            if members is None:
                unresolved = True
            elif login_l in members:
                return True, ""
        elif entry.lower() == login_l:
            return True, ""
    return False, "not allowed (team membership could not be checked)" if unresolved else "not allowed"


def judge_bypasses(comments: list, pr_author: str, cfg: dict, known_ids: set[str],
                   bot_login: str, resolve=team_members) -> dict:
    valid: dict[str, dict] = {}
    ignored: list[dict] = []
    teams: dict[str, set[str] | None] = {}

    def cached(slug: str):  # one API call per team, not per bypass line
        if slug not in teams:
            teams[slug] = resolve(slug)
        return teams[slug]

    for c in sorted(comments, key=lambda c: (c.get("created_at", ""), c.get("id", 0))):
        login = (c.get("user") or {}).get("login", "")
        body = (c.get("body") or "").replace("\r\n", "\n")
        lines = body.strip().split("\n")
        if login == bot_login or not lines or lines[0].strip().lower() != "bypass-utr":
            continue
        for line in lines[1:]:
            m = BYPASS_LINE.match(line)
            if not m:
                if LIST_ITEM.match(line):  # meant as a bypass line, but not readable: say it
                    ignored.append({"id": line.strip()[:40], "by": login, "comment_id": c.get("id"),
                                    "ignored_because": "unreadable line", "reason": ""})
                continue
            fid, reason = f"UTR-{int(m.group(1)):02d}", (m.group(2) or "").strip()
            why = ""
            if not reason:
                why = "no reason"
            elif login.lower() == pr_author.lower() and not cfg["allow_self_bypass"]:
                why = "PR author"
            elif fid not in known_ids:
                why = "unknown id"
            else:
                ok, why = is_allowed(login, cfg["bypass"]["allowed"], cached)
                why = "" if ok else why
            entry = {"id": fid, "by": login, "comment_id": c.get("id")}
            if why:
                ignored.append({**entry, "ignored_because": why, "reason": reason})
            else:
                valid[fid] = {**entry, "reason": reason}
    return {"valid": list(valid.values()), "ignored": ignored}


def prepare(a) -> int:
    cfg = load_config(a.config)
    comments = json.loads(pathlib.Path(a.comments).read_text(encoding="utf-8"))
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    previous = None
    for c in comments:
        if (c.get("user") or {}).get("login") == a.bot_login and TITLE.search(c.get("body") or ""):
            previous = c  # the latest one wins
    state = {"run": 1, "previous_sha": None, "previous_comment_id": None}
    known: set[str] = set()
    if previous:
        body = previous["body"]
        state["run"] = int(TITLE.search(body).group(1)) + 1
        state["previous_comment_id"] = previous.get("id")
        (out / "previous-comment.md").write_text(strip_data(body), encoding="utf-8")
        data = decode_data(body)
        if isinstance(data, dict) and isinstance(data.get("findings"), dict):
            state["previous_sha"] = data.get("head_sha")
            (out / "previous-findings.json").write_text(
                json.dumps(data["findings"], ensure_ascii=False, indent=2), encoding="utf-8")
            items = data["findings"].get("findings")
            known = {f["id"] for f in items if isinstance(f, dict) and "id" in f} if isinstance(items, list) else set()
    bypasses = judge_bypasses(comments, a.pr_author, cfg, known, a.bot_login)
    (out / "bypasses.json").write_text(json.dumps(bypasses, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(json.dumps(state))
    return 0


# --- finalize ----------------------------------------------------------------------------

def validate(doc) -> list[str]:
    """The checks blocking depends on (a subset of findings.schema.json)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("findings"), list):
        return ["no findings list"]
    errors = []
    seen: set[str] = set()
    for i, f in enumerate(doc["findings"]):
        if not isinstance(f, dict):
            errors.append(f"finding {i}: not an object")
            continue
        fid = str(f.get("id", ""))
        if not re.fullmatch(r"UTR-\d{2,}", fid):
            errors.append(f"finding {i}: bad id")
        elif fid in seen:
            errors.append(f"finding {i}: duplicate id {fid}")
        seen.add(fid)
        if f.get("severity") not in SEVERITIES:
            errors.append(f"finding {i}: bad severity")
        if f.get("label") not in LABELS:
            errors.append(f"finding {i}: bad label")
        if f.get("status") not in STATUSES:
            errors.append(f"finding {i}: bad status")
        tests = f.get("tests", [])
        if not isinstance(tests, list) or not all(
                isinstance(t, dict) and t.get("status") in ("open", "fixed", "bypassed") for t in tests):
            errors.append(f"finding {i}: bad tests")
        if "file" in f and not isinstance(f["file"], str):
            errors.append(f"finding {i}: bad file")
        if "line" in f and (not isinstance(f["line"], int) or isinstance(f["line"], bool)):
            errors.append(f"finding {i}: bad line")
    return errors


def effective_status(f: dict, valid_ids: set[str]) -> str:
    """open or closed, from the JSON and the bypasses judged by `prepare` only."""
    if f["id"] in valid_ids:
        return "closed"
    if f["status"] == "fixed" and not any(t.get("status") == "open" for t in f.get("tests", [])):
        return "closed"
    return "open"  # open, partial, a group with an open test, or bypassed with no valid bypass


def decide(doc: dict, bypasses: dict, cfg: dict) -> dict:
    valid_ids = {b["id"] for b in bypasses.get("valid", [])}
    opened = [f for f in doc["findings"] if effective_status(f, valid_ids) == "open"]
    blocking = [f["id"] for f in opened
                if f["severity"] in BLOCKING[cfg["fail_on"]] and f["label"] in ("STATIC", "EXECUTED")]
    serious = [f["id"] for f in opened if f["severity"] in ("critical", "high")]
    if blocking:
        icon, conclusion = "⛔", "failure"
    elif serious:
        icon, conclusion = "⚠️", "neutral"
    else:
        icon, conclusion = "✅", "success"
    return {"icon": icon, "conclusion": conclusion, "blocking": blocking, "open_serious": serious}


def set_icon(comment: str, run: int, icon: str) -> str:
    title = f"## Unit Test Review - run #{run} {icon}"
    if TITLE.search(comment):
        return TITLE.sub(title, comment, count=1)
    return f"{title}\n\n{comment}"


def review_comments(doc: dict, valid_ids: set[str], head_sha: str, run: int | None = None) -> dict:
    run = doc.get("run") if run is None else run
    comments = []
    for f in doc["findings"]:
        if (f["severity"] in ("critical", "high") and f.get("file") and f.get("line")
                and f.get("first_run") == run and effective_status(f, valid_ids) == "open"):
            comments.append({"path": f["file"], "line": f["line"], "side": "RIGHT",
                             "body": f"**{f['id']} · {f['label']}** · {f.get('text') or f['summary']}"})
    return {"commit_id": head_sha, "event": "COMMENT", "body": "", "comments": comments}


BYPASS_BLOCK = re.compile(r"\n*<!-- utr-bypasses -->.*?<!-- /utr-bypasses -->\n*", re.S)
WORDING = {
    "en": {"heading": "### Bypasses", "valid": '🟦 {id} bypassed by @{by}: "{reason}"',
           "ignored": "{id}: bypass by @{by} ignored ({why})",
           "invalid": "The review output was missing or invalid, so no new decision could be taken "
                      "from it; the findings of the previous review are kept. See the job log.",
           "why": {}},
    "fr": {"heading": "### Dérogations", "valid": "🟦 {id} dérogé par @{by} : « {reason} »",
           "ignored": "{id} : dérogation de @{by} ignorée ({why})",
           "invalid": "La sortie de la revue est absente ou invalide : aucune nouvelle décision n'a pu "
                      "en être tirée, et les constats de la revue précédente sont conservés. Voir le "
                      "journal du job.",
           "why": {"no reason": "sans motif", "PR author": "auteur de la PR", "unknown id": "id inconnu",
                   "not allowed": "non autorisé",
                   "not allowed (team membership could not be checked)":
                       "non autorisé, appartenance à l'équipe non vérifiable",
                   "unreadable line": "ligne illisible"}},
}


def wording(cfg: dict) -> dict:
    return WORDING.get(str(cfg.get("language", "en")).lower()[:2], WORDING["en"])


def bypass_block(bypasses: dict, cfg: dict) -> str:
    """The bypasses as judged by `prepare`, written by the script on a bypass-only run."""
    w = wording(cfg)
    lines = [w["valid"].format(**b) for b in bypasses.get("valid", [])]
    lines += [w["ignored"].format(id=b["id"], by=b["by"], why=w["why"].get(b["ignored_because"], b["ignored_because"]))
              for b in bypasses.get("ignored", [])]
    if not lines:
        return ""
    return "\n\n<!-- utr-bypasses -->\n" + w["heading"] + "\n" + "\n".join(lines) + "\n<!-- /utr-bypasses -->\n"


def _read_json(path: pathlib.Path):
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    except (OSError, ValueError):
        return None


def restore_missing(doc: dict, previous: dict | None) -> list[str]:
    """Put back the previous findings the model left out: a finding is never closed by omission."""
    if not isinstance(previous, dict) or not isinstance(previous.get("findings"), list):
        return []
    ids = {f.get("id") for f in doc["findings"]}
    missing = [f for f in previous["findings"] if isinstance(f, dict) and f.get("id") not in ids]
    doc["findings"].extend(missing)
    return [f.get("id") for f in missing]


def finalize(a) -> int:
    cfg = load_config(a.config)
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    bypasses = {"valid": [], "ignored": []}
    if a.bypasses and pathlib.Path(a.bypasses).is_file():
        bypasses = json.loads(pathlib.Path(a.bypasses).read_text(encoding="utf-8"))
    comment_path = pathlib.Path(a.comment)
    comment = comment_path.read_text(encoding="utf-8") if comment_path.is_file() else ""
    prev_dir = pathlib.Path(a.previous_dir) if a.previous_dir else None
    state = (_read_json(prev_dir / "state.json") if prev_dir else None) or {}
    previous = _read_json(prev_dir / "previous-findings.json") if prev_dir else None
    try:
        doc = json.loads(pathlib.Path(a.findings).read_text(encoding="utf-8"))
        errors = validate(doc)
        if not errors and doc.get("head_sha") not in (None, a.head_sha) and a.mode == "review":
            errors = [f"head_sha {doc.get('head_sha')} is not the reviewed head {a.head_sha}"]
    except (OSError, ValueError) as e:
        doc, errors = None, [f"{type(e).__name__}: {e}"]

    # Run number: from state.json (prepare) when given, never from the model.
    if isinstance(state.get("run"), int):
        run = state["run"] - 1 if a.mode == "bypass" else state["run"]
    elif not errors and isinstance(doc.get("run"), int) and not isinstance(doc.get("run"), bool):
        run = doc["run"]
    else:
        run = int(TITLE.search(comment).group(1)) if TITLE.search(comment) else 1
    run = max(run, 1)

    if not errors and not isinstance(state.get("run"), int) and not isinstance(doc.get("run"), int):
        errors = ["no run number"]

    if errors:
        # The review output cannot be trusted: never report success, block only if the team blocks.
        # Keep the previous findings and the previous reviewed commit, so that nothing is lost and
        # the commits of this run are reviewed again next time.
        conclusion = "neutral" if cfg["fail_on"] == "none" else "failure"
        icon = "⚠️" if conclusion == "neutral" else "⛔"
        gate = {"icon": icon, "conclusion": conclusion, "blocking": [], "open_serious": [],
                "invalid_output": errors}
        prev_body = ""
        if prev_dir and (prev_dir / "previous-comment.md").is_file():
            prev_body = TITLE.sub("", (prev_dir / "previous-comment.md").read_text(encoding="utf-8"), count=1)
            prev_body = BYPASS_BLOCK.sub("\n", prev_body).strip()
        comment = f"## Unit Test Review - run #{run} {icon}\n\n{wording(cfg)['invalid']}\n"
        if prev_body:
            comment += f"\n{prev_body}\n"
        review = {"commit_id": a.head_sha, "event": "COMMENT", "body": "", "comments": []}
        doc = previous if isinstance(previous, dict) and isinstance(previous.get("findings"), list) else {"findings": []}
        data_sha = state.get("previous_sha")
    else:
        restored = restore_missing(doc, previous) if a.mode == "review" else []
        doc["run"] = run
        gate = decide(doc, bypasses, cfg)
        if restored:
            gate["restored"] = restored
        comment = set_icon(BYPASS_BLOCK.sub("\n", comment) or "No finding.\n", run, gate["icon"])
        if a.mode == "bypass":
            comment = comment.rstrip() + "\n" + bypass_block(bypasses, cfg)
        review = review_comments(doc, {b["id"] for b in bypasses.get("valid", [])}, a.head_sha, run)
        data_sha = a.head_sha

    (out / "comment.md").write_text(strip_data(comment) + encode_data(doc, data_sha), encoding="utf-8")
    (out / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    if cfg["warnings"]:
        gate["config_warnings"] = cfg["warnings"]
    (out / "gate.json").write_text(json.dumps(gate, ensure_ascii=False, indent=2), encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"conclusion={gate['conclusion']}\n")
    print(gate["conclusion"])
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--comments", required=True)
    p.add_argument("--pr-author", required=True)
    p.add_argument("--config", default="")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--bot-login", default="github-actions[bot]")
    f = sub.add_parser("finalize")
    f.add_argument("--findings", required=True)
    f.add_argument("--comment", required=True)
    f.add_argument("--bypasses", default="")
    f.add_argument("--config", default="")
    f.add_argument("--head-sha", required=True)
    f.add_argument("--out-dir", required=True)
    f.add_argument("--previous-dir", default="")
    f.add_argument("--mode", choices=("review", "bypass"), default="review")
    a = ap.parse_args(argv)
    return prepare(a) if a.cmd == "prepare" else finalize(a)


if __name__ == "__main__":
    sys.exit(main())
