#!/usr/bin/env python3
"""Offline verifier for CLI 1.0 & signed feed Windows E2E human checklist direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "cli-1-0-signed-feed-windows-e2e-human-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    groups = manifest["checkGroups"]
    if len(groups) != 8:
        errors.append(f"checkGroups expected 8, got {len(groups)}")
    seen_groups = set()
    for g in groups:
        gid = g["id"]
        if gid in seen_groups:
            errors.append(f"duplicate check group: {gid}")
        seen_groups.add(gid)
        if f"### {gid}:" not in en_text:
            errors.append(f"missing {gid} in EN checklist")
        if f"### {gid}:" not in ja_text:
            errors.append(f"missing {gid} in JA checklist")

    baseline = manifest["verifiedBaseline"]
    for cmd in ("list", "download", "verify", "install"):
        if cmd not in baseline["commands"]:
            errors.append(f"missing command in baseline: {cmd}")
        if f"`{cmd}`" not in en_text or f"`{cmd}`" not in ja_text:
            errors.append(f"missing command {cmd} in checklists")

    if baseline["exitCodes"] != [0, 1, 2, 3, 4, 5, 6, 130]:
        errors.append("exitCodes mismatch")

    nulls = manifest["nullTokens12"]
    if len(nulls) != 12:
        errors.append(f"nullTokens12 expected 12, got {len(nulls)}")
    seen_nulls = set()
    for item in nulls:
        tok = item["token"]
        if tok in seen_nulls:
            errors.append(f"duplicate null token: {tok}")
        seen_nulls.add(tok)
        if item["value"] is not None:
            errors.append(f"null token has non-null value: {tok}")
        if tok not in en_text or tok not in ja_text:
            errors.append(f"null token missing from checklist: {tok}")

    for name, txt in (("EN", en_text), ("JA", ja_text)):
        if "mailto:" in txt and "`mailto:`" not in txt:
            errors.append(f"raw mailto found in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["cliCandidateCompleteActual"] != "0/1":
        errors.append("numerator state mismatch")

    gov = manifest["governance"]
    if not gov["stagingDraftPrOnly"]:
        errors.append("stagingDraftPrOnly must be True")
    for k, v in gov.items():
        if k != "stagingDraftPrOnly" and v is not False:
            errors.append(f"governance flag {k} must be False")

    if errors:
        raise AssertionError("; ".join(errors))

    return {
        "status": "PASS",
        "checkGroups": len(groups),
        "commands": len(baseline["commands"]),
        "exitCodes": len(baseline["exitCodes"]),
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "cliCandidateCompleteActual": num["cliCandidateCompleteActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
