#!/usr/bin/env python3
"""Offline verifier for Post-Public Feature Request Inquiry First-Response Copy (EN/JA) Direct-Input Pack."""

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "post-public-feature-request-inquiry-first-response-copy-manifest.json"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def verify_pack() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["files"]["enCopy"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["files"]["jaCopy"]).read_text(encoding="utf-8")
    readme_text = (BASE_DIR / manifest["files"]["readme"]).read_text(encoding="utf-8")

    # 1. Section symmetry & uniqueness (FR-01..FR-06)
    sections = manifest["sections"]
    ids = [s["id"] for s in sections]
    duplicates = len(ids) - len(set(ids))
    missing = 0

    for sec in sections:
        if f"## {sec['enHeading']}" not in en_text:
            missing += 1
        if f"## {sec['jaHeading']}" not in ja_text:
            missing += 1

    # 2. Null-maintained tokens check (strictly null + resolutionCondition + present in both EN & JA)
    null_entries = manifest["nullMaintainedTokens"]
    expected_tokens = [e["token"] for e in null_entries]
    if len(expected_tokens) != len(set(expected_tokens)):
        duplicates += len(expected_tokens) - len(set(expected_tokens))

    for entry in null_entries:
        if entry["value"] is not None:
            raise AssertionError(f"Token {entry['token']} must remain null, got {entry['value']!r}")
        if not entry.get("resolutionCondition"):
            raise AssertionError(f"Token {entry['token']} missing resolutionCondition")
        if entry["token"] not in en_text:
            missing += 1
        if entry["token"] not in ja_text:
            missing += 1

    found_en = set(TOKEN_RE.findall(en_text))
    found_ja = set(TOKEN_RE.findall(ja_text))
    expected_set = set(expected_tokens)
    if found_en != expected_set:
        raise AssertionError(f"EN token mismatch: {found_en ^ expected_set}")
    if found_ja != expected_set:
        raise AssertionError(f"JA token mismatch: {found_ja ^ expected_set}")

    # 3. No personal email / no mailto:
    for label, text in [("EN", en_text), ("JA", ja_text), ("README", readme_text)]:
        if "mailto:" in text.lower() and label != "README":
            raise AssertionError(f"Forbidden mailto: found in {label}")
        emails = EMAIL_RE.findall(text)
        if emails:
            raise AssertionError(f"Forbidden email address found in {label}: {emails}")

    # 4. Security 7-day best effort, 90-day deprecation policy & governance flags
    if "7 days" not in en_text or "7日以内" not in ja_text:
        raise AssertionError("Missing 7-day best-effort security initial response guidance")
    if "90-day" not in en_text or "90日前" not in ja_text:
        raise AssertionError("Missing 90-day deprecation notice policy")

    gov = manifest["governance"]
    if not gov.get("stagingDraftPrOnly"):
        raise AssertionError("stagingDraftPrOnly must be true")
    for k, v in gov.items():
        if k != "stagingDraftPrOnly" and v is not False:
            raise AssertionError(f"Governance flag {k} must be false, got {v!r}")

    if duplicates != 0 or missing != 0:
        raise AssertionError(f"Verification failed: duplicates={duplicates}, missing={missing}")

    counters = manifest["counters"]
    return {
        "status": "PASS",
        "sections": len(sections),
        "nullTokens": len(null_entries),
        "duplicates": duplicates,
        "missing": missing,
        "liveFeatureRequestResponseActual": counters["liveFeatureRequestResponseActual"],
        "seoLiveActual": counters["seoLiveActual"],
        "upstreamApprovedActual": counters["upstreamApprovedActual"],
        "upstreamSentActual": counters["upstreamSentActual"],
    }


def main() -> int:
    result = verify_pack()
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
