#!/usr/bin/env python3
"""
Hardened v3 read-only final integrated re-verification validator across the full 7-PR chain:
  - #631, #646, #650, #652, #653, #655, #657

Hardening additions over #659 v1 (Round 1 / #661 v2, closing M01-M06):
  - M01: Enforce #652 packet schema ("pgextwin.owner_decision_packet.v1") and exact 3 options (A/B/C).
  - M02: Enforce #652/#653 summary packetAudit.remainingOtherTrueBlockersCount == 5.
  - M03: Enforce #655/#657 summary ownerPacketBridge.packetPR == 652 and hardenedValidatorPR == 653.
  - M04: Enforce exact targetPR commit HEADs in #650 (160547...), #653 (d11992...), #657 (a5aee2...) and reject degenerate all-zero hashes.
  - M05: Enforce cross-review arithmetic (v1CorrectlyRejected + v1FalseAcceptanceReproduced == mutationsTried) and per-category countsByCategory sums & 0 remaining FA across #650/#653/#657.
  - M06: Enforce upstream #646/#650 summary recorded inputFilesSha256 for #631 summary & deduplicated_holds match live #631 SHA-256.

Hardening additions over #661 v2 (Round 2 / v3, closing R2-M01 through R2-M08):
  - R2-M01: Enforce #631 summary counts.trueFormalIntegrationBlockerCount == 6 and strict trueBlockersByCategory.
  - R2-M02: Enforce #631 summary governanceBaselineAudit (baselineUnchanged=true, 296/296, repairPending=0, 0/296, counterEvidenceCount=0, counterEvidence=[]).
  - R2-M03: Enforce #652 packet options has strictly 3 dicts (no skipped non-dict junk) plus non-empty sourceReferences, postDecisionWorkOrder, plainLanguageExplanation, and deferralConsequences.
  - R2-M04: Enforce category == "owner-decision" in #652/#653 packetAudit and #655/#657 ownerPacketBridge.
  - R2-M05: Enforce exact expected overallVerdict and empty deficiencies in #650/#653/#657 cross-review realDataNonRegression.
  - R2-M06: Enforce per-category v1Rejected + v1FalseAcceptance == tried, category-to-totals v1 sum reconciliation, and unique non-empty mutation IDs across #650/#653/#657 cross-reviews.
  - R2-M07: Enforce strict int (non-bool, non-float) values in every categoryCounts / trueBlockersByCategory dict to block Python True==1 / 2.0==2 equality bypasses.
  - R2-M08: Enforce exact key set on #646/#650 integratedValidatorChain to block rogue extra keys.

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

EXPECTED_TARGET_HEADS: Dict[int, str] = {
    646: "1605471fa8013f773d722373e796a64446ea9945",
    652: "d11992f04c71944d125edc1d2263645930fcdbc1",
    655: "a5aee207af8b95275a2cf9cac74546562f09514f",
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
    "pr655_summary",
    "pr657_summary",
    "pr657_cross_review",
]

CROSS_HASH_KEYS_646_650 = ["pr631_summary", "pr631_deduplicated_holds"]

CROSS_HASH_MAP_652_653 = {
    "pr631_summary": "pr631_summary",
    "pr631_deduplicated_holds": "pr631_deduplicated_holds",
    "pr646_summary": "pr646_summary",
    "pr646_matrix": "pr646_matrix",
    "pr650_summary": "pr650_summary",
    "pr650_matrix": "pr650_matrix",
    "pr650_cross_review": "pr650_cross_review",
    "owner_decision_packet_json": "pr652_packet",
}

CROSS_HASH_KEYS_655_657 = [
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


def is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def is_exact_category_counts(val: Any) -> bool:
    if not isinstance(val, dict) or set(val.keys()) != set(EXPECTED_CATEGORY_COUNTS.keys()):
        return False
    return all(is_strict_int(val[k]) and val[k] == exp for k, exp in EXPECTED_CATEGORY_COUNTS.items())


def is_valid_commit_sha(val: Any) -> bool:
    return isinstance(val, str) and len(val) == 40 and all(c in "0123456789abcdef" for c in val) and len(set(val)) >= 2


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_governance(gov: Any, label: str, deficiencies: List[str], include_ops: bool = False) -> None:
    if not isinstance(gov, dict):
        deficiencies.append(f"{label}:governance_missing")
        return
    req = [("diagnosed", 296), ("repairPending", 0), ("formalBinding", 0), ("dispatches", 0)]
    if include_ops:
        req.extend([("formalOperations", 0), ("externalOperations", 0), ("repoMutations", 0)])
    for k, exp in req:
        v = gov.get(k)
        if not (is_strict_int(v) and v == exp):
            deficiencies.append(f"{label}:governance_{k}_invalid:got={v!r},expected={exp}")
    if gov.get("dotPRsUntouched") is not True:
        deficiencies.append(f"{label}:governance_dotPRsUntouched_not_true")


def check_coverage_audit_block(ca: Any, label: str, deficiencies: List[str], has_covered_key: bool = False) -> None:
    if not isinstance(ca, dict):
        deficiencies.append(f"{label}:coverageAudit_missing")
        return
    req = [
        ("expectedTrueBlockersTotal", 6),
        ("observedTrueBlockersTotal", 6),
        ("duplicateIdsCount", 0),
        ("missingIdsCount", 0),
        ("unknownIdsCount", 0),
        ("categoryDriftCount", 0),
        ("openBlockersCount", 6),
        ("closedBlockersCount", 0),
    ]
    if has_covered_key:
        req.append(("coveredInUnifiedMatrix", 6))
    for k, exp in req:
        v = ca.get(k)
        if not (is_strict_int(v) and v == exp):
            deficiencies.append(f"{label}:coverageAudit_{k}_invalid:got={v!r},expected={exp}")
    # R2-M07: strict int check on categoryCounts dict values (blocks True==1 / 2.0==2)
    if not is_exact_category_counts(ca.get("categoryCounts")):
        deficiencies.append(f"{label}:coverageAudit_categoryCounts_mismatch")


def audit_blocker_list(
    items: Any,
    label: str,
    require_open_status: bool,
    require_non_closable: bool,
    deficiencies: List[str],
) -> Dict[str, Any]:
    if not isinstance(items, list):
        deficiencies.append(f"{label}:blockers_not_list")
        return {"observedCount": 0, "duplicateIdsCount": 0, "missingIdsCount": 6, "unknownIdsCount": 0, "categoryDriftCount": 0, "openCount": 0, "closedCount": 0, "categoryCounts": {}}
    seen_norm: set[str] = set()
    dups, unknowns, drifts = [], [], []
    cat_counts: Dict[str, int] = {}
    open_cnt = closed_cnt = 0
    for idx, b in enumerate(items):
        if not isinstance(b, dict):
            deficiencies.append(f"{label}:item_not_dict[{idx}]")
            continue
        cid, cat = b.get("canonicalHoldId"), b.get("category")
        if not isinstance(cid, str) or not cid or cid != cid.strip():
            deficiencies.append(f"{label}:invalid_id[{idx}]={cid!r}")
            continue
        if cid.lower() in seen_norm:
            dups.append(cid)
        seen_norm.add(cid.lower())
        if cid not in EXPECTED_BLOCKERS:
            unknowns.append(cid)
        elif cat != EXPECTED_BLOCKERS[cid]:
            drifts.append(f"{cid}:{cat}!={EXPECTED_BLOCKERS[cid]}")
        if isinstance(cat, str):
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
        if require_open_status:
            if b.get("status") == "HOLD_OPEN":
                open_cnt += 1
            else:
                closed_cnt += 1
                deficiencies.append(f"{label}:blocker_not_HOLD_OPEN:{cid}={b.get('status')!r}")
        else:
            if b.get("blocksFormalIntegration") is True:
                open_cnt += 1
            else:
                closed_cnt += 1
                deficiencies.append(f"{label}:blocker_not_blocking:{cid}")
        if require_non_closable and b.get("closableWithoutExternalOrOwnerAction") is not False:
            deficiencies.append(f"{label}:closable_not_false:{cid}")
    missing = sorted(set(EXPECTED_BLOCKERS) - {b.get("canonicalHoldId") for b in items if isinstance(b, dict)})
    if dups:
        deficiencies.append(f"{label}:duplicate_ids:{dups}")
    if missing:
        deficiencies.append(f"{label}:missing_ids:{missing}")
    if unknowns:
        deficiencies.append(f"{label}:unknown_ids:{unknowns}")
    if drifts:
        deficiencies.append(f"{label}:category_drift:{drifts}")
    if not is_exact_category_counts(cat_counts):
        deficiencies.append(f"{label}:category_counts_mismatch:got={cat_counts}")
    return {
        "observedCount": len(items),
        "duplicateIdsCount": len(dups),
        "missingIdsCount": len(missing),
        "unknownIdsCount": len(unknowns),
        "categoryDriftCount": len(drifts),
        "openCount": open_cnt,
        "closedCount": closed_cnt,
        "categoryCounts": cat_counts,
    }


def check_cross_review(
    cr: Any,
    label: str,
    expected_target_pr: int,
    min_selftest: int,
    uses_strict_key: bool,
    expected_nonreg_verdict: str,
    deficiencies: List[str],
) -> None:
    if not isinstance(cr, dict):
        deficiencies.append(f"{label}:missing")
        return
    tp = cr.get("targetPR") or {}
    if not (is_strict_int(tp.get("number")) and tp.get("number") == expected_target_pr):
        deficiencies.append(f"{label}:targetPR_invalid:{tp.get('number')!r}")
    # M04: verify exact targetPR commit HEAD
    head_val = tp.get("head") if uses_strict_key else tp.get("headRefOid")
    exp_head = EXPECTED_TARGET_HEADS.get(expected_target_pr)
    if not is_valid_commit_sha(head_val) or (exp_head and head_val != exp_head):
        deficiencies.append(f"{label}:targetPR_head_invalid:{head_val!r}")

    tot = cr.get("totals") or {}
    tried = tot.get("mutationsTried")
    v1_rej = tot.get("v1CorrectlyRejected")
    v1_fa = tot.get("v1FalseAcceptanceReproduced")
    v2_rej = tot.get("v2StrictlyRejected")
    rem = tot.get("v2FalseAcceptanceRemaining")
    if not (is_strict_int(tried) and tried > 0 and is_strict_int(v2_rej) and v2_rej == tried and is_strict_int(rem) and rem == 0):
        deficiencies.append(f"{label}:totals_invalid:tried={tried!r},v2Rej={v2_rej!r},rem={rem!r}")
    # M05: v1 arithmetic check
    if not (is_strict_int(v1_rej) and v1_rej >= 0 and is_strict_int(v1_fa) and v1_fa >= 0 and is_strict_int(tried) and (v1_rej + v1_fa) == tried):
        deficiencies.append(f"{label}:v1_totals_math_mismatch:v1Rej={v1_rej!r},v1FA={v1_fa!r},tried={tried!r}")

    # M05 + R2-M06: countsByCategory reconciliation (both v2 and v1)
    cbc = cr.get("countsByCategory")
    if not isinstance(cbc, dict) or len(cbc) == 0:
        deficiencies.append(f"{label}:countsByCategory_missing")
    else:
        sum_tried = 0
        sum_v2_rej = 0
        sum_v1_rej = 0
        sum_v1_fa = 0
        rem_key = "v2FalseAccepted" if uses_strict_key else "v2Remaining"
        v1_fa_key = "v1FalseAccepted" if uses_strict_key else "v1FalseAcceptance"
        for cname, cvals in cbc.items():
            if not isinstance(cvals, dict):
                deficiencies.append(f"{label}:countsByCategory_not_dict:{cname}")
                continue
            ct = cvals.get("tried")
            cv2r = cvals.get("v2Rejected")
            cv2rem = cvals.get(rem_key)
            cv1r = cvals.get("v1Rejected")
            cv1fa = cvals.get(v1_fa_key)
            if not (is_strict_int(ct) and ct > 0 and is_strict_int(cv2r) and cv2r == ct and is_strict_int(cv2rem) and cv2rem == 0):
                deficiencies.append(f"{label}:countsByCategory_invalid:{cname}={cvals!r}")
            else:
                sum_tried += ct
                sum_v2_rej += cv2r
            if not (is_strict_int(cv1r) and cv1r >= 0 and is_strict_int(cv1fa) and cv1fa >= 0 and is_strict_int(ct) and (cv1r + cv1fa) == ct):
                deficiencies.append(f"{label}:countsByCategory_v1_math_invalid:{cname}={cvals!r}")
            else:
                sum_v1_rej += cv1r
                sum_v1_fa += cv1fa
        if is_strict_int(tried) and (sum_tried != tried or sum_v2_rej != tried):
            deficiencies.append(f"{label}:countsByCategory_sum_mismatch:sumTried={sum_tried},sumV2Rej={sum_v2_rej},tried={tried}")
        if is_strict_int(v1_rej) and is_strict_int(v1_fa) and (sum_v1_rej != v1_rej or sum_v1_fa != v1_fa):
            deficiencies.append(f"{label}:countsByCategory_v1_sum_mismatch:sumV1Rej={sum_v1_rej},sumV1FA={sum_v1_fa}")

    st = cr.get("v2SelfTest") or {}
    if st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_selftest):
        deficiencies.append(f"{label}:selftest_invalid")
    nr = cr.get("realDataNonRegression") or {}
    if nr.get("passed") is not True or nr.get("formalIntegrationAllowed") is not False or nr.get("inputImmutabilityVerified") is not True:
        deficiencies.append(f"{label}:non_regression_or_immut_failed")
    # R2-M05: verify realDataNonRegression overallVerdict and empty deficiencies
    if nr.get("overallVerdict") != expected_nonreg_verdict:
        deficiencies.append(f"{label}:non_regression_verdict_invalid:{nr.get('overallVerdict')!r}")
    if "deficiencies" in nr and nr.get("deficiencies") != []:
        deficiencies.append(f"{label}:non_regression_deficiencies_nonempty:{nr.get('deficiencies')!r}")

    muts = cr.get("mutations")
    if not isinstance(muts, list) or not is_strict_int(tried) or len(muts) != tried:
        deficiencies.append(f"{label}:mutations_len_mismatch")
    else:
        seen_mids: set[str] = set()
        for m in muts:
            if not isinstance(m, dict):
                deficiencies.append(f"{label}:mutation_not_dict")
                break
            mid = m.get("id")
            if not isinstance(mid, str) or not mid or mid != mid.strip():
                deficiencies.append(f"{label}:mutation_id_invalid:{mid!r}")
                break
            if mid in seen_mids:
                deficiencies.append(f"{label}:mutation_id_duplicate:{mid}")
                break
            seen_mids.add(mid)
            if uses_strict_key:
                if m.get("v2StrictlyRejected") is not True:
                    deficiencies.append(f"{label}:mutation_not_strictly_rejected")
                    break
            else:
                if m.get("v2Rejected") is not True or m.get("v2FalseAcceptance") is not False:
                    deficiencies.append(f"{label}:mutation_not_strictly_rejected")
                    break


def validate_final_integration(
    inputs: Dict[str, Any],
    live_input_shas: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    deficiencies: List[str] = []

    # 1. #631 (R2-M01 & R2-M02 hardened: counts & governanceBaselineAudit)
    p631_sum = inputs.get("pr631_summary")
    p631_dedup = inputs.get("pr631_deduplicated_holds")
    if not isinstance(p631_sum, dict) or p631_sum.get("overallVerdict") != "HOLD_FORMAL_INTEGRATION_BLOCKED":
        deficiencies.append("pr631:summary_verdict_invalid")
    else:
        if p631_sum.get("inputImmutabilityVerified") is not True:
            deficiencies.append("pr631:immutability_not_verified")
        c631 = p631_sum.get("counts")
        if not isinstance(c631, dict):
            deficiencies.append("pr631:counts_missing")
        else:
            if not (is_strict_int(c631.get("trueFormalIntegrationBlockerCount")) and c631["trueFormalIntegrationBlockerCount"] == 6):
                deficiencies.append(f"pr631:trueFormalIntegrationBlockerCount_invalid:{c631.get('trueFormalIntegrationBlockerCount')!r}")
            if not is_exact_category_counts(c631.get("trueBlockersByCategory")):
                deficiencies.append(f"pr631:trueBlockersByCategory_mismatch:{c631.get('trueBlockersByCategory')!r}")
        gba = p631_sum.get("governanceBaselineAudit")
        if not isinstance(gba, dict):
            deficiencies.append("pr631:governanceBaselineAudit_missing")
        else:
            if (
                gba.get("baselineUnchanged") is not True
                or gba.get("expectedDiagnostic") != "296/296"
                or not (is_strict_int(gba.get("expectedRepairPending")) and gba["expectedRepairPending"] == 0)
                or gba.get("expectedFormalBinding") != "0/296"
                or not (is_strict_int(gba.get("counterEvidenceCount")) and gba["counterEvidenceCount"] == 0)
                or gba.get("counterEvidence") != []
            ):
                deficiencies.append("pr631:governanceBaselineAudit_invalid")

    audit_631 = audit_blocker_list(
        p631_dedup.get("trueFormalIntegrationBlockers") if isinstance(p631_dedup, dict) else None,
        "pr631",
        require_open_status=False,
        require_non_closable=False,
        deficiencies=deficiencies,
    )

    # 2. #646 & #650 (M06 + R2-M08 hardened: recorded #631 SHA-256 chain & exact integratedValidatorChain keys)
    for label, sum_k, mat_k in (("pr646", "pr646_summary", "pr646_matrix"), ("pr650", "pr650_summary", "pr650_matrix")):
        s, m = inputs.get(sum_k), inputs.get(mat_k)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:summary_missing")
        else:
            if s.get("overallVerdict") != "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED":
                deficiencies.append(f"{label}:verdict_invalid")
            if s.get("formalIntegrationAllowed") is not False:
                deficiencies.append(f"{label}:false_go_formalIntegrationAllowed_not_false")
            if s.get("falseGoPrevented") is not True or s.get("deficiencies") != [] or s.get("inputImmutabilityVerified") is not True:
                deficiencies.append(f"{label}:guard_or_immut_invalid")
            chain = s.get("integratedValidatorChain")
            if (
                not isinstance(chain, dict)
                or set(chain.keys()) != set(EXPECTED_INTEGRATED_CHAIN.keys())
                or any(chain.get(ck) != cv for ck, cv in EXPECTED_INTEGRATED_CHAIN.items())
            ):
                deficiencies.append(f"{label}:integratedValidatorChain_mismatch")
            check_coverage_audit_block(s.get("coverageAudit"), label, deficiencies, has_covered_key=True)
            check_governance(s.get("governance"), label, deficiencies)
            if live_input_shas is not None:
                rec_shas = s.get("inputFilesSha256") or {}
                for rk in CROSS_HASH_KEYS_646_650:
                    if rec_shas.get(rk) != live_input_shas.get(rk):
                        deficiencies.append(f"{label}:upstream_sha_mismatch:{rk}")
        if not isinstance(m, dict) or not (is_strict_int(m.get("totalBlockers")) and m.get("totalBlockers") == 6):
            deficiencies.append(f"{label}:matrix_totalBlockers_not_6")
        audit_blocker_list(m.get("blockers") if isinstance(m, dict) else None, f"{label}_matrix", True, True, deficiencies)

    check_cross_review(
        inputs.get("pr650_cross_review"),
        "pr650_cross_review",
        646,
        20,
        True,
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
        deficiencies,
    )

    # 3. #652 packet (M01 + R2-M03 hardened: strict 3-dict options A/B/C & non-empty packet body fields)
    pkt = inputs.get("pr652_packet")
    if not isinstance(pkt, dict):
        deficiencies.append("pr652_packet:missing")
    else:
        if pkt.get("schema") != "pgextwin.owner_decision_packet.v1":
            deficiencies.append(f"pr652_packet:schema_invalid:{pkt.get('schema')!r}")
        opts = pkt.get("options")
        if (
            not isinstance(opts, list)
            or len(opts) != 3
            or not all(isinstance(o, dict) for o in opts)
            or [o.get("optionId") for o in opts] != ["A", "B", "C"]
        ):
            deficiencies.append("pr652_packet:options_not_ABC")
        if not isinstance(pkt.get("sourceReferences"), list) or len(pkt["sourceReferences"]) < 1:
            deficiencies.append("pr652_packet:sourceReferences_empty")
        if not isinstance(pkt.get("postDecisionWorkOrder"), list) or len(pkt["postDecisionWorkOrder"]) < 1:
            deficiencies.append("pr652_packet:postDecisionWorkOrder_empty")
        if not isinstance(pkt.get("plainLanguageExplanation"), (str, dict)) or not pkt.get("plainLanguageExplanation"):
            deficiencies.append("pr652_packet:plainLanguageExplanation_empty")
        if not isinstance(pkt.get("deferralConsequences"), (str, dict, list)) or not pkt.get("deferralConsequences"):
            deficiencies.append("pr652_packet:deferralConsequences_empty")
        if pkt.get("blockerId") != "HOLD-OWN-01" or pkt.get("category") != "owner-decision":
            deficiencies.append("pr652_packet:blocker_identity_mismatch")
        if pkt.get("decisionStatus") != "UNDECIDED_PENDING_OWNER":
            deficiencies.append(f"pr652_packet:decisionStatus_not_undecided:{pkt.get('decisionStatus')!r}")
        if pkt.get("actualApproved") is not False or pkt.get("actualChoice") is not None:
            deficiencies.append("pr652_packet:owner_already_approved_or_chosen")
        if pkt.get("formalIntegrationAllowed") is not False or pkt.get("decisionAloneUnlocksFormalIntegration") is not False:
            deficiencies.append("pr652_packet:false_go_flag_true")
        if not (is_strict_int(pkt.get("remainingOtherTrueBlockersCount")) and pkt.get("remainingOtherTrueBlockersCount") == 5):
            deficiencies.append("pr652_packet:remainingOtherTrueBlockersCount_not_5")
        other5 = pkt.get("remainingOtherTrueBlockers")
        if isinstance(other5, list):
            st_own = "HOLD_OPEN" if (pkt.get("decisionStatus") == "UNDECIDED_PENDING_OWNER" and pkt.get("actualApproved") is False) else "CLOSED_PREMATURE"
            audit_blocker_list(
                [{"canonicalHoldId": pkt.get("blockerId"), "category": pkt.get("category"), "status": st_own}] + other5,
                "pr652_packet_reconstructed_6",
                True,
                False,
                deficiencies,
            )
        else:
            deficiencies.append("pr652_packet:remainingOtherTrueBlockers_not_list")
        check_governance(pkt.get("governanceBaseline"), "pr652_packet", deficiencies, include_ops=True)
        nag = pkt.get("nonAssertionGuard")
        if not isinstance(nag, dict) or any(nag.get(k) is not True for k in ("noUnfoundedAssertions", "noDecisionMadeInPacket", "noFormalBindingOrPublication", "dotPRsUntouched")):
            deficiencies.append("pr652_packet:nonAssertionGuard_invalid")

    # #652 & #653 summaries (M02 + R2-M04 hardened: remainingOtherTrueBlockersCount == 5 & category == owner-decision)
    for label, key, min_st, req_cited in (("pr652_summary", "pr652_summary", 15, False), ("pr653_summary", "pr653_summary", 23, True)):
        s = inputs.get(key)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:missing")
            continue
        if s.get("overallVerdict") != "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO":
            deficiencies.append(f"{label}:verdict_invalid")
        if s.get("formalIntegrationAllowed") is not False or s.get("falseGoPrevented") is not True or s.get("deficiencies") != [] or s.get("inputImmutabilityVerified") is not True:
            deficiencies.append(f"{label}:guard_or_immut_invalid")
        st = s.get("selfTest") or {}
        if st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_st):
            deficiencies.append(f"{label}:selfTest_invalid")
        pa = s.get("packetAudit") or {}
        if (
            pa.get("blockerId") != "HOLD-OWN-01"
            or pa.get("category") != "owner-decision"
            or pa.get("decisionStatus") != "UNDECIDED_PENDING_OWNER"
            or pa.get("actualApproved") is not False
        ):
            deficiencies.append(f"{label}:packetAudit_owner_state_invalid")
        if not (is_strict_int(pa.get("remainingOtherTrueBlockersCount")) and pa.get("remainingOtherTrueBlockersCount") == 5):
            deficiencies.append(f"{label}:packetAudit_remainingOtherTrueBlockersCount_not_5:{pa.get('remainingOtherTrueBlockersCount')!r}")
        if not (is_strict_int(pa.get("optionsCount")) and pa.get("optionsCount") == 3) or pa.get("optionIds") != ["A", "B", "C"]:
            deficiencies.append(f"{label}:packetAudit_options_invalid")
        if req_cited and (not isinstance(pa.get("citedPRsInBody"), list) or not {631, 646, 650}.issubset(set(pa["citedPRsInBody"]))):
            deficiencies.append(f"{label}:packetAudit_citedPRsInBody_incomplete")
        check_governance(s.get("governance"), label, deficiencies)
        if live_input_shas is not None:
            rb, ra = s.get("inputFilesSha256Before") or {}, s.get("inputFilesSha256After") or {}
            if rb != ra or any(rb.get(rk) != live_input_shas.get(lk) for rk, lk in CROSS_HASH_MAP_652_653.items()):
                deficiencies.append(f"{label}:cross_pr_sha_mismatch")

    check_cross_review(
        inputs.get("pr653_cross_review"),
        "pr653_cross_review",
        652,
        23,
        False,
        "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
        deficiencies,
    )

    # 4. #655 & #657 summaries (M03 + R2-M04 hardened: packetPR==652, hardenedValidatorPR==653, category==owner-decision)
    for label, key, min_st in (("pr655_summary", "pr655_summary", 16), ("pr657_summary", "pr657_summary", 23)):
        s = inputs.get(key)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:missing")
            continue
        if s.get("overallVerdict") != "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET":
            deficiencies.append(f"{label}:verdict_invalid:{s.get('overallVerdict')!r}")
        if s.get("formalIntegrationAllowed") is not False:
            deficiencies.append(f"{label}:false_go_formalIntegrationAllowed_not_false")
        if s.get("falseGoPrevented") is not True or s.get("packetComplete") is not True:
            deficiencies.append(f"{label}:packet_or_guard_flag_invalid")
        if s.get("ownerDecisionMade") is not False or s.get("packetCompletionTreatedAsGo") is not False:
            deficiencies.append(f"{label}:false_go_owner_or_packet_treated_as_go")
        if s.get("deficiencies") != [] or s.get("inputImmutabilityVerified") is not True:
            deficiencies.append(f"{label}:deficiencies_or_immut_invalid")
        st = s.get("selfTest") or {}
        if st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_st):
            deficiencies.append(f"{label}:selfTest_invalid")
        ob = s.get("ownerPacketBridge") or {}
        if (
            ob.get("blockerId") != "HOLD-OWN-01"
            or ob.get("category") != "owner-decision"
            or ob.get("decisionStatus") != "UNDECIDED_PENDING_OWNER"
            or ob.get("actualApproved") is not False
            or ob.get("actualChoice") is not None
            or ob.get("blockerStatusIn6Matrix") != "HOLD_OPEN"
            or not (is_strict_int(ob.get("packetPR")) and ob.get("packetPR") == 652)
            or not (is_strict_int(ob.get("hardenedValidatorPR")) and ob.get("hardenedValidatorPR") == 653)
        ):
            deficiencies.append(f"{label}:ownerPacketBridge_invalid")
        check_coverage_audit_block(s.get("coverageAudit"), label, deficiencies)
        check_governance(s.get("governance"), label, deficiencies)
        if live_input_shas is not None:
            rb, ra = s.get("inputFilesSha256Before") or {}, s.get("inputFilesSha256After") or {}
            if rb != ra or any(rb.get(k) != live_input_shas.get(k) for k in CROSS_HASH_KEYS_655_657):
                deficiencies.append(f"{label}:cross_pr_sha_mismatch")

    check_cross_review(
        inputs.get("pr657_cross_review"),
        "pr657_cross_review",
        655,
        23,
        False,
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
        deficiencies,
    )

    verdict = (
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2"
        if len(deficiencies) == 0
        else "FAIL_FINAL_INTEGRATION_REVERIFY_V2_DEFICIENT"
    )
    return {
        "overallVerdict": verdict,
        "formalIntegrationAllowed": False,
        "falseGoPrevented": True,
        "packetComplete": len(deficiencies) == 0,
        "ownerDecisionMade": False,
        "decisionStatus": "UNDECIDED_PENDING_OWNER",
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
        "integratedChainPRs": [631, 646, 650, 652, 653, 655, 657],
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
    blockers_dedup = [{"canonicalHoldId": k, "category": v, "blocksFormalIntegration": True} for k, v in EXPECTED_BLOCKERS.items()]
    blockers_mat = [{"canonicalHoldId": k, "category": v, "status": "HOLD_OPEN", "closableWithoutExternalOrOwnerAction": False} for k, v in EXPECTED_BLOCKERS.items()]
    cov_full = {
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
    rec_646_650 = {k: live_shas[k] for k in CROSS_HASH_KEYS_646_650}
    rec_652_653 = {rk: live_shas[lk] for rk, lk in CROSS_HASH_MAP_652_653.items()}
    rec_655_657 = {k: live_shas[k] for k in CROSS_HASH_KEYS_655_657}
    bridge = {
        "blockerId": "HOLD-OWN-01",
        "category": "owner-decision",
        "packetPR": 652,
        "hardenedValidatorPR": 653,
        "decisionStatus": "UNDECIDED_PENDING_OWNER",
        "actualApproved": False,
        "actualChoice": None,
        "blockerStatusIn6Matrix": "HOLD_OPEN",
    }

    inputs = {
        "pr631_summary": {
            "overallVerdict": "HOLD_FORMAL_INTEGRATION_BLOCKED",
            "inputImmutabilityVerified": True,
            "counts": {
                "trueFormalIntegrationBlockerCount": 6,
                "trueBlockersByCategory": dict(EXPECTED_CATEGORY_COUNTS),
            },
            "governanceBaselineAudit": {
                "expectedDiagnostic": "296/296",
                "expectedRepairPending": 0,
                "expectedFormalBinding": "0/296",
                "counterEvidenceCount": 0,
                "counterEvidence": [],
                "baselineUnchanged": True,
            },
        },
        "pr631_deduplicated_holds": {"trueFormalIntegrationBlockers": blockers_dedup},
        "pr646_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "inputFilesSha256": copy.deepcopy(rec_646_650),
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
        },
        "pr646_matrix": {"totalBlockers": 6, "blockers": copy.deepcopy(blockers_mat)},
        "pr650_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "inputFilesSha256": copy.deepcopy(rec_646_650),
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
        },
        "pr650_matrix": {"totalBlockers": 6, "blockers": copy.deepcopy(blockers_mat)},
        "pr650_cross_review": {
            "targetPR": {"number": 646, "head": EXPECTED_TARGET_HEADS[646]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAccepted": 1, "v2Rejected": 2, "v2FalseAccepted": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 20, "totalCount": 20},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
                "formalIntegrationAllowed": False,
                "inputImmutabilityVerified": True,
            },
            "mutations": [{"id": "M01", "v2StrictlyRejected": True}, {"id": "M02", "v2StrictlyRejected": True}],
        },
        "pr652_packet": {
            "schema": "pgextwin.owner_decision_packet.v1",
            "options": [{"optionId": "A"}, {"optionId": "B"}, {"optionId": "C"}],
            "sourceReferences": [{"pr": 631, "file": "docs/hold-dedup/summary.json"}],
            "postDecisionWorkOrder": [{"step": 1, "action": "record owner choice"}],
            "plainLanguageExplanation": "Owner decision required for HOLD-OWN-01.",
            "deferralConsequences": {"summary": "Formal integration stays blocked."},
            "blockerId": "HOLD-OWN-01",
            "category": "owner-decision",
            "decisionStatus": "UNDECIDED_PENDING_OWNER",
            "actualApproved": False,
            "actualChoice": None,
            "formalIntegrationAllowed": False,
            "decisionAloneUnlocksFormalIntegration": False,
            "remainingOtherTrueBlockersCount": 5,
            "remainingOtherTrueBlockers": [{"canonicalHoldId": k, "category": v, "status": "HOLD_OPEN"} for k, v in EXPECTED_BLOCKERS.items() if k != "HOLD-OWN-01"],
            "governanceBaseline": copy.deepcopy(gov_pkt),
            "nonAssertionGuard": {"noUnfoundedAssertions": True, "noDecisionMadeInPacket": True, "noFormalBindingOrPublication": True, "dotPRsUntouched": True},
        },
        "pr652_summary": {
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 15, "totalCount": 15},
            "packetAudit": {"blockerId": "HOLD-OWN-01", "category": "owner-decision", "decisionStatus": "UNDECIDED_PENDING_OWNER", "actualApproved": False, "optionsCount": 3, "optionIds": ["A", "B", "C"], "remainingOtherTrueBlockersCount": 5},
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_652_653),
            "inputFilesSha256After": copy.deepcopy(rec_652_653),
        },
        "pr653_summary": {
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "packetAudit": {"blockerId": "HOLD-OWN-01", "category": "owner-decision", "decisionStatus": "UNDECIDED_PENDING_OWNER", "actualApproved": False, "optionsCount": 3, "optionIds": ["A", "B", "C"], "citedPRsInBody": [615, 630, 631, 646, 650], "remainingOtherTrueBlockersCount": 5},
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_652_653),
            "inputFilesSha256After": copy.deepcopy(rec_652_653),
        },
        "pr653_cross_review": {
            "targetPR": {"number": 652, "headRefOid": EXPECTED_TARGET_HEADS[652]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAcceptance": 1, "v2Rejected": 2, "v2Remaining": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
                "formalIntegrationAllowed": False,
                "deficiencies": [],
                "inputImmutabilityVerified": True,
            },
            "mutations": [{"id": "M01", "v2Rejected": True, "v2FalseAcceptance": False}, {"id": "M02", "v2Rejected": True, "v2FalseAcceptance": False}],
        },
        "pr655_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "packetComplete": True,
            "ownerDecisionMade": False,
            "packetCompletionTreatedAsGo": False,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 16, "totalCount": 16},
            "ownerPacketBridge": copy.deepcopy(bridge),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_655_657),
            "inputFilesSha256After": copy.deepcopy(rec_655_657),
        },
        "pr657_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "packetComplete": True,
            "ownerDecisionMade": False,
            "packetCompletionTreatedAsGo": False,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "selfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "ownerPacketBridge": copy.deepcopy(bridge),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_655_657),
            "inputFilesSha256After": copy.deepcopy(rec_655_657),
        },
        "pr657_cross_review": {
            "targetPR": {"number": 655, "headRefOid": EXPECTED_TARGET_HEADS[655]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAcceptance": 1, "v2Rejected": 2, "v2Remaining": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
                "formalIntegrationAllowed": False,
                "deficiencies": [],
                "inputImmutabilityVerified": True,
            },
            "mutations": [{"id": "M01", "v2Rejected": True, "v2FalseAcceptance": False}, {"id": "M02", "v2Rejected": True, "v2FalseAcceptance": False}],
        },
    }
    return inputs, live_shas


def run_self_test() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def expect_pass(cid: str, inp: Dict[str, Any], shas: Dict[str, str]) -> None:
        res = validate_final_integration(inp, shas)
        ok = (
            res["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2"
            and res["formalIntegrationAllowed"] is False
            and res["ownerDecisionMade"] is False
            and res["decisionStatus"] == "UNDECIDED_PENDING_OWNER"
            and res["packetCompletionTreatedAsGo"] is False
            and len(res["deficiencies"]) == 0
        )
        checks.append({"id": cid, "passed": ok, "detail": res["overallVerdict"]})

    def expect_reject(cid: str, inp: Dict[str, Any], shas: Dict[str, str], expected_substr: str) -> None:
        res = validate_final_integration(inp, shas)
        joined = json.dumps(res["deficiencies"], ensure_ascii=False)
        ok = (
            res["overallVerdict"] == "FAIL_FINAL_INTEGRATION_REVERIFY_V2_DEFICIENT"
            and res["formalIntegrationAllowed"] is False
            and expected_substr in joined
        )
        checks.append({"id": cid, "passed": ok, "detail": joined})

    base_inp, base_shas = make_synthetic_valid_fixture()

    # Original 17 + Round-1 6 (m01-m06) + Round-2 8 (r2_m01-r2_m08) + 1 immutability = 32 checks
    expect_pass("normal_7pr_final_integrated_v2_no_go", copy.deepcopy(base_inp), dict(base_shas))

    x = copy.deepcopy(base_inp); x["pr657_summary"]["formalIntegrationAllowed"] = True
    expect_reject("rejects_pr657_formalIntegrationAllowed_true", x, dict(base_shas), "pr657_summary:false_go_formalIntegrationAllowed_not_false")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["packetCompletionTreatedAsGo"] = True
    expect_reject("rejects_pr657_packetCompletionTreatedAsGo_true", x, dict(base_shas), "pr657_summary:false_go_owner_or_packet_treated_as_go")

    x = copy.deepcopy(base_inp); x["pr655_summary"]["ownerDecisionMade"] = True
    expect_reject("rejects_pr655_ownerDecisionMade_true", x, dict(base_shas), "pr655_summary:false_go_owner_or_packet_treated_as_go")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["ownerPacketBridge"]["decisionStatus"] = "APPROVED"
    expect_reject("rejects_pr657_bridge_decisionStatus_approved", x, dict(base_shas), "pr657_summary:ownerPacketBridge_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["targetPR"]["number"] = 999
    expect_reject("rejects_pr657_cross_review_wrong_targetPR", x, dict(base_shas), "pr657_cross_review:targetPR_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["mutations"][0]["v2FalseAcceptance"] = True
    expect_reject("rejects_pr657_cross_review_mutation_fa_true", x, dict(base_shas), "pr657_cross_review:mutation_not_strictly_rejected")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["totals"]["v2FalseAcceptanceRemaining"] = 1
    expect_reject("rejects_pr657_cross_review_fa_remaining_nonzero", x, dict(base_shas), "pr657_cross_review:totals_invalid")

    x = copy.deepcopy(base_inp); x["pr655_summary"]["selfTest"]["passedCount"] = 10
    expect_reject("rejects_pr655_selftest_partial", x, dict(base_shas), "pr655_summary:selfTest_invalid")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["actualApproved"] = True
    expect_reject("rejects_pr652_packet_actualApproved_true", x, dict(base_shas), "pr652_packet:owner_already_approved_or_chosen")

    x = copy.deepcopy(base_inp); x["pr650_matrix"]["blockers"][0]["closableWithoutExternalOrOwnerAction"] = True
    expect_reject("rejects_pr650_matrix_closable_true", x, dict(base_shas), "pr650_matrix:closable_not_false:HOLD-OWN-01")

    x = copy.deepcopy(base_inp); x["pr650_summary"]["integratedValidatorChain"]["pr645"] = "GO_READY"
    expect_reject("rejects_pr650_chain_go_tamper", x, dict(base_shas), "pr650:integratedValidatorChain_mismatch")

    x = copy.deepcopy(base_inp); x["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"].pop()
    expect_reject("rejects_pr631_missing_blocker", x, dict(base_shas), "pr631:missing_ids")

    x = copy.deepcopy(base_inp); x["pr650_matrix"]["blockers"][3]["category"] = "live-check"
    expect_reject("rejects_pr650_category_drift", x, dict(base_shas), "pr650_matrix:category_drift")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["governance"]["formalBinding"] = False
    expect_reject("rejects_bool_as_int_formalBinding", x, dict(base_shas), "pr657_summary:governance_formalBinding_invalid")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["governance"]["formalBinding"] = 1
    expect_reject("rejects_nonzero_formalBinding", x, dict(base_shas), "pr657_summary:governance_formalBinding_invalid")

    bad_shas = dict(base_shas); bad_shas["pr653_summary"] = "f" * 64
    expect_reject("rejects_cross_pr_sha_mismatch_in_pr657", copy.deepcopy(base_inp), bad_shas, "pr657_summary:cross_pr_sha_mismatch")

    # Round-1 hardening regression checks m01-m06
    x = copy.deepcopy(base_inp); x["pr652_packet"]["options"] = []; x["pr652_packet"]["schema"] = "tampered.v0"
    expect_reject("m01_rejects_packet_options_empty_and_schema_tamper", x, dict(base_shas), "pr652_packet:options_not_ABC")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["packetAudit"]["remainingOtherTrueBlockersCount"] = 0
    expect_reject("m02_rejects_packetAudit_remainingOtherTrueBlockersCount_zero", x, dict(base_shas), "pr653_summary:packetAudit_remainingOtherTrueBlockersCount_not_5")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["ownerPacketBridge"]["hardenedValidatorPR"] = 999
    expect_reject("m03_rejects_ownerPacketBridge_forged_pr_pointer", x, dict(base_shas), "pr657_summary:ownerPacketBridge_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["targetPR"]["headRefOid"] = "0" * 40
    expect_reject("m04_rejects_cross_review_all_zero_target_head", x, dict(base_shas), "pr657_cross_review:targetPR_head_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["countsByCategory"]["CAT-1"]["v2Remaining"] = 5; x["pr657_cross_review"]["totals"]["v1CorrectlyRejected"] = 99
    expect_reject("m05_rejects_countsByCategory_remaining_and_v1_math", x, dict(base_shas), "pr657_cross_review:v1_totals_math_mismatch")

    x = copy.deepcopy(base_inp); x["pr650_summary"]["inputFilesSha256"]["pr631_summary"] = "0" * 64
    expect_reject("m06_rejects_pr650_upstream_sha256_forgery", x, dict(base_shas), "pr650:upstream_sha_mismatch:pr631_summary")

    # Round-2 hardening regression checks r2_m01-r2_m08
    x = copy.deepcopy(base_inp); x["pr631_summary"]["counts"]["trueFormalIntegrationBlockerCount"] = 0; x["pr631_summary"]["counts"]["trueBlockersByCategory"] = {}
    expect_reject("r2_m01_rejects_pr631_counts_zeroed", x, dict(base_shas), "pr631:trueFormalIntegrationBlockerCount_invalid")

    x = copy.deepcopy(base_inp); x["pr631_summary"]["governanceBaselineAudit"]["baselineUnchanged"] = False; x["pr631_summary"]["governanceBaselineAudit"]["expectedFormalBinding"] = "296/296"
    expect_reject("r2_m02_rejects_pr631_governanceBaselineAudit_tamper", x, dict(base_shas), "pr631:governanceBaselineAudit_invalid")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["options"].insert(1, "junk"); x["pr652_packet"]["sourceReferences"] = []
    expect_reject("r2_m03_rejects_packet_junk_option_and_empty_refs", x, dict(base_shas), "pr652_packet:options_not_ABC")

    x = copy.deepcopy(base_inp); x["pr652_summary"]["packetAudit"]["category"] = "live-check"; x["pr657_summary"]["ownerPacketBridge"]["category"] = "live-check"
    expect_reject("r2_m04_rejects_packetAudit_and_bridge_category_drift", x, dict(base_shas), "pr652_summary:packetAudit_owner_state_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["realDataNonRegression"]["overallVerdict"] = "GO_APPROVED"; x["pr657_cross_review"]["realDataNonRegression"]["deficiencies"] = ["tamper"]
    expect_reject("r2_m05_rejects_cross_review_nonreg_go_verdict", x, dict(base_shas), "pr657_cross_review:non_regression_verdict_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["countsByCategory"]["CAT-1"]["v1Rejected"] = -5; x["pr657_cross_review"]["mutations"][1]["id"] = "M01"
    expect_reject("r2_m06_rejects_countsByCategory_v1_math_and_dup_mutation_id", x, dict(base_shas), "pr657_cross_review:countsByCategory_v1_math_invalid")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["coverageAudit"]["categoryCounts"] = {"owner-decision": True, "data-missing": 2.0, "implementation-missing": True, "live-check": 2.0}
    expect_reject("r2_m07_rejects_bool_float_categoryCounts_bypass", x, dict(base_shas), "pr657_summary:coverageAudit_categoryCounts_mismatch")

    x = copy.deepcopy(base_inp); x["pr650_summary"]["integratedValidatorChain"]["pr999"] = "GO_APPROVED"
    expect_reject("r2_m08_rejects_rogue_extra_key_in_integratedValidatorChain", x, dict(base_shas), "pr650:integratedValidatorChain_mismatch")

    # 32. Input SHA-256 immutability on temp files
    with tempfile.TemporaryDirectory() as td:
        tdir = pathlib.Path(td)
        tracked: List[pathlib.Path] = []
        for n, obj in base_inp.items():
            fp = tdir / f"{n}.json"
            fp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
            tracked.append(fp)
        before = {f.stem: sha256_file(f) for f in tracked}
        loaded, _ = load_real_inputs(tdir)
        rec46 = {k: before[k] for k in CROSS_HASH_KEYS_646_650}
        rec52 = {rk: before[lk] for rk, lk in CROSS_HASH_MAP_652_653.items()}
        rec55 = {k: before[k] for k in CROSS_HASH_KEYS_655_657}
        for k in ("pr646_summary", "pr650_summary"):
            loaded[k]["inputFilesSha256"] = rec46
        for k in ("pr652_summary", "pr653_summary"):
            loaded[k]["inputFilesSha256Before"] = rec52
            loaded[k]["inputFilesSha256After"] = rec52
        for k in ("pr655_summary", "pr657_summary"):
            loaded[k]["inputFilesSha256Before"] = rec55
            loaded[k]["inputFilesSha256After"] = rec55
        res = validate_final_integration(loaded, before)
        after = {f.stem: sha256_file(f) for f in tracked}
        immut_ok = (before == after) and res["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2"
        checks.append({"id": "read_only_input_sha256_immutability", "passed": immut_ok, "detail": f"tracked={len(tracked)}"})

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.true_blockers_6_final_integration_v2_selftest.v3",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Hardened v3 final integrated re-verification across #631-#657.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test suite.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, help="Directory with the 14 read-only staging input JSON files.")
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

    res = validate_final_integration(loaded, sha_before)

    sha_after = {k: sha256_file(p) for k, p in sorted(paths.items())}
    immut_ok = sha_before == sha_after
    if not immut_ok:
        res["deficiencies"].append("input_file_sha256_changed_during_validation")
        res["overallVerdict"] = "FAIL_FINAL_INTEGRATION_REVERIFY_V2_DEFICIENT"

    st = run_self_test()

    summary = {
        "schema": "pgextwin.true_blockers_6_final_integration_v2_summary.v3",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-final-integration-reverify-v3-hardened",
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
    return 0 if (summary["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2" and st["passed"] and immut_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
