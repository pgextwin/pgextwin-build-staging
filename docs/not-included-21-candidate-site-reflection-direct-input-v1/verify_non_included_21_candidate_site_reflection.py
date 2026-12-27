#!/usr/bin/env python3
"""Offline mechanical verifier for the 21 remaining non-included items reflected on catalog-clean-candidate (EN/JA 4 surfaces + data seed)."""

import argparse
import json
import sys
from pathlib import Path


def verify_candidate_site(manifest: dict, catalog_dir: Path) -> dict:
    errors = []
    items_21 = manifest["items"]
    ids_21 = [it["id"] for it in items_21]
    existing_8 = manifest["nonOverlapAnchors"]["existingDisplayed8Ids"]
    watch_5 = manifest["nonOverlapAnchors"]["separateOfficialWatch5Ids"]
    expected_29 = set(ids_21) | set(existing_8)

    seed_path = catalog_dir / "site/data/not-included.json"
    if not seed_path.is_file():
        errors.append({"surface": "site/data/not-included.json", "check": "file_exists", "detail": "Missing canonical seed"})
    else:
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        entries = seed.get("items") or seed.get("entries") or (seed if isinstance(seed, list) else [])
        seed_ids = [e["id"] for e in entries if isinstance(e, dict) and "id" in e]
        if len(seed_ids) != len(set(seed_ids)):
            errors.append({"surface": "site/data/not-included.json", "check": "no_duplicates", "detail": "Duplicate IDs in seed"})
        if set(seed_ids) != expected_29:
            missing = sorted(expected_29 - set(seed_ids))
            extra = sorted(set(seed_ids) - expected_29)
            errors.append({"surface": "site/data/not-included.json", "check": "exact_29_ids", "detail": f"missing={missing}, extra={extra}"})
        if "pg_stat_kcache" in seed_ids:
            errors.append({"surface": "site/data/not-included.json", "check": "pg_stat_kcache_excluded", "detail": "pg_stat_kcache must not be in non-included 29"})
        for wid in watch_5:
            if wid in seed_ids:
                errors.append({"surface": "site/data/not-included.json", "check": "watch_5_excluded", "detail": f"Official watch item {wid} leaked into non-included 29"})

    surfaces = [
        ("site/en/index.html", "en"),
        ("site/ja/index.html", "ja"),
        ("README.md", "en"),
        ("README_ja.md", "ja"),
    ]
    checked_surfaces = 0
    for rel_path, lang in surfaces:
        p = catalog_dir / rel_path
        if not p.is_file():
            errors.append({"surface": rel_path, "check": "file_exists", "detail": f"Missing {rel_path}"})
            continue
        checked_surfaces += 1
        text = p.read_text(encoding="utf-8")
        if "mailto:" in text:
            errors.append({"surface": rel_path, "check": "no_personal_email", "detail": "mailto: detected"})
        if "pg_stat_kcache" in text:
            errors.append({"surface": rel_path, "check": "pg_stat_kcache_excluded", "detail": "pg_stat_kcache leaked into surface"})
        for it in items_21:
            if it["id"] not in text and it["displayName"][lang] not in text:
                errors.append({"surface": rel_path, "check": "item_present", "detail": f"Missing item {it['id']}"})
            if not it["officialUrl"].startswith("https://") or it["officialUrl"] not in text:
                errors.append({"surface": rel_path, "check": "official_url_present", "detail": f"Missing officialUrl for {it['id']}"})
        for eid in existing_8:
            if eid not in text:
                errors.append({"surface": rel_path, "check": "existing_8_preserved", "detail": f"Existing displayed item {eid} missing"})

    return {
        "passed": len(errors) == 0,
        "checkedSurfaces": checked_surfaces,
        "expectedSurfaces": 4,
        "verifiedRemaining21Count": len(items_21),
        "expectedPostCutoverTotal": 29,
        "errorCount": len(errors),
        "errors": errors,
    }


def main():
    ap = argparse.ArgumentParser(description="Verify non-included 21 candidate-site reflection across EN/JA 4 surfaces and data seed.")
    ap.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent / "candidate-site-reflection-21-direct-input-manifest.json")
    ap.add_argument("--catalog-dir", type=Path, required=True)
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    result = verify_candidate_site(manifest, args.catalog_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
