#!/usr/bin/env python3
"""Offline verifier for cutover-day EN/JA owner decision sheet direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "cutover-day-owner-decision-sheet-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["sheetFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["sheetFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    decisions = manifest["decisions"]
    if len(decisions) != 7:
        errors.append(f"decisions expected 7, got {len(decisions)}")
    seen_ids = set()
    for d in decisions:
        did = d["id"]
        if did in seen_ids:
            errors.append(f"duplicate decision {did}")
        seen_ids.add(did)
        if d["recommendedOption"] != 1 or d["optionCount"] != 3:
            errors.append(f"unexpected option spec for {did}")
        if f"### {did}:" not in en_text:
            errors.append(f"missing {did} in EN")
        if f"### {did}:" not in ja_text:
            errors.append(f"missing {did} in JA")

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
        for ref in ("#1514", "#1513"):
            if ref not in txt:
                errors.append(f"missing ref {ref} in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["g1OwnerConfirmActual"] != "0/1" or num["phaseBCutoverActual"] != "0/2":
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
        "decisions": len(decisions),
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "g1OwnerConfirmActual": num["g1OwnerConfirmActual"],
        "phaseBCutoverActual": num["phaseBCutoverActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
