#!/usr/bin/env python3
"""Offline verifier for Phase B cutover-day EN/JA human execution checklist direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "phase-b-cutover-day-human-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    stages = manifest["stages"]
    if len(stages) != 6:
        errors.append(f"stages expected 6, got {len(stages)}")
    seen_stages = set()
    for s in stages:
        sid = s["id"]
        if sid in seen_stages:
            errors.append(f"duplicate stage: {sid}")
        seen_stages.add(sid)
        if f"### {sid}:" not in en_text:
            errors.append(f"missing {sid} in EN checklist")
        if f"### {sid}:" not in ja_text:
            errors.append(f"missing {sid} in JA checklist")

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
            errors.append(f"non-null value for {tok}")
        if tok not in en_text or tok not in ja_text:
            errors.append(f"missing null token {tok} in checklists")

    for name, txt in (("EN", en_text), ("JA", ja_text)):
        if "mailto:" in txt and "`mailto:`" not in txt:
            errors.append(f"raw mailto found in {name}")
        for ref in ("#1499", "#1497", "#1501", "#1511", "#1512", "BR-1..BR-5", "CR-1..CR-6"):
            if ref not in txt:
                errors.append(f"missing reference {ref} in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["phaseBCutoverActual"] != "0/2" or num["g1OwnerConfirmActual"] != "0/1":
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
        "stages": len(stages),
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "phaseBCutoverActual": num["phaseBCutoverActual"],
        "g1OwnerConfirmActual": num["g1OwnerConfirmActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
