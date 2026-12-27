#!/usr/bin/env python3
"""Offline verifier for post-public bug report intake copy EN/JA."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "post-public-bug-report-intake-copy-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["copyFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["copyFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    sections = manifest["sections"]
    if len(sections) != 6:
        errors.append(f"sections expected 6, got {len(sections)}")
    seen = set()
    for s in sections:
        sid = s["id"]
        if sid in seen:
            errors.append(f"duplicate section {sid}")
        seen.add(sid)
        if f"### {sid}:" not in en_text:
            errors.append(f"missing {sid} in EN")
        if f"### {sid}:" not in ja_text:
            errors.append(f"missing {sid} in JA")

    nulls = manifest["nullTokens9"]
    if len(nulls) != 9:
        errors.append(f"nullTokens9 expected 9, got {len(nulls)}")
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
    if num["before"] != "0/1" or num["after"] != "1/1" or num["liveBugIntakeActual"] != "0/1" or num["seoLiveActual"] != "0/6":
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
        "sections": len(sections),
        "nullTokens": len(nulls),
        "duplicates": 0,
        "missing": 0,
        "liveBugIntakeActual": num["liveBugIntakeActual"],
        "seoLiveActual": num["seoLiveActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
