#!/usr/bin/env python3
"""Offline verifier for blocked multi_group_16 Batch 2 (8 docs / 10 slots) W2 patch bundle."""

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
DEFAULT_MANIFEST = HERE / "multi-group-batch2-8-w2-candidate-apply-patch-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:", re.IGNORECASE)

EXPECTED_REPOS = {
    "pgextwin/build-clean-candidate": 2,
    "pgextwin/catalog-clean-candidate": 8,
}
EXPECTED_BATCH_NULL_TOKENS = sorted(
    [
        "{{CLI_RELEASE_TAG}}",
        "{{CLI_RELEASE_VERSION}}",
        "{{CLI_VERSION}}",
        "{{EXIT_CODE_SPEC_URL}}",
        "{{JSON_SCHEMA_URL}}",
        "{{RELEASE_DATE}}",
        "{{RELEASE_TAG}}",
        "{{REVIEW_DATE}}",
        "{{SIGNED_FEED_ENDPOINT_URL}}",
    ]
)
EXPECTED_CROSS_REPO_SLOTS = {
    "pgextwin/catalog-clean-candidate:CHANGELOG.md",
    "pgextwin/catalog-clean-candidate:CHANGELOG_ja.md",
}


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

    if manifest.get("schema") != "pgextwin.clean_docs_multi_group_batch2_8_w2_candidate_apply_patch_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    cov = manifest.get("coverageSummary", {})
    if cov.get("uniqueDocuments") != 8:
        errors.append(f"expected 8 uniqueDocuments, got {cov.get('uniqueDocuments')}")
    if cov.get("totalWriteSlots") != 10:
        errors.append(f"expected 10 totalWriteSlots, got {cov.get('totalWriteSlots')}")
    if cov.get("byRepo") != EXPECTED_REPOS:
        errors.append(f"unexpected byRepo: {cov.get('byRepo')}")
    if cov.get("byApplyAction") != {"create": 10, "overwrite": 0}:
        errors.append(f"unexpected byApplyAction: {cov.get('byApplyAction')}")
    if cov.get("crossRepoLinkAdjustedSlotsCount") != 2:
        errors.append(
            f"expected 2 crossRepoLinkAdjustedSlotsCount, got {cov.get('crossRepoLinkAdjustedSlotsCount')}"
        )

    num = manifest.get("numerator", {})
    if num.get("combinedCandidateApplyPatchDirectInputDocs", {}).get("total") != 64:
        errors.append("combinedCandidateApplyPatchDirectInputDocs.total must be 64")
    if num.get("combinedCandidateApplyPatchDirectInputSlots", {}).get("total") != 80:
        errors.append("combinedCandidateApplyPatchDirectInputSlots.total must be 80")
    if num.get("multiGroup16CumulativeDirectInputDocs", {}).get("after") != 16:
        errors.append("multiGroup16CumulativeDirectInputDocs.after must be 16")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")
    if num.get("publicDocsReadyActual", {}).get("actual") != 14:
        errors.append("publicDocsReadyActual.actual must stay 14")

    gov = manifest.get("governance", {})
    for flag in [
        "liveApplyExecuted",
        "mergeExecuted",
        "formalInclusionExecuted",
        "publicationExecuted",
        "signingExecuted",
        "workflowDispatchExecuted",
        "repoAdminOperationExecuted",
        "upstreamSubmissionExecuted",
        "externalRegistrationExecuted",
    ]:
        if gov.get(flag) is not False:
            errors.append(f"governance.{flag} must be False, got {gov.get(flag)}")

    ntp = manifest.get("nullTokensPreservation", {})
    b2_tokens = sorted(ntp.get("batch2ExpectedNullTokens", []))
    if b2_tokens != EXPECTED_BATCH_NULL_TOKENS:
        errors.append(f"batch2ExpectedNullTokens mismatch: {b2_tokens}")

    ledger = ntp.get("full68DocsNullTokensLedger", {})
    if not isinstance(ledger, dict) or len(ledger) != 18:
        errors.append(f"full68DocsNullTokensLedger must be dict of 18 tokens, got {type(ledger).__name__} len={len(ledger) if isinstance(ledger, dict) else 'n/a'}")
    else:
        for token, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"ledger token {token} is not UNINJECTED_NULL/null")

    slots = manifest.get("writeSlots", [])
    if len(slots) != 10:
        errors.append(f"expected 10 writeSlots, got {len(slots)}")

    seen_slot_ids: set[str] = set()
    cross_repo_slots: set[str] = set()
    for slot in slots:
        sid = slot.get("slotId")
        if sid in seen_slot_ids:
            errors.append(f"duplicate slotId: {sid}")
        seen_slot_ids.add(sid)

        if slot.get("applyAction") != "create":
            errors.append(f"slot {sid} applyAction must be create")
        pre = slot.get("preimage", {})
        if pre.get("status") != "ABSENT" or pre.get("exists") is not False or pre.get("bytes") != 0:
            errors.append(f"slot {sid} preimage must be ABSENT/0B")

        if slot.get("crossRepoLinkAdjusted") is True:
            cross_repo_slots.add(sid)
            if slot.get("postimage", {}).get("sourcePR") != 1460:
                errors.append(f"cross-repo slot {sid} must have sourcePR=1460")
        else:
            if slot.get("postimage", {}).get("sourcePR") != 1453:
                errors.append(f"slot {sid} must have sourcePR=1453")

    if cross_repo_slots != EXPECTED_CROSS_REPO_SLOTS:
        errors.append(f"cross-repo adjusted slots mismatch: {sorted(cross_repo_slots)}")

    return errors


def verify_patches(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []
    patches = manifest.get("patches", {})
    for repo, info in patches.items():
        patch_path = bundle_dir / info["path"]
        if not patch_path.exists():
            errors.append(f"missing patch file for {repo}: {patch_path}")
            continue
        raw = patch_path.read_bytes()
        if len(raw) != info["bytes"]:
            errors.append(f"patch bytes mismatch for {repo}: {len(raw)} != {info['bytes']}")
        digest = sha256_bytes(raw)
        if digest != info["sha256"]:
            errors.append(f"patch sha256 mismatch for {repo}: {digest} != {info['sha256']}")
        text = raw.decode("utf-8")
        if MAILTO_RE.search(text):
            errors.append(f"forbidden mailto: found in patch for {repo}")
    return errors


def verify_slot_content(file_path: Path, slot: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sid = slot["slotId"]
    if not file_path.exists():
        return [f"missing postimage file for {sid}: {file_path}"]

    raw = file_path.read_bytes()
    post = slot["postimage"]
    if len(raw) != post["bytes"]:
        errors.append(f"{sid}: bytes mismatch ({len(raw)} != {post['bytes']})")
    digest = sha256_bytes(raw)
    if digest != post["sha256"]:
        errors.append(f"{sid}: sha256 mismatch ({digest} != {post['sha256']})")

    text = raw.decode("utf-8")
    ver = slot.get("verification", {})

    if ver.get("mailtoAllowed") is False and MAILTO_RE.search(text):
        errors.append(f"{sid}: forbidden mailto: detected")

    found_tokens = sorted(set(TOKEN_RE.findall(text)))
    expected_tokens = sorted(ver.get("expectedRemainingNullTokens", []))
    if found_tokens != expected_tokens:
        errors.append(f"{sid}: null token mismatch (found={found_tokens}, expected={expected_tokens})")

    for entry in ver.get("crossRepoAbsoluteUrls", []):
        url = entry["url"] if isinstance(entry, dict) else str(entry)
        if url not in text:
            errors.append(f"{sid}: missing expected cross-repo URL: {url}")

    return errors


def verify_applied_repo(repo_dir: Path, repo_name: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    slots = [s for s in manifest.get("writeSlots", []) if s["repo"] == repo_name]
    for slot in slots:
        errors.extend(verify_slot_content(repo_dir / slot["path"], slot))
    return errors


def verify_preimage(repo_dir: Path, repo_name: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    slots = [s for s in manifest.get("writeSlots", []) if s["repo"] == repo_name]
    for slot in slots:
        target = repo_dir / slot["path"]
        if target.exists():
            errors.append(f"preimage expected ABSENT but exists: {slot['slotId']}")
    return errors


def self_test_apply_in_temp(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []
    tmp_root = Path(tempfile.mkdtemp(prefix="verify_mg_b2_"))
    try:
        for repo_name, info in manifest.get("patches", {}).items():
            repo_dir = tmp_root / repo_name.split("/")[-1]
            repo_dir.mkdir(parents=True, exist_ok=True)
            init = run_git(repo_dir, "init")
            if init.returncode != 0:
                errors.append(f"git init failed for {repo_name}: {init.stderr}")
                continue
            patch_path = bundle_dir / info["path"]

            errors.extend(verify_preimage(repo_dir, repo_name, manifest))

            chk = run_git(repo_dir, "apply", "--check", str(patch_path))
            if chk.returncode != 0:
                errors.append(f"git apply --check failed for {repo_name}: {chk.stderr.strip()}")
                continue

            app = run_git(repo_dir, "apply", str(patch_path))
            if app.returncode != 0:
                errors.append(f"git apply failed for {repo_name}: {app.stderr.strip()}")
                continue

            errors.extend(verify_applied_repo(repo_dir, repo_name, manifest))

            rev_chk = run_git(repo_dir, "apply", "-R", "--check", str(patch_path))
            if rev_chk.returncode != 0:
                errors.append(f"git apply -R --check failed for {repo_name}: {rev_chk.stderr.strip()}")
                continue

            rev = run_git(repo_dir, "apply", "-R", str(patch_path))
            if rev.returncode != 0:
                errors.append(f"git apply -R failed for {repo_name}: {rev.stderr.strip()}")
                continue

            errors.extend(verify_preimage(repo_dir, repo_name, manifest))
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--repo", choices=["build", "catalog", "all"], default="all")
    parser.add_argument("--phase", choices=["manifest", "preimage", "postapply"], default="manifest")
    parser.add_argument("--target-dir", type=Path)
    parser.add_argument("--self-test-apply-in-temp", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    bundle_dir = args.manifest.resolve().parent

    errors: list[str] = []
    errors.extend(verify_manifest_structure(manifest))
    errors.extend(verify_patches(manifest, bundle_dir))

    if args.self_test_apply_in_temp:
        errors.extend(self_test_apply_in_temp(manifest, bundle_dir))

    if args.phase in {"preimage", "postapply"}:
        if not args.target_dir:
            errors.append("--target-dir is required for preimage/postapply")
        else:
            repo_map = {
                "build": ["pgextwin/build-clean-candidate"],
                "catalog": ["pgextwin/catalog-clean-candidate"],
                "all": ["pgextwin/build-clean-candidate", "pgextwin/catalog-clean-candidate"],
            }
            for repo_name in repo_map[args.repo]:
                if args.phase == "preimage":
                    errors.extend(verify_preimage(args.target_dir, repo_name, manifest))
                else:
                    errors.extend(verify_applied_repo(args.target_dir, repo_name, manifest))

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: multi_group_16 Batch 2 (8 docs / 10 slots) verification succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
