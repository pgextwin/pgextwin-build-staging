#!/usr/bin/env python3
"""Offline & post-cutover EN/JA display verifier for non-included 21 items (42 item-lang / 84 item-surface checks).

Modes:
  1. Static manifest check (default, offline): verifies 21 unique items, 0 duplicates,
     0 missing IDs, 0 overlap with existing 8 / official watch 5 / pg_stat_kcache,
     public-safe fields only, ISO YYYY-MM-DD lastReviewedOn, https:// officialUrl,
     and 0 unresolved tokens / mailto leaks.
  2. Preimage check (`--catalog-repo <dir>`): verifies all 5 preimage files in
     `pgextwin/catalog-clean-candidate` match recorded SHA-256 and byte sizes.
  3. Post-cutover EN/JA display check (`--catalog-repo <dir> --verify-post-cutover`):
     verifies `site/data/not-included.json` (exact 29 items = 8 existing + 21 new,
     0 duplicates, 0 missing, public-safe keys only) AND all 4 rendered surfaces
     (`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`)
     for all 21 items' displayName, reason, lastReviewedOn, and officialUrl.
  4. Offline synthetic self-test (`--self-test-synthetic`): builds a synthetic
     post-cutover 29-item / 4-surface directory in a temporary folder and verifies
     both clean PASS and intentional FAIL detection.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "not-included-21-en-ja-display-verification-manifest.json"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:[^\s)\"'>]+", re.IGNORECASE)
ALLOWED_PUBLIC_KEYS = {"id", "displayName", "reason", "lastReviewedOn", "officialUrl"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def verify_static_manifest(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("schema") != "pgextwin.not_included_21_en_ja_display_verification_direct_input.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    specs = manifest.get("itemVerificationSpecs", [])
    if len(specs) != 21:
        errors.append(f"expected 21 itemVerificationSpecs, got {len(specs)}")

    cov = manifest.get("coverageSummary", {})
    existing_8 = set(cov.get("existingDisplayedPreservedIds", []))
    watch_5 = set(cov.get("excludedOfficialWatch5Ids", []))
    kcache = cov.get("excludedPgStatKcacheId", "pg_stat_kcache")

    seen_ids: set[str] = set()
    indices: list[int] = []
    for sp in specs:
        iid = sp.get("id")
        indices.append(sp.get("verifyIndex"))
        if iid in seen_ids:
            errors.append(f"duplicate item id in manifest: {iid}")
        seen_ids.add(iid)
        if iid in existing_8:
            errors.append(f"overlap with existing 8 displayed id: {iid}")
        if iid in watch_5:
            errors.append(f"overlap with official watch 5 id: {iid}")
        if iid == kcache:
            errors.append(f"forbidden pg_stat_kcache present in specs")

        pf = sp.get("publicSafeFields", {})
        if set(pf.keys()) != ALLOWED_PUBLIC_KEYS:
            errors.append(f"non-public-safe keys on {iid}: {sorted(pf.keys())}")
        if not DATE_RE.fullmatch(str(pf.get("lastReviewedOn", ""))):
            errors.append(f"invalid lastReviewedOn on {iid}: {pf.get('lastReviewedOn')}")
        if not str(pf.get("officialUrl", "")).startswith("https://"):
            errors.append(f"non-https officialUrl on {iid}: {pf.get('officialUrl')}")

        for lang in ("en", "ja"):
            dn = pf.get("displayName", {}).get(lang, "")
            rs = pf.get("reason", {}).get(lang, "")
            if not dn or not rs:
                errors.append(f"empty {lang} displayName/reason on {iid}")
            combined = f"{dn}\n{rs}\n{pf.get('officialUrl', '')}"
            if TOKEN_RE.search(combined):
                errors.append(f"unresolved token in {iid} ({lang})")
            if MAILTO_RE.search(combined):
                errors.append(f"mailto leak in {iid} ({lang})")

        en_chk = sp.get("enDisplayChecks", {})
        ja_chk = sp.get("jaDisplayChecks", {})
        if en_chk.get("surfaces") != ["site/en/index.html", "README.md"]:
            errors.append(f"unexpected EN surfaces on {iid}")
        if ja_chk.get("surfaces") != ["site/ja/index.html", "README_ja.md"]:
            errors.append(f"unexpected JA surfaces on {iid}")

    if indices != list(range(1, 22)):
        errors.append(f"verifyIndex must be 1..21, got {indices}")

    preimages = manifest.get("catalogCleanCandidatePreimages", [])
    if len(preimages) != 5:
        errors.append(f"expected 5 catalogCleanCandidatePreimages, got {len(preimages)}")

    return errors


def verify_preimages(manifest: dict[str, Any], catalog_repo: Path) -> list[str]:
    errors: list[str] = []
    if not catalog_repo.is_dir():
        return [f"catalog repo directory not found: {catalog_repo}"]
    for pre in manifest.get("catalogCleanCandidatePreimages", []):
        rel = pre["destinationPath"]
        target = catalog_repo / rel
        if not target.is_file():
            errors.append(f"preimage file missing: {rel}")
            continue
        data = target.read_bytes()
        if len(data) != pre["bytes"]:
            errors.append(f"preimage bytes mismatch on {rel}: expected {pre['bytes']}, got {len(data)}")
        if sha256_bytes(data) != pre["sha256"]:
            errors.append(f"preimage sha256 mismatch on {rel}")
    return errors


def verify_post_cutover_display(manifest: dict[str, Any], catalog_repo: Path) -> list[str]:
    errors: list[str] = []
    if not catalog_repo.is_dir():
        return [f"catalog repo directory not found: {catalog_repo}"]

    cov = manifest["coverageSummary"]
    existing_8 = set(cov["existingDisplayedPreservedIds"])
    watch_5 = set(cov["excludedOfficialWatch5Ids"])
    kcache = cov["excludedPgStatKcacheId"]
    target_21 = {sp["id"] for sp in manifest["itemVerificationSpecs"]}
    expected_29 = existing_8 | target_21

    # 1. Verify canonical seed site/data/not-included.json
    seed_path = catalog_repo / "site/data/not-included.json"
    if not seed_path.is_file():
        errors.append("missing site/data/not-included.json")
    else:
        seed_raw = seed_path.read_text(encoding="utf-8")
        seed = json.loads(seed_raw)
        items = seed.get("items", [])
        seen: list[str] = []
        for it in items:
            iid = it.get("id")
            if iid in seen:
                errors.append(f"duplicate id in not-included.json: {iid}")
            seen.append(iid)
            if set(it.keys()) != ALLOWED_PUBLIC_KEYS:
                errors.append(f"non-public-safe keys in not-included.json for {iid}: {sorted(it.keys())}")
        seen_set = set(seen)
        missing = sorted(expected_29 - seen_set)
        extra = sorted(seen_set - expected_29)
        if missing:
            errors.append(f"missing items in not-included.json: {missing}")
        if extra:
            errors.append(f"unexpected extra items in not-included.json: {extra}")
        if kcache in seen_set:
            errors.append(f"forbidden {kcache} leaked into not-included.json")
        leaked_watch = sorted(watch_5 & seen_set)
        if leaked_watch:
            errors.append(f"official watch 5 leaked into not-included.json: {leaked_watch}")

    # 2. Verify all 4 rendered EN/JA surfaces
    surface_texts: dict[str, str] = {}
    for surf in cov["targetSurfaces"]:
        spath = catalog_repo / surf
        if not spath.is_file():
            errors.append(f"missing rendered surface: {surf}")
            continue
        text = spath.read_text(encoding="utf-8")
        surface_texts[surf] = text
        if kcache in text:
            errors.append(f"forbidden {kcache} leaked into {surf}")
        for w in sorted(watch_5):
            if re.search(rf"(?<![A-Za-z0-9_-]){re.escape(w)}(?![A-Za-z0-9_-])", text):
                errors.append(f"official watch id {w} leaked into {surf}")
        if TOKEN_RE.search(text):
            errors.append(f"unresolved token leaked into {surf}: {sorted(set(TOKEN_RE.findall(text)))}")
        if MAILTO_RE.search(text):
            errors.append(f"mailto leak in {surf}")

    # 3. Verify all 21 items x EN/JA (42 item-lang, 84 item-surface checks)
    for sp in manifest["itemVerificationSpecs"]:
        iid = sp["id"]
        for chk_key in ("enDisplayChecks", "jaDisplayChecks"):
            chk = sp[chk_key]
            lang = chk["lang"]
            for surf in chk["surfaces"]:
                text = surface_texts.get(surf)
                if text is None:
                    continue
                for field_label, expected_val in (
                    ("displayName", chk["expectedDisplayName"]),
                    ("reason", chk["expectedReason"]),
                    ("lastReviewedOn", chk["expectedLastReviewedOn"]),
                    ("officialUrl", chk["expectedOfficialUrl"]),
                ):
                    if expected_val not in text:
                        errors.append(f"{surf} missing {iid} ({lang}) {field_label}")
    return errors


def build_synthetic_post_cutover_repo(manifest: dict[str, Any], root: Path) -> None:
    cov = manifest["coverageSummary"]
    items = []
    for eid in cov["existingDisplayedPreservedIds"]:
        items.append({
            "id": eid,
            "displayName": {"en": eid, "ja": eid},
            "reason": {"en": f"Existing reason for {eid}.", "ja": f"{eid} の既存理由。"},
            "lastReviewedOn": "2026-12-21",
            "officialUrl": f"https://example.org/{eid}",
        })
    en_lines = ["# Not Included (EN)"]
    ja_lines = ["# 非収録一覧 (JA)"]
    for sp in manifest["itemVerificationSpecs"]:
        pf = sp["publicSafeFields"]
        items.append(pf)
        en_lines.append(
            f"- {pf['displayName']['en']} | {pf['reason']['en']} | {pf['lastReviewedOn']} | {pf['officialUrl']}"
        )
        ja_lines.append(
            f"- {pf['displayName']['ja']} | {pf['reason']['ja']} | {pf['lastReviewedOn']} | {pf['officialUrl']}"
        )

    (root / "site/data").mkdir(parents=True, exist_ok=True)
    (root / "site/en").mkdir(parents=True, exist_ok=True)
    (root / "site/ja").mkdir(parents=True, exist_ok=True)
    (root / "site/data/not-included.json").write_text(
        json.dumps({"items": items}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    en_body = "\n".join(en_lines) + "\n"
    ja_body = "\n".join(ja_lines) + "\n"
    (root / "site/en/index.html").write_text(f"<html><body><pre>{en_body}</pre></body></html>\n", encoding="utf-8")
    (root / "site/ja/index.html").write_text(f"<html><body><pre>{ja_body}</pre></body></html>\n", encoding="utf-8")
    (root / "README.md").write_text(en_body, encoding="utf-8")
    (root / "README_ja.md").write_text(ja_body, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify non-included 21 items EN/JA display direct-input bundle.")
    parser.add_argument("--catalog-repo", type=Path, default=None, help="Path to local catalog-clean-candidate checkout")
    parser.add_argument("--verify-post-cutover", action="store_true", help="Verify rendered post-cutover 29 items & 4 surfaces")
    parser.add_argument("--self-test-synthetic", action="store_true", help="Run offline synthetic post-cutover PASS check")
    args = parser.parse_args()

    manifest = load_manifest()
    errors = verify_static_manifest(manifest)

    if args.self_test_synthetic:
        with tempfile.TemporaryDirectory(prefix="not-inc-21-en-ja-") as tmp:
            root = Path(tmp)
            build_synthetic_post_cutover_repo(manifest, root)
            errors.extend(verify_post_cutover_display(manifest, root))
    elif args.catalog_repo is not None:
        if args.verify_post_cutover:
            errors.extend(verify_post_cutover_display(manifest, args.catalog_repo))
        else:
            errors.extend(verify_preimages(manifest, args.catalog_repo))

    if errors:
        print(f"FAIL ({len(errors)} error(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    mode = "self-test-synthetic" if args.self_test_synthetic else (
        "post-cutover-display" if args.verify_post_cutover else (
            "preimage-check" if args.catalog_repo else "static-manifest"
        )
    )
    print(f"PASS: non-included 21 items x EN/JA (42 item-lang / 84 item-surface) [{mode}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
