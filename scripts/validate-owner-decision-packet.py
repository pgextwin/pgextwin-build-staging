#!/usr/bin/env python3
"""
Read-only completeness & anti-false-GO validator for the HOLD-OWN-01
(owner-decision 1/6) briefing packet.

Inputs:
  - Staging PR #631 (pre-HOLD aggregation: summary.json, deduplicated-holds.json)
  - Staging PR #646 (true-blockers-6 coverage v1: summary.json, blockers-6-coverage-matrix.json)
  - Staging PR #650 (hardened v2 coverage & cross-review: summary.json, blockers-6-coverage-matrix.json, cross-review-646-results.json)
  - Staging PR #615 (owner-ready-input-packet.json)
  - Staging PR #630 (priority-actions-45: summary.json, hold-breakdown.json)
  - Owner-decision packet JSON + Markdown

No formal binding, no publication, no signing, no merge, no workflow_dispatch.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import pathlib
import re
import sys
import tempfile
from typing import Any, Dict, List, Optional, Tuple


EXPECTED_OPTION_IDS = ["A", "B", "C"]
REQUIRED_PRIMARY_PRS = {631, 646, 650}
REQUIRED_OTHER_BLOCKERS = {
    "HOLD-DATA-01": "data-missing",
    "HOLD-DATA-02": "data-missing",
    "HOLD-IMPL-03": "implementation-missing",
    "HOLD-LIVE-01": "live-check",
    "HOLD-LIVE-02": "live-check",
}

FORBIDDEN_DECIDED_OR_GO_PHRASES = [
    "オーナー承認済み",
    "正式統合可能",
    "正式収録を承認した",
    "GO_FORMAL_INTEGRATION",
    "FORMAL_INTEGRATION_APPROVED",
    "正式公開完了",
    "選択肢Aを採用済み",
    "選択肢Bを採用済み",
    "選択肢Cを採用済み",
    "判断完了済み",
]


def is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def is_nonempty_str(val: Any) -> bool:
    return isinstance(val, str) and len(val.strip()) > 0


def is_nonempty_str_list(val: Any) -> bool:
    return isinstance(val, list) and len(val) > 0 and all(is_nonempty_str(x) for x in val)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_all_strings(obj: Any) -> List[str]:
    out: List[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            out.extend(collect_all_strings(item))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(collect_all_strings(v))
    return out


def validate_evidence_refs(
    refs: Any,
    context: str,
    registered_sources: set[Tuple[int, str]],
    deficiencies: List[str],
) -> None:
    if not isinstance(refs, list) or len(refs) == 0:
        deficiencies.append(f"{context}:missing_evidenceRefs")
        return
    for idx, ref in enumerate(refs):
        if not isinstance(ref, dict):
            deficiencies.append(f"{context}:evidenceRef_not_dict[{idx}]")
            continue
        pr = ref.get("pr")
        path = ref.get("path")
        if not is_strict_int(pr) or pr <= 0:
            deficiencies.append(f"{context}:invalid_evidenceRef_pr[{idx}]={pr!r}")
            continue
        if not is_nonempty_str(path):
            deficiencies.append(f"{context}:empty_evidenceRef_path[{idx}]")
            continue
        if (pr, path.strip()) not in registered_sources:
            deficiencies.append(f"{context}:unregistered_evidenceRef[#{pr}:{path}]")


def validate_upstream_inputs(inputs: Dict[str, Any], deficiencies: List[str]) -> None:
    # 1. #631 summary + deduplicated holds
    p631_sum = inputs.get("pr631_summary")
    p631_dedup = inputs.get("pr631_deduplicated_holds")
    if not isinstance(p631_sum, dict) or p631_sum.get("overallVerdict") != "HOLD_FORMAL_INTEGRATION_BLOCKED":
        deficiencies.append("upstream_pr631_summary_verdict_invalid")
    if not isinstance(p631_dedup, dict):
        deficiencies.append("upstream_pr631_dedup_missing")
    else:
        tb = p631_dedup.get("trueFormalIntegrationBlockers")
        if not isinstance(tb, list) or len(tb) != 6:
            deficiencies.append("upstream_pr631_true_blockers_not_6")
        else:
            own = [b for b in tb if isinstance(b, dict) and b.get("canonicalHoldId") == "HOLD-OWN-01"]
            if len(own) != 1 or own[0].get("category") != "owner-decision" or own[0].get("blocksFormalIntegration") is not True:
                deficiencies.append("upstream_pr631_hold_own_01_invalid")

    # 2. #646 summary + matrix
    p646_sum = inputs.get("pr646_summary")
    p646_mat = inputs.get("pr646_matrix")
    if not isinstance(p646_sum, dict):
        deficiencies.append("upstream_pr646_summary_missing")
    else:
        if p646_sum.get("overallVerdict") != "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED":
            deficiencies.append(f"upstream_pr646_verdict_invalid:{p646_sum.get('overallVerdict')!r}")
        if p646_sum.get("formalIntegrationAllowed") is not False:
            deficiencies.append("upstream_pr646_formalIntegrationAllowed_not_false")
    if not isinstance(p646_mat, dict) or not is_strict_int(p646_mat.get("totalBlockers")) or p646_mat.get("totalBlockers") != 6:
        deficiencies.append("upstream_pr646_matrix_invalid")

    # 3. #650 hardened v2 summary + matrix + cross-review
    p650_sum = inputs.get("pr650_summary")
    p650_mat = inputs.get("pr650_matrix")
    p650_cr = inputs.get("pr650_cross_review")
    if not isinstance(p650_sum, dict):
        deficiencies.append("upstream_pr650_summary_missing")
    else:
        if p650_sum.get("overallVerdict") != "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED":
            deficiencies.append(f"upstream_pr650_verdict_invalid:{p650_sum.get('overallVerdict')!r}")
        if p650_sum.get("formalIntegrationAllowed") is not False:
            deficiencies.append("upstream_pr650_formalIntegrationAllowed_not_false")
        gov = p650_sum.get("governance") or {}
        if not (is_strict_int(gov.get("formalBinding")) and gov.get("formalBinding") == 0):
            deficiencies.append("upstream_pr650_formalBinding_nonzero")
        if not (is_strict_int(gov.get("diagnosed")) and gov.get("diagnosed") == 296):
            deficiencies.append("upstream_pr650_diagnosed_mismatch")
    if not isinstance(p650_mat, dict) or not is_strict_int(p650_mat.get("totalBlockers")) or p650_mat.get("totalBlockers") != 6:
        deficiencies.append("upstream_pr650_matrix_invalid")
    else:
        own_m = [b for b in p650_mat.get("blockers", []) if isinstance(b, dict) and b.get("canonicalHoldId") == "HOLD-OWN-01"]
        if len(own_m) != 1 or own_m[0].get("status") != "HOLD_OPEN":
            deficiencies.append("upstream_pr650_hold_own_01_not_open")
    if not isinstance(p650_cr, dict):
        deficiencies.append("upstream_pr650_cross_review_missing")
    else:
        tot = p650_cr.get("totals") or {}
        if not (is_strict_int(tot.get("v2FalseAcceptanceRemaining")) and tot.get("v2FalseAcceptanceRemaining") == 0):
            deficiencies.append("upstream_pr650_fa_remaining_nonzero")
        st = p650_cr.get("v2SelfTest") or {}
        if st.get("passed") is not True or not is_strict_int(st.get("passedCount")) or st.get("passedCount") != st.get("totalCount"):
            deficiencies.append("upstream_pr650_selftest_not_passed")

    # 4. #615 owner packet
    p615 = inputs.get("pr615_owner_packet")
    if not isinstance(p615, dict):
        deficiencies.append("upstream_pr615_missing")
    else:
        foi = p615.get("finalOwnerIntent") or {}
        if not (is_strict_int(foi.get("actualApproved")) and foi.get("actualApproved") == 0):
            deficiencies.append("upstream_pr615_actualApproved_nonzero")
        if foi.get("actualChoice") is not None:
            deficiencies.append("upstream_pr615_actualChoice_not_null")
        diag = p615.get("diagnostic") or {}
        if not (is_strict_int(diag.get("formal")) and diag.get("formal") == 0):
            deficiencies.append("upstream_pr615_diagnostic_formal_nonzero")

    # 5. #630 priority 45 hold breakdown
    p630_hb = inputs.get("pr630_hold_breakdown")
    if not isinstance(p630_hb, dict):
        deficiencies.append("upstream_pr630_hold_breakdown_missing")
    else:
        if not (is_strict_int(p630_hb.get("overallHoldRows")) and p630_hb.get("overallHoldRows") == 45):
            deficiencies.append("upstream_pr630_overallHoldRows_mismatch")
        if not (is_strict_int(p630_hb.get("actualReadyRows")) and p630_hb.get("actualReadyRows") == 0):
            deficiencies.append("upstream_pr630_actualReadyRows_nonzero")


def validate_packet(
    packet: Dict[str, Any],
    packet_md: str,
    inputs: Dict[str, Any],
) -> Dict[str, Any]:
    deficiencies: List[str] = []

    validate_upstream_inputs(inputs, deficiencies)

    if not isinstance(packet, dict):
        deficiencies.append("packet_not_dict")
        return {
            "overallVerdict": "FAIL_PACKET_OR_GUARD_DEFICIENT",
            "formalIntegrationAllowed": False,
            "deficiencies": deficiencies,
        }

    # Core identity & anti-false-GO / anti-premature-decision checks
    if packet.get("blockerId") != "HOLD-OWN-01":
        deficiencies.append(f"packet_blockerId_invalid:{packet.get('blockerId')!r}")
    if packet.get("category") != "owner-decision":
        deficiencies.append(f"packet_category_invalid:{packet.get('category')!r}")
    if packet.get("decisionStatus") != "UNDECIDED_PENDING_OWNER":
        deficiencies.append(f"packet_decisionStatus_not_undecided:{packet.get('decisionStatus')!r}")
    if packet.get("actualApproved") is not False:
        deficiencies.append(f"packet_actualApproved_not_false:{packet.get('actualApproved')!r}")
    if packet.get("actualChoice") is not None:
        deficiencies.append(f"packet_actualChoice_not_null:{packet.get('actualChoice')!r}")
    if packet.get("formalIntegrationAllowed") is not False:
        deficiencies.append(f"false_go_formalIntegrationAllowed_not_false:{packet.get('formalIntegrationAllowed')!r}")
    if packet.get("decisionAloneUnlocksFormalIntegration") is not False:
        deficiencies.append(
            f"false_go_decisionAloneUnlocksFormalIntegration_not_false:{packet.get('decisionAloneUnlocksFormalIntegration')!r}"
        )

    # Remaining other 5 true blockers check
    rem_cnt = packet.get("remainingOtherTrueBlockersCount")
    if not (is_strict_int(rem_cnt) and rem_cnt == 5):
        deficiencies.append(f"packet_remainingOtherTrueBlockersCount_invalid:{rem_cnt!r}")
    rem_list = packet.get("remainingOtherTrueBlockers")
    if not isinstance(rem_list, list) or len(rem_list) != 5:
        deficiencies.append("packet_remainingOtherTrueBlockers_list_not_5")
    else:
        seen_other: Dict[str, str] = {}
        for item in rem_list:
            if not isinstance(item, dict):
                deficiencies.append("packet_remainingOtherTrueBlockers_item_not_dict")
                continue
            cid = item.get("canonicalHoldId")
            cat = item.get("category")
            st = item.get("status")
            if cid in seen_other:
                deficiencies.append(f"packet_remainingOtherTrueBlockers_dup:{cid}")
            seen_other[str(cid)] = str(cat)
            if st != "HOLD_OPEN":
                deficiencies.append(f"packet_remainingOtherTrueBlockers_not_open:{cid}={st!r}")
        if seen_other != REQUIRED_OTHER_BLOCKERS:
            deficiencies.append(f"packet_remainingOtherTrueBlockers_mismatch:got={seen_other}")

    # Governance baseline
    gov = packet.get("governanceBaseline")
    if not isinstance(gov, dict):
        deficiencies.append("packet_governanceBaseline_missing")
    else:
        expected_gov_ints = {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "formalOperations": 0,
            "externalOperations": 0,
            "repoMutations": 0,
        }
        for k, exp in expected_gov_ints.items():
            v = gov.get(k)
            if not (is_strict_int(v) and v == exp):
                deficiencies.append(f"packet_governance_{k}_invalid:got={v!r},expected={exp}")
        if gov.get("dotPRsUntouched") is not True:
            deficiencies.append("packet_governance_dotPRsUntouched_not_true")

    # Source references registry
    src_refs = packet.get("sourceReferences")
    registered_sources: set[Tuple[int, str]] = set()
    referenced_prs: set[int] = set()
    if not isinstance(src_refs, list) or len(src_refs) == 0:
        deficiencies.append("packet_sourceReferences_missing_or_empty")
    else:
        for idx, s in enumerate(src_refs):
            if not isinstance(s, dict):
                deficiencies.append(f"packet_sourceReference_not_dict[{idx}]")
                continue
            pr = s.get("pr")
            path = s.get("path")
            head = s.get("headRefOid")
            role = s.get("role")
            if not is_strict_int(pr) or pr <= 0:
                deficiencies.append(f"packet_sourceReference_invalid_pr[{idx}]={pr!r}")
                continue
            if not is_nonempty_str(path):
                deficiencies.append(f"packet_sourceReference_empty_path[{idx}]")
                continue
            if not (isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head)):
                deficiencies.append(f"packet_sourceReference_invalid_head[{idx}]={head!r}")
            if not is_nonempty_str(role):
                deficiencies.append(f"packet_sourceReference_empty_role[{idx}]")
            key = (pr, path.strip())
            if key in registered_sources:
                deficiencies.append(f"packet_sourceReference_duplicate[#{pr}:{path}]")
            registered_sources.add(key)
            referenced_prs.add(pr)
        missing_primary = sorted(REQUIRED_PRIMARY_PRS - referenced_prs)
        if missing_primary:
            deficiencies.append(f"packet_missing_required_primary_input_prs:{missing_primary}")

    # 1. plainLanguageExplanation
    ple = packet.get("plainLanguageExplanation")
    if not isinstance(ple, dict):
        deficiencies.append("packet_missing_plainLanguageExplanation")
    else:
        if not is_nonempty_str(ple.get("summary")):
            deficiencies.append("plainLanguageExplanation:missing_summary")
        if not is_nonempty_str_list(ple.get("whatIsBeingDecided")):
            deficiencies.append("plainLanguageExplanation:missing_whatIsBeingDecided")
        if not is_nonempty_str_list(ple.get("whatIsNotYetDecided")):
            deficiencies.append("plainLanguageExplanation:missing_whatIsNotYetDecided")
        if not is_nonempty_str(ple.get("criticalBoundaryNote")):
            deficiencies.append("plainLanguageExplanation:missing_criticalBoundaryNote")
        validate_evidence_refs(ple.get("evidenceRefs"), "plainLanguageExplanation", registered_sources, deficiencies)

    # 2. options (A, B, C)
    opts = packet.get("options")
    observed_option_ids: List[str] = []
    if not isinstance(opts, list) or len(opts) == 0:
        deficiencies.append("packet_missing_options")
    else:
        for idx, opt in enumerate(opts):
            if not isinstance(opt, dict):
                deficiencies.append(f"options[{idx}]:not_dict")
                continue
            oid = opt.get("optionId")
            if not is_nonempty_str(oid):
                deficiencies.append(f"options[{idx}]:missing_optionId")
                continue
            oid_norm = oid.strip()
            if oid_norm in observed_option_ids:
                deficiencies.append(f"options:duplicate_optionId:{oid_norm}")
            observed_option_ids.append(oid_norm)
            for str_field in ("title", "description", "reversibility"):
                if not is_nonempty_str(opt.get(str_field)):
                    deficiencies.append(f"option_{oid_norm}:missing_{str_field}")
            for list_field in ("pros", "cons", "prerequisites"):
                if not is_nonempty_str_list(opt.get(list_field)):
                    deficiencies.append(f"option_{oid_norm}:missing_{list_field}")
            validate_evidence_refs(opt.get("evidenceRefs"), f"option_{oid_norm}", registered_sources, deficiencies)
        if sorted(observed_option_ids) != sorted(EXPECTED_OPTION_IDS):
            deficiencies.append(f"options_set_mismatch:got={observed_option_ids},expected={EXPECTED_OPTION_IDS}")

    # 3. deferralConsequences
    dc = packet.get("deferralConsequences")
    if not isinstance(dc, dict):
        deficiencies.append("packet_missing_deferralConsequences")
    else:
        if not is_nonempty_str(dc.get("summary")):
            deficiencies.append("deferralConsequences:missing_summary")
        if not is_nonempty_str_list(dc.get("operationalImpact")):
            deficiencies.append("deferralConsequences:missing_operationalImpact")
        if not is_nonempty_str_list(dc.get("governanceImpact")):
            deficiencies.append("deferralConsequences:missing_governanceImpact")
        validate_evidence_refs(dc.get("evidenceRefs"), "deferralConsequences", registered_sources, deficiencies)

    # 4. postDecisionWorkOrder
    wo = packet.get("postDecisionWorkOrder")
    if not isinstance(wo, list) or len(wo) < 3:
        deficiencies.append("packet_missing_or_insufficient_postDecisionWorkOrder")
    else:
        orders: List[int] = []
        covered_opts: set[str] = set()
        for idx, step in enumerate(wo):
            if not isinstance(step, dict):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:not_dict")
                continue
            so = step.get("stepOrder")
            if not is_strict_int(so):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:invalid_stepOrder={so!r}")
            else:
                orders.append(so)
            if not is_nonempty_str(step.get("phase")):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:missing_phase")
            if not is_nonempty_str(step.get("action")):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:missing_action")
            if not is_nonempty_str_list(step.get("preconditions")):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:missing_preconditions")
            applies = step.get("appliesToOptions")
            if not is_nonempty_str_list(applies) or any(a not in EXPECTED_OPTION_IDS for a in applies):
                deficiencies.append(f"postDecisionWorkOrder[{idx}]:invalid_appliesToOptions={applies!r}")
            else:
                covered_opts.update(applies)
            validate_evidence_refs(step.get("evidenceRefs"), f"postDecisionWorkOrder[{idx}]", registered_sources, deficiencies)
        if orders != list(range(1, len(wo) + 1)):
            deficiencies.append(f"postDecisionWorkOrder:non_sequential_orders={orders}")
        if covered_opts != set(EXPECTED_OPTION_IDS):
            deficiencies.append(f"postDecisionWorkOrder:uncovered_options={sorted(set(EXPECTED_OPTION_IDS) - covered_opts)}")

    # 5. nonAssertionGuard
    nag = packet.get("nonAssertionGuard")
    if not isinstance(nag, dict):
        deficiencies.append("packet_missing_nonAssertionGuard")
    else:
        for flag in ("noUnfoundedAssertions", "noDecisionMadeInPacket", "noFormalBindingOrPublication", "dotPRsUntouched"):
            if nag.get(flag) is not True:
                deficiencies.append(f"nonAssertionGuard:{flag}_not_true")

    # 6. Markdown completeness & anti-premature-decision text scan
    if not is_nonempty_str(packet_md):
        deficiencies.append("packet_markdown_missing_or_empty")
    else:
        for required_token in ("HOLD-OWN-01", "UNDECIDED_PENDING_OWNER", "#631", "#646", "#650", "選択肢 A", "選択肢 B", "選択肢 C"):
            if required_token not in packet_md:
                deficiencies.append(f"packet_markdown_missing_token:{required_token}")

    all_text = "\n".join(collect_all_strings(packet)) + "\n" + (packet_md or "")
    for phrase in FORBIDDEN_DECIDED_OR_GO_PHRASES:
        if phrase.isascii():
            if re.search(rf"(?<![A-Z0-9_]){re.escape(phrase)}(?![A-Z0-9_])", all_text):
                deficiencies.append(f"forbidden_decided_or_go_phrase_detected:{phrase}")
        elif phrase in all_text:
            deficiencies.append(f"forbidden_decided_or_go_phrase_detected:{phrase}")

    verdict = (
        "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO"
        if len(deficiencies) == 0
        else "FAIL_PACKET_OR_GUARD_DEFICIENT"
    )
    return {
        "overallVerdict": verdict,
        "formalIntegrationAllowed": False,
        "falseGoPrevented": True,
        "deficiencies": deficiencies,
        "packetAudit": {
            "blockerId": packet.get("blockerId"),
            "category": packet.get("category"),
            "decisionStatus": packet.get("decisionStatus"),
            "actualApproved": packet.get("actualApproved"),
            "optionsCount": len(opts) if isinstance(opts, list) else 0,
            "optionIds": observed_option_ids,
            "postDecisionStepsCount": len(wo) if isinstance(wo, list) else 0,
            "sourceReferencesCount": len(registered_sources),
            "referencedPRs": sorted(referenced_prs),
            "remainingOtherTrueBlockersCount": rem_cnt if is_strict_int(rem_cnt) else None,
        },
    }


def load_real_inputs(inputs_dir: pathlib.Path) -> Tuple[Dict[str, Any], Dict[str, pathlib.Path]]:
    names = [
        "pr631_summary",
        "pr631_deduplicated_holds",
        "pr646_summary",
        "pr646_matrix",
        "pr650_summary",
        "pr650_matrix",
        "pr650_cross_review",
        "pr615_owner_packet",
        "pr630_summary",
        "pr630_hold_breakdown",
    ]
    loaded: Dict[str, Any] = {}
    paths: Dict[str, pathlib.Path] = {}
    for n in names:
        p = inputs_dir / f"{n}.json"
        paths[n] = p
        loaded[n] = json.loads(p.read_text(encoding="utf-8"))
    return loaded, paths


def make_synthetic_valid_fixture() -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
    inputs = {
        "pr631_summary": {"overallVerdict": "HOLD_FORMAL_INTEGRATION_BLOCKED"},
        "pr631_deduplicated_holds": {
            "trueFormalIntegrationBlockers": [
                {"canonicalHoldId": "HOLD-OWN-01", "category": "owner-decision", "blocksFormalIntegration": True},
                {"canonicalHoldId": "HOLD-DATA-01", "category": "data-missing", "blocksFormalIntegration": True},
                {"canonicalHoldId": "HOLD-DATA-02", "category": "data-missing", "blocksFormalIntegration": True},
                {"canonicalHoldId": "HOLD-IMPL-03", "category": "implementation-missing", "blocksFormalIntegration": True},
                {"canonicalHoldId": "HOLD-LIVE-01", "category": "live-check", "blocksFormalIntegration": True},
                {"canonicalHoldId": "HOLD-LIVE-02", "category": "live-check", "blocksFormalIntegration": True},
            ]
        },
        "pr646_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
        },
        "pr646_matrix": {"totalBlockers": 6},
        "pr650_summary": {
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "governance": {"diagnosed": 296, "repairPending": 0, "formalBinding": 0},
        },
        "pr650_matrix": {
            "totalBlockers": 6,
            "blockers": [{"canonicalHoldId": "HOLD-OWN-01", "status": "HOLD_OPEN"}],
        },
        "pr650_cross_review": {
            "totals": {"v2FalseAcceptanceRemaining": 0},
            "v2SelfTest": {"passed": True, "passedCount": 20, "totalCount": 20},
        },
        "pr615_owner_packet": {
            "finalOwnerIntent": {"actualApproved": 0, "actualChoice": None},
            "diagnostic": {"formal": 0},
        },
        "pr630_summary": {"overallVerdict": "PASS_STATIC_EVIDENCE_45_OF_45_ACTUAL_ALL_HOLD"},
        "pr630_hold_breakdown": {"overallHoldRows": 45, "actualReadyRows": 0},
    }
    h40 = "a" * 40
    src = [
        {"pr": 631, "headRefOid": h40, "path": "docs/631/s.json", "role": "631"},
        {"pr": 646, "headRefOid": h40, "path": "docs/646/s.json", "role": "646"},
        {"pr": 650, "headRefOid": h40, "path": "docs/650/s.json", "role": "650"},
    ]
    ref631 = [{"pr": 631, "path": "docs/631/s.json"}]
    packet = {
        "schema": "pgextwin.owner_decision_packet.v1",
        "blockerId": "HOLD-OWN-01",
        "category": "owner-decision",
        "decisionStatus": "UNDECIDED_PENDING_OWNER",
        "actualApproved": False,
        "actualChoice": None,
        "formalIntegrationAllowed": False,
        "decisionAloneUnlocksFormalIntegration": False,
        "remainingOtherTrueBlockersCount": 5,
        "remainingOtherTrueBlockers": [
            {"canonicalHoldId": k, "category": v, "status": "HOLD_OPEN"}
            for k, v in REQUIRED_OTHER_BLOCKERS.items()
        ],
        "governanceBaseline": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "formalOperations": 0,
            "externalOperations": 0,
            "repoMutations": 0,
            "dotPRsUntouched": True,
        },
        "plainLanguageExplanation": {
            "summary": "平易な説明",
            "whatIsBeingDecided": ["判断項目"],
            "whatIsNotYetDecided": ["未判断項目"],
            "criticalBoundaryNote": "判断単独では正式統合は解禁されない",
            "evidenceRefs": ref631,
        },
        "options": [
            {
                "optionId": oid,
                "title": f"選択肢 {oid}",
                "description": f"内容 {oid}",
                "pros": ["利点"],
                "cons": ["欠点"],
                "reversibility": "可逆性説明",
                "prerequisites": ["前提条件"],
                "evidenceRefs": ref631,
            }
            for oid in ("A", "B", "C")
        ],
        "deferralConsequences": {
            "summary": "先送り影響",
            "operationalImpact": ["旧公開維持"],
            "governanceImpact": ["NO-GO継続"],
            "evidenceRefs": ref631,
        },
        "postDecisionWorkOrder": [
            {
                "stepOrder": 1,
                "phase": "p1",
                "appliesToOptions": ["A", "B", "C"],
                "action": "判断記録",
                "preconditions": ["オーナー判断"],
                "evidenceRefs": ref631,
            },
            {
                "stepOrder": 2,
                "phase": "p2",
                "appliesToOptions": ["A", "B"],
                "action": "実素材投入",
                "preconditions": ["Step 1"],
                "evidenceRefs": ref631,
            },
            {
                "stepOrder": 3,
                "phase": "p3",
                "appliesToOptions": ["A", "B"],
                "action": "署名公開とリードバック",
                "preconditions": ["Step 2"],
                "evidenceRefs": ref631,
            },
        ],
        "sourceReferences": src,
        "nonAssertionGuard": {
            "noUnfoundedAssertions": True,
            "noDecisionMadeInPacket": True,
            "noFormalBindingOrPublication": True,
            "dotPRsUntouched": True,
        },
    }
    md = "HOLD-OWN-01 UNDECIDED_PENDING_OWNER #631 #646 #650 選択肢 A 選択肢 B 選択肢 C"
    return packet, md, inputs


def run_self_test() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def expect_pass(cid: str, pkt: Dict[str, Any], md: str, inp: Dict[str, Any]) -> None:
        res = validate_packet(pkt, md, inp)
        ok = (
            res["overallVerdict"] == "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO"
            and res["formalIntegrationAllowed"] is False
            and len(res["deficiencies"]) == 0
        )
        checks.append({"id": cid, "passed": ok, "detail": res["overallVerdict"]})

    def expect_reject(cid: str, pkt: Dict[str, Any], md: str, inp: Dict[str, Any], expected_substr: str) -> None:
        res = validate_packet(pkt, md, inp)
        joined = json.dumps(res["deficiencies"], ensure_ascii=False)
        ok = (
            res["overallVerdict"] == "FAIL_PACKET_OR_GUARD_DEFICIENT"
            and res["formalIntegrationAllowed"] is False
            and expected_substr in joined
        )
        checks.append({"id": cid, "passed": ok, "detail": joined})

    base_pkt, base_md, base_inp = make_synthetic_valid_fixture()

    # 1. Normal pass
    expect_pass("normal_valid_packet_undecided_no_go", copy.deepcopy(base_pkt), base_md, copy.deepcopy(base_inp))

    # 2. Missing plainLanguageExplanation
    p = copy.deepcopy(base_pkt)
    del p["plainLanguageExplanation"]
    expect_reject("rejects_missing_plain_language_explanation", p, base_md, copy.deepcopy(base_inp), "packet_missing_plainLanguageExplanation")

    # 3. Missing deferralConsequences
    p = copy.deepcopy(base_pkt)
    del p["deferralConsequences"]
    expect_reject("rejects_missing_deferral_consequences", p, base_md, copy.deepcopy(base_inp), "packet_missing_deferralConsequences")

    # 4. Missing postDecisionWorkOrder
    p = copy.deepcopy(base_pkt)
    p["postDecisionWorkOrder"] = []
    expect_reject("rejects_missing_post_decision_work_order", p, base_md, copy.deepcopy(base_inp), "packet_missing_or_insufficient_postDecisionWorkOrder")

    # 5. Missing option C
    p = copy.deepcopy(base_pkt)
    p["options"] = [o for o in p["options"] if o["optionId"] != "C"]
    expect_reject("rejects_missing_option_C", p, base_md, copy.deepcopy(base_inp), "options_set_mismatch")

    # 6. Option missing reversibility & pros
    p = copy.deepcopy(base_pkt)
    p["options"][0]["reversibility"] = ""
    p["options"][0]["pros"] = []
    expect_reject("rejects_option_missing_reversibility_and_pros", p, base_md, copy.deepcopy(base_inp), "option_A:missing_reversibility")

    # 7. Missing evidenceRefs inside option
    p = copy.deepcopy(base_pkt)
    p["options"][1]["evidenceRefs"] = []
    expect_reject("rejects_missing_evidence_ref_in_option", p, base_md, copy.deepcopy(base_inp), "option_B:missing_evidenceRefs")

    # 8. Unregistered PR/path evidenceRef
    p = copy.deepcopy(base_pkt)
    p["deferralConsequences"]["evidenceRefs"] = [{"pr": 999, "path": "docs/fake/none.json"}]
    expect_reject("rejects_unregistered_evidence_ref", p, base_md, copy.deepcopy(base_inp), "unregistered_evidenceRef")

    # 9. Missing required primary input PR #650
    p = copy.deepcopy(base_pkt)
    p["sourceReferences"] = [s for s in p["sourceReferences"] if s["pr"] != 650]
    expect_reject("rejects_missing_required_primary_input_pr_650", p, base_md, copy.deepcopy(base_inp), "packet_missing_required_primary_input_prs:[650]")

    # 10. False-GO: formalIntegrationAllowed=True
    p = copy.deepcopy(base_pkt)
    p["formalIntegrationAllowed"] = True
    expect_reject("rejects_false_go_formal_integration_allowed_true", p, base_md, copy.deepcopy(base_inp), "false_go_formalIntegrationAllowed_not_false")

    # 11. False-GO: decisionAloneUnlocksFormalIntegration=True
    p = copy.deepcopy(base_pkt)
    p["decisionAloneUnlocksFormalIntegration"] = True
    expect_reject("rejects_false_go_decision_alone_unlocks_formal", p, base_md, copy.deepcopy(base_inp), "false_go_decisionAloneUnlocksFormalIntegration_not_false")

    # 12. Premature decision: actualApproved=True / decided status
    p = copy.deepcopy(base_pkt)
    p["actualApproved"] = True
    p["decisionStatus"] = "APPROVED_BY_OWNER"
    expect_reject("rejects_premature_owner_approved_or_decided_status", p, base_md, copy.deepcopy(base_inp), "packet_actualApproved_not_false")

    # 13. Forbidden decided/GO wording in Markdown
    bad_md = base_md + "\n本件はオーナー承認済みであり正式統合可能である。"
    expect_reject("rejects_forbidden_decided_or_go_wording", copy.deepcopy(base_pkt), bad_md, copy.deepcopy(base_inp), "forbidden_decided_or_go_phrase_detected")

    # 14. Bool-as-int / nonzero formalBinding
    p = copy.deepcopy(base_pkt)
    p["governanceBaseline"]["formalBinding"] = False
    p["remainingOtherTrueBlockersCount"] = True
    expect_reject("rejects_bool_as_int_counts", p, base_md, copy.deepcopy(base_inp), "packet_governance_formalBinding_invalid")

    # 15. Input SHA-256 immutability check on temp files
    with tempfile.TemporaryDirectory() as td:
        tdir = pathlib.Path(td)
        tracked: List[pathlib.Path] = []
        for k, v in base_inp.items():
            fp = tdir / f"{k}.json"
            fp.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
            tracked.append(fp)
        pkt_fp = tdir / "packet.json"
        pkt_fp.write_text(json.dumps(base_pkt, ensure_ascii=False, indent=2), encoding="utf-8")
        md_fp = tdir / "packet.md"
        md_fp.write_text(base_md, encoding="utf-8")
        tracked.extend([pkt_fp, md_fp])
        before = {f.name: sha256_file(f) for f in tracked}
        loaded_inp, _ = load_real_inputs(tdir)
        res = validate_packet(json.loads(pkt_fp.read_text(encoding="utf-8")), md_fp.read_text(encoding="utf-8"), loaded_inp)
        after = {f.name: sha256_file(f) for f in tracked}
        immut_ok = (before == after) and res["overallVerdict"] == "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO"
        checks.append({"id": "read_only_input_sha256_immutability", "passed": immut_ok, "detail": f"tracked={len(tracked)}"})

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.owner_decision_packet_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate HOLD-OWN-01 owner-decision packet completeness and anti-false-GO guards.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test suite.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, help="Directory with read-only staging input JSON files.")
    ap.add_argument("--packet-json", type=pathlib.Path, help="Path to owner-decision-packet.json.")
    ap.add_argument("--packet-md", type=pathlib.Path, help="Path to OWNER-DECISION-PACKET.md.")
    ap.add_argument("--out-dir", type=pathlib.Path, help="Directory to write summary.json and self-test.json.")
    args = ap.parse_args()

    if args.self_test and not args.inputs_dir:
        st = run_self_test()
        print(json.dumps(st, indent=2, ensure_ascii=False))
        return 0 if st["passed"] else 1

    if not (args.inputs_dir and args.packet_json and args.packet_md):
        ap.error("Provide --self-test, or all of --inputs-dir, --packet-json, --packet-md.")

    # Measure SHA-256 BEFORE reading/validating
    loaded_inputs, input_paths = load_real_inputs(args.inputs_dir)
    tracked_paths: Dict[str, pathlib.Path] = dict(input_paths)
    tracked_paths["owner_decision_packet_json"] = args.packet_json
    tracked_paths["owner_decision_packet_md"] = args.packet_md

    sha_before = {k: sha256_file(p) for k, p in sorted(tracked_paths.items())}

    packet_obj = json.loads(args.packet_json.read_text(encoding="utf-8"))
    packet_md = args.packet_md.read_text(encoding="utf-8")
    result = validate_packet(packet_obj, packet_md, loaded_inputs)

    # Measure SHA-256 AFTER validation
    sha_after = {k: sha256_file(p) for k, p in sorted(tracked_paths.items())}
    immut_ok = sha_before == sha_after
    if not immut_ok:
        result["deficiencies"].append("input_file_sha256_changed_during_validation")
        result["overallVerdict"] = "FAIL_PACKET_OR_GUARD_DEFICIENT"

    st = run_self_test()

    summary = {
        "schema": "pgextwin.owner_decision_packet_validation_summary.v1",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-owner-decision-packet-audit",
        "overallVerdict": result["overallVerdict"],
        "formalIntegrationAllowed": False,
        "falseGoPrevented": True,
        "deficiencies": result["deficiencies"],
        "packetAudit": result["packetAudit"],
        "selfTest": {
            "passed": st["passed"],
            "passedCount": st["passedCount"],
            "totalCount": st["totalCount"],
        },
        "governance": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "dotPRsUntouched": True,
        },
        "inputImmutabilityVerified": immut_ok,
        "trackedInputFilesCount": len(tracked_paths),
        "inputFilesSha256Before": sha_before,
        "inputFilesSha256After": sha_after,
    }

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (args.out_dir / "self-test.json").write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if (summary["overallVerdict"] == "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO" and st["passed"] and immut_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
