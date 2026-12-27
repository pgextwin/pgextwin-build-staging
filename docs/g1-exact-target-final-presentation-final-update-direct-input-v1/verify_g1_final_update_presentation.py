#!/usr/bin/env python3
"""Offline verifier for G1 exact target final-update presentation direct-input bundle."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "g1-exact-target-final-presentation-final-update-manifest.json"


def verify_manifest(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.g1_exact_target_final_presentation_final_update_direct_input.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    num = manifest.get("numerator", {})
    if num.get("g1FinalUpdatePresentationDirectInput", {}).get("after") != 1:
        errors.append("g1FinalUpdatePresentationDirectInput.after must be 1")
    if num.get("g1OwnerFinalConfirmationActual", {}).get("actual") != 0:
        errors.append("g1OwnerFinalConfirmationActual.actual must stay 0")
    if num.get("formalCombinedProductionSlots", {}).get("actual") != 296:
        errors.append("formalCombinedProductionSlots.actual must be 296")
    if num.get("formalNoticeClosure", {}).get("actual") != 83:
        errors.append("formalNoticeClosure.actual must be 83")
    if num.get("publicDocsIntegratedDirectInputDocs", {}).get("actual") != 68:
        errors.append("publicDocsIntegratedDirectInputDocs.actual must be 68")
    if num.get("publicDocsIntegratedDirectInputSlots", {}).get("actual") != 84:
        errors.append("publicDocsIntegratedDirectInputSlots.actual must be 84")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")
    if num.get("phaseBCutoverActual", {}).get("actual") != 0:
        errors.append("phaseBCutoverActual.actual must stay 0")

    items = manifest.get("remaining10ItemsOrder", [])
    if len(items) != 10:
        errors.append(f"expected 10 remaining items, got {len(items)}")
    orders = [it.get("order") for it in items]
    if orders != list(range(1, 11)):
        errors.append(f"remaining10ItemsOrder orders mismatch: {orders}")
    ids = [it.get("id") for it in items]
    if len(set(ids)) != 10:
        errors.append("duplicate IDs in remaining10ItemsOrder")

    delta_prs = {d.get("pr") for d in manifest.get("deltaFromPriorG1Presentations", {}).get("newCompletedDirectInputsIntegratedSince1476", [])}
    for req_pr in (1493, 1494, 1495, 1496):
        if req_pr not in delta_prs:
            errors.append(f"missing post-#1476 integrated PR #{req_pr} in delta")

    if manifest.get("placeholder12AlreadyDecidedNoRequestion", {}).get("reQuestioningForbidden") is not True:
        errors.append("placeholder12AlreadyDecidedNoRequestion.reQuestioningForbidden must be True")

    opts = manifest.get("ownerDecisionOptionsNumbered", [])
    if len(opts) < 2:
        errors.append("expected at least 2 numbered owner decision questions")
    for q in opts:
        rec_cnt = sum(1 for o in q.get("options", []) if o.get("recommended") is True)
        if rec_cnt != 1:
            errors.append(f"question {q.get('questionId')} must have exactly 1 recommended option")

    et = manifest.get("g1ExactTargetsReverificationRequiredBeforeExecution", {})
    for key in ("buildLine", "catalogLine", "archive27Protection"):
        if not et.get(key, {}).get("mustReverifyBeforeExecution"):
            errors.append(f"exact target {key} missing mustReverifyBeforeExecution")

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

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    for fname in (
        "g1-exact-target-final-presentation-final-update-manifest.json",
        "G1-OWNER-FINAL-CONFIRMATION-PRESENTATION-FINAL-UPDATE.md",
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

    print("PASS: G1 final-update presentation bundle (10 remaining items, 18 doc null tokens + 5 admin null items) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
