#!/usr/bin/env python3
"""Offline verifier for integrated 68-doc (84-slot) clean-apply final direct-input bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "integrated-68-docs-84-slots-final-direct-input-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:", re.IGNORECASE)

EXPECTED_BUNDLE_PRS = [1470, 1478, 1480, 1483, 1484, 1486, 1487, 1489, 1491]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=False,
    )


def verify_manifest_structure(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.clean_docs_68_patch_integration_final_direct_input_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    num = manifest.get("numerator", {})
    if num.get("integrated68DocsCleanApplyFinalDirectInput", {}).get("after") != 1:
        errors.append("integrated68DocsCleanApplyFinalDirectInput.after must be 1")
    if num.get("integratedCandidateApplyPatchDirectInputDocs", {}).get("actual") != 68:
        errors.append("integratedCandidateApplyPatchDirectInputDocs.actual must be 68")
    if num.get("integratedCandidateApplyPatchDirectInputSlots", {}).get("actual") != 84:
        errors.append("integratedCandidateApplyPatchDirectInputSlots.actual must be 84")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")
    if num.get("publicDocsReadyActual", {}).get("actual") != 14:
        errors.append("publicDocsReadyActual.actual must stay 14")

    cov = manifest.get("coverageSummary", {})
    if cov.get("uniqueDocuments") != 68:
        errors.append(f"expected 68 uniqueDocuments, got {cov.get('uniqueDocuments')}")
    if cov.get("totalWriteSlots") != 84:
        errors.append(f"expected 84 totalWriteSlots, got {cov.get('totalWriteSlots')}")
    if cov.get("duplicateSlotCount") != 0 or cov.get("missingSlotCount") != 0:
        errors.append("duplicateSlotCount and missingSlotCount must both be 0")
    if cov.get("byRepo") != {
        "pgextwin/build-clean-candidate": 24,
        "pgextwin/catalog-clean-candidate": 60,
    }:
        errors.append(f"unexpected byRepo: {cov.get('byRepo')}")
    if cov.get("byApplyAction") != {"create": 82, "overwrite": 2}:
        errors.append(f"unexpected byApplyAction: {cov.get('byApplyAction')}")
    if cov.get("byLang") != {"en": 34, "ja": 34}:
        errors.append(f"unexpected byLang: {cov.get('byLang')}")
    if cov.get("preservedNullTokenCount") != 18:
        errors.append(f"expected 18 preservedNullTokenCount, got {cov.get('preservedNullTokenCount')}")

    bundles = manifest.get("sourceReferences", {}).get("integratedPatchBundles", [])
    bundle_prs = [b.get("pr") for b in bundles]
    if bundle_prs != EXPECTED_BUNDLE_PRS:
        errors.append(f"integratedPatchBundles PR mismatch: {bundle_prs}")

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if key.endswith("Executed") and val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    ledger = manifest.get("nullTokensPreservation", {}).get("full68DocsNullTokensLedger", {})
    if not isinstance(ledger, dict) or len(ledger) != 18:
        errors.append(f"full68DocsNullTokensLedger must be dict of 18 tokens")
    else:
        for token, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"ledger token {token} is not UNINJECTED_NULL/null")

    slots = manifest.get("writeSlots", [])
    if len(slots) != 84:
        errors.append(f"expected 84 writeSlots, got {len(slots)}")

    orders = [s.get("applyOrder") for s in slots]
    if orders != list(range(1, 85)):
        errors.append("writeSlots applyOrder must be strictly 1..84 without gaps or duplicates")

    seen_sids: set[str] = set()
    seen_repo_paths: set[tuple[str, str]] = set()
    seen_docs: set[str] = set()
    observed_tokens: set[str] = set()
    for s in slots:
        sid = s.get("slotId")
        rp = (s.get("repo"), s.get("path"))
        if sid in seen_sids:
            errors.append(f"duplicate slotId: {sid}")
        seen_sids.add(sid)
        if rp in seen_repo_paths:
            errors.append(f"duplicate (repo, path): {rp}")
        seen_repo_paths.add(rp)
        seen_docs.add(s.get("docId"))
        for tok in s.get("expectedRemainingNullTokens", []):
            observed_tokens.add(tok)

    if len(seen_docs) != 68:
        errors.append(f"expected 68 unique docIds, got {len(seen_docs)}")
    if isinstance(ledger, dict) and sorted(observed_tokens) != sorted(ledger.keys()):
        errors.append("observed tokens across 84 slots do not match 18-token ledger")

    return errors


def verify_patches(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []
    patches = manifest.get("integratedPatches", {})
    for repo, info in patches.items():
        patch_path = bundle_dir / info["path"]
        if not patch_path.exists():
            errors.append(f"missing integrated patch for {repo}: {patch_path}")
            continue
        raw = patch_path.read_bytes()
        if len(raw) != info["bytes"]:
            errors.append(f"patch bytes mismatch for {repo}: {len(raw)} != {info['bytes']}")
        digest = sha256_bytes(raw)
        if digest != info["sha256"]:
            errors.append(f"patch sha256 mismatch for {repo}: {digest} != {info['sha256']}")
        text = raw.decode("utf-8")
        if MAILTO_RE.search(text):
            errors.append(f"forbidden mailto: found in integrated patch for {repo}")
    return errors


def verify_preimage(repo_dir: Path, repo_name: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    slots = [s for s in manifest.get("writeSlots", []) if s["repo"] == repo_name]
    for s in slots:
        target = repo_dir / s["path"]
        pre = s["preimage"]
        if pre["exists"]:
            if not target.exists():
                errors.append(f"preimage expected EXISTS but missing: {s['slotId']}")
                continue
            raw = target.read_bytes()
            if len(raw) != pre["bytes"] or sha256_bytes(raw) != pre["sha256"]:
                errors.append(f"preimage content mismatch for {s['slotId']}")
        else:
            if target.exists():
                errors.append(f"preimage expected ABSENT but exists: {s['slotId']}")
    return errors


def verify_slot_content(file_path: Path, slot: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sid = slot["slotId"]
    if not file_path.exists():
        return [f"missing postimage file for {sid}: {file_path}"]
    raw = file_path.read_bytes()
    if len(raw) != slot["postimageBytes"]:
        errors.append(f"{sid}: bytes mismatch ({len(raw)} != {slot['postimageBytes']})")
    if sha256_bytes(raw) != slot["postimageSha256"]:
        errors.append(f"{sid}: sha256 mismatch")
    text = raw.decode("utf-8")
    if MAILTO_RE.search(text):
        errors.append(f"{sid}: forbidden mailto: detected")
    found_tokens = sorted(set(TOKEN_RE.findall(text)))
    expected_tokens = sorted(slot.get("expectedRemainingNullTokens", []))
    if found_tokens != expected_tokens:
        errors.append(f"{sid}: null token mismatch (found={found_tokens}, expected={expected_tokens})")
    return errors


def verify_applied_repo(repo_dir: Path, repo_name: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    slots = [s for s in manifest.get("writeSlots", []) if s["repo"] == repo_name]
    for s in slots:
        errors.extend(verify_slot_content(repo_dir / s["path"], s))
    return errors


def self_test_catalog_apply_in_temp(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    """Full apply -> verify 60 slots -> reverse apply -> clean restore in a temp git repo."""
    errors: list[str] = []
    repo_name = "pgextwin/catalog-clean-candidate"
    info = manifest["integratedPatches"][repo_name]
    patch_path = bundle_dir / info["path"]
    tmp_root = Path(tempfile.mkdtemp(prefix="verify_int68_cat_"))
    try:
        init = run_git(tmp_root, "init")
        if init.returncode != 0:
            return [f"git init failed: {init.stderr}"]
        errors.extend(verify_preimage(tmp_root, repo_name, manifest))
        for args in [
            ("apply", "--check", str(patch_path)),
            ("apply", str(patch_path)),
        ]:
            res = run_git(tmp_root, *args)
            if res.returncode != 0:
                errors.append(f"git {' '.join(args)} failed: {res.stderr.strip()}")
                return errors
        errors.extend(verify_applied_repo(tmp_root, repo_name, manifest))
        for args in [
            ("apply", "-R", "--check", str(patch_path)),
            ("apply", "-R", str(patch_path)),
        ]:
            res = run_git(tmp_root, *args)
            if res.returncode != 0:
                errors.append(f"git {' '.join(args)} failed: {res.stderr.strip()}")
                return errors
        errors.extend(verify_preimage(tmp_root, repo_name, manifest))
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--repo", choices=["build", "catalog"], default="catalog")
    parser.add_argument("--phase", choices=["manifest", "preimage", "postapply"], default="manifest")
    parser.add_argument("--target-dir", type=Path)
    parser.add_argument("--self-test-catalog-in-temp", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    bundle_dir = args.manifest.resolve().parent

    errors: list[str] = []
    errors.extend(verify_manifest_structure(manifest))
    errors.extend(verify_patches(manifest, bundle_dir))

    if args.self_test_catalog_in_temp:
        errors.extend(self_test_catalog_apply_in_temp(manifest, bundle_dir))

    if args.phase in {"preimage", "postapply"}:
        if not args.target_dir:
            errors.append("--target-dir is required for preimage/postapply")
        else:
            repo_name = (
                "pgextwin/build-clean-candidate"
                if args.repo == "build"
                else "pgextwin/catalog-clean-candidate"
            )
            if args.phase == "preimage":
                errors.extend(verify_preimage(args.target_dir, repo_name, manifest))
            else:
                errors.extend(verify_applied_repo(args.target_dir, repo_name, manifest))

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: integrated 68-doc (84-slot, 18 null tokens) verification succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
