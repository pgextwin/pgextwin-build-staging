#!/usr/bin/env python3
"""Offline verifier for Phase B pre-execution runbook final direct-input bundle."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "phase-b-pre-execution-runbook-final-manifest.json"


def verify_manifest(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.phase_b_pre_execution_runbook_final_direct_input.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")
    if manifest.get("noNewFormalGateOrDenominatorAdded") is not True:
        errors.append("noNewFormalGateOrDenominatorAdded must be True")

    num = manifest.get("numerator", {})
    if num.get("phaseBPreExecutionRunbookDirectInput", {}).get("after") != 1:
        errors.append("phaseBPreExecutionRunbookDirectInput.after must be 1")
    if num.get("phaseBCutoverActual", {}).get("actual") != 0:
        errors.append("phaseBCutoverActual.actual must stay 0")
    if num.get("g1OwnerFinalConfirmationActual", {}).get("actual") != 0:
        errors.append("g1OwnerFinalConfirmationActual.actual must stay 0")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")

    src = manifest.get("sourceReferencesAndDeltaFrom1417", {})
    if src.get("basePhaseBDirectInputPR", {}).get("pr") != 1417:
        errors.append("basePhaseBDirectInputPR must reference #1417")
    if src.get("preCutoverChecklistPR", {}).get("pr") != 1495:
        errors.append("preCutoverChecklistPR must reference #1495")
    if src.get("g1FinalUpdatePR", {}).get("pr") != 1497:
        errors.append("g1FinalUpdatePR must reference #1497")

    if manifest.get("placeholder12AlreadyDecidedNoRequestion", {}).get("reQuestioningForbidden") is not True:
        errors.append("placeholder12AlreadyDecidedNoRequestion.reQuestioningForbidden must be True")

    lines = manifest.get("lines", [])
    if len(lines) != 2:
        errors.append(f"expected 2 lines (BUILD_LINE, CATALOG_LINE), got {len(lines)}")
    lids = [ln.get("id") for ln in lines]
    if lids != ["BUILD_LINE", "CATALOG_LINE"]:
        errors.append(f"line IDs mismatch: {lids}")

    for ln in lines:
        lid = ln.get("id")
        for req_key in (
            "preExecutionReverification",
            "cutoverOrderSteps",
            "settingsVerification",
            "stopConditions",
            "rollbackSteps",
            "postExecutionReadback",
        ):
            if not ln.get(req_key):
                errors.append(f"{lid} missing {req_key}")

    if manifest.get("archive27Protection", {}).get("count") != 27:
        errors.append("archive27Protection.count must be 27")

    ntp = manifest.get("nullTokensPreservation", {})
    doc_tokens = ntp.get("documentNullTokens18", {})
    if len(doc_tokens) != 18:
        errors.append(f"expected 18 documentNullTokens18, got {len(doc_tokens)}")
    for tok, entry in doc_tokens.items():
        if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
            errors.append(f"doc token {tok} must be null / UNINJECTED_NULL")

    admin_items = ntp.get("adminPreflightNullObservations5", {})
    if len(admin_items) != 5:
        errors.append(f"expected 5 adminPreflightNullObservations5, got {len(admin_items)}")
    for name, entry in admin_items.items():
        if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
            errors.append(f"admin item {name} must be null / UNINJECTED_NULL")

    if manifest.get("nonOverlapWithDotLane", {}).get("dotLaneCliWorkDuplicated") is not False:
        errors.append("dotLaneCliWorkDuplicated must be False")

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    for fname in (
        "phase-b-pre-execution-runbook-final-manifest.json",
        "PHASE-B-PRE-EXECUTION-RUNBOOK-FINAL.md",
    ):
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

    print("PASS: Phase B pre-execution runbook final bundle (2 lines, 18 doc null tokens + 5 admin null items) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
