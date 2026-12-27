#!/usr/bin/env python3
"""Validator for G1 exact target final confirmation input (v2)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

EXPECTED_ROLES = ("legacy_build", "clean_build", "legacy_catalog", "clean_catalog")
EXPECTED_TRANSITIONS = {
    "legacy_build": ("pgextwin/build", "pgextwin/build-dev", "private", "B-2", "BR-3"),
    "clean_build": ("pgextwin/build-clean-candidate", "pgextwin/build", "public", "B-3", "BR-2"),
    "legacy_catalog": ("pgextwin/catalog", "pgextwin/catalog-dev", "private", "C-2", "CR-3"),
    "clean_catalog": ("pgextwin/catalog-clean-candidate", "pgextwin/catalog", "public", "C-3", "CR-2"),
}


def validate_input(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if data.get("schema") != "pgextwin.g1-exact-target-input-refresh/v2":
        errors.append(f"unexpected schema: {data.get('schema')!r}")

    # 1. Exact four targets (build line + catalog line)
    targets = data.get("exactFourTargets", [])
    if len(targets) != 4:
        errors.append(f"expected 4 exact targets, got {len(targets)}")
    roles = [t.get("role") for t in targets]
    if tuple(roles) != EXPECTED_ROLES:
        errors.append(f"roles mismatch: {roles!r} != {list(EXPECTED_ROLES)!r}")

    target_ids: set[int] = set()
    for t in targets:
        role = t.get("role")
        cur = t.get("current", {})
        cond = t.get("conditionalPhaseBTarget", {})
        rb = t.get("rollbackBinding", {})
        repo_id = cur.get("repositoryId")
        if not isinstance(repo_id, int):
            errors.append(f"{role}: missing integer repositoryId")
        else:
            target_ids.add(repo_id)

        if role in EXPECTED_TRANSITIONS:
            exp_from, exp_to, exp_vis, exp_act, exp_rb = EXPECTED_TRANSITIONS[role]
            if cur.get("fullName") != exp_from:
                errors.append(f"{role}: current.fullName {cur.get('fullName')!r} != {exp_from!r}")
            if cond.get("fullName") != exp_to:
                errors.append(f"{role}: target.fullName {cond.get('fullName')!r} != {exp_to!r}")
            if cond.get("visibility") != exp_vis:
                errors.append(f"{role}: target.visibility {cond.get('visibility')!r} != {exp_vis!r}")
            if cond.get("actionReference") != exp_act:
                errors.append(f"{role}: actionReference {cond.get('actionReference')!r} != {exp_act!r}")
            if rb.get("identityRestoreStep") != exp_rb:
                errors.append(f"{role}: identityRestoreStep {rb.get('identityRestoreStep')!r} != {exp_rb!r}")
        if cond.get("executed") is not False:
            errors.append(f"{role}: conditionalPhaseBTarget.executed must be False")
        if cond.get("ownerG1Selection") is not None:
            errors.append(f"{role}: ownerG1Selection must remain null")
        if cur.get("archived") is not False:
            errors.append(f"{role}: current.archived must be False")

    if len(target_ids) != 4:
        errors.append(f"expected 4 distinct target repositoryIds, got {len(target_ids)}")

    # 2. Archive 27 protection
    arch = data.get("archive27Handling", {})
    rows = arch.get("rows", [])
    if arch.get("expectedCount") != 27 or len(rows) != 27:
        errors.append(f"expected 27 archive rows, got expectedCount={arch.get('expectedCount')} rows={len(rows)}")
    arch_ids: set[int] = set()
    arch_names: set[str] = set()
    for row in rows:
        rid = row.get("repositoryId")
        name = row.get("currentName")
        if not isinstance(rid, int):
            errors.append(f"archive row missing integer repositoryId: {row!r}")
        else:
            arch_ids.add(rid)
        if not isinstance(name, str) or not name.startswith("pgextwin/"):
            errors.append(f"archive row invalid currentName: {name!r}")
        else:
            arch_names.add(name)
        if row.get("currentVisibility") != "public" or row.get("currentArchived") is not True:
            errors.append(f"archive row {name}: must be public & archived")
        if row.get("phaseBDisposition") != "excluded_from_phase_b_mutations":
            errors.append(f"archive row {name}: invalid phaseBDisposition")
        if row.get("actualOperation") is not False:
            errors.append(f"archive row {name}: actualOperation must be False")
        if row.get("separateLaterArchiveDecision") is not None:
            errors.append(f"archive row {name}: separateLaterArchiveDecision must remain null")

    if len(arch_ids) != 27 or len(arch_names) != 27:
        errors.append(f"archive rows must have 27 unique ids/names (ids={len(arch_ids)}, names={len(arch_names)})")
    if target_ids & arch_ids:
        errors.append(f"overlap between 4 mutation targets and archive27: {sorted(target_ids & arch_ids)}")

    # 3. Candidate readiness state & preserved counters
    readiness = data.get("candidateReadinessState", {})
    if readiness.get("publicDocsCandidateApplied") != {"documents": "58/68", "placements": "72/84"}:
        errors.append("publicDocsCandidateApplied must be 58/68 docs and 72/84 placements")
    if readiness.get("publicDocsEnJaLinkDisplayAudit", {}).get("status") != "1/1" or readiness.get("publicDocsEnJaLinkDisplayAudit", {}).get("pr") != 1597:
        errors.append("publicDocsEnJaLinkDisplayAudit must be 1/1 via PR #1597")
    if readiness.get("notIncluded29CandidateDisplayAudit", {}).get("status") != "1/1" or readiness.get("notIncluded29CandidateDisplayAudit", {}).get("pr") != 1599:
        errors.append("notIncluded29CandidateDisplayAudit must be 1/1 via PR #1599")
    if readiness.get("preCutoverInspection", {}).get("status") != "1/1" or readiness.get("preCutoverInspection", {}).get("prs") != [1593, 1594]:
        errors.append("preCutoverInspection must be 1/1 via PRs [1593, 1594]")

    g1 = data.get("g1Status", {})
    if g1.get("g1InputUpdate") != "0/1->1/1":
        errors.append(f"g1InputUpdate must be '0/1->1/1', got {g1.get('g1InputUpdate')!r}")
    if g1.get("g1ActualOwnerConfirmation") != "0/1":
        errors.append("g1ActualOwnerConfirmation must remain '0/1'")
    if g1.get("phaseBActualExecution") != "0/2":
        errors.append("phaseBActualExecution must remain '0/2'")
    if g1.get("currentOwnerSelection") is not None:
        errors.append("currentOwnerSelection must remain null")

    preserved = data.get("preservedActualCounters", {})
    expected_preserved = {
        "cleanMainDocsApplied": "0/68",
        "notIncludedLiveDisplay": "8/29",
        "notIncludedLivePageCutover": "0/21",
        "g1ActualOwnerConfirmation": "0/1",
        "phaseBActualExecution": "0/2",
        "upstreamSent": "0/79",
    }
    for k, v in expected_preserved.items():
        if preserved.get(k) != v:
            errors.append(f"preservedActualCounters.{k} must be {v!r}, got {preserved.get(k)!r}")

    # 4. Governance & non-execution invariants
    gov = data.get("governance", {})
    for flag in (
        "noRepositoryMutation",
        "noActualRename",
        "noVisibilityChange",
        "noDelete",
        "noMerge",
        "noPublication",
        "noSigning",
        "noRelease",
        "noUpstreamSend",
        "noPrivatePrepLeak",
    ):
        if gov.get(flag) is not True:
            errors.append(f"governance.{flag} must be True")

    # 5. No private-prep reference leak
    serialized = json.dumps(data, ensure_ascii=False).lower()
    if "private-prep" in serialized:
        errors.append("serialized payload must not mention private-prep")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate G1 exact target input refresh v2 JSON.")
    ap.add_argument("path", help="Path to g1-exact-target-input-v2.json")
    args = ap.parse_args()
    data = json.loads(Path(args.path).read_text(encoding="utf-8"))
    errors = validate_input(data)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print("OK: G1 exact target input v2 passed all validations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
