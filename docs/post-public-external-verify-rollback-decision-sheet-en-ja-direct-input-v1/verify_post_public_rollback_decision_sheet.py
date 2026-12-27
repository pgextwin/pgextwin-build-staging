#!/usr/bin/env python3
"""Offline verifier for post-public external verification rollback decision sheet EN/JA."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "post-public-external-verify-rollback-decision-sheet-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["sheetFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["sheetFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    for section_key, expected_len in (("criteria", 4), ("steps", 5), ("commTemplates", 3)):
        items = manifest[section_key]
        if len(items) != expected_len:
            errors.append(f"{section_key} expected {expected_len}, got {len(items)}")
        seen = set()
        for item in items:
            iid = item["id"]
            if iid in seen:
                errors.append(f"duplicate id {iid}")
            seen.add(iid)
            if f"### {iid}:" not in en_text:
                errors.append(f"missing {iid} in EN")
            if f"### {iid}:" not in ja_text:
                errors.append(f"missing {iid} in JA")

    nulls = manifest["nullTokens10"]
    if len(nulls) != 10:
        errors.append(f"nullTokens10 expected 10, got {len(nulls)}")
    seen_nulls = set()
    for item in nulls:
        tok = item["token"]
        if tok in seen_nulls:
            errors.append(f"duplicate null token {tok}")
        seen_nulls.add(tok)
        if item["value"] is not None:
            errors.append(f"non-null value for {tok}")
        if tok not in en_text or tok not in ja_text:
            errors.append(f"missing null token {tok}")

    for name, txt in (("EN", en_text), ("JA", ja_text)):
        if "mailto:" in txt and "`mailto:`" not in txt:
            errors.append(f"raw mailto found in {name}")
        for ref in ("#1507", "#1517", "#1518", "BR-1..BR-5", "CR-1..CR-6"):
            if ref not in txt:
                errors.append(f"missing ref {ref} in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["liveExternalVerifyActual"] != "0/1" or num["phaseBCutoverActual"] != "0/2":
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
        "criteria": 4,
        "steps": 5,
        "commTemplates": 3,
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "liveExternalVerifyActual": num["liveExternalVerifyActual"],
        "phaseBCutoverActual": num["phaseBCutoverActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
