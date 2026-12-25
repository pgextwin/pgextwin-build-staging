#!/usr/bin/env python3
"""
Final unified coverage validator for all 6 true formal-integration blockers
from PR #631:
  - owner-decision (1):         HOLD-OWN-01
  - data-missing (2):           HOLD-DATA-01, HOLD-DATA-02
  - implementation-missing (1): HOLD-IMPL-03
  - live-check (2):             HOLD-LIVE-01, HOLD-LIVE-02

Integrates PR #631, #635, #639, #642, #645 (plus #615/#630 for HOLD-OWN-01)
to mechanically verify:
  1. Exact 6/6 partition (zero omissions, zero duplicates, zero unknown IDs,
     zero category drift).
  2. Every specialist validator & cross-audit proof is internally consistent,
     self-test passing, immutable, and free of remaining false-acceptance.
  3. Zero false-GO path: formalIntegrationAllowed is strictly False whenever
     any of the 6 blockers remains open or any deficiency is detected.

Strictly read-only. Does NOT touch any dot PRs. Verifies SHA-256 immutability
of all 11 tracked input files before and after execution.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

EXPECTED_TRUE_BLOCKERS: dict[str, str] = {
    "HOLD-OWN-01": "owner-decision",
    "HOLD-DATA-01": "data-missing",
    "HOLD-DATA-02": "data-missing",
    "HOLD-IMPL-03": "implementation-missing",
    "HOLD-LIVE-01": "live-check",
    "HOLD-LIVE-02": "live-check",
}
EXPECTED_CATEGORY_COUNTS: dict[str, int] = {
    "owner-decision": 1,
    "data-missing": 2,
    "implementation-missing": 1,
    "live-check": 2,
}


def is_non_negative_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def is_positive_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val > 0


def norm_key(val: Any) -> str:
    return str(val).strip().lower()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_true_blockers_6_coverage(
    *,
    pr631_holds_path: Path,
    pr631_summary_path: Path,
    pr635_summary_path: Path,
    pr635_cross_path: Path,
    pr639_summary_path: Path,
    pr639_cross_path: Path,
    pr642_summary_path: Path,
    pr645_summary_path: Path,
    pr645_cross_path: Path,
    pr615_packet_path: Path,
    pr630_hold_path: Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    tracked_named = [
        ("pr631_deduplicated_holds", pr631_holds_path),
        ("pr631_summary", pr631_summary_path),
        ("pr635_summary", pr635_summary_path),
        ("pr635_cross_review", pr635_cross_path),
        ("pr639_summary", pr639_summary_path),
        ("pr639_cross_review", pr639_cross_path),
        ("pr642_summary", pr642_summary_path),
        ("pr645_summary", pr645_summary_path),
        ("pr645_cross_review", pr645_cross_path),
        ("pr615_owner_packet", pr615_packet_path),
        ("pr630_hold_breakdown", pr630_hold_path),
    ]
    pre_hashes = {lbl: sha256_file(p) for lbl, p in tracked_named if p.is_file()}
    deficiencies: list[str] = []

    for lbl, p in tracked_named:
        if not p.is_file():
            deficiencies.append(f"missing_required_input:{lbl}")

    if deficiencies:
        return (
            {
                "schema": "pgextwin.true_blockers_6_coverage_summary.v1",
                "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "overallVerdict": "FAIL_INPUT_DEFICIENCY",
                "formalIntegrationAllowed": False,
                "deficiencies": deficiencies,
                "inputImmutabilityVerified": False,
            },
            {"schema": "pgextwin.true_blockers_6_coverage_matrix.v1", "blockers": []},
        )

    pr631_holds = load_json(pr631_holds_path)
    pr631_sum = load_json(pr631_summary_path)
    pr635_sum = load_json(pr635_summary_path)
    pr635_cr = load_json(pr635_cross_path)
    pr639_sum = load_json(pr639_summary_path)
    pr639_cr = load_json(pr639_cross_path)
    pr642_sum = load_json(pr642_summary_path)
    pr645_sum = load_json(pr645_summary_path)
    pr645_cr = load_json(pr645_cross_path)
    pr615 = load_json(pr615_packet_path)
    pr630_hold = load_json(pr630_hold_path)

    # -------------------------------------------------------------------------
    # 1. PR #631 Exact 6-Blocker Partition Audit (no dups, no omissions, no drift)
    # -------------------------------------------------------------------------
    if pr631_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append("pr631_immutability_not_verified")
    if pr631_sum.get("overallVerdict") != "HOLD_FORMAL_INTEGRATION_BLOCKED":
        deficiencies.append(f"pr631_unexpected_verdict:{pr631_sum.get('overallVerdict')}")

    raw_blockers = pr631_holds.get("trueFormalIntegrationBlockers")
    if not isinstance(raw_blockers, list):
        deficiencies.append("pr631_trueFormalIntegrationBlockers_not_list")
        raw_blockers = []

    norm_ids = [norm_key(b.get("canonicalHoldId", "")) for b in raw_blockers if isinstance(b, dict)]
    dup_ids = sorted(k for k, c in Counter(norm_ids).items() if c > 1)
    if dup_ids:
        deficiencies.append(f"pr631_duplicate_true_blocker_ids:{dup_ids}")

    observed_map: dict[str, str] = {}
    for b in raw_blockers:
        if not isinstance(b, dict):
            deficiencies.append("pr631_non_dict_blocker_entry")
            continue
        bid = b.get("canonicalHoldId")
        cat = b.get("category")
        if b.get("blocksFormalIntegration") is not True:
            deficiencies.append(f"pr631_blocker_not_flagged_blocking:{bid}")
        if isinstance(bid, str) and isinstance(cat, str):
            observed_map[bid] = cat
        else:
            deficiencies.append(f"pr631_invalid_blocker_fields:{bid}")

    missing_ids = sorted(set(EXPECTED_TRUE_BLOCKERS) - set(observed_map))
    extra_ids = sorted(set(observed_map) - set(EXPECTED_TRUE_BLOCKERS))
    drifted = sorted(
        f"{bid}:{observed_map[bid]}!={EXPECTED_TRUE_BLOCKERS[bid]}"
        for bid in set(EXPECTED_TRUE_BLOCKERS) & set(observed_map)
        if observed_map[bid] != EXPECTED_TRUE_BLOCKERS[bid]
    )
    if missing_ids:
        deficiencies.append(f"pr631_missing_true_blockers:{missing_ids}")
    if extra_ids:
        deficiencies.append(f"pr631_unknown_true_blockers:{extra_ids}")
    if drifted:
        deficiencies.append(f"pr631_category_drift:{drifted}")

    observed_cat_counts = dict(Counter(observed_map.values()))
    if observed_cat_counts != EXPECTED_CATEGORY_COUNTS:
        deficiencies.append(f"pr631_category_counts_mismatch:got={observed_cat_counts}")

    # -------------------------------------------------------------------------
    # 2. PR #635 (Hardened Dependency-Supply 28 Closure v2 + Cross-Review)
    # -------------------------------------------------------------------------
    gc635 = pr635_sum.get("graphClosure") or {}
    c635 = pr635_sum.get("counts") or {}
    if pr635_sum.get("overallVerdict") != "NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD":
        deficiencies.append(f"pr635_unexpected_verdict:{pr635_sum.get('overallVerdict')}")
    if pr635_sum.get("globalDeficiencies"):
        deficiencies.append("pr635_nonzero_globalDeficiencies")
    if pr635_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append("pr635_immutability_not_verified")
    if gc635.get("dagAcyclic") is not True:
        deficiencies.append("pr635_dag_not_acyclic")
    for k, exp in (("targetEdges", 28), ("finalClosureComplete", 0), ("staticClosureValidActualHold", 28), ("staticOrGraphDeficient", 0)):
        v = c635.get(k)
        if not is_non_negative_int(v) or v != exp:
            deficiencies.append(f"pr635_count_mismatch:{k}={v},expected={exp}")
    if pr635_cr.get("allCounterExamplesRejectedOnV2") is not True:
        deficiencies.append("pr635_cross_review_not_all_rejected")
    if (pr635_cr.get("v2SelfTest") or {}).get("passed") is not True:
        deficiencies.append("pr635_selftest_not_passed")

    # -------------------------------------------------------------------------
    # 3. PR #639 (Hardened Data-Missing 2 Supplementability v2 + Cross-Review)
    # -------------------------------------------------------------------------
    if pr639_sum.get("overallVerdict") != "NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD":
        deficiencies.append(f"pr639_unexpected_verdict:{pr639_sum.get('overallVerdict')}")
    if pr639_sum.get("deficiencies"):
        deficiencies.append("pr639_nonzero_deficiencies")
    if pr639_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append("pr639_immutability_not_verified")
    t639 = pr639_sum.get("targetDataMissingBlockers") or {}
    if sorted(t639.get("ids") or []) != ["HOLD-DATA-01", "HOLD-DATA-02"]:
        deficiencies.append(f"pr639_blocker_ids_mismatch:{t639.get('ids')}")
    if not is_non_negative_int(t639.get("closableFromPublicCatalogAndStagingAlone")) or t639.get("closableFromPublicCatalogAndStagingAlone") != 0:
        deficiencies.append(f"pr639_unexpected_closable:{t639.get('closableFromPublicCatalogAndStagingAlone')}")
    if not is_non_negative_int(t639.get("unsupplementableActualHold")) or t639.get("unsupplementableActualHold") != 2:
        deficiencies.append(f"pr639_unexpected_unsupplementable:{t639.get('unsupplementableActualHold')}")
    co639 = pr639_sum.get("countsOverall") or {}
    if not is_non_negative_int(co639.get("actualClosureSupplementable")) or co639.get("actualClosureSupplementable") != 0:
        deficiencies.append(f"pr639_unexpected_actualClosureSupplementable:{co639.get('actualClosureSupplementable')}")
    if pr639_cr.get("allCounterExamplesRejectedOnV2") is not True:
        deficiencies.append("pr639_cross_review_not_all_rejected")
    if (pr639_cr.get("v2SelfTest") or {}).get("passed") is not True:
        deficiencies.append("pr639_selftest_not_passed")

    # -------------------------------------------------------------------------
    # 4. PR #642 (Baseline v1) & PR #645 (Hardened v2 Impl/Live Boundary + Audit)
    # -------------------------------------------------------------------------
    if pr642_sum.get("overallVerdict") != "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV":
        deficiencies.append(f"pr642_unexpected_verdict:{pr642_sum.get('overallVerdict')}")
    if pr642_sum.get("deficiencies"):
        deficiencies.append("pr642_nonzero_deficiencies")

    if pr645_sum.get("overallVerdict") != "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV":
        deficiencies.append(f"pr645_unexpected_verdict:{pr645_sum.get('overallVerdict')}")
    if pr645_sum.get("deficiencies"):
        deficiencies.append("pr645_nonzero_deficiencies")
    if pr645_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append("pr645_immutability_not_verified")
    t645 = pr645_sum.get("targetBlockers") or {}
    if t645.get("byId") != {
        "HOLD-IMPL-03": "implementation-missing",
        "HOLD-LIVE-01": "live-check",
        "HOLD-LIVE-02": "live-check",
    }:
        deficiencies.append(f"pr645_blocker_map_mismatch:{t645.get('byId')}")
    if not is_non_negative_int(t645.get("closableOfflineAlone")) or t645.get("closableOfflineAlone") != 0:
        deficiencies.append(f"pr645_unexpected_closableOfflineAlone:{t645.get('closableOfflineAlone')}")
    if not is_non_negative_int(t645.get("requiringLiveOrPrivateEnv")) or t645.get("requiringLiveOrPrivateEnv") != 3:
        deficiencies.append(f"pr645_unexpected_requiringLiveOrPrivateEnv:{t645.get('requiringLiveOrPrivateEnv')}")
    co645 = pr645_sum.get("countsOverall") or {}
    if not is_non_negative_int(co645.get("liveEnvObserved")) or co645.get("liveEnvObserved") != 0:
        deficiencies.append(f"pr645_unexpected_liveEnvObserved:{co645.get('liveEnvObserved')}")

    cr645_tot = pr645_cr.get("totals") or {}
    if not is_non_negative_int(cr645_tot.get("v2FalseAcceptanceRemaining")) or cr645_tot.get("v2FalseAcceptanceRemaining") != 0:
        deficiencies.append(f"pr645_cross_review_remaining_fa:{cr645_tot.get('v2FalseAcceptanceRemaining')}")
    if (pr645_cr.get("v2SelfTest") or {}).get("passed") is not True:
        deficiencies.append("pr645_selftest_not_passed")

    # -------------------------------------------------------------------------
    # 5. HOLD-OWN-01 Grounding (#615 Owner Packet + #630 Priority45 Breakdown)
    # -------------------------------------------------------------------------
    foi = pr615.get("finalOwnerIntent") or {}
    act_app = foi.get("actualApproved")
    if not (act_app is False or (is_non_negative_int(act_app) and act_app == 0)):
        deficiencies.append(f"pr615_owner_actualApproved_unexpected:{foi.get('actualApproved')}")
    for gf in ("formalOperations", "externalOperations", "repoMutations", "dispatch"):
        gv = pr615.get(gf)
        if not is_non_negative_int(gv) or gv != 0:
            deficiencies.append(f"pr615_governance_violation:{gf}={gv}")

    hold_subjects = pr630_hold.get("holdSubjects") or []
    own_subj = next((s for s in hold_subjects if s.get("subject") == "TRUE_APPROVAL_PER_ACTUAL_FRAME"), None)
    if not own_subj or not is_positive_int(own_subj.get("affectedRowCount")) or own_subj.get("affectedRowCount") != 45:
        deficiencies.append(f"pr630_owner_approval_subject_mismatch:{own_subj.get('affectedRowCount') if own_subj else None}")

    # -------------------------------------------------------------------------
    # 6. Governance Baseline Consistency Across Specialists
    # -------------------------------------------------------------------------
    for label, doc in (("pr639", pr639_sum), ("pr645", pr645_sum)):
        gov = doc.get("governance") or {}
        if not is_non_negative_int(gov.get("diagnosed")) or gov.get("diagnosed") != 296:
            deficiencies.append(f"{label}_governance_diagnosed_mismatch:{gov.get('diagnosed')}")
        if not is_non_negative_int(gov.get("repairPending")) or gov.get("repairPending") != 0:
            deficiencies.append(f"{label}_governance_repairPending_mismatch:{gov.get('repairPending')}")
        if not is_non_negative_int(gov.get("formalBinding")) or gov.get("formalBinding") != 0:
            deficiencies.append(f"{label}_governance_formalBinding_mismatch:{gov.get('formalBinding')}")
        if not is_non_negative_int(gov.get("dispatches")) or gov.get("dispatches") != 0:
            deficiencies.append(f"{label}_governance_dispatches_mismatch:{gov.get('dispatches')}")

    # -------------------------------------------------------------------------
    # 7. Build 6-Blocker Coverage Matrix (100% Partitioned, Zero-False-GO)
    # -------------------------------------------------------------------------
    c639_by_b = pr639_sum.get("countsByBlocker") or {}
    c645_by_b = pr645_sum.get("countsByBlocker") or {}

    blocker_matrix = [
        {
            "canonicalHoldId": "HOLD-OWN-01",
            "category": "owner-decision",
            "coveredByPRs": [631, 615, 630, 635],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr615.finalOwnerIntent.actualApproved={foi.get('actualApproved')}, pr630.TRUE_APPROVAL_PER_ACTUAL_FRAME={own_subj.get('affectedRowCount') if own_subj else None}/45, pr635.formalBinding=0",
        },
        {
            "canonicalHoldId": "HOLD-DATA-01",
            "category": "data-missing",
            "coveredByPRs": [631, 635, 639],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr639.HOLD-DATA-01={c639_by_b.get('HOLD-DATA-01')}",
        },
        {
            "canonicalHoldId": "HOLD-DATA-02",
            "category": "data-missing",
            "coveredByPRs": [631, 635, 639],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr639.HOLD-DATA-02={c639_by_b.get('HOLD-DATA-02')}, pr635.finalClosureComplete={c635.get('finalClosureComplete')}/28",
        },
        {
            "canonicalHoldId": "HOLD-IMPL-03",
            "category": "implementation-missing",
            "coveredByPRs": [631, 635, 642, 645],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr645.HOLD-IMPL-03={c645_by_b.get('HOLD-IMPL-03')}",
        },
        {
            "canonicalHoldId": "HOLD-LIVE-01",
            "category": "live-check",
            "coveredByPRs": [631, 635, 642, 645],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr645.HOLD-LIVE-01={c645_by_b.get('HOLD-LIVE-01')}",
        },
        {
            "canonicalHoldId": "HOLD-LIVE-02",
            "category": "live-check",
            "coveredByPRs": [631, 642, 645],
            "status": "HOLD_OPEN",
            "closableWithoutExternalOrOwnerAction": False,
            "evidenceSummary": f"pr645.HOLD-LIVE-02={c645_by_b.get('HOLD-LIVE-02')}",
        },
    ]

    # Post-hash immutability check
    post_hashes = {lbl: sha256_file(p) for lbl, p in tracked_named if p.is_file()}
    immutability_ok = pre_hashes == post_hashes
    if not immutability_ok:
        deficiencies.append("input_file_sha256_mutated_during_execution")

    open_blockers = sum(1 for b in blocker_matrix if b["status"] == "HOLD_OPEN")
    formal_allowed = (len(deficiencies) == 0) and (open_blockers == 0)

    if deficiencies:
        overall_verdict = "FAIL_INTEGRATION_AUDIT_DEFICIENCY"
    elif open_blockers > 0:
        overall_verdict = "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED"
    else:
        overall_verdict = "PASS_FORMAL_INTEGRATION_READY"

    summary = {
        "schema": "pgextwin.true_blockers_6_coverage_summary.v1",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-unified-coverage-audit",
        "overallVerdict": overall_verdict,
        "formalIntegrationAllowed": formal_allowed,
        "falseGoPrevented": not formal_allowed,
        "deficiencies": deficiencies,
        "coverageAudit": {
            "expectedTrueBlockersTotal": 6,
            "observedTrueBlockersTotal": len(observed_map),
            "coveredInUnifiedMatrix": len(blocker_matrix),
            "duplicateIdsCount": len(dup_ids),
            "missingIdsCount": len(missing_ids),
            "unknownIdsCount": len(extra_ids),
            "categoryDriftCount": len(drifted),
            "openBlockersCount": open_blockers,
            "closedBlockersCount": len(blocker_matrix) - open_blockers,
            "categoryCounts": observed_cat_counts,
            "expectedCategoryCounts": EXPECTED_CATEGORY_COUNTS,
        },
        "integratedValidatorChain": {
            "pr631": pr631_sum.get("overallVerdict"),
            "pr635": pr635_sum.get("overallVerdict"),
            "pr639": pr639_sum.get("overallVerdict"),
            "pr642": pr642_sum.get("overallVerdict"),
            "pr645": pr645_sum.get("overallVerdict"),
        },
        "governance": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "dotPRsUntouched": True,
        },
        "inputImmutabilityVerified": immutability_ok,
        "trackedInputFilesCount": len(pre_hashes),
        "inputFilesSha256": dict(sorted(pre_hashes.items())),
    }
    matrix_doc = {
        "schema": "pgextwin.true_blockers_6_coverage_matrix.v1",
        "generatedAtUtc": summary["generatedAtUtc"],
        "totalBlockers": len(blocker_matrix),
        "blockers": blocker_matrix,
    }
    return summary, matrix_doc


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _build_synthetic_fixture(root: Path) -> dict[str, Path]:
    pr631_holds = {
        "trueFormalIntegrationBlockers": [
            {"canonicalHoldId": bid, "category": cat, "blocksFormalIntegration": True}
            for bid, cat in EXPECTED_TRUE_BLOCKERS.items()
        ]
    }
    pr631_sum = {"overallVerdict": "HOLD_FORMAL_INTEGRATION_BLOCKED", "inputImmutabilityVerified": True}
    pr635_sum = {
        "overallVerdict": "NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD",
        "globalDeficiencies": [],
        "inputImmutabilityVerified": True,
        "graphClosure": {"dagAcyclic": True},
        "counts": {"targetEdges": 28, "finalClosureComplete": 0, "staticClosureValidActualHold": 28, "staticOrGraphDeficient": 0},
    }
    pr635_cr = {"allCounterExamplesRejectedOnV2": True, "v2SelfTest": {"passed": True, "passedCount": 9, "totalCount": 9}}
    pr639_sum = {
        "overallVerdict": "NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD",
        "deficiencies": [],
        "inputImmutabilityVerified": True,
        "targetDataMissingBlockers": {"ids": ["HOLD-DATA-01", "HOLD-DATA-02"], "closableFromPublicCatalogAndStagingAlone": 0, "unsupplementableActualHold": 2},
        "countsOverall": {"actualClosureSupplementable": 0, "actualClosureUnsupplementableHold": 165},
        "countsByBlocker": {"HOLD-DATA-01": {"total": 9}, "HOLD-DATA-02": {"total": 156}},
        "governance": {"diagnosed": 296, "repairPending": 0, "formalBinding": 0, "dispatches": 0},
    }
    pr639_cr = {"allCounterExamplesRejectedOnV2": True, "v2SelfTest": {"passed": True, "passedCount": 14, "totalCount": 14}}
    pr642_sum = {"overallVerdict": "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV", "deficiencies": []}
    pr645_sum = {
        "overallVerdict": "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV",
        "deficiencies": [],
        "inputImmutabilityVerified": True,
        "targetBlockers": {
            "closableOfflineAlone": 0,
            "requiringLiveOrPrivateEnv": 3,
            "byId": {"HOLD-IMPL-03": "implementation-missing", "HOLD-LIVE-01": "live-check", "HOLD-LIVE-02": "live-check"},
        },
        "countsOverall": {"liveEnvObserved": 0},
        "countsByBlocker": {"HOLD-IMPL-03": {"total": 9}, "HOLD-LIVE-01": {"total": 68}, "HOLD-LIVE-02": {"total": 6}},
        "governance": {"diagnosed": 296, "repairPending": 0, "formalBinding": 0, "dispatches": 0},
    }
    pr645_cr = {"totals": {"v2FalseAcceptanceRemaining": 0}, "v2SelfTest": {"passed": True, "passedCount": 18, "totalCount": 18}}
    pr615 = {"finalOwnerIntent": {"actualApproved": False}, "formalOperations": 0, "externalOperations": 0, "repoMutations": 0, "dispatch": 0}
    pr630_hold = {"holdSubjects": [{"subject": "TRUE_APPROVAL_PER_ACTUAL_FRAME", "affectedRowCount": 45}]}

    paths = {
        "pr631_holds_path": root / "pr631_holds.json",
        "pr631_summary_path": root / "pr631_sum.json",
        "pr635_summary_path": root / "pr635_sum.json",
        "pr635_cross_path": root / "pr635_cr.json",
        "pr639_summary_path": root / "pr639_sum.json",
        "pr639_cross_path": root / "pr639_cr.json",
        "pr642_summary_path": root / "pr642_sum.json",
        "pr645_summary_path": root / "pr645_sum.json",
        "pr645_cross_path": root / "pr645_cr.json",
        "pr615_packet_path": root / "pr615.json",
        "pr630_hold_path": root / "pr630_hold.json",
    }
    for k, data in (
        ("pr631_holds_path", pr631_holds),
        ("pr631_summary_path", pr631_sum),
        ("pr635_summary_path", pr635_sum),
        ("pr635_cross_path", pr635_cr),
        ("pr639_summary_path", pr639_sum),
        ("pr639_cross_path", pr639_cr),
        ("pr642_summary_path", pr642_sum),
        ("pr645_summary_path", pr645_sum),
        ("pr645_cross_path", pr645_cr),
        ("pr615_packet_path", pr615),
        ("pr630_hold_path", pr630_hold),
    ):
        _write_json(paths[k], data)
    return paths


def run_self_test() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(cid: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "passed": bool(ok), "detail": detail})

    # 1. Normal 6/6 coverage NO-GO
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = (
            s["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED"
            and s["formalIntegrationAllowed"] is False
            and s["deficiencies"] == []
            and s["coverageAudit"]["categoryCounts"] == EXPECTED_CATEGORY_COUNTS
            and s["inputImmutabilityVerified"] is True
        )
        add("normal_6_of_6_coverage_no_go", ok, f"verdict={s['overallVerdict']}")

    # 2. Reject missing blocker omission
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        d["trueFormalIntegrationBlockers"] = [b for b in d["trueFormalIntegrationBlockers"] if b["canonicalHoldId"] != "HOLD-OWN-01"]
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and s["formalIntegrationAllowed"] is False and any("pr631_missing_true_blockers" in x for x in s["deficiencies"])
        add("rejects_missing_blocker_omission", ok, str(s["deficiencies"]))

    # 3. Reject duplicate blocker ID (case/whitespace variant)
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        d["trueFormalIntegrationBlockers"].append({"canonicalHoldId": "hold-data-01 ", "category": "data-missing", "blocksFormalIntegration": True})
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and any("pr631_duplicate_true_blocker_ids" in x for x in s["deficiencies"])
        add("rejects_duplicate_blocker_id", ok, str(s["deficiencies"]))

    # 4. Reject category drift
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        for b in d["trueFormalIntegrationBlockers"]:
            if b["canonicalHoldId"] == "HOLD-IMPL-03":
                b["category"] = "live-check"
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and any("pr631_category_drift" in x for x in s["deficiencies"])
        add("rejects_category_drift", ok, str(s["deficiencies"]))

    # 5. Reject false GO on owner approved tamper
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr615_packet_path"])
        d["finalOwnerIntent"]["actualApproved"] = True
        _write_json(p["pr615_packet_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and s["formalIntegrationAllowed"] is False and any("pr615_owner_actualApproved_unexpected" in x for x in s["deficiencies"])
        add("rejects_false_go_on_owner_approved_tamper", ok, str(s["deficiencies"]))

    # 6. Reject false GO on data-missing closable tamper
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr639_summary_path"])
        d["targetDataMissingBlockers"]["closableFromPublicCatalogAndStagingAlone"] = 1
        _write_json(p["pr639_summary_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and s["formalIntegrationAllowed"] is False and any("pr639_unexpected_closable" in x for x in s["deficiencies"])
        add("rejects_false_go_on_data_missing_closable_tamper", ok, str(s["deficiencies"]))

    # 7. Reject false GO on impl-live closable tamper
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr645_summary_path"])
        d["targetBlockers"]["closableOfflineAlone"] = 1
        _write_json(p["pr645_summary_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and s["formalIntegrationAllowed"] is False and any("pr645_unexpected_closableOfflineAlone" in x for x in s["deficiencies"])
        add("rejects_false_go_on_impl_live_closable_tamper", ok, str(s["deficiencies"]))

    # 8. Reject cross-review remaining false-acceptance
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr645_cross_path"])
        d["totals"]["v2FalseAcceptanceRemaining"] = 1
        _write_json(p["pr645_cross_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and any("pr645_cross_review_remaining_fa" in x for x in s["deficiencies"])
        add("rejects_cross_review_remaining_fa", ok, str(s["deficiencies"]))

    # 9. Reject bool as int counts
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_summary_path"])
        d["counts"]["finalClosureComplete"] = False
        _write_json(p["pr635_summary_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY" and any("pr635_count_mismatch:finalClosureComplete" in x for x in s["deficiencies"])
        add("rejects_bool_as_int_counts", ok, str(s["deficiencies"]))

    # 10. Reject #635 dagAcyclic=False & globalDeficiencies
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_summary_path"])
        d["graphClosure"]["dagAcyclic"] = False
        d["globalDeficiencies"] = ["err"]
        _write_json(p["pr635_summary_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = (
            s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY"
            and any("pr635_dag_not_acyclic" in x for x in s["deficiencies"])
            and any("pr635_nonzero_globalDeficiencies" in x for x in s["deficiencies"])
        )
        add("rejects_pr635_dag_or_deficiency_tamper", ok, str(s["deficiencies"]))

    # 11. Reject nonzero formalBinding or diagnosed baseline tamper
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr639_summary_path"])
        d["governance"]["formalBinding"] = 1
        d["governance"]["diagnosed"] = 295
        _write_json(p["pr639_summary_path"], d)
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = (
            s["overallVerdict"] == "FAIL_INTEGRATION_AUDIT_DEFICIENCY"
            and any("pr639_governance_formalBinding_mismatch" in x for x in s["deficiencies"])
            and any("pr639_governance_diagnosed_mismatch" in x for x in s["deficiencies"])
        )
        add("rejects_nonzero_formal_binding_or_baseline_tamper", ok, str(s["deficiencies"]))

    # 12. Read-only input SHA-256 immutability
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_true_blockers_6_coverage(**p)
        ok = s["inputImmutabilityVerified"] is True and s["trackedInputFilesCount"] == 11
        add("read_only_input_immutability", ok, f"immutability={s['inputImmutabilityVerified']}, tracked={s['trackedInputFilesCount']}")

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.true_blockers_6_coverage_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Final unified coverage validator for all 6 true formal-integration blockers from #631.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in 12-check self-test suite.")
    ap.add_argument("--pr631-holds", type=Path)
    ap.add_argument("--pr631-summary", type=Path)
    ap.add_argument("--pr635-summary", type=Path)
    ap.add_argument("--pr635-cross", type=Path)
    ap.add_argument("--pr639-summary", type=Path)
    ap.add_argument("--pr639-cross", type=Path)
    ap.add_argument("--pr642-summary", type=Path)
    ap.add_argument("--pr645-summary", type=Path)
    ap.add_argument("--pr645-cross", type=Path)
    ap.add_argument("--pr615-packet", type=Path)
    ap.add_argument("--pr630-hold", type=Path)
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1

    summary, matrix_doc = validate_true_blockers_6_coverage(
        pr631_holds_path=args.pr631_holds,
        pr631_summary_path=args.pr631_summary,
        pr635_summary_path=args.pr635_summary,
        pr635_cross_path=args.pr635_cross,
        pr639_summary_path=args.pr639_summary,
        pr639_cross_path=args.pr639_cross,
        pr642_summary_path=args.pr642_summary,
        pr645_summary_path=args.pr645_summary,
        pr645_cross_path=args.pr645_cross,
        pr615_packet_path=args.pr615_packet,
        pr630_hold_path=args.pr630_hold,
    )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(args.out_dir / "summary.json", summary)
        _write_json(args.out_dir / "blockers-6-coverage-matrix.json", matrix_doc)
        st = run_self_test()
        _write_json(args.out_dir / "self-test.json", st)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["overallVerdict"] != "FAIL_INTEGRATION_AUDIT_DEFICIENCY" else 1


if __name__ == "__main__":
    sys.exit(main())
