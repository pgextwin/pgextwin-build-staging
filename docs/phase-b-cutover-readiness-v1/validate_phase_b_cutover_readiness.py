#!/usr/bin/env python3
"""Validator for phase_b_cutover_readiness (Phase B input convergence v1).

Validates convergence JSON invariants only; does NOT duplicate dot-side settings comparators (#1596/#1598).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REQUIRED_SOURCE_PRS = (1593, 1594, 1595, 1596, 1597, 1598, 1599, 1601, 1602, 1604, 1606, 1607)


def validate_readiness(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if data.get("schema") != "pgextwin.phase-b-cutover-readiness/v1":
        errors.append(f"unexpected schema: {data.get('schema')!r}")

    st = data.get("status", {})
    if st.get("phaseBInputConvergence") != "0/1->1/1":
        errors.append("phaseBInputConvergence must be '0/1->1/1'")
    if st.get("g1ActualOwnerConfirmation") != "0/1":
        errors.append("g1ActualOwnerConfirmation must remain '0/1'")
    if st.get("phaseBActualCutover") != "0/2":
        errors.append("phaseBActualCutover must remain '0/2'")

    # Exact targets: 2 build + 2 catalog + 27 archive (no overlap)
    et = data.get("exactTargets", {})
    four = et.get("fourTargets", [])
    if len(four) != 4:
        errors.append(f"expected 4 exact targets, got {len(four)}")
    four_ids = {t.get("repositoryId") for t in four}
    if len(four_ids) != 4:
        errors.append("fourTargets must have 4 distinct repositoryIds")

    id_by_role = {t.get("role"): t.get("repositoryId") for t in four}
    if id_by_role.get("clean_build") != 1512723678:
        errors.append("clean_build repositoryId must be 1512723678")
    if id_by_role.get("clean_catalog") != 1512723737:
        errors.append("clean_catalog repositoryId must be 1512723737")

    for t in four:
        if t.get("executed") is not False:
            errors.append(f"{t.get('role')}: executed must be False")

    arch = et.get("archive27", {})
    arch_rows = arch.get("rows", [])
    if arch.get("count") != 27 or len(arch_rows) != 27:
        errors.append(f"expected 27 archive rows, got count={arch.get('count')} rows={len(arch_rows)}")
    arch_ids = {r.get("repositoryId") for r in arch_rows}
    if len(arch_ids) != 27:
        errors.append("archive27 rows must have 27 distinct repositoryIds")
    if four_ids & arch_ids:
        errors.append(f"overlap between fourTargets and archive27: {sorted(four_ids & arch_ids)}")
    for r in arch_rows:
        if r.get("phaseBDisposition") != "excluded_from_phase_b_mutations":
            errors.append(f"archive {r.get('fullName')} must be excluded_from_phase_b_mutations")
        if r.get("actualOperation") is not False:
            errors.append(f"archive {r.get('fullName')} actualOperation must be False")

    # Source PR bindings (must include dot-side #1596/#1598 and #1595/#1601/#1602/#1604/#1606/#1607)
    bindings = {b.get("pr"): b for b in data.get("inputSourceBindings", [])}
    for pr_num in REQUIRED_SOURCE_PRS:
        if pr_num not in bindings:
            errors.append(f"missing required source PR binding #{pr_num}")
        elif not bindings[pr_num].get("head"):
            errors.append(f"source PR #{pr_num} missing head SHA")

    # Measured counters
    mc = data.get("measuredCounters", {})
    if mc.get("publicDocsCandidateApplied") != {"documents": "60/68", "placements": "74/84", "remainingDocuments": 8, "remainingPlacements": 10}:
        errors.append("publicDocsCandidateApplied must match 60/68 docs, 74/84 placements, 8/10 remaining")
    if mc.get("cleanMainDocsApplied") != "0/68":
        errors.append("cleanMainDocsApplied must remain '0/68'")
    if mc.get("notIncludedLiveDisplay") != "8/29" or mc.get("notIncludedLivePageCutover") != "0/21":
        errors.append("notIncluded live display 8/29 and live page cutover 0/21 must be maintained")
    if mc.get("cliCandidateCompletion") != "0/1":
        errors.append("cliCandidateCompletion must remain '0/1'")
    if mc.get("centralReceiptsUncovered") != {"slots": 46, "extensions": 11}:
        errors.append("centralReceiptsUncovered must be 46 slots / 11 extensions")

    # Unmet existing items (exact 6, no new gate/denominator)
    unmet = data.get("unmetExistingItems", [])
    if len(unmet) != 6:
        errors.append(f"expected 6 unmetExistingItems, got {len(unmet)}")

    # Owner decision options (Q1, numbered 1..3, currentOwnerSelection=null)
    od = data.get("ownerDecision", {})
    if od.get("questionId") != "Q1" or od.get("currentOwnerSelection") is not None:
        errors.append("ownerDecision must be Q1 with currentOwnerSelection=null")
    opts = od.get("options", [])
    if [o.get("number") for o in opts] != [1, 2, 3]:
        errors.append("ownerDecision options must be numbered [1, 2, 3]")

    # Execution order & rollback conditions
    eo = data.get("executionOrder", [])
    if [x.get("line") for x in eo] != ["BUILD_LINE", "CATALOG_LINE"]:
        errors.append("executionOrder must be BUILD_LINE then CATALOG_LINE")
    rb = data.get("rollbackConditions", {})
    if not rb.get("immediateTriggers") or not rb.get("restoreStepsByLine"):
        errors.append("rollbackConditions must define immediateTriggers and restoreStepsByLine")

    # Governance
    gov = data.get("governance", {})
    for flag in (
        "noNewGateOrDenominator",
        "noDuplicateSettingsComparator",
        "noActualCutover",
        "noRename",
        "noVisibilityChange",
        "noDelete",
        "noMerge",
        "noPublication",
        "noRealSigning",
        "noSeo",
        "noUpstreamSend",
        "noPrivatePrepLeak",
    ):
        if gov.get(flag) is not True:
            errors.append(f"governance.{flag} must be True")

    if "private-prep" in json.dumps(data, ensure_ascii=False).lower():
        errors.append("payload must not reference private-prep")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate phase-b-cutover-readiness.json.")
    ap.add_argument("path")
    args = ap.parse_args()
    data = json.loads(Path(args.path).read_text(encoding="utf-8"))
    errors = validate_readiness(data)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print("OK: phase-b-cutover-readiness.json passed all validations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
