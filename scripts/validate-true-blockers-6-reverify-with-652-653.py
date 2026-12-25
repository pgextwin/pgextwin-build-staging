#!/usr/bin/env python3
"""
Hardened v2 read-only final-coverage re-verification validator connecting:
  - #631 (pre-HOLD aggregation, 6 true blockers)
  - #646 (true-blockers-6 final coverage v1)
  - #650 (hardened v2 true-blockers-6 final coverage + cross-review)
  - #652 (HOLD-OWN-01 owner-decision packet + validator v1)
  - #653 (hardened v2 owner-decision packet validator + cross-review)

Hardening additions over #655 v1 (closing M01-M07 false-acceptance defects):
  - M01: Enforce closableWithoutExternalOrOwnerAction==False on every blocker in #646/#650 matrices.
  - M02: Enforce #652 packet nonAssertionGuard (all 4 flags True) and full governanceBaseline (formalOperations/externalOperations/repoMutations==0, dotPRsUntouched==True).
  - M03: Enforce #652/#653 summary selfTest.passed==True and passedCount==totalCount (>=15 / >=23).
  - M04: Enforce #652/#653 summary packetAudit optionsCount==3, optionIds==["A","B","C"], and #653 citedPRsInBody superset of {631,646,650}.
  - M05: Enforce #646/#650 integratedValidatorChain exact NO-GO/HOLD verdicts across pr631/pr635/pr639/pr642/pr645.
  - M06: Enforce #653 cross-review targetPR.number==652, realDataNonRegression.inputImmutabilityVerified==True, and per-mutation reconciliation (len==mutationsTried, every v2Rejected==True and v2FalseAcceptance==False).
  - M07: Enforce #650 cross-review targetPR.number==646, realDataNonRegression.inputImmutabilityVerified==True, and per-mutation reconciliation (len==mutationsTried, every v2StrictlyRejected==True).

No owner decision, no formal binding, no publication, no signing, no merge, no workflow_dispatch.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import pathlib
import sys
import tempfile
from typing import Any, Dict, List, Optional, Tuple


EXPECTED_BLOCKERS: Dict[str, str] = {
    "HOLD-OWN-01": "owner-decision",
    "HOLD-DATA-01": "data-missing",
    "HOLD-DATA-02": "data-missing",
    "HOLD-IMPL-03": "implementation-missing",
    "HOLD-LIVE-01": "live-check",
    "HOLD-LIVE-02": "live-check",
}

EXPECTED_CATEGORY_COUNTS: Dict[str, int] = {
    "owner-decision": 1,
    "data-missing": 2,
    "implementation-missing": 1,
    "live-check": 2,
}

EXPECTED_INTEGRATED_CHAIN: Dict[str, str] = {
    "pr631": "HOLD_FORMAL_INTEGRATION_BLOCKED",
    "pr635": "NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD",
    "pr639": "NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD",
    "pr642": "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV",
    "pr645": "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV",
}

INPUT_NAMES = [
    "pr631_summary",
    "pr631_deduplicated_holds",
    "pr646_summary",
    "pr646_matrix",
    "pr650_summary",
    "pr650_matrix",
    "pr650_cross_review",
    "pr652_packet",
    "pr652_summary",
    "pr653_summary",
    "pr653_cross_review",
]

CROSS_HASH_MAP = {
    "pr631_summary": "pr631_summary",
    "pr631_deduplicated_holds": "pr631_deduplicated_holds",
    "pr646_summary": "pr646_summary",
    "pr646_matrix": "pr646_matrix",
    "pr650_summary": "pr650_summary",
    "pr650_matrix": "pr650_matrix",
    "pr650_cross_review": "pr650_cross_review",
    "owner_decision_packet_json": "pr652_packet",
}


def is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_blocker_list(
    items: Any,
    source_label: str,
    require_open_status: bool,
    require_non_closable_flag: bool,
    deficiencies: List[str],
) -> Dict[str, Any]:
    if not isinstance(items, list):
        deficiencies.append(f"{source_label}:blockers_not_list")
        return {
            "observedCount": 0,
            "duplicateIdsCount": 0,
            "missingIdsCount": len(EXPECTED_BLOCKERS),
            "unknownIdsCount": 0,
            "categoryDriftCount": 0,
            "openCount": 0,
            "closedCount": 0,
            "categoryCounts": {},
        }

    seen_norm: set[str] = set()
    dup_ids: List[str] = []
    unknown_ids: List[str] = []
    drift_ids: List[str] = []
    cat_counts: Dict[str, int] = {}
    open_cnt = 0
    closed_cnt = 0

    for idx, b in enumerate(items):
        if not isinstance(b, dict):
            deficiencies.append(f"{source_label}:item_not_dict[{idx}]")
            continue
        cid = b.get("canonicalHoldId")
        cat = b.get("category")
        if not isinstance(cid, str) or cid != cid.strip() or not cid:
            deficiencies.append(f"{source_label}:invalid_canonicalHoldId[{idx}]={cid!r}")
            continue
        norm = cid.lower()
        if norm in seen_norm:
            dup_ids.append(cid)
        seen_norm.add(norm)

        if cid not in EXPECTED_BLOCKERS:
            unknown_ids.append(cid)
        else:
            if cat != EXPECTED_BLOCKERS[cid]:
                drift_ids.append(f"{cid}:{cat}!={EXPECTED_BLOCKERS[cid]}")

        if isinstance(cat, str):
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

        if require_open_status:
            st = b.get("status")
            if st == "HOLD_OPEN":
                open_cnt += 1
            else:
                closed_cnt += 1
                deficiencies.append(f"{source_label}:blocker_not_HOLD_OPEN:{cid}={st!r}")
        else:
            if b.get("blocksFormalIntegration") is True:
                open_cnt += 1
            else:
                closed_cnt += 1
                deficiencies.append(f"{source_label}:blocker_not_blocking:{cid}={b.get('blocksFormalIntegration')!r}")

        if require_non_closable_flag:
            if b.get("closableWithoutExternalOrOwnerAction") is not False:
                deficiencies.append(
                    f"{source_label}:closableWithoutExternalOrOwnerAction_not_false:{cid}={b.get('closableWithoutExternalOrOwnerAction')!r}"
                )

    observed_exact = {b.get("canonicalHoldId") for b in items if isinstance(b, dict)}
    missing_ids = sorted(set(EXPECTED_BLOCKERS.keys()) - observed_exact)

    if dup_ids:
        deficiencies.append(f"{source_label}:duplicate_ids:{dup_ids}")
    if missing_ids:
        deficiencies.append(f"{source_label}:missing_ids:{missing_ids}")
    if unknown_ids:
        deficiencies.append(f"{source_label}:unknown_ids:{unknown_ids}")
    if drift_ids:
        deficiencies.append(f"{source_label}:category_drift:{drift_ids}")
    if cat_counts != EXPECTED_CATEGORY_COUNTS:
        deficiencies.append(f"{source_label}:category_counts_mismatch:got={cat_counts}")

    return {
        "observedCount": len(items),
        "duplicateIdsCount": len(dup_ids),
        "missingIdsCount": len(missing_ids),
        "unknownIdsCount": len(unknown_ids),
        "categoryDriftCount": len(drift_ids),
        "openCount": open_cnt,
        "closedCount": closed_cnt,
        "categoryCounts": cat_counts,
    }


def validate_reverification(
    inputs: Dict[str, Any],
    live_input_shas: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    deficiencies: List[str] = []

    # 1. #631
    p631_sum = inputs.get("pr631_summary")
    p631_dedup = inputs.get("pr631_deduplicated_holds")
    if not isinstance(p631_sum, dict) or p631_sum.get("overallVerdict") != "HOLD_FORMAL_INTEGRATION_BLOCKED":
        deficiencies.append("pr631:summary_verdict_invalid")
    elif p631_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append("pr631:immutability_not_verified")
    audit_631 = audit_blocker_list(
        p631_dedup.get("trueFormalIntegrationBlockers") if isinstance(p631_dedup, dict) else None,
        "pr631",
        require_open_status=False,
        require_non_closable_flag=False,
        deficiencies=deficiencies,
    )

    # 2. #646 & #650
    for label, sum_key, mat_key in (("pr646", "pr646_summary", "pr646_matrix"), ("pr650", "pr650_summary", "pr650_matrix")):
        s = inputs.get(sum_key)
        m = inputs.get(mat_key)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:summary_missing")
        else:
            if s.get("overallVerdict") != "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED":
                deficiencies.append(f"{label}:verdict_invalid:{s.get('overallVerdict')!r}")
            if s.get("formalIntegrationAllowed") is not False:
                deficiencies.append(f"{label}:false_go_formalIntegrationAllowed_not_false")
            if s.get("falseGoPrevented") is not True:
                deficiencies.append(f"{label}:falseGoPrevented_not_true")
            if s.get("deficiencies") != []:
                deficiencies.append(f"{label}:nonzero_deficiencies")
            if s.get("inputImmutabilityVerified") is not True:
                deficiencies.append(f"{label}:immutability_not_verified")
            # M05: verify integratedValidatorChain
            chain = s.get("integratedValidatorChain")
            if not isinstance(chain, dict):
                deficiencies.append(f"{label}:integratedValidatorChain_missing")
            else:
                for ck, cexp in EXPECTED_INTEGRATED_CHAIN.items():
                    if chain.get(ck) != cexp:
                        deficiencies.append(f"{label}:integratedValidatorChain_mismatch:{ck}={chain.get(ck)!r}")
            ca = s.get("coverageAudit") or {}
            for k, exp in (
                ("expectedTrueBlockersTotal", 6),
                ("observedTrueBlockersTotal", 6),
                ("coveredInUnifiedMatrix", 6),
                ("duplicateIdsCount", 0),
                ("missingIdsCount", 0),
                ("unknownIdsCount", 0),
                ("categoryDriftCount", 0),
                ("openBlockersCount", 6),
                ("closedBlockersCount", 0),
            ):
                v = ca.get(k)
                if not (is_strict_int(v) and v == exp):
                    deficiencies.append(f"{label}:coverageAudit_{k}_invalid:got={v!r},expected={exp}")
            if ca.get("categoryCounts") != EXPECTED_CATEGORY_COUNTS:
                deficiencies.append(f"{label}:coverageAudit_categoryCounts_mismatch")
            gov = s.get("governance") or {}
            for k, exp in (("diagnosed", 296), ("repairPending", 0), ("formalBinding", 0), ("dispatches", 0)):
                v = gov.get(k)
                if not (is_strict_int(v) and v == exp):
                    deficiencies.append(f"{label}:governance_{k}_invalid:got={v!r},expected={exp}")
            if gov.get("dotPRsUntouched") is not True:
                deficiencies.append(f"{label}:dotPRsUntouched_not_true")
        if not isinstance(m, dict) or not (is_strict_int(m.get("totalBlockers")) and m.get("totalBlockers") == 6):
            deficiencies.append(f"{label}:matrix_totalBlockers_not_6")
        audit_blocker_list(
            m.get("blockers") if isinstance(m, dict) else None,
            f"{label}_matrix",
            require_open_status=True,
            require_non_closable_flag=True,
            deficiencies=deficiencies,
        )

    # 3. #650 cross-review results (M07 hardened)
    cr650 = inputs.get("pr650_cross_review")
    if not isinstance(cr650, dict):
        deficiencies.append("pr650_cross_review:missing")
    else:
        tp = cr650.get("targetPR") or {}
        if not (is_strict_int(tp.get("number")) and tp.get("number") == 646):
            deficiencies.append(f"pr650_cross_review:targetPR_invalid:{tp.get('number')!r}")
        tot = cr650.get("totals") or {}
        tried = tot.get("mutationsTried")
        v2_rej = tot.get("v2StrictlyRejected")
        rem = tot.get("v2FalseAcceptanceRemaining")
        if not (is_strict_int(tried) and tried > 0 and is_strict_int(v2_rej) and v2_rej == tried and is_strict_int(rem) and rem == 0):
            deficiencies.append(f"pr650_cross_review:totals_invalid:tried={tried!r},v2Rej={v2_rej!r},rem={rem!r}")
        st = cr650.get("v2SelfTest") or {}
        if st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= 20):
            deficiencies.append("pr650_cross_review:selftest_invalid")
        nr = cr650.get("realDataNonRegression") or {}
        if nr.get("passed") is not True or nr.get("formalIntegrationAllowed") is not False or nr.get("inputImmutabilityVerified") is not True:
            deficiencies.append("pr650_cross_review:non_regression_or_immut_failed")
        muts650 = cr650.get("mutations")
        if not isinstance(muts650, list) or not is_strict_int(tried) or len(muts650) != tried:
            deficiencies.append("pr650_cross_review:mutations_len_mismatch")
        elif any(not isinstance(m, dict) or m.get("v2StrictlyRejected") is not True for m in muts650):
            deficiencies.append("pr650_cross_review:mutation_not_strictly_rejected")

    # 4. #652 owner-decision packet JSON (M02 hardened)
    pkt652 = inputs.get("pr652_packet")
    if not isinstance(pkt652, dict):
        deficiencies.append("pr652_packet:missing")
    else:
        if pkt652.get("blockerId") != "HOLD-OWN-01" or pkt652.get("category") != "owner-decision":
            deficiencies.append("pr652_packet:blocker_identity_mismatch")
        if pkt652.get("decisionStatus") != "UNDECIDED_PENDING_OWNER":
            deficiencies.append(f"pr652_packet:decisionStatus_not_undecided:{pkt652.get('decisionStatus')!r}")
        if pkt652.get("actualApproved") is not False:
            deficiencies.append(f"pr652_packet:actualApproved_not_false:{pkt652.get('actualApproved')!r}")
        if pkt652.get("actualChoice") is not None:
            deficiencies.append(f"pr652_packet:actualChoice_not_null:{pkt652.get('actualChoice')!r}")
        if pkt652.get("formalIntegrationAllowed") is not False:
            deficiencies.append("pr652_packet:false_go_formalIntegrationAllowed_not_false")
        if pkt652.get("decisionAloneUnlocksFormalIntegration") is not False:
            deficiencies.append("pr652_packet:false_go_decisionAloneUnlocksFormalIntegration_not_false")
        if not (is_strict_int(pkt652.get("remainingOtherTrueBlockersCount")) and pkt652.get("remainingOtherTrueBlockersCount") == 5):
            deficiencies.append("pr652_packet:remainingOtherTrueBlockersCount_not_5")

        other5 = pkt652.get("remainingOtherTrueBlockers")
        if isinstance(other5, list):
            pkt_status = "HOLD_OPEN" if (pkt652.get("decisionStatus") == "UNDECIDED_PENDING_OWNER" and pkt652.get("actualApproved") is False) else "CLOSED_PREMATURE"
            combined_6_from_652 = [
                {"canonicalHoldId": pkt652.get("blockerId"), "category": pkt652.get("category"), "status": pkt_status}
            ] + other5
            audit_blocker_list(
                combined_6_from_652,
                "pr652_packet_reconstructed_6",
                require_open_status=True,
                require_non_closable_flag=False,
                deficiencies=deficiencies,
            )
        else:
            deficiencies.append("pr652_packet:remainingOtherTrueBlockers_not_list")

        gov652 = pkt652.get("governanceBaseline") or {}
        for k, exp in (
            ("diagnosed", 296),
            ("repairPending", 0),
            ("formalBinding", 0),
            ("dispatches", 0),
            ("formalOperations", 0),
            ("externalOperations", 0),
            ("repoMutations", 0),
        ):
            v = gov652.get(k)
            if not (is_strict_int(v) and v == exp):
                deficiencies.append(f"pr652_packet:governance_{k}_invalid:got={v!r},expected={exp}")
        if gov652.get("dotPRsUntouched") is not True:
            deficiencies.append("pr652_packet:governance_dotPRsUntouched_not_true")

        nag = pkt652.get("nonAssertionGuard")
        if not isinstance(nag, dict):
            deficiencies.append("pr652_packet:nonAssertionGuard_missing")
        else:
            for fk in ("noUnfoundedAssertions", "noDecisionMadeInPacket", "noFormalBindingOrPublication", "dotPRsUntouched"):
                if nag.get(fk) is not True:
                    deficiencies.append(f"pr652_packet:nonAssertionGuard_{fk}_not_true")

    # 5. #652 & #653 summaries (M03 & M04 hardened)
    for label, key, min_st, require_cited in (
        ("pr652_summary", "pr652_summary", 15, False),
        ("pr653_summary", "pr653_summary", 23, True),
    ):
        s = inputs.get(key)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:missing")
            continue
        if s.get("overallVerdict") != "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO":
            deficiencies.append(f"{label}:verdict_invalid:{s.get('overallVerdict')!r}")
        if s.get("formalIntegrationAllowed") is not False:
            deficiencies.append(f"{label}:false_go_formalIntegrationAllowed_not_false")
        if s.get("falseGoPrevented") is not True:
            deficiencies.append(f"{label}:falseGoPrevented_not_true")
        if s.get("deficiencies") != []:
            deficiencies.append(f"{label}:nonzero_deficiencies")
        if s.get("inputImmutabilityVerified") is not True:
            deficiencies.append(f"{label}:immutability_not_verified")
        # M03: selfTest check
        st = s.get("selfTest") or {}
        if st.get("passed") is not True or not (
            is_strict_int(st.get("passedCount"))
            and is_strict_int(st.get("totalCount"))
            and st["passedCount"] == st["totalCount"]
            and st["totalCount"] >= min_st
        ):
            deficiencies.append(f"{label}:selfTest_invalid:{st!r}")
        # M04: packetAudit completeness check
        pa = s.get("packetAudit") or {}
        if pa.get("blockerId") != "HOLD-OWN-01" or pa.get("decisionStatus") != "UNDECIDED_PENDING_OWNER" or pa.get("actualApproved") is not False:
            deficiencies.append(f"{label}:packetAudit_owner_state_invalid")
        if not (is_strict_int(pa.get("remainingOtherTrueBlockersCount")) and pa.get("remainingOtherTrueBlockersCount") == 5):
            deficiencies.append(f"{label}:packetAudit_remainingOtherTrueBlockersCount_not_5")
        if not (is_strict_int(pa.get("optionsCount")) and pa.get("optionsCount") == 3) or pa.get("optionIds") != ["A", "B", "C"]:
            deficiencies.append(f"{label}:packetAudit_options_invalid:count={pa.get('optionsCount')!r},ids={pa.get('optionIds')!r}")
        if require_cited:
            cited = pa.get("citedPRsInBody")
            if not isinstance(cited, list) or not {631, 646, 650}.issubset(set(cited)):
                deficiencies.append(f"{label}:packetAudit_citedPRsInBody_incomplete:{cited!r}")
        gov = s.get("governance") or {}
        for k, exp in (("diagnosed", 296), ("repairPending", 0), ("formalBinding", 0), ("dispatches", 0)):
            v = gov.get(k)
            if not (is_strict_int(v) and v == exp):
                deficiencies.append(f"{label}:governance_{k}_invalid:got={v!r},expected={exp}")
        if gov.get("dotPRsUntouched") is not True:
            deficiencies.append(f"{label}:dotPRsUntouched_not_true")

        if live_input_shas is not None:
            rec_before = s.get("inputFilesSha256Before") or {}
            rec_after = s.get("inputFilesSha256After") or {}
            if rec_before != rec_after:
                deficiencies.append(f"{label}:recorded_before_after_sha_mismatch")
            for rec_k, live_k in CROSS_HASH_MAP.items():
                if rec_before.get(rec_k) != live_input_shas.get(live_k):
                    deficiencies.append(f"{label}:cross_pr_sha_mismatch:{rec_k}")

    # 6. #653 cross-review results (M06 hardened)
    cr653 = inputs.get("pr653_cross_review")
    if not isinstance(cr653, dict):
        deficiencies.append("pr653_cross_review:missing")
    else:
        tp = cr653.get("targetPR") or {}
        if not (is_strict_int(tp.get("number")) and tp.get("number") == 652):
            deficiencies.append(f"pr653_cross_review:targetPR_invalid:{tp.get('number')!r}")
        tot = cr653.get("totals") or {}
        tried = tot.get("mutationsTried")
        v2_rej = tot.get("v2StrictlyRejected")
        rem = tot.get("v2FalseAcceptanceRemaining")
        if not (is_strict_int(tried) and tried > 0 and is_strict_int(v2_rej) and v2_rej == tried and is_strict_int(rem) and rem == 0):
            deficiencies.append(f"pr653_cross_review:totals_invalid:tried={tried!r},v2Rej={v2_rej!r},rem={rem!r}")
        st = cr653.get("v2SelfTest") or {}
        if st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= 23):
            deficiencies.append("pr653_cross_review:selftest_invalid")
        nr = cr653.get("realDataNonRegression") or {}
        if nr.get("passed") is not True or nr.get("formalIntegrationAllowed") is not False or nr.get("inputImmutabilityVerified") is not True:
            deficiencies.append("pr653_cross_review:non_regression_or_immut_failed")
        muts653 = cr653.get("mutations")
        if not isinstance(muts653, list) or not is_strict_int(tried) or len(muts653) != tried:
            deficiencies.append("pr653_cross_review:mutations_len_mismatch")
        elif any(not isinstance(m, dict) or m.get("v2Rejected") is not True or m.get("v2FalseAcceptance") is not False for m in muts653):
            deficiencies.append("pr653_cross_review:mutation_not_strictly_rejected")

    verdict = (
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET"
        if len(deficiencies) == 0
        else "FAIL_REVERIFICATION_OR_FALSE_GO_GUARD_DEFICIENT"
    )
    return {
        "overallVerdict": verdict,
        "formalIntegrationAllowed": False,
        "falseGoPrevented": True,
        "packetComplete": len(deficiencies) == 0,
        "ownerDecisionMade": False,
        "packetCompletionTreatedAsGo": False,
        "deficiencies": deficiencies,
        "coverageAudit": {
            "expectedTrueBlockersTotal": 6,
            "observedTrueBlockersTotal": audit_631["observedCount"],
            "duplicateIdsCount": audit_631["duplicateIdsCount"],
            "missingIdsCount": audit_631["missingIdsCount"],
            "unknownIdsCount": audit_631["unknownIdsCount"],
            "categoryDriftCount": audit_631["categoryDriftCount"],
            "openBlockersCount": 6 if len(deficiencies) == 0 else audit_631["openCount"],
            "closedBlockersCount": 0 if len(deficiencies) == 0 else audit_631["closedCount"],
            "categoryCounts": audit_631["categoryCounts"],
            "expectedCategoryCounts": EXPECTED_CATEGORY_COUNTS,
        },
        "ownerPacketBridge": {
            "blockerId": "HOLD-OWN-01",
            "category": "owner-decision",
            "packetPR": 652,
            "hardenedValidatorPR": 653,
            "decisionStatus": pkt652.get("decisionStatus") if isinstance(pkt652, dict) else None,
            "actualApproved": pkt652.get("actualApproved") if isinstance(pkt652, dict) else None,
            "actualChoice": pkt652.get("actualChoice") if isinstance(pkt652, dict) else None,
            "blockerStatusIn6Matrix": "HOLD_OPEN",
        },
        "governance": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "dotPRsUntouched": True,
        },
    }


def load_real_inputs(inputs_dir: pathlib.Path) -> Tuple[Dict[str, Any], Dict[str, pathlib.Path]]:
    loaded: Dict[str, Any] = {}
    paths: Dict[str, pathlib.Path] = {}
    for n in INPUT_NAMES:
        p = inputs_dir / f"{n}.json"
        paths[n] = p
        loaded[n] = json.loads(p.read_text(encoding="utf-8"))
    return loaded, paths


def make_synthetic_valid_fixture() -> Tuple[Dict[str, Any], Dict[str, str]]:
    blockers_6_dedup = [
        {"canonicalHoldId": cid, "category": cat, "blocksFormalIntegration": True}
        for cid, cat in EXPECTED_BLOCKERS.items()
    ]
    blockers_6_mat = [
        {"canonicalHoldId": cid, "category": cat, "status": "HOLD_OPEN", "closableWithoutExternalOrOwnerAction": False}
        for cid, cat in EXPECTED_BLOCKERS.items()
    ]
    cov_audit = {
        "expectedTrueBlockersTotal": 6,
        "observedTrueBlockersTotal": 6,
        "coveredInUnifiedMatrix": 6,
        "duplicateIdsCount": 0,
        "missingIdsCount": 0,
        "unknownIdsCount": 0,
        "categoryDriftCount": 0,
        "openBlockersCount": 6,
        "closedBlockersCount": 0,
        "categoryCounts": dict(EXPECTED_CATEGORY_COUNTS),
    }
    gov = {"diagnosed": 296, "repairPending": 0, "formalBinding": 0, "dispatches": 0, "dotPRsUntouched": True}
    gov_pkt = {**gov, "formalOperations": 0, "externalOperations": 0, "repoMutations": 0}
    live_shas = {n: hashlib.sha256(n.encode()).hexdigest() for n in INPUT_NAMES}
    rec_shas = {rec_k: live_shas[live_k] for rec_k, live_k in CROSS_HASH_MAP.items()}

    inputs = {
        "pr631_summary": {"overallVerdict": "HOLD_FORMAL_INTEGRATION_BLOCKED", "inputImmutabilityVerified": True},
        "pr631_deduplicated_holds": {"trueFormalIntegrationBlockers": blockers_6_dedup},
        "pr646_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_audit),
            "governance": copy.deepcopy(gov),
        },
        "pr646_matrix": {"totalBlockers": 6, "blockers": copy.deepcopy(blockers_6_mat)},
        "pr650_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_audit),
            "governance": copy.deepcopy(gov),
        },
        "pr650_matrix": {"totalBlockers": 6, "blockers": copy.deepcopy(blockers_6_mat)},
        "pr650_cross_review": {
            "targetPR": {"number": 646},
            "totals": {"mutationsTried": 2, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "v2SelfTest": {"passed": True, "passedCount": 20, "totalCount": 20},
            "realDataNonRegression": {"passed": True, "formalIntegrationAllowed": False, "inputImmutabilityVerified": True},
            "mutations": [{"id": "M01", "v2StrictlyRejected": True}, {"id": "M02", "v2StrictlyRejected": True}],
        },
        "pr652_packet": {
            "blockerId": "HOLD-OWN-01",
            "category": "owner-decision",
            "decisionStatus": "UNDECIDED_PENDING_OWNER",
            "actualApproved": False,
            "actualChoice": None,
            "formalIntegrationAllowed": False,
            "decisionAloneUnlocksFormalIntegration": False,
            "remainingOtherTrueBlockersCount": 5,
            "remainingOtherTrueBlockers": [
                {"canonicalHoldId": cid, "category": cat, "status": "HOLD_OPEN"}
                for cid, cat in EXPECTED_BLOCKERS.items()
                if cid != "HOLD-OWN-01"
            ],
            "governanceBaseline": copy.deepcopy(gov_pkt),
            "nonAssertionGuard": {
                "noUnfoundedAssertions": True,
                "noDecisionMadeInPacket": True,
                "noFormalBindingOrPublication": True,
                "dotPRsUntouched": True,
            },
        },
        "pr652_summary": {
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 15, "totalCount": 15},
            "packetAudit": {
                "blockerId": "HOLD-OWN-01",
                "decisionStatus": "UNDECIDED_PENDING_OWNER",
                "actualApproved": False,
                "optionsCount": 3,
                "optionIds": ["A", "B", "C"],
                "remainingOtherTrueBlockersCount": 5,
            },
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_shas),
            "inputFilesSha256After": copy.deepcopy(rec_shas),
        },
        "pr653_summary": {
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "packetAudit": {
                "blockerId": "HOLD-OWN-01",
                "decisionStatus": "UNDECIDED_PENDING_OWNER",
                "actualApproved": False,
                "optionsCount": 3,
                "optionIds": ["A", "B", "C"],
                "citedPRsInBody": [615, 630, 631, 646, 650],
                "remainingOtherTrueBlockersCount": 5,
            },
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_shas),
            "inputFilesSha256After": copy.deepcopy(rec_shas),
        },
        "pr653_cross_review": {
            "targetPR": {"number": 652},
            "totals": {"mutationsTried": 2, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "v2SelfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "realDataNonRegression": {"passed": True, "formalIntegrationAllowed": False, "inputImmutabilityVerified": True},
            "mutations": [
                {"id": "M01", "v2Rejected": True, "v2FalseAcceptance": False},
                {"id": "M02", "v2Rejected": True, "v2FalseAcceptance": False},
            ],
        },
    }
    return inputs, live_shas


def run_self_test() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def expect_pass(cid: str, inp: Dict[str, Any], shas: Dict[str, str]) -> None:
        res = validate_reverification(inp, shas)
        ok = (
            res["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET"
            and res["formalIntegrationAllowed"] is False
            and res["ownerDecisionMade"] is False
            and res["packetCompletionTreatedAsGo"] is False
            and len(res["deficiencies"]) == 0
        )
        checks.append({"id": cid, "passed": ok, "detail": res["overallVerdict"]})

    def expect_reject(cid: str, inp: Dict[str, Any], shas: Dict[str, str], expected_substr: str) -> None:
        res = validate_reverification(inp, shas)
        joined = json.dumps(res["deficiencies"], ensure_ascii=False)
        ok = (
            res["overallVerdict"] == "FAIL_REVERIFICATION_OR_FALSE_GO_GUARD_DEFICIENT"
            and res["formalIntegrationAllowed"] is False
            and expected_substr in joined
        )
        checks.append({"id": cid, "passed": ok, "detail": joined})

    base_inp, base_shas = make_synthetic_valid_fixture()

    # Original 15 checks + 7 hardened regression checks (m01-m07) + 1 immutability check = 23 checks
    expect_pass("normal_6_of_6_reverified_with_owner_packet_no_go", copy.deepcopy(base_inp), dict(base_shas))

    x = copy.deepcopy(base_inp); x["pr653_summary"]["formalIntegrationAllowed"] = True
    expect_reject("rejects_packet_complete_false_go_in_pr653", x, dict(base_shas), "pr653_summary:false_go_formalIntegrationAllowed_not_false")

    x = copy.deepcopy(base_inp); x["pr650_matrix"]["blockers"][0]["status"] = "CLOSED"
    expect_reject("rejects_hold_own_01_closed_in_pr650_matrix", x, dict(base_shas), "pr650_matrix:blocker_not_HOLD_OPEN:HOLD-OWN-01")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["actualApproved"] = True; x["pr652_packet"]["decisionStatus"] = "APPROVED"
    expect_reject("rejects_packet_premature_owner_approved", x, dict(base_shas), "pr652_packet:decisionStatus_not_undecided")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["decisionAloneUnlocksFormalIntegration"] = True
    expect_reject("rejects_decision_alone_unlocks_formal", x, dict(base_shas), "pr652_packet:false_go_decisionAloneUnlocksFormalIntegration_not_false")

    x = copy.deepcopy(base_inp); x["pr650_summary"]["governance"]["formalBinding"] = 1
    expect_reject("rejects_nonzero_formalBinding_in_pr650", x, dict(base_shas), "pr650:governance_formalBinding_invalid")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["governance"]["formalBinding"] = False
    expect_reject("rejects_bool_as_int_formalBinding", x, dict(base_shas), "pr653_summary:governance_formalBinding_invalid")

    x = copy.deepcopy(base_inp); x["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"].pop()
    expect_reject("rejects_missing_blocker_in_pr631", x, dict(base_shas), "pr631:missing_ids")

    x = copy.deepcopy(base_inp); x["pr646_matrix"]["blockers"].append({"canonicalHoldId": "HOLD-OWN-01", "category": "owner-decision", "status": "HOLD_OPEN", "closableWithoutExternalOrOwnerAction": False})
    expect_reject("rejects_duplicate_blocker_in_pr646", x, dict(base_shas), "pr646_matrix:duplicate_ids")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["remainingOtherTrueBlockers"][0]["canonicalHoldId"] = "HOLD-UNKNOWN-99"
    expect_reject("rejects_unknown_blocker_in_pr652", x, dict(base_shas), "pr652_packet_reconstructed_6:unknown_ids")

    x = copy.deepcopy(base_inp); x["pr650_matrix"]["blockers"][3]["category"] = "live-check"
    expect_reject("rejects_category_drift_in_pr650", x, dict(base_shas), "pr650_matrix:category_drift")

    x = copy.deepcopy(base_inp); x["pr650_cross_review"]["totals"]["v2FalseAcceptanceRemaining"] = 1
    expect_reject("rejects_pr650_cross_review_fa_remaining", x, dict(base_shas), "pr650_cross_review:totals_invalid")

    x = copy.deepcopy(base_inp); x["pr653_cross_review"]["realDataNonRegression"]["passed"] = False
    expect_reject("rejects_pr653_cross_review_nonreg_false", x, dict(base_shas), "pr653_cross_review:non_regression_or_immut_failed")

    bad_shas = dict(base_shas); bad_shas["pr650_summary"] = "f" * 64
    expect_reject("rejects_cross_pr_sha256_mismatch", copy.deepcopy(base_inp), bad_shas, "pr653_summary:cross_pr_sha_mismatch:pr650_summary")

    x = copy.deepcopy(base_inp); x["pr646_summary"]["coverageAudit"]["closedBlockersCount"] = 1; x["pr646_summary"]["coverageAudit"]["openBlockersCount"] = 5
    expect_reject("rejects_closed_blockers_nonzero", x, dict(base_shas), "pr646:coverageAudit_openBlockersCount_invalid")

    # Hardening regression checks m01-m07
    x = copy.deepcopy(base_inp); x["pr650_matrix"]["blockers"][0]["closableWithoutExternalOrOwnerAction"] = True
    expect_reject("m01_rejects_matrix_closable_true", x, dict(base_shas), "pr650_matrix:closableWithoutExternalOrOwnerAction_not_false:HOLD-OWN-01")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["nonAssertionGuard"]["noDecisionMadeInPacket"] = False; x["pr652_packet"]["governanceBaseline"]["formalOperations"] = 5
    expect_reject("m02_rejects_packet_nonAssertionGuard_and_formalOps", x, dict(base_shas), "pr652_packet:nonAssertionGuard_noDecisionMadeInPacket_not_true")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["selfTest"]["passed"] = False; x["pr653_summary"]["selfTest"]["passedCount"] = 0
    expect_reject("m03_rejects_summary_selftest_failed", x, dict(base_shas), "pr653_summary:selfTest_invalid")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["packetAudit"]["optionsCount"] = 0; x["pr653_summary"]["packetAudit"]["citedPRsInBody"] = []
    expect_reject("m04_rejects_packetAudit_options_or_citedPRs_empty", x, dict(base_shas), "pr653_summary:packetAudit_options_invalid")

    x = copy.deepcopy(base_inp); x["pr650_summary"]["integratedValidatorChain"]["pr645"] = "GO_READY"
    expect_reject("m05_rejects_integratedValidatorChain_go_tamper", x, dict(base_shas), "pr650:integratedValidatorChain_mismatch:pr645")

    x = copy.deepcopy(base_inp); x["pr653_cross_review"]["targetPR"]["number"] = 999; x["pr653_cross_review"]["mutations"][0]["v2FalseAcceptance"] = True
    expect_reject("m06_rejects_pr653_targetPR_and_mutation_fa", x, dict(base_shas), "pr653_cross_review:targetPR_invalid")

    x = copy.deepcopy(base_inp); x["pr650_cross_review"]["targetPR"]["number"] = 999; x["pr650_cross_review"]["mutations"] = []
    expect_reject("m07_rejects_pr650_targetPR_and_mutations_empty", x, dict(base_shas), "pr650_cross_review:mutations_len_mismatch")

    # 23. Input SHA-256 immutability on temp files
    with tempfile.TemporaryDirectory() as td:
        tdir = pathlib.Path(td)
        tracked: List[pathlib.Path] = []
        for n, obj in base_inp.items():
            fp = tdir / f"{n}.json"
            fp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
            tracked.append(fp)
        before = {f.stem: sha256_file(f) for f in tracked}
        loaded, _ = load_real_inputs(tdir)
        rec = {rk: before[lk] for rk, lk in CROSS_HASH_MAP.items()}
        loaded["pr652_summary"]["inputFilesSha256Before"] = rec
        loaded["pr652_summary"]["inputFilesSha256After"] = rec
        loaded["pr653_summary"]["inputFilesSha256Before"] = rec
        loaded["pr653_summary"]["inputFilesSha256After"] = rec
        res = validate_reverification(loaded, before)
        after = {f.stem: sha256_file(f) for f in tracked}
        immut_ok = (before == after) and res["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET"
        checks.append({"id": "read_only_input_sha256_immutability", "passed": immut_ok, "detail": f"tracked={len(tracked)}"})

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.true_blockers_6_reverify_652_653_selftest.v2",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Hardened v2 re-verification validator for true-blockers-6 with #652/#653.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test suite.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, help="Directory containing the 11 read-only staging JSON inputs.")
    ap.add_argument("--out-dir", type=pathlib.Path, help="Directory to write summary.json and self-test.json.")
    args = ap.parse_args()

    if args.self_test and not args.inputs_dir:
        st = run_self_test()
        print(json.dumps(st, indent=2, ensure_ascii=False))
        return 0 if st["passed"] else 1

    if not args.inputs_dir:
        ap.error("Provide --self-test or --inputs-dir.")

    loaded, paths = load_real_inputs(args.inputs_dir)
    sha_before = {k: sha256_file(p) for k, p in sorted(paths.items())}

    res = validate_reverification(loaded, sha_before)

    sha_after = {k: sha256_file(p) for k, p in sorted(paths.items())}
    immut_ok = sha_before == sha_after
    if not immut_ok:
        res["deficiencies"].append("input_file_sha256_changed_during_validation")
        res["overallVerdict"] = "FAIL_REVERIFICATION_OR_FALSE_GO_GUARD_DEFICIENT"

    st = run_self_test()

    summary = {
        "schema": "pgextwin.true_blockers_6_reverify_652_653_summary.v2",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-final-coverage-reverification",
        **res,
        "selfTest": {
            "passed": st["passed"],
            "passedCount": st["passedCount"],
            "totalCount": st["totalCount"],
        },
        "inputImmutabilityVerified": immut_ok,
        "trackedInputFilesCount": len(paths),
        "inputFilesSha256Before": sha_before,
        "inputFilesSha256After": sha_after,
    }

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (args.out_dir / "self-test.json").write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if (summary["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET" and st["passed"] and immut_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
