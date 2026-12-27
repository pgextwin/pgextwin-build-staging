#!/usr/bin/env python3
"""Offline verifier for clean-docs-68 EN/JA link & display human checklist direct input."""
import json
import pathlib
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "clean-docs-68-en-ja-link-display-human-checklist-manifest.json"


def verify() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    en_text = (BASE_DIR / manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
    ja_text = (BASE_DIR / manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    errors = []

    counts = manifest["counts"]
    if counts["totalDocuments"] != 68:
        errors.append(f"totalDocuments expected 68, got {counts['totalDocuments']}")
    if counts["totalThemes"] != 34:
        errors.append(f"totalThemes expected 34, got {counts['totalThemes']}")
    if counts["totalWriteSlots"] != 84:
        errors.append(f"totalWriteSlots expected 84, got {counts['totalWriteSlots']}")
    if counts["buildGithubMarkdownSlots"] + counts["catalogGithubMarkdownSlots"] + counts["catalogWebsiteDocsSlots"] != 84:
        errors.append("surface slot sum != 84")
    if counts["enSlots"] != 42 or counts["jaSlots"] != 42:
        errors.append("EN/JA slot split must be 42/42")
    if counts["crossRepoShared2RepoCatalogSlots"] != 8 or counts["crossRepoMeasuredAbsoluteUrls"] != 28:
        errors.append("cross-repo counts must be 8 slots / 28 measured URLs")
    if counts["duplicateDocIds"] != 0 or counts["missingDocIds"] != 0:
        errors.append("duplicateDocIds and missingDocIds must be 0")

    themes = manifest["canonical34Themes"]
    if len(themes) != 34:
        errors.append(f"canonical34Themes length expected 34, got {len(themes)}")
    seen_themes = set()
    seen_docs = set()
    slot_sum = 0
    for t in themes:
        tid = t["themeId"]
        if tid in seen_themes:
            errors.append(f"duplicate themeId: {tid}")
        seen_themes.add(tid)
        for doc_id in (t["enDocId"], t["jaDocId"]):
            if doc_id in seen_docs:
                errors.append(f"duplicate docId: {doc_id}")
            seen_docs.add(doc_id)
            if doc_id not in en_text:
                errors.append(f"missing docId in EN checklist: {doc_id}")
            if doc_id not in ja_text:
                errors.append(f"missing docId in JA checklist: {doc_id}")
        slot_sum += t["slotCount"]
    if len(seen_docs) != 68:
        errors.append(f"unique docIds expected 68, got {len(seen_docs)}")
    if slot_sum != 84:
        errors.append(f"theme slotCount sum expected 84, got {slot_sum}")

    groups = manifest["checkGroups"]
    if len(groups) != 7:
        errors.append(f"checkGroups expected 7, got {len(groups)}")
    for g in groups:
        gid = g["id"]
        if f"### {gid}:" not in en_text:
            errors.append(f"missing check group {gid} in EN checklist")
        if f"### {gid}:" not in ja_text:
            errors.append(f"missing check group {gid} in JA checklist")

    if len(manifest["docNullTokens18"]) != 18:
        errors.append("docNullTokens18 must have 18 items")
    for item in manifest["docNullTokens18"]:
        if item["value"] is not None:
            errors.append(f"docNullToken not null: {item['token']}")
        if item["token"] not in en_text or item["token"] not in ja_text:
            errors.append(f"docNullToken missing from checklist: {item['token']}")

    if len(manifest["checklistNullTokens8"]) != 8:
        errors.append("checklistNullTokens8 must have 8 items")
    for item in manifest["checklistNullTokens8"]:
        if item["value"] is not None:
            errors.append(f"checklistNullToken not null: {item['token']}")
        if item["token"] not in en_text or item["token"] not in ja_text:
            errors.append(f"checklistNullToken missing from checklist: {item['token']}")

    for text_name, text_val in (("EN", en_text), ("JA", ja_text)):
        if "mailto:" in text_val and "`mailto:`" not in text_val:
            errors.append(f"unexpected raw mailto in {text_name}")

    num = manifest["numerator"]
    if num["before"] != "0/1" or num["after"] != "1/1" or num["cleanApplyActual"] != "0/68":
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
        "documents": len(seen_docs),
        "themes": len(seen_themes),
        "slots": slot_sum,
        "checkGroups": len(groups),
        "crossRepoMeasuredUrls": counts["crossRepoMeasuredAbsoluteUrls"],
        "docNullTokens": len(manifest["docNullTokens18"]),
        "checklistNullTokens": len(manifest["checklistNullTokens8"]),
        "duplicates": 0,
        "missing": 0,
        "cleanApplyActual": num["cleanApplyActual"],
    }


if __name__ == "__main__":
    try:
        res = verify()
        print(json.dumps(res, ensure_ascii=False))
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
