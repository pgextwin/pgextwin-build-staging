#!/usr/bin/env python3
"""Offline verifier for post-public compatibility/version inquiry first-response copy EN/JA."""
import json
import pathlib
import re
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "post-public-compatibility-version-inquiry-first-response-copy-manifest.json"
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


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
        if not item.get("resolveEn") or not item.get("resolveJa"):
            errors.append(f"missing resolution condition for {tok}")
        if tok not in en_text or tok not in ja_text:
            errors.append(f"missing null token {tok}")

    for name, txt in (("EN", en_text), ("JA", ja_text)):
        if "mailto:" in txt and "`mailto:`" not in txt:
            errors.append(f"raw mailto found in {name}")
        if EMAIL_PATTERN.search(txt):
            errors.append(f"email address found in {name}")
        if "Private Vulnerability Reporting" not in txt:
            errors.append(f"missing Private Vulnerability Reporting reference in {name}")
        if "Discussions" not in txt:
            errors.append(f"missing Discussions reference in {name}")

    if "7 days" not in en_text or "best effort" not in en_text.lower():
        errors.append("missing 7-day best-effort security reference in EN")
    if "7日以内" not in ja_text or "ベストエフォート" not in ja_text:
        errors.append("missing 7-day best-effort security reference in JA")

    num = manifest["numerator"]
    expected_num = {
        "before": "0/1",
        "after": "1/1",
        "liveCompatibilityResponseActual": "0/1",
        "liveAnnouncementActual": "0/1",
        "g1LiveConfirmedActual": "0/1",
        "phaseBLiveCutoverActual": "0/2",
        "seoLiveActual": "0/6",
        "upstreamApprovedActual": "0/79",
        "upstreamSentActual": "0/79",
    }
    for k, expected in expected_num.items():
        if num.get(k) != expected:
            errors.append(f"numerator.{k} expected {expected}, got {num.get(k)}")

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
        "liveCompatibilityResponseActual": num["liveCompatibilityResponseActual"],
        "seoLiveActual": num["seoLiveActual"],
        "upstreamApprovedActual": num["upstreamApprovedActual"],
        "upstreamSentActual": num["upstreamSentActual"],
    }


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
