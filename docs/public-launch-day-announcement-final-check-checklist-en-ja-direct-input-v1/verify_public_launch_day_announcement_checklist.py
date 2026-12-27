#!/usr/bin/env python3
"""Offline verifier for public launch-day announcement EN/JA final check checklist."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "public-launch-day-announcement-final-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    groups = manifest["checkGroups"]
    if len(groups) != 6:
        errors.append(f"checkGroups expected 6, got {len(groups)}")
    seen_groups = set()
    for g in groups:
        gid = g["id"]
        if gid in seen_groups:
            errors.append(f"duplicate group {gid}")
        seen_groups.add(gid)
        if f"### {gid}:" not in en_text:
            errors.append(f"missing {gid} in EN")
        if f"### {gid}:" not in ja_text:
            errors.append(f"missing {gid} in JA")

    nulls = manifest["nullTokens11"]
    if len(nulls) != 11:
        errors.append(f"nullTokens11 expected 11, got {len(nulls)}")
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
        for ref in ("#1496", "#1507", "#1508", "#1519"):
            if ref not in txt:
                errors.append(f"missing ref {ref} in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["announcementLiveActual"] != "0/1" or num["seoLiveActual"] != "0/6":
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
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "announcementLiveActual": num["announcementLiveActual"],
        "seoLiveActual": num["seoLiveActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
