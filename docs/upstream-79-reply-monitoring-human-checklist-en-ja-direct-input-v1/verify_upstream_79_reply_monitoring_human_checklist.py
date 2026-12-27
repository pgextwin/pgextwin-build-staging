#!/usr/bin/env python3
"""Offline verifier for upstream-79 reply monitoring EN/JA human checklist direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "upstream-79-reply-monitoring-human-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    b = manifest["verifiedUpstreamBreakdown"]
    if b["totalItems"] != 79:
        errors.append("totalItems != 79")
    if b["contributionReportTrack"]["total"] != 25 or b["contributionReportTrack"]["ready"] + b["contributionReportTrack"]["defer"] != 25:
        errors.append("contributionReportTrack breakdown mismatch")
    if b["permissionRequestTrack"]["total"] != 54 or b["permissionRequestTrack"]["watch"] + b["permissionRequestTrack"]["hold"] != 54:
        errors.append("permissionRequestTrack breakdown mismatch")
    if b["contributionReportTrack"]["total"] + b["permissionRequestTrack"]["total"] != 79:
        errors.append("25 + 54 != 79")
    if b["duplicateItems"] != 0 or b["missingItems"] != 0:
        errors.append("duplicateItems or missingItems non-zero")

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
        "checkGroups": len(groups),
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
