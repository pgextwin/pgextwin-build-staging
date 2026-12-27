#!/usr/bin/env python3
"""Verifier for the remaining-10-docs candidate-apply slice (2 applied / 8 deferred)."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_pack(pack_dir: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = pack_dir / "manifest.json"
    if not manifest_path.exists():
        return ["missing manifest.json"]
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))

    # 1. Numerator invariants
    num = manifest.get("numeratorDelta", {})
    if (num.get("documentsAppliedBefore"), num.get("documentsDelta"), num.get("documentsAppliedAfter")) != (58, 2, 60):
        errors.append(f"unexpected document numerator delta: {num!r}")
    if (num.get("slotsAppliedBefore"), num.get("slotsDelta"), num.get("slotsAppliedAfter")) != (72, 2, 74):
        errors.append(f"unexpected slot numerator delta: {num!r}")
    if num.get("remainingDeferredDocuments") != 8 or num.get("remainingDeferredSlots") != 10:
        errors.append("remaining deferred counts must be 8 docs / 10 slots")
    if num.get("cleanProductionApplyMaintained") != "0/68":
        errors.append("cleanProductionApplyMaintained must remain '0/68'")

    # 2. Patch artifact hash & length
    patch_meta = manifest.get("patchArtifact", {})
    patch_path = pack_dir / patch_meta.get("relativePath", "")
    if not patch_path.exists():
        errors.append(f"missing patch file: {patch_path}")
    else:
        raw_patch = patch_path.read_bytes()
        if hashlib.sha256(raw_patch).hexdigest() != patch_meta.get("sha256"):
            errors.append("candidate.patch sha256 mismatch")
        if len(raw_patch) != patch_meta.get("byteLength"):
            errors.append("candidate.patch byteLength mismatch")

    # 3. Applied candidate documents (2 docs / 2 slots)
    applied = manifest.get("candidateAppliedDocuments", [])
    if len(applied) != 2:
        errors.append(f"expected 2 candidateAppliedDocuments, got {len(applied)}")

    ev = manifest.get("candidateEvidence", {})
    cand_sha = ev.get("candidateExeSha256", "")

    applied_doc_ids: set[str] = set()
    for doc in applied:
        doc_id = doc.get("docId", "")
        applied_doc_ids.add(doc_id)
        f_path = pack_dir / doc.get("candidateFileRelativePath", "")
        if not f_path.exists():
            errors.append(f"{doc_id}: missing candidate file {f_path}")
            continue
        text = f_path.read_text(encoding="utf-8")
        if _sha256(f_path) != doc.get("candidateAppliedSha256"):
            errors.append(f"{doc_id}: candidateAppliedSha256 mismatch")
        if cand_sha not in text:
            errors.append(f"{doc_id}: candidate CLI SHA-256 missing in text")
        if "296" not in text or "63" not in text:
            errors.append(f"{doc_id}: candidate inventory 63/296 missing in text")

        found_tokens = sorted(set(TOKEN_RE.findall(text)))
        expected_preserved = sorted(doc.get("preservedUnresolvedPlaceholders", []))
        if found_tokens != expected_preserved:
            errors.append(f"{doc_id}: preserved tokens mismatch: found={found_tokens} expected={expected_preserved}")
        for replaced in doc.get("candidateReplacedPlaceholders", []):
            if replaced in text:
                errors.append(f"{doc_id}: placeholder {replaced} was not replaced")

    # 4. Deferred documents (8 docs / 10 slots)
    deferred = manifest.get("deferredDocuments", [])
    if len(deferred) != 8:
        errors.append(f"expected 8 deferredDocuments, got {len(deferred)}")
    deferred_slots = sum(len(d.get("slots", [])) for d in deferred)
    if deferred_slots != 10:
        errors.append(f"expected 10 deferred slots, got {deferred_slots}")
    deferred_ids = {d.get("docId") for d in deferred}
    if applied_doc_ids & deferred_ids:
        errors.append(f"overlap between applied and deferred docIds: {applied_doc_ids & deferred_ids}")
    for d in deferred:
        if not d.get("unresolvedTokens") or not d.get("reason") or not d.get("resolutionCondition"):
            errors.append(f"deferred doc {d.get('docId')} missing unresolvedTokens/reason/resolutionCondition")

    # 5. Governance & private-prep leak check
    gov = manifest.get("governance", {})
    for flag in (
        "formalInclusionExecuted",
        "publicReleaseExecuted",
        "realSigningExecuted",
        "mergeExecuted",
        "repoMutationExecuted",
        "upstreamSendExecuted",
        "billingOrPaidActionExecuted",
    ):
        if gov.get(flag) is not False:
            errors.append(f"governance.{flag} must be False")
    if "private-prep" in json.dumps(manifest, ensure_ascii=False).lower():
        errors.append("manifest must not reference private-prep")

    return errors


def main() -> int:
    pack_dir = Path(__file__).resolve().parent
    errors = verify_pack(pack_dir)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print("OK: remaining10-docs-candidate-apply-slice-v1 verified (2 applied / 8 deferred, 0 errors).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
