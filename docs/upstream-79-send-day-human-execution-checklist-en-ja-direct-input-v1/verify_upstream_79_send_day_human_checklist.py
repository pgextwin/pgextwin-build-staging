#!/usr/bin/env python3
"""Offline verifier for upstream-79 send-day EN/JA human execution checklist direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "upstream-79-send-day-human-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    b = manifest["verifiedUpstreamBreakdown"]
    if b["totalItems"] != 79 or b["contributionReportTrack"]["total"] + b["permissionRequestTrack"]["total"] != 79:
        errors.append("79-item breakdown mismatch")
    if b["duplicateItems"] != 0 or b["missingItems"] != 0:
        errors.append("duplicateItems or missingItems non-zero")

    stages = manifest["stages"]
    if len(stages) != 6:
        errors.append(f"stages expected 6, got {len(stages)}")
    seen_stages = set()
    for s in stages:
        sid = s["id"]
        if sid in seen_stages:
            errors.append(f"duplicate stage {sid}")
        seen_stages.add(sid)
        if f"### {sid}:" not in en_text:
            errors.append(f"missing {sid} in EN")
        if f"### {sid}:" not in ja_text:
            errors.append(f"missing {sid} in JA")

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
        for ref in ("#1420", "#1505", "#1515", "#1516"):
            if ref not in txt:
                errors.append(f"missing ref {ref} in {name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["upstreamApprovedActual"] != "0/79" or num["upstreamSentActual"] != "0/79":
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
        "upstreamTotal": 79,
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "upstreamApprovedActual": num["upstreamApprovedActual"],
        "upstreamSentActual": num["upstreamSentActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
