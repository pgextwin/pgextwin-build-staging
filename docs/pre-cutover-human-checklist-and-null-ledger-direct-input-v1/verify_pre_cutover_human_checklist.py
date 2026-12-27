#!/usr/bin/env python3
"""Offline verifier for pre-cutover human checklist and null token ledger direct-input bundle."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "pre-cutover-human-checklist-and-null-ledger-manifest.json"

EXPECTED_POINT_IDS = [
    "LICENSE_NOTICE",
    "SECRETS_HISTORY_INTERNAL_MEMO",
    "ORG_APPEARANCE_AND_SETTING_INHERITANCE",
    "PAGES_ACTIONS_BRANCH_PROTECTION",
    "ROLLBACK_PROCEDURE",
]
EXPECTED_EXISTING_PRS = [1444, 1459, 1464, 1469, 1472, 1477]


def verify_manifest(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.pre_cutover_human_checklist_and_null_ledger_direct_input.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    num = manifest.get("numerator", {})
    if num.get("preCutoverHumanChecklistAndNullLedgerDirectInput", {}).get("after") != 1:
        errors.append("preCutoverHumanChecklistAndNullLedgerDirectInput.after must be 1")
    if num.get("preCutoverInspectionActual", {}).get("actual") != 0:
        errors.append("preCutoverInspectionActual.actual must stay 0")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")
    if num.get("phaseBCutoverActual", {}).get("actual") != 0:
        errors.append("phaseBCutoverActual.actual must stay 0")

    refs = [r.get("pr") for r in manifest.get("existingMechanicalReferencesNotDuplicated", [])]
    if refs != EXPECTED_EXISTING_PRS:
        errors.append(f"existingMechanicalReferencesNotDuplicated mismatch: {refs}")

    points = manifest.get("points", [])
    if len(points) != 5:
        errors.append(f"expected 5 points, got {len(points)}")
    point_ids = [p.get("id") for p in points]
    if point_ids != EXPECTED_POINT_IDS:
        errors.append(f"point IDs mismatch: {point_ids}")

    for p in points:
        pid = p.get("id")
        if not p.get("existingObservedEvidence", {}).get("sourcePRs"):
            errors.append(f"point {pid} missing existingObservedEvidence.sourcePRs")
        if not p.get("preCutoverHumanChecks"):
            errors.append(f"point {pid} missing preCutoverHumanChecks")
        pfc = p.get("passFailCriteria", {})
        for k in ("pass", "fail", "holdOrNeedsDecision"):
            if not pfc.get(k):
                errors.append(f"point {pid} missing passFailCriteria.{k}")
        if not p.get("evidenceSpec") or not p.get("abortAndRollbackConditions"):
            errors.append(f"point {pid} missing evidenceSpec or abortAndRollbackConditions")

    doc_tokens = manifest.get("nullTokensLedger", {}).get("documentNullTokens18", {}).get("tokens", {})
    if not isinstance(doc_tokens, dict) or len(doc_tokens) != 18:
        errors.append(f"expected 18 document null tokens, got {len(doc_tokens) if isinstance(doc_tokens, dict) else 'n/a'}")
    else:
        for tok, entry in doc_tokens.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"doc token {tok} must be null / UNINJECTED_NULL")
            if not entry.get("resolutionCondition") or not entry.get("resolutionStage"):
                errors.append(f"doc token {tok} missing resolutionCondition or resolutionStage")
            if not isinstance(entry.get("affectedDocCount"), int) or entry["affectedDocCount"] <= 0:
                errors.append(f"doc token {tok} invalid affectedDocCount")

    admin_items = manifest.get("nullTokensLedger", {}).get("adminPreflightNullObservations5", {}).get("items", {})
    if not isinstance(admin_items, dict) or len(admin_items) != 5:
        errors.append(f"expected 5 admin preflight null observations, got {len(admin_items) if isinstance(admin_items, dict) else 'n/a'}")
    else:
        for name, entry in admin_items.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"admin item {name} must be null / UNINJECTED_NULL")

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if key.endswith(("Executed", "Reimplemented")) and val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    for fname in ("pre-cutover-human-checklist-and-null-ledger-manifest.json", "PRE-CUTOVER-HUMAN-INTEGRATED-CHECKLIST.md"):
        fpath = bundle_dir / fname
        if not fpath.exists():
            errors.append(f"missing companion file: {fname}")
            continue
        txt = fpath.read_text(encoding="utf-8")
        if re.search(r"mailto:[A-Za-z0-9._%+-]+@", txt, re.IGNORECASE):
            errors.append(f"forbidden personal mailto: address in {fname}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    errors = verify_manifest(manifest, args.manifest.resolve().parent)
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: pre-cutover human checklist (5 points) + null ledger (18 doc tokens + 5 admin items) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
