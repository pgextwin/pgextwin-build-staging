#!/usr/bin/env python3
"""Offline verifier for remaining 4 public docs (terms EN/JA + troubleshooting EN/JA) W2 patch bundle."""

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
DEFAULT_MANIFEST = HERE / "remaining-4-w2-candidate-apply-patch-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:", re.IGNORECASE)

EXPECTED_BY_REPO = {
    "pgextwin/build-clean-candidate": 0,
    "pgextwin/catalog-clean-candidate": 4,
}
EXPECTED_REM4_NULL_TOKENS = ["{{DISCUSSIONS_URL}}", "{{EFFECTIVE_DATE}}"]
EXPECTED_SLOT_IDS = [
    "pgextwin/catalog-clean-candidate:site/en/docs/terms.md",
    "pgextwin/catalog-clean-candidate:site/en/docs/troubleshooting.md",
    "pgextwin/catalog-clean-candidate:site/ja/docs/terms.md",
    "pgextwin/catalog-clean-candidate:site/ja/docs/troubleshooting.md",
]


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

    if manifest.get("schema") != "pgextwin.clean_docs_remaining_4_w2_candidate_apply_patch_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    cov = manifest.get("coverageSummary", {})
    if cov.get("uniqueDocuments") != 4:
        errors.append(f"expected 4 uniqueDocuments, got {cov.get('uniqueDocuments')}")
    if cov.get("totalWriteSlots") != 4:
        errors.append(f"expected 4 totalWriteSlots, got {cov.get('totalWriteSlots')}")
    if cov.get("byRepo") != EXPECTED_BY_REPO:
        errors.append(f"unexpected byRepo: {cov.get('byRepo')}")
    if cov.get("byApplyAction") != {"create": 4, "overwrite": 0}:
        errors.append(f"unexpected byApplyAction: {cov.get('byApplyAction')}")

    num = manifest.get("numerator", {})
    if num.get("combinedCandidateApplyPatchDirectInputDocs", {}).get("total") != 68:
        errors.append("combinedCandidateApplyPatchDirectInputDocs.total must be 68")
    if num.get("combinedCandidateApplyPatchDirectInputSlots", {}).get("total") != 84:
        errors.append("combinedCandidateApplyPatchDirectInputSlots.total must be 84")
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
        "githubFeatureToggleExecuted",
        "earlySeoOrOutreachExecuted",
    ]:
        if gov.get(flag) is not False:
            errors.append(f"governance.{flag} must be False, got {gov.get(flag)}")

    ntp = manifest.get("nullTokensPreservation", {})
    rem4_tokens = sorted(ntp.get("remaining4ExpectedNullTokens", []))
    if rem4_tokens != EXPECTED_REM4_NULL_TOKENS:
        errors.append(f"remaining4ExpectedNullTokens mismatch: {rem4_tokens}")

    ledger = ntp.get("full68DocsNullTokensLedger", {})
    if not isinstance(ledger, dict) or len(ledger) != 18:
        errors.append(f"full68DocsNullTokensLedger must be dict of 18 tokens, got len={len(ledger) if isinstance(ledger, dict) else 'n/a'}")
    else:
        for token, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"ledger token {token} is not UNINJECTED_NULL/null")

    slots = manifest.get("writeSlots", [])
    if len(slots) != 4:
        errors.append(f"expected 4 writeSlots, got {len(slots)}")

    slot_ids = [s.get("slotId") for s in slots]
    if sorted(slot_ids) != sorted(EXPECTED_SLOT_IDS):
        errors.append(f"slotIds mismatch: {slot_ids}")

    for slot in slots:
        sid = slot.get("slotId")
        if slot.get("applyAction") != "create":
            errors.append(f"slot {sid} applyAction must be create")
        pre = slot.get("preimage", {})
        if pre.get("status") != "ABSENT" or pre.get("exists") is not False or pre.get("bytes") != 0:
            errors.append(f"slot {sid} preimage must be ABSENT/0B")
        if slot.get("postimage", {}).get("sourcePR") != 1456:
            errors.append(f"slot {sid} must have sourcePR=1456")
        if "deprecation" in str(slot.get("docId", "")):
            errors.append(f"deprecation must not overlap with PR #1478: {sid}")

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
    tmp_root = Path(tempfile.mkdtemp(prefix="verify_rem4_"))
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
    parser.add_argument("--repo", choices=["catalog", "all"], default="all")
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
            repo_name = "pgextwin/catalog-clean-candidate"
            if args.phase == "preimage":
                errors.extend(verify_preimage(args.target_dir, repo_name, manifest))
            else:
                errors.extend(verify_applied_repo(args.target_dir, repo_name, manifest))

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: remaining 4 docs (4 write slots, 68/68 docs & 84/84 slots complete) verification succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
