#!/usr/bin/env python3
"""Offline & candidate-checkout verifier for the non-included 21 items catalog-clean-candidate patch bundle."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import pathlib
import re
import subprocess
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "not-included-21-catalog-clean-candidate-patch-manifest.json"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

FORBIDDEN_GLOBAL_TOKENS = ("{{", "}}", "mailto:", "pg_stat_kcache")
FORBIDDEN_NON_INCLUDED_IDS = (
    "pg_stat_kcache",
    "timescaledb",
    "hypopg",
    "pg_qualstats",
    "pg_permissions",
    "pg_squeeze",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def extract_non_included_section(text: str, lang: str) -> str:
    start_marker = "## Non-included" if lang == "en" else "## 非収録"
    end_marker = (
        "## Official builds under observation"
        if lang == "en"
        else "## 公式配布物の確認対象"
    )
    start = text.find(start_marker)
    end = text.find(end_marker)
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"Could not locate non-included section ({start_marker}..{end_marker})")
    return text[start:end]


def verify_manifest_and_patch(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    manifest_path = bundle_dir / "not-included-21-catalog-clean-candidate-patch-manifest.json"
    m = load_manifest(manifest_path)

    if m.get("schema") != "pgextwin.not-included-21-catalog-clean-candidate-apply-patch-bundle/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    pr = num["nonIncludedCandidateReflectionPatchReady"]
    if (pr["before"], pr["after"], pr["denominator"], pr["surfaceCount"], pr["itemSurfaceReflectionSlots"]) != (0, 21, 21, 4, 84):
        errors.append(f"unexpected patchReady numerator: {pr}")
    if (num["nonIncludedLiveDisplayed"]["actual"], num["nonIncludedLiveDisplayed"]["denominator"]) != (8, 29):
        errors.append("liveDisplayed must stay 8/29")
    if (num["nonIncludedLivePageSwitched"]["actual"], num["nonIncludedLivePageSwitched"]["denominator"]) != (0, 21):
        errors.append("livePageSwitched must stay 0/21")

    refs = m["sourceRefs"]
    if refs.get("applyDraftBundlePR") != 1433 or refs.get("candidateReflectionDirectInputPR") != 1468 or refs.get("enJaDisplayVerificationDirectInputPR") != 1474:
        errors.append("missing canonical source PR references (#1433/#1468/#1474)")

    cov = m["coverageSummary"]
    expected_cov = {
        "remaining21Count": 21,
        "enEntriesCount": 21,
        "jaEntriesCount": 21,
        "targetPatchedSurfaceFilesCount": 4,
        "itemSurfaceReflectionSlotsCount": 84,
        "existingDisplayed8Count": 8,
        "postCutoverTotalCount": 29,
        "duplicateIdCount": 0,
        "missingIdCount": 0,
        "overlapWithExisting8Count": 0,
        "overlapWithOfficialWatch5Count": 0,
        "overlapWithPgStatKcacheCount": 0,
    }
    for k, v in expected_cov.items():
        if cov.get(k) != v:
            errors.append(f"coverageSummary.{k} mismatch: got {cov.get(k)!r}, want {v!r}")

    # Governance checks
    gov = m["governance"]
    if not gov.get("draftOnly") or not gov.get("publicSafeFieldsOnly"):
        errors.append("draftOnly and publicSafeFieldsOnly must be true")
    for k, v in gov.items():
        if k in ("draftOnly", "publicSafeFieldsOnly"):
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    # Null preservation for unconfirmed fields
    null_pol = m["unconfirmedValuesNullPolicy"]
    for k in (
        "liveCutoverExecutedAtJst",
        "livePageSwitchPublishedAtJst",
        "livePagesDeploymentUrlAfterCutover",
        "livePostApplyCommitSha",
    ):
        if null_pol.get(k) is not None:
            errors.append(f"unconfirmedValuesNullPolicy.{k} must remain null")

    # Item checks
    items = m["items"]
    if len(items) != 21:
        errors.append(f"expected 21 items, got {len(items)}")
    seen_ids: set[str] = set()
    existing_8 = set(m["nonOverlapAnchors"]["existingDisplayed8Ids"])
    official_5 = set(m["nonOverlapAnchors"]["separateOfficialWatch5Ids"])
    for idx, it in enumerate(items, 1):
        iid = it["id"]
        if it["applyIndex"] != idx:
            errors.append(f"item {iid}: applyIndex={it['applyIndex']} != {idx}")
        if iid in seen_ids:
            errors.append(f"duplicate item id: {iid}")
        seen_ids.add(iid)
        if iid in existing_8:
            errors.append(f"item {iid} overlaps existingDisplayed8Ids")
        if iid in official_5 or iid == "pg_stat_kcache":
            errors.append(f"item {iid} overlaps forbidden/watch id")
        if not DATE_RE.match(it["lastReviewedOn"]):
            errors.append(f"item {iid}: invalid lastReviewedOn={it['lastReviewedOn']!r}")
        if not it["officialUrl"].startswith("https://"):
            errors.append(f"item {iid}: non-https officialUrl={it['officialUrl']!r}")
        if it["liveDisplayedActual"] is not False or it["livePageSwitchedActual"] is not False:
            errors.append(f"item {iid}: live flags must stay false")
        if it["patchReady"] is not True or it["enJaParityVerified"] is not True:
            errors.append(f"item {iid}: patchReady and enJaParityVerified must be true")
        fields_to_check = [
            it["displayName"]["en"],
            it["displayName"]["ja"],
            it["reason"]["en"],
            it["reason"]["ja"],
            it["officialUrl"],
            it["enLineRendered"],
            it["jaLineRendered"],
        ]
        joined = "\n".join(fields_to_check)
        for tok in FORBIDDEN_GLOBAL_TOKENS:
            if tok in joined:
                errors.append(f"item {iid}: contains forbidden token {tok!r}")

    # Patch file integrity
    pb = m["patchBundle"]
    patch_file = bundle_dir / pb["patchPath"]
    if not patch_file.is_file():
        errors.append(f"missing patch file: {patch_file}")
    else:
        patch_bytes = patch_file.read_bytes()
        if sha256_bytes(patch_bytes) != pb["patchSha256"]:
            errors.append("patchSha256 mismatch")
        if len(patch_bytes) != pb["patchBytes"]:
            errors.append("patchBytes mismatch")
        patch_text = patch_bytes.decode("utf-8")
        if len(patch_text.splitlines()) != pb["patchLines"]:
            errors.append("patchLines mismatch")
        for tok in FORBIDDEN_GLOBAL_TOKENS:
            if tok in patch_text:
                errors.append(f"patch contains forbidden token {tok!r}")
        for surf in pb["patchedSurfaces"]:
            if f"+++ b/{surf['destinationPath']}" not in patch_text:
                errors.append(f"patch missing target surface {surf['destinationPath']}")

    return errors


def verify_checkout(repo_dir: pathlib.Path, phase: str, bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors = verify_manifest_and_patch(bundle_dir)
    if errors:
        return errors

    m = load_manifest(bundle_dir / "not-included-21-catalog-clean-candidate-patch-manifest.json")
    pb = m["patchBundle"]

    # Always verify read-only seed preimage
    seed = pb["readOnlySeedPreimageCheck"]
    seed_path = repo_dir / seed["destinationPath"]
    if not seed_path.is_file():
        errors.append(f"missing seed file: {seed['destinationPath']}")
    else:
        sb = seed_path.read_bytes()
        if sha256_bytes(sb) != seed["sha256"] or len(sb) != seed["bytes"]:
            errors.append(f"seed preimage mismatch: {seed['destinationPath']}")

    if phase == "preimage":
        for surf in pb["patchedSurfaces"]:
            fp = repo_dir / surf["destinationPath"]
            if not fp.is_file():
                errors.append(f"missing preimage file: {surf['destinationPath']}")
                continue
            b = fp.read_bytes()
            if sha256_bytes(b) != surf["preimage"]["sha256"] or len(b) != surf["preimage"]["bytes"]:
                errors.append(f"preimage SHA/bytes mismatch: {surf['destinationPath']}")
        patch_file = bundle_dir / pb["patchPath"]
        proc = subprocess.run(
            ["git", "apply", "--check", str(patch_file)],
            cwd=repo_dir,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            errors.append(f"git apply --check failed: {proc.stderr.strip()}")
    elif phase == "postapply":
        items = m["items"]
        existing_8 = m["nonOverlapAnchors"]["existingDisplayed8Ids"]
        for surf in pb["patchedSurfaces"]:
            rel = surf["destinationPath"]
            lang = surf["lang"]
            is_html = rel.endswith(".html")
            fp = repo_dir / rel
            if not fp.is_file():
                errors.append(f"missing postapply file: {rel}")
                continue
            b = fp.read_bytes()
            if sha256_bytes(b) != surf["postimage"]["sha256"] or len(b) != surf["postimage"]["bytes"]:
                errors.append(f"postimage SHA/bytes mismatch: {rel}")
            text = b.decode("utf-8")
            if is_html and '<meta name="robots" content="noindex">' not in text:
                errors.append(f"noindex meta missing in {rel}")
            for tok in FORBIDDEN_GLOBAL_TOKENS:
                if tok in text:
                    errors.append(f"forbidden token {tok!r} found in {rel}")
            section = extract_non_included_section(text, lang)
            for forbidden_id in FORBIDDEN_NON_INCLUDED_IDS:
                if f"({forbidden_id})" in section:
                    errors.append(f"forbidden id {forbidden_id} leaked into non-included section of {rel}")
            for ex8 in existing_8:
                if f"({ex8})" not in section:
                    errors.append(f"existing 8 id {ex8} missing in {rel}")
            for it in items:
                expected = it["enLineRendered"] if lang == "en" else it["jaLineRendered"]
                if is_html:
                    expected = html.escape(expected, quote=True)
                count = section.count(expected)
                if count != 1:
                    errors.append(f"{rel}: expected exact 1 occurrence of {it['id']}, found {count}")
    else:
        errors.append(f"unknown phase: {phase}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify non-included 21 catalog-clean-candidate patch bundle.")
    parser.add_argument("--catalog-repo", type=pathlib.Path, default=None, help="Path to local catalog-clean-candidate checkout")
    parser.add_argument("--phase", choices=("preimage", "postapply"), default="preimage")
    args = parser.parse_args(argv)

    if args.catalog_repo is None:
        errors = verify_manifest_and_patch()
    else:
        errors = verify_checkout(args.catalog_repo, args.phase)

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    mode = "offline-manifest+patch" if args.catalog_repo is None else f"checkout-{args.phase}"
    print(f"PASS ({mode}): 21/21 items, 4 surfaces (84 slots), 0 duplicates, 0 missing, governance intact.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
