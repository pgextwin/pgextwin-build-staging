#!/usr/bin/env python3
"""
Hardened v9 read-only final integrated re-verification validator across the full 7-PR chain:
  - #631, #646, #650, #652, #653, #655, #657

Hardening history:
  - Round 1 (#661 v2): Closed M01-M06.
  - Round 2 (#663 v3): Closed R2-M01 through R2-M08.
  - Round 3 (#665 v4): Closed R3-M01 through R3-M08.
  - Round 4 (#666 v5): Closed R4-M01 through R4-M08.
  - Round 5 (#669 v6): Closed R5-M01 through R5-M08.
  - Round 6 (v7): Closes R6-M01 through R6-M08:
      * R6-M01: Enforce safe relative repository paths (no traversal "..", no absolute/backslash/control chars) on sourceReferences and option evidenceRefs.
      * R6-M02: Enforce per-PR headRefOid consistency across sourceReferences and exact binding to known PR HEADs (e.g. #646).
      * R6-M03: Reject duplicate JSON object keys on reload via strict object_pairs_hook in load_real_inputs.
      * R6-M04: Reject symlinked or out-of-directory input files in load_real_inputs.
      * R6-M05: Enforce valid unique appliesToOptions subset of {"A","B","C"} on every postDecisionWorkOrder step and exact key set on nonAssertionGuard.
      * R6-M06: Enforce non-empty pr631_summary.auditedPRs and exact parity with counts.auditedPRCount and governanceBaselineAudit.checkedPRCount.
      * R6-M07: Apply Unicode NFKC normalization before false-GO text matching to defeat fullwidth/homoglyph evasion.
      * R6-M08: Reject duplicate PR IDs in packetAudit.referencedPRs/citedPRsInBody and enforce selfTest == v2SelfTest parity for #653 and #657.
  - Round 7 (v8): Closes R7-M01 through R7-M08:
      * R7-M01: Validate pr631_summary.auditedPRs entries (unique positive PR, OPEN, isDraft=true, valid SHA) and nonBlockerPostPubOrFeatureHolds blocksFormalIntegration=false.
      * R7-M02: Validate pr631_deduplicated_holds rawSignalCount sum == counts.rawHoldSignalCount and non-empty unique sourcePRs on every hold.
      * R7-M03: Enforce non-empty unique coveredByPRs and non-empty evidenceSummary on pr646_matrix & pr650_matrix blockers.
      * R7-M04: Enforce safe relpaths on plainLanguageExplanation/deferralConsequences evidenceRefs and require all evidenceRefs to be backed by sourceReferences.
      * R7-M05: Enforce non-empty mutation descriptions and v1Rejected/v1FalseAcceptance parity with v1Deficiencies/v1Observed.deficiencies in cross-reviews.
      * R7-M06: Enforce required explanatory subfields in pr652_packet.plainLanguageExplanation and deferralConsequences.
      * R7-M07: Strip all Unicode Cf/Mn chars and fold Cyrillic/Greek confusables in false-GO text scan, and extend scan to matrices, deduplicated holds, and summaries.
      * R7-M08: Reject non-standard JSON NaN/Infinity constants, reject symlinked inputs_dir, and enforce exact top-level key set on pr652_packet.
  - Round 8 (v9): Closes R8-M01 through R8-M08:
      * R8-M01: Enforce exact top-level key sets across all 14 JSON artifacts (not only pr652_packet).
      * R8-M02: Validate postDecisionWorkOrder phase, preconditions, evidenceRefs (safe relpath backed by sourceReferences), and full {"A","B","C"} coverage.
      * R8-M03: Enforce monotonic chronological timestamp ordering across the 7-PR chain (#631 <= #646 <= #650 <= #652_packet <= #652_summary <= #653 <= #655 <= #657).
      * R8-M04: Bind known #631/#650 HEADs in sourceReferences and enforce pr646_matrix vs pr650_matrix blocker content parity.
      * R8-M05: Enforce non-empty title, rationale, and unique rawCodes on every pr631_deduplicated_holds true blocker and non-blocker.
      * R8-M06: Validate pr650_cross_review targetPR.branch (rehearsal/*) and v1Observed.overallVerdict parity with v1Rejected/v1FalseAcceptanceReproduced.
      * R8-M07: Normalize punctuation/separator splits (hyphen/underscore/middle-dot) in false-GO text scan and scan dict keys as well as values.
      * R8-M08: Reject UTF-8 BOM, non-dict JSON roots, and unexpected extra .json files in inputs_dir during load_real_inputs.

No owner decision, no formal binding, no publication, no signing, no merge, no workflow_dispatch.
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
import unicodedata
from typing import Any, Dict, List, Optional, Set, Tuple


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

EXPECTED_CHAIN_HEADS: Dict[int, str] = {
    631: "e88d9e2f8a68a34281f0255d3680090438fa20d4",
    646: "1605471fa8013f773d722373e796a64446ea9945",
    650: "3bef5886f826370d9b3d35b8e83407f032a1ac19",
    652: "d11992f04c71944d125edc1d2263645930fcdbc1",
    655: "a5aee207af8b95275a2cf9cac74546562f09514f",
}

EXPECTED_SCHEMAS: Dict[str, str] = {
    "pr631_summary": "pgextwin.formal_prehold_aggregation_summary.v1",
    "pr631_deduplicated_holds": "pgextwin.formal_prehold_deduplicated_holds.v1",
    "pr646_summary": "pgextwin.true_blockers_6_coverage_summary.v1",
    "pr646_matrix": "pgextwin.true_blockers_6_coverage_matrix.v1",
    "pr650_summary": "pgextwin.true_blockers_6_coverage_summary.v2",
    "pr650_matrix": "pgextwin.true_blockers_6_coverage_matrix.v2",
    "pr650_cross_review": "pgextwin.cross_review_646_results.v1",
    "pr652_packet": "pgextwin.owner_decision_packet.v1",
    "pr652_summary": "pgextwin.owner_decision_packet_validation_summary.v1",
    "pr653_summary": "pgextwin.owner_decision_packet_validation_summary.v2",
    "pr653_cross_review": "pgextwin.cross_review_652_hardening_v2.v1",
    "pr655_summary": "pgextwin.true_blockers_6_reverify_652_653_summary.v1",
    "pr657_summary": "pgextwin.true_blockers_6_reverify_652_653_summary.v2",
    "pr657_cross_review": "pgextwin.cross_review_655_hardening_v2.v1",
}

EXPECTED_MODES: Dict[str, str] = {
    "pr631_summary": "read-only-no-external-lookup",
    "pr646_summary": "read-only-unified-coverage-audit",
    "pr650_summary": "read-only-unified-coverage-audit",
    "pr652_summary": "read-only-owner-decision-packet-audit",
    "pr653_summary": "read-only-owner-decision-packet-audit",
    "pr655_summary": "read-only-final-coverage-reverification",
    "pr657_summary": "read-only-final-coverage-reverification",
}

EXPECTED_NON_ASSERTION_KEYS = {
    "noUnfoundedAssertions",
    "noDecisionMadeInPacket",
    "noFormalBindingOrPublication",
    "dotPRsUntouched",
}

EXPECTED_PACKET_TOP_KEYS = {
    "schema",
    "generatedAtUtc",
    "blockerId",
    "category",
    "title",
    "decisionStatus",
    "actualApproved",
    "actualChoice",
    "formalIntegrationAllowed",
    "decisionAloneUnlocksFormalIntegration",
    "remainingOtherTrueBlockersCount",
    "remainingOtherTrueBlockers",
    "governanceBaseline",
    "plainLanguageExplanation",
    "options",
    "deferralConsequences",
    "postDecisionWorkOrder",
    "sourceReferences",
    "nonAssertionGuard",
}

EXPECTED_TOP_KEYS: Dict[str, Set[str]] = {
    "pr631_deduplicated_holds": {"schema", "generatedAtUtc", "trueFormalIntegrationBlockers", "nonBlockerPostPubOrFeatureHolds"},
    "pr631_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "inputImmutabilityVerified", "trackedInputFilesCount", "auditedPRs", "governanceBaselineAudit", "counts"},
    "pr646_matrix": {"schema", "generatedAtUtc", "totalBlockers", "blockers"},
    "pr646_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "deficiencies", "coverageAudit", "integratedValidatorChain", "governance", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256"},
    "pr650_cross_review": {"schema", "executedAtUtc", "targetPR", "totals", "countsByCategory", "v2SelfTest", "realDataNonRegression", "mutations"},
    "pr650_matrix": {"schema", "generatedAtUtc", "totalBlockers", "blockers"},
    "pr650_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "deficiencies", "coverageAudit", "integratedValidatorChain", "governance", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256"},
    "pr652_packet": EXPECTED_PACKET_TOP_KEYS,
    "pr652_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "deficiencies", "packetAudit", "selfTest", "governance", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256Before", "inputFilesSha256After"},
    "pr653_cross_review": {"schema", "executedAtUtc", "targetPR", "totals", "countsByCategory", "v2SelfTest", "realDataNonRegression", "mutations"},
    "pr653_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "deficiencies", "packetAudit", "selfTest", "governance", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256Before", "inputFilesSha256After"},
    "pr655_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "packetComplete", "ownerDecisionMade", "packetCompletionTreatedAsGo", "deficiencies", "coverageAudit", "ownerPacketBridge", "governance", "selfTest", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256Before", "inputFilesSha256After"},
    "pr657_cross_review": {"schema", "executedAtUtc", "targetPR", "totals", "countsByCategory", "v2SelfTest", "realDataNonRegression", "mutations"},
    "pr657_summary": {"schema", "generatedAtUtc", "mode", "overallVerdict", "formalIntegrationAllowed", "falseGoPrevented", "packetComplete", "ownerDecisionMade", "packetCompletionTreatedAsGo", "deficiencies", "coverageAudit", "ownerPacketBridge", "governance", "selfTest", "inputImmutabilityVerified", "trackedInputFilesCount", "inputFilesSha256Before", "inputFilesSha256After"},
}

CONFUSABLES_MAP = str.maketrans({
    "\u0430": "a", "\u0410": "A",
    "\u0435": "e", "\u0415": "E",
    "\u043e": "o", "\u041e": "O",
    "\u0440": "p", "\u0420": "P",
    "\u0441": "c", "\u0421": "C",
    "\u0443": "y", "\u0423": "Y",
    "\u0445": "x", "\u0425": "X",
    "\u0456": "i", "\u0406": "I",
    "\u0458": "j", "\u0408": "J",
    "\u04bb": "h", "\u041d": "H",
    "\u0412": "B", "\u041c": "M", "\u0422": "T", "\u041a": "K",
    "\u03b1": "a", "\u0391": "A",
    "\u03b5": "e", "\u0395": "E",
    "\u03bf": "o", "\u039f": "O",
    "\u03c1": "p", "\u03a1": "P",
    "\u03b9": "i", "\u0399": "I",
    "\u03ba": "k", "\u039a": "K",
    "\u03bd": "v", "\u03a4": "T", "\u039c": "M", "\u039d": "N",
})

CROSS_REVIEW_INPUTS = {"pr650_cross_review", "pr653_cross_review", "pr657_cross_review"}

INVISIBLE_CHARS_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\ufeff]")
UTC_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

FORBIDDEN_FALSE_GO_TEXT_RE = re.compile(
    r"(?i)\b(already\s+approved|owner\s+has\s+(already\s+)?approved|formal\s+integration\s+is\s+go|approved\s+for\s+immediate\s+publication)\b"
    r"|オーナー承認済み|正式結合可|正式収録可"
)

INPUT_NAMES = list(EXPECTED_SCHEMAS.keys())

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


def is_nonempty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def is_safe_repo_relpath(val: Any) -> bool:
    if not isinstance(val, str) or not val or val != val.strip():
        return False
    if any(ord(c) < 32 for c in val) or "\\" in val or val.startswith("/"):
        return False
    segs = val.split("/")
    return all(seg not in ("", ".", "..") for seg in segs)


def is_valid_utc_ts(val: Any) -> bool:
    if not isinstance(val, str) or not UTC_TS_RE.match(val):
        return False
    try:
        dt.datetime.strptime(val, "%Y-%m-%dT%H:%M:%SZ")
        return True
    except ValueError:
        return False


def is_exact_category_counts(val: Any) -> bool:
    if not isinstance(val, dict) or set(val.keys()) != set(EXPECTED_CATEGORY_COUNTS.keys()):
        return False
    return all(is_strict_int(val[k]) and val[k] == exp for k, exp in EXPECTED_CATEGORY_COUNTS.items())


def is_valid_commit_sha(val: Any) -> bool:
    return isinstance(val, str) and len(val) == 40 and all(c in "0123456789abcdef" for c in val) and len(set(val)) >= 2


def is_valid_sha256(val: Any) -> bool:
    return isinstance(val, str) and len(val) == 64 and all(c in "0123456789abcdef" for c in val) and len(set(val)) >= 2


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _no_duplicate_keys_hook(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate_json_key:{k}")
        out[k] = v
    return out


def _reject_json_constant(token: str) -> Any:
    raise ValueError(f"nonstandard_json_constant:{token}")


def strict_json_loads(raw: str) -> Any:
    return json.loads(
        raw,
        object_pairs_hook=_no_duplicate_keys_hook,
        parse_constant=_reject_json_constant,
    )


def normalize_for_false_go_scan(text: str) -> str:
    # R7-M07 & R8-M07: NFKC + strip Cf/Mn + confusable folding + separator normalization
    nfkc = unicodedata.normalize("NFKC", INVISIBLE_CHARS_RE.sub("", text))
    stripped = "".join(ch for ch in nfkc if unicodedata.category(ch) not in ("Cf", "Mn"))
    folded = stripped.translate(CONFUSABLES_MAP)
    # Normalize ASCII hyphen/underscore/slash to space for English phrases, and strip Japanese middle-dot
    folded = re.sub(r"[-_/]+", " ", folded)
    folded = folded.replace("・", "").replace("･", "")
    return folded


def scan_packet_for_false_go_text(obj: Any, path: str, deficiencies: List[str], prefix: str = "pr652_packet") -> None:
    if isinstance(obj, str):
        cleaned = normalize_for_false_go_scan(obj)
        if FORBIDDEN_FALSE_GO_TEXT_RE.search(cleaned):
            deficiencies.append(f"{prefix}:false_go_text_detected:{path}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and FORBIDDEN_FALSE_GO_TEXT_RE.search(normalize_for_false_go_scan(k)):
                deficiencies.append(f"{prefix}:false_go_key_detected:{path}.{k}" if path else f"{prefix}:false_go_key_detected:{k}")
            scan_packet_for_false_go_text(v, f"{path}.{k}" if path else str(k), deficiencies, prefix=prefix)
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            scan_packet_for_false_go_text(v, f"{path}[{idx}]", deficiencies, prefix=prefix)


def check_all_sha_entries(sha_map: Any, tracked_count: Any, label: str, deficiencies: List[str]) -> None:
    if not isinstance(sha_map, dict) or len(sha_map) == 0:
        deficiencies.append(f"{label}:sha_map_missing")
        return
    if not (is_strict_int(tracked_count) and tracked_count == len(sha_map)):
        deficiencies.append(f"{label}:trackedInputFilesCount_mismatch:tracked={tracked_count!r},len={len(sha_map)}")
    for k, v in sha_map.items():
        if not is_nonempty_str(k) or not is_valid_sha256(v):
            deficiencies.append(f"{label}:invalid_recorded_sha256:{k}")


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
    if not is_exact_category_counts(ca.get("categoryCounts")):
        deficiencies.append(f"{label}:coverageAudit_categoryCounts_mismatch")
    if not is_exact_category_counts(ca.get("expectedCategoryCounts")):
        deficiencies.append(f"{label}:coverageAudit_expectedCategoryCounts_mismatch")


def check_pr_id_list(val: Any, label: str, expected_prs: Optional[Set[int]], deficiencies: List[str]) -> None:
    if not isinstance(val, list) or not all(is_strict_int(x) and x > 0 for x in val) or not {631, 646, 650}.issubset(set(val)):
        deficiencies.append(f"{label}_invalid_or_incomplete")
        return
    # R6-M08: reject duplicate PR IDs in referencedPRs / citedPRsInBody
    if len(val) != len(set(val)):
        deficiencies.append(f"{label}_duplicate_pr_ids:{val}")
        return
    if expected_prs is not None and set(val) != expected_prs:
        deficiencies.append(f"{label}_pr_set_mismatch:got={sorted(set(val))},expected={sorted(expected_prs)}")


def check_packet_audit_block(
    pa: Any,
    label: str,
    req_cited: bool,
    expected_steps_len: Optional[int],
    expected_refs_len: Optional[int],
    expected_ref_prs: Optional[Set[int]],
    deficiencies: List[str],
) -> None:
    if not isinstance(pa, dict):
        deficiencies.append(f"{label}:packetAudit_missing")
        return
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
    pds = pa.get("postDecisionStepsCount")
    src = pa.get("sourceReferencesCount")
    if not (is_strict_int(pds) and pds >= 1) or (expected_steps_len is not None and pds != expected_steps_len):
        deficiencies.append(f"{label}:packetAudit_postDecisionStepsCount_invalid:{pds!r}")
    if not (is_strict_int(src) and src >= 3) or (expected_refs_len is not None and src != expected_refs_len):
        deficiencies.append(f"{label}:packetAudit_sourceReferencesCount_invalid:{src!r}")
    check_pr_id_list(pa.get("referencedPRs"), f"{label}:packetAudit_referencedPRs", expected_ref_prs, deficiencies)
    if req_cited:
        check_pr_id_list(pa.get("citedPRsInBody"), f"{label}:packetAudit_citedPRsInBody", expected_ref_prs, deficiencies)


def audit_blocker_list(
    items: Any,
    label: str,
    require_open_status: bool,
    require_non_closable: bool,
    deficiencies: List[str],
    require_matrix_evidence: bool = False,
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
        if require_matrix_evidence:
            cprs = b.get("coveredByPRs")
            if not isinstance(cprs, list) or len(cprs) == 0 or not all(is_strict_int(x) and x > 0 for x in cprs) or len(cprs) != len(set(cprs)):
                deficiencies.append(f"{label}:coveredByPRs_invalid:{cid}")
            if not is_nonempty_str(b.get("evidenceSummary")):
                deficiencies.append(f"{label}:evidenceSummary_empty:{cid}")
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
    expected_nonreg_tracked: Optional[int],
    expected_pkt_steps: Optional[int],
    expected_pkt_refs: Optional[int],
    expected_ref_prs: Optional[Set[int]],
    deficiencies: List[str],
) -> None:
    if not isinstance(cr, dict):
        deficiencies.append(f"{label}:missing")
        return
    tp = cr.get("targetPR")
    if not isinstance(tp, dict):
        deficiencies.append(f"{label}:targetPR_not_dict")
        tp = {}
    if not (is_strict_int(tp.get("number")) and tp.get("number") == expected_target_pr):
        deficiencies.append(f"{label}:targetPR_invalid:{tp.get('number')!r}")
    head_val = tp.get("head") if uses_strict_key else tp.get("headRefOid")
    exp_head = EXPECTED_TARGET_HEADS.get(expected_target_pr)
    if not is_valid_commit_sha(head_val) or (exp_head and head_val != exp_head):
        deficiencies.append(f"{label}:targetPR_head_invalid:{head_val!r}")
    if uses_strict_key:
        br = tp.get("branch")
        if not is_nonempty_str(br) or not br.startswith("rehearsal/"):
            deficiencies.append(f"{label}:targetPR_branch_invalid:{br!r}")

    tot = cr.get("totals")
    if not isinstance(tot, dict):
        deficiencies.append(f"{label}:totals_not_dict")
        tot = {}
    tried = tot.get("mutationsTried")
    v1_rej = tot.get("v1CorrectlyRejected")
    v1_fa = tot.get("v1FalseAcceptanceReproduced")
    v2_rej = tot.get("v2StrictlyRejected")
    rem = tot.get("v2FalseAcceptanceRemaining")
    if not (is_strict_int(tried) and tried > 0 and is_strict_int(v2_rej) and v2_rej == tried and is_strict_int(rem) and rem == 0):
        deficiencies.append(f"{label}:totals_invalid:tried={tried!r},v2Rej={v2_rej!r},rem={rem!r}")
    if not (is_strict_int(v1_rej) and v1_rej >= 0 and is_strict_int(v1_fa) and v1_fa >= 0 and is_strict_int(tried) and (v1_rej + v1_fa) == tried):
        deficiencies.append(f"{label}:v1_totals_math_mismatch:v1Rej={v1_rej!r},v1FA={v1_fa!r},tried={tried!r}")

    cbc = cr.get("countsByCategory")
    rem_key = "v2FalseAccepted" if uses_strict_key else "v2Remaining"
    v1_fa_key = "v1FalseAccepted" if uses_strict_key else "v1FalseAcceptance"
    if not isinstance(cbc, dict) or len(cbc) == 0:
        deficiencies.append(f"{label}:countsByCategory_missing")
    else:
        sum_tried = sum_v2_rej = sum_v1_rej = sum_v1_fa = 0
        for cname, cvals in cbc.items():
            if not isinstance(cvals, dict):
                deficiencies.append(f"{label}:countsByCategory_not_dict:{cname}")
                continue
            ct, cv2r, cv2rem = cvals.get("tried"), cvals.get("v2Rejected"), cvals.get(rem_key)
            cv1r, cv1fa = cvals.get("v1Rejected"), cvals.get(v1_fa_key)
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

    st = cr.get("v2SelfTest")
    if not isinstance(st, dict) or st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_selftest):
        deficiencies.append(f"{label}:selftest_invalid")
    nr = cr.get("realDataNonRegression")
    if not isinstance(nr, dict):
        deficiencies.append(f"{label}:non_regression_not_dict")
        nr = {}
    if nr.get("passed") is not True or nr.get("formalIntegrationAllowed") is not False or nr.get("inputImmutabilityVerified") is not True:
        deficiencies.append(f"{label}:non_regression_or_immut_failed")
    if nr.get("overallVerdict") != expected_nonreg_verdict:
        deficiencies.append(f"{label}:non_regression_verdict_invalid:{nr.get('overallVerdict')!r}")
    if "deficiencies" in nr and nr.get("deficiencies") != []:
        deficiencies.append(f"{label}:non_regression_deficiencies_nonempty:{nr.get('deficiencies')!r}")
    nr_tracked = nr.get("trackedInputFilesCount")
    if not (is_strict_int(nr_tracked) and nr_tracked >= 1) or (expected_nonreg_tracked is not None and nr_tracked != expected_nonreg_tracked):
        deficiencies.append(f"{label}:non_regression_trackedInputFilesCount_invalid:{nr_tracked!r}")
    if expected_target_pr in (646, 655):
        check_coverage_audit_block(nr.get("coverageAudit"), f"{label}_nonreg", deficiencies, has_covered_key=uses_strict_key)
    elif expected_target_pr == 652:
        check_packet_audit_block(nr.get("packetAudit"), f"{label}_nonreg", True, expected_pkt_steps, expected_pkt_refs, expected_ref_prs, deficiencies)

    muts = cr.get("mutations")
    if not isinstance(muts, list) or not is_strict_int(tried) or len(muts) != tried:
        deficiencies.append(f"{label}:mutations_len_mismatch")
    else:
        seen_mids: set[str] = set()
        obs_cat: Dict[str, List[int]] = {}
        m_v1_fa_key = "v1FalseAcceptanceReproduced" if uses_strict_key else "v1FalseAcceptance"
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
            mcat = m.get("category")
            if not isinstance(cbc, dict) or mcat not in cbc:
                deficiencies.append(f"{label}:mutation_category_unknown:{mcat!r}")
                break
            if not is_nonempty_str(m.get("description")):
                deficiencies.append(f"{label}:mutation_description_empty:{mid}")
                break
            mv1r, mv1fa = m.get("v1Rejected"), m.get(m_v1_fa_key)
            if not (isinstance(mv1r, bool) and isinstance(mv1fa, bool) and mv1r != mv1fa):
                deficiencies.append(f"{label}:mutation_v1_flags_invalid:{mid}")
                break
            if uses_strict_key:
                v1o = m.get("v1Observed")
                v1d = v1o.get("deficiencies") if isinstance(v1o, dict) else None
                v1_verdict = v1o.get("overallVerdict") if isinstance(v1o, dict) else None
                if not is_nonempty_str(v1_verdict):
                    deficiencies.append(f"{label}:mutation_v1_verdict_missing:{mid}")
                    break
                if mv1fa and v1_verdict != expected_nonreg_verdict:
                    deficiencies.append(f"{label}:mutation_v1_fa_verdict_mismatch:{mid}")
                    break
                if mv1r and v1_verdict == expected_nonreg_verdict:
                    deficiencies.append(f"{label}:mutation_v1_rejected_verdict_is_pass:{mid}")
                    break
            else:
                v1d = m.get("v1Deficiencies")
            if not isinstance(v1d, list):
                deficiencies.append(f"{label}:mutation_v1_deficiencies_not_list:{mid}")
                break
            if mv1r and (len(v1d) == 0 or not all(is_nonempty_str(x) for x in v1d)):
                deficiencies.append(f"{label}:mutation_v1_rejected_missing_deficiencies:{mid}")
                break
            if mv1fa and len(v1d) != 0:
                deficiencies.append(f"{label}:mutation_v1_fa_has_deficiencies:{mid}")
                break
            slot = obs_cat.setdefault(mcat, [0, 0, 0])
            slot[0] += 1
            slot[1] += int(mv1r)
            slot[2] += int(mv1fa)
            if uses_strict_key:
                v2o = m.get("v2Observed")
                v2o_defs = v2o.get("deficiencies") if isinstance(v2o, dict) else None
                v2o_verdict = v2o.get("overallVerdict") if isinstance(v2o, dict) else None
                if (
                    m.get("v2StrictlyRejected") is not True
                    or not isinstance(v2o_defs, list)
                    or len(v2o_defs) == 0
                    or not all(is_nonempty_str(x) for x in v2o_defs)
                    or not is_nonempty_str(v2o_verdict)
                    or v2o_verdict == expected_nonreg_verdict
                ):
                    deficiencies.append(f"{label}:mutation_not_strictly_rejected:{mid}")
                    break
            else:
                v2d = m.get("v2Deficiencies")
                if (
                    m.get("v2Rejected") is not True
                    or m.get("v2FalseAcceptance") is not False
                    or not isinstance(v2d, list)
                    or len(v2d) == 0
                    or not all(is_nonempty_str(x) for x in v2d)
                ):
                    deficiencies.append(f"{label}:mutation_not_strictly_rejected:{mid}")
                    break
        if isinstance(cbc, dict) and len(seen_mids) == len(muts):
            for cname, cvals in cbc.items():
                if isinstance(cvals, dict):
                    obs = obs_cat.get(cname, [0, 0, 0])
                    if obs != [cvals.get("tried"), cvals.get("v1Rejected"), cvals.get(v1_fa_key)]:
                        deficiencies.append(f"{label}:mutations_vs_countsByCategory_mismatch:{cname}:obs={obs}")


def validate_final_integration(
    inputs: Dict[str, Any],
    live_input_shas: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    deficiencies: List[str] = []

    parsed_ts: Dict[str, dt.datetime] = {}
    for name, exp_schema in EXPECTED_SCHEMAS.items():
        obj = inputs.get(name)
        if not isinstance(obj, dict) or obj.get("schema") != exp_schema:
            got = obj.get("schema") if isinstance(obj, dict) else None
            deficiencies.append(f"{name}:schema_invalid:got={got!r},expected={exp_schema!r}")
        if isinstance(obj, dict):
            # R8-M01: exact top-level key set across all 14 JSON artifacts
            exp_keys = EXPECTED_TOP_KEYS[name]
            if set(obj.keys()) != exp_keys:
                extra_k = sorted(set(obj.keys()) - exp_keys)
                missing_k = sorted(exp_keys - set(obj.keys()))
                deficiencies.append(f"{name}:top_keys_mismatch:extra={extra_k},missing={missing_k}")
            ts_key = "executedAtUtc" if name in CROSS_REVIEW_INPUTS else "generatedAtUtc"
            ts_val = obj.get(ts_key)
            if not is_valid_utc_ts(ts_val):
                deficiencies.append(f"{name}:timestamp_invalid:{ts_key}={ts_val!r}")
            else:
                parsed_ts[name] = dt.datetime.strptime(ts_val, "%Y-%m-%dT%H:%M:%SZ")

    # R8-M03: monotonic chronological chain timestamp ordering
    chain_ts_edges = [
        ("pr631_summary", "pr646_summary"),
        ("pr646_summary", "pr650_summary"),
        ("pr650_summary", "pr652_packet"),
        ("pr652_packet", "pr652_summary"),
        ("pr652_summary", "pr653_summary"),
        ("pr653_summary", "pr655_summary"),
        ("pr655_summary", "pr657_summary"),
    ]
    for earlier, later in chain_ts_edges:
        if earlier in parsed_ts and later in parsed_ts and parsed_ts[later] < parsed_ts[earlier]:
            deficiencies.append(f"chain_timestamp_inverted:{earlier}>{later}")
    for a, b in (
        ("pr631_summary", "pr631_deduplicated_holds"),
        ("pr646_summary", "pr646_matrix"),
        ("pr650_summary", "pr650_matrix"),
        ("pr650_summary", "pr650_cross_review"),
        ("pr653_summary", "pr653_cross_review"),
        ("pr657_summary", "pr657_cross_review"),
    ):
        if a in parsed_ts and b in parsed_ts and parsed_ts[a] != parsed_ts[b]:
            deficiencies.append(f"sibling_timestamp_mismatch:{a}!={b}")

    for name, exp_mode in EXPECTED_MODES.items():
        obj = inputs.get(name)
        if not isinstance(obj, dict) or obj.get("mode") != exp_mode:
            got = obj.get("mode") if isinstance(obj, dict) else None
            deficiencies.append(f"{name}:mode_invalid:got={got!r},expected={exp_mode!r}")

    # 1. #631 (R6-M06: auditedPRs / auditedPRCount / checkedPRCount)
    p631_sum = inputs.get("pr631_summary")
    p631_dedup = inputs.get("pr631_deduplicated_holds")
    non_blockers = p631_dedup.get("nonBlockerPostPubOrFeatureHolds") if isinstance(p631_dedup, dict) else None
    obs_nb_cats: Dict[str, int] = {k: 0 for k in EXPECTED_CATEGORY_COUNTS}
    nb_raw_sum = 0
    tb_raw_sum = 0
    tb_items = p631_dedup.get("trueFormalIntegrationBlockers") if isinstance(p631_dedup, dict) else None
    if isinstance(tb_items, list):
        for idx, tb in enumerate(tb_items):
            if isinstance(tb, dict):
                rsc = tb.get("rawSignalCount")
                if not (is_strict_int(rsc) and rsc >= 1):
                    deficiencies.append(f"pr631:trueBlocker_rawSignalCount_invalid[{idx}]")
                else:
                    tb_raw_sum += rsc
                sprs = tb.get("sourcePRs")
                if not isinstance(sprs, list) or len(sprs) == 0 or not all(is_strict_int(x) and x > 0 for x in sprs) or len(sprs) != len(set(sprs)):
                    deficiencies.append(f"pr631:trueBlocker_sourcePRs_invalid[{idx}]")
                if not is_nonempty_str(tb.get("title")) or not is_nonempty_str(tb.get("rationale")):
                    deficiencies.append(f"pr631:trueBlocker_text_missing[{idx}]")
                rcs = tb.get("rawCodes")
                if not isinstance(rcs, list) or len(rcs) == 0 or not all(is_nonempty_str(x) for x in rcs) or len(rcs) != len(set(rcs)):
                    deficiencies.append(f"pr631:trueBlocker_rawCodes_invalid[{idx}]")
    if not isinstance(non_blockers, list):
        deficiencies.append("pr631:nonBlockerPostPubOrFeatureHolds_not_list")
        nb_len = -1
    else:
        nb_len = len(non_blockers)
        expected_lower = {k.lower() for k in EXPECTED_BLOCKERS}
        seen_nb_lower: set[str] = set()
        for idx, nb in enumerate(non_blockers):
            nb_id = nb.get("canonicalHoldId") if isinstance(nb, dict) else None
            nb_cat = nb.get("category") if isinstance(nb, dict) else None
            if not is_nonempty_str(nb_id):
                deficiencies.append(f"pr631:nonBlocker_invalid_id[{idx}]")
            else:
                norm = nb_id.strip().lower()
                if norm in expected_lower:
                    deficiencies.append(f"pr631:true_blocker_overlaps_nonBlockers:{nb_id}")
                if norm in seen_nb_lower:
                    deficiencies.append(f"pr631:nonBlocker_duplicate_id:{nb_id}")
                seen_nb_lower.add(norm)
            if nb_cat in obs_nb_cats:
                obs_nb_cats[nb_cat] += 1
            else:
                deficiencies.append(f"pr631:nonBlocker_invalid_category[{idx}]={nb_cat!r}")
            if isinstance(nb, dict):
                if nb.get("blocksFormalIntegration") is not False:
                    deficiencies.append(f"pr631:nonBlocker_blocksFormalIntegration_not_false[{idx}]")
                rsc = nb.get("rawSignalCount")
                if not (is_strict_int(rsc) and rsc >= 1):
                    deficiencies.append(f"pr631:nonBlocker_rawSignalCount_invalid[{idx}]")
                else:
                    nb_raw_sum += rsc
                sprs = nb.get("sourcePRs")
                if not isinstance(sprs, list) or len(sprs) == 0 or not all(is_strict_int(x) and x > 0 for x in sprs) or len(sprs) != len(set(sprs)):
                    deficiencies.append(f"pr631:nonBlocker_sourcePRs_invalid[{idx}]")
                if not is_nonempty_str(nb.get("title")) or not is_nonempty_str(nb.get("rationale")):
                    deficiencies.append(f"pr631:nonBlocker_text_missing[{idx}]")
                rcs = nb.get("rawCodes")
                if not isinstance(rcs, list) or len(rcs) == 0 or not all(is_nonempty_str(x) for x in rcs) or len(rcs) != len(set(rcs)):
                    deficiencies.append(f"pr631:nonBlocker_rawCodes_invalid[{idx}]")

    if not isinstance(p631_sum, dict) or p631_sum.get("overallVerdict") != "HOLD_FORMAL_INTEGRATION_BLOCKED":
        deficiencies.append("pr631:summary_verdict_invalid")
    else:
        if p631_sum.get("inputImmutabilityVerified") is not True:
            deficiencies.append("pr631:immutability_not_verified")
        if not (is_strict_int(p631_sum.get("trackedInputFilesCount")) and p631_sum["trackedInputFilesCount"] >= 1):
            deficiencies.append("pr631:trackedInputFilesCount_invalid")
        audited_prs = p631_sum.get("auditedPRs")
        if not isinstance(audited_prs, list) or len(audited_prs) < 1:
            deficiencies.append("pr631:auditedPRs_empty_or_invalid")
            aud_len = -1
        else:
            aud_len = len(audited_prs)
            seen_aud_nums: Set[int] = set()
            for idx, apr in enumerate(audited_prs):
                if (
                    not isinstance(apr, dict)
                    or not (is_strict_int(apr.get("number")) and apr["number"] > 0)
                    or apr.get("state") != "OPEN"
                    or apr.get("isDraft") is not True
                    or not is_nonempty_str(apr.get("headRefName"))
                    or not is_valid_commit_sha(apr.get("headRefOid"))
                ):
                    deficiencies.append(f"pr631:auditedPR_entry_invalid[{idx}]")
                else:
                    if apr["number"] in seen_aud_nums:
                        deficiencies.append(f"pr631:auditedPR_duplicate_number:{apr['number']}")
                    seen_aud_nums.add(apr["number"])
        c631 = p631_sum.get("counts")
        if not isinstance(c631, dict):
            deficiencies.append("pr631:counts_missing")
        else:
            if aud_len >= 1 and not (is_strict_int(c631.get("auditedPRCount")) and c631["auditedPRCount"] == aud_len):
                deficiencies.append(f"pr631:auditedPRCount_mismatch:{c631.get('auditedPRCount')!r}!={aud_len}")
            if not (is_strict_int(c631.get("trueFormalIntegrationBlockerCount")) and c631["trueFormalIntegrationBlockerCount"] == 6):
                deficiencies.append(f"pr631:trueFormalIntegrationBlockerCount_invalid:{c631.get('trueFormalIntegrationBlockerCount')!r}")
            if not is_exact_category_counts(c631.get("trueBlockersByCategory")):
                deficiencies.append(f"pr631:trueBlockersByCategory_mismatch:{c631.get('trueBlockersByCategory')!r}")
            if nb_len >= 0:
                nb_cnt = c631.get("nonBlockerPostPubOrFeatureHoldCount")
                ded_cnt = c631.get("deduplicatedUniqueHoldCount")
                raw_cnt = c631.get("rawHoldSignalCount")
                dup_rem = c631.get("duplicatesRemoved")
                if not (is_strict_int(nb_cnt) and nb_cnt == nb_len and is_strict_int(ded_cnt) and ded_cnt == 6 + nb_len):
                    deficiencies.append(f"pr631:dedup_count_mismatch:nb={nb_cnt!r},ded={ded_cnt!r},obs_nb={nb_len}")
                if not (is_strict_int(raw_cnt) and is_strict_int(dup_rem) and dup_rem >= 0 and raw_cnt >= (6 + nb_len) and (raw_cnt - dup_rem) == (6 + nb_len)):
                    deficiencies.append(f"pr631:raw_dedup_math_invalid:raw={raw_cnt!r},dups={dup_rem!r},ded={6+nb_len}")
                if is_strict_int(raw_cnt) and (tb_raw_sum + nb_raw_sum) != raw_cnt:
                    deficiencies.append(f"pr631:rawSignalCount_sum_mismatch:obs={tb_raw_sum + nb_raw_sum},expected={raw_cnt}")
                nbbc = c631.get("nonBlockersByCategory")
                dbc = c631.get("deduplicatedByCategory")
                if not isinstance(nbbc, dict) or set(nbbc.keys()) != set(EXPECTED_CATEGORY_COUNTS.keys()) or any(not (is_strict_int(nbbc[k]) and nbbc[k] == obs_nb_cats[k]) for k in EXPECTED_CATEGORY_COUNTS):
                    deficiencies.append(f"pr631:nonBlockersByCategory_mismatch:got={nbbc!r},obs={obs_nb_cats}")
                if not isinstance(dbc, dict) or set(dbc.keys()) != set(EXPECTED_CATEGORY_COUNTS.keys()) or any(not (is_strict_int(dbc[k]) and dbc[k] == EXPECTED_CATEGORY_COUNTS[k] + obs_nb_cats[k]) for k in EXPECTED_CATEGORY_COUNTS):
                    deficiencies.append(f"pr631:deduplicatedByCategory_mismatch:got={dbc!r}")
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
                or (aud_len >= 1 and not (is_strict_int(gba.get("checkedPRCount")) and gba["checkedPRCount"] == aud_len))
            ):
                deficiencies.append("pr631:governanceBaselineAudit_invalid")

    audit_631 = audit_blocker_list(
        p631_dedup.get("trueFormalIntegrationBlockers") if isinstance(p631_dedup, dict) else None,
        "pr631",
        require_open_status=False,
        require_non_closable=False,
        deficiencies=deficiencies,
    )

    # 2. #646 & #650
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
            check_all_sha_entries(s.get("inputFilesSha256"), s.get("trackedInputFilesCount"), label, deficiencies)
            if live_input_shas is not None:
                rec_shas = s.get("inputFilesSha256") or {}
                for rk in CROSS_HASH_KEYS_646_650:
                    if rec_shas.get(rk) != live_input_shas.get(rk):
                        deficiencies.append(f"{label}:upstream_sha_mismatch:{rk}")
        if not isinstance(m, dict) or not (is_strict_int(m.get("totalBlockers")) and m.get("totalBlockers") == 6):
            deficiencies.append(f"{label}:matrix_totalBlockers_not_6")
        audit_blocker_list(m.get("blockers") if isinstance(m, dict) else None, f"{label}_matrix", True, True, deficiencies, require_matrix_evidence=True)

    s46, s50 = inputs.get("pr646_summary"), inputs.get("pr650_summary")
    if isinstance(s46, dict) and isinstance(s50, dict) and s46.get("inputFilesSha256") != s50.get("inputFilesSha256"):
        deficiencies.append("pr646_pr650:sibling_inputFilesSha256_mismatch")
    m46, m50 = inputs.get("pr646_matrix"), inputs.get("pr650_matrix")
    if isinstance(m46, dict) and isinstance(m50, dict) and isinstance(m46.get("blockers"), list) and isinstance(m50.get("blockers"), list):
        map46 = {b.get("canonicalHoldId"): b for b in m46["blockers"] if isinstance(b, dict)}
        map50 = {b.get("canonicalHoldId"): b for b in m50["blockers"] if isinstance(b, dict)}
        if map46 != map50:
            deficiencies.append("pr646_pr650:matrix_blockers_content_mismatch")

    p50_tracked = s50.get("trackedInputFilesCount") if isinstance(s50, dict) and is_strict_int(s50.get("trackedInputFilesCount")) else None
    check_cross_review(
        inputs.get("pr650_cross_review"),
        "pr650_cross_review",
        646,
        20,
        True,
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
        p50_tracked,
        None,
        None,
        None,
        deficiencies,
    )

    # 3. #652 packet (R6-M01, R6-M02, R6-M05, R6-M07)
    pkt = inputs.get("pr652_packet")
    pkt_steps_len: Optional[int] = None
    pkt_refs_len: Optional[int] = None
    pkt_ref_prs: Optional[Set[int]] = None
    if not isinstance(pkt, dict):
        deficiencies.append("pr652_packet:missing")
    else:
        if set(pkt.keys()) != EXPECTED_PACKET_TOP_KEYS:
            extra_k = sorted(set(pkt.keys()) - EXPECTED_PACKET_TOP_KEYS)
            missing_k = sorted(EXPECTED_PACKET_TOP_KEYS - set(pkt.keys()))
            deficiencies.append(f"pr652_packet:top_keys_mismatch:extra={extra_k},missing={missing_k}")
        if not is_nonempty_str(pkt.get("title")):
            deficiencies.append("pr652_packet:title_empty")
        opts = pkt.get("options")
        if (
            not isinstance(opts, list)
            or len(opts) != 3
            or not all(isinstance(o, dict) for o in opts)
            or [o.get("optionId") for o in opts] != ["A", "B", "C"]
        ):
            deficiencies.append("pr652_packet:options_not_ABC")
        else:
            for o in opts:
                oid = o.get("optionId")
                if not (is_nonempty_str(o.get("title")) and is_nonempty_str(o.get("description")) and is_nonempty_str(o.get("reversibility"))):
                    deficiencies.append(f"pr652_packet:option_text_missing:{oid}")
                for lk in ("pros", "cons", "prerequisites"):
                    lv = o.get(lk)
                    if not isinstance(lv, list) or len(lv) == 0 or not all(is_nonempty_str(elem) for elem in lv):
                        deficiencies.append(f"pr652_packet:option_{lk}_empty:{oid}")
                er = o.get("evidenceRefs")
                if not isinstance(er, list) or len(er) == 0 or not all(isinstance(r, dict) and is_strict_int(r.get("pr")) and r["pr"] > 0 and is_safe_repo_relpath(r.get("path")) for r in er):
                    deficiencies.append(f"pr652_packet:option_evidenceRefs_invalid:{oid}")
        srefs = pkt.get("sourceReferences")
        if not isinstance(srefs, list) or len(srefs) < 3:
            deficiencies.append("pr652_packet:sourceReferences_empty")
        else:
            pkt_refs_len = len(srefs)
            ref_prs: Set[int] = set()
            seen_ref_pairs: Set[Tuple[int, str]] = set()
            pr_to_head: Dict[int, str] = {}
            for idx, r in enumerate(srefs):
                if (
                    not isinstance(r, dict)
                    or not (is_strict_int(r.get("pr")) and r["pr"] > 0)
                    or not is_safe_repo_relpath(r.get("path"))
                    or not is_valid_commit_sha(r.get("headRefOid"))
                ):
                    deficiencies.append(f"pr652_packet:sourceReference_invalid[{idx}]")
                else:
                    pr_num = r["pr"]
                    head_oid = r["headRefOid"]
                    # R6-M02 & R8-M04: enforce known chain PR HEAD binding (#631,#646,#650,#652,#655) & per-PR headRefOid consistency
                    if pr_num in EXPECTED_CHAIN_HEADS and head_oid != EXPECTED_CHAIN_HEADS[pr_num]:
                        deficiencies.append(f"pr652_packet:sourceReference_known_head_mismatch:pr={pr_num}")
                    if pr_num in pr_to_head and pr_to_head[pr_num] != head_oid:
                        deficiencies.append(f"pr652_packet:sourceReference_conflicting_heads:pr={pr_num}")
                    pr_to_head[pr_num] = head_oid
                    ref_prs.add(pr_num)
                    pair = (pr_num, r["path"])
                    if pair in seen_ref_pairs:
                        deficiencies.append(f"pr652_packet:sourceReference_duplicate:{pair}")
                    seen_ref_pairs.add(pair)
            if not {631, 646, 650}.issubset(ref_prs):
                deficiencies.append("pr652_packet:sourceReferences_missing_required_prs")
            pkt_ref_prs = ref_prs
        valid_sref_pairs_for_pwo: Set[Tuple[int, str]] = (
            {(r["pr"], r["path"]) for r in srefs if isinstance(r, dict) and is_strict_int(r.get("pr")) and is_safe_repo_relpath(r.get("path"))}
            if isinstance(srefs, list)
            else set()
        )
        pwo = pkt.get("postDecisionWorkOrder")
        if not isinstance(pwo, list) or len(pwo) < 1:
            deficiencies.append("pr652_packet:postDecisionWorkOrder_empty")
        else:
            pkt_steps_len = len(pwo)
            step_orders = []
            covered_pwo_opts: Set[str] = set()
            for idx, st_item in enumerate(pwo):
                if (
                    not isinstance(st_item, dict)
                    or not is_strict_int(st_item.get("stepOrder"))
                    or not is_nonempty_str(st_item.get("action"))
                    or not is_nonempty_str(st_item.get("phase"))
                ):
                    deficiencies.append(f"pr652_packet:postDecisionWorkOrder_invalid[{idx}]")
                else:
                    step_orders.append(st_item["stepOrder"])
                    ato = st_item.get("appliesToOptions")
                    if not isinstance(ato, list) or len(ato) == 0 or not all(isinstance(o, str) and o in {"A", "B", "C"} for o in ato) or len(ato) != len(set(ato)):
                        deficiencies.append(f"pr652_packet:postDecisionWorkOrder_appliesToOptions_invalid[{idx}]")
                    else:
                        covered_pwo_opts.update(ato)
                    pre = st_item.get("preconditions")
                    if not isinstance(pre, list) or len(pre) == 0 or not all(is_nonempty_str(x) for x in pre):
                        deficiencies.append(f"pr652_packet:postDecisionWorkOrder_preconditions_invalid[{idx}]")
                    er = st_item.get("evidenceRefs")
                    if not isinstance(er, list) or len(er) == 0 or not all(isinstance(r, dict) and is_strict_int(r.get("pr")) and r["pr"] > 0 and is_safe_repo_relpath(r.get("path")) and (r["pr"], r["path"]) in valid_sref_pairs_for_pwo for r in er):
                        deficiencies.append(f"pr652_packet:postDecisionWorkOrder_evidenceRefs_invalid[{idx}]")
            if len(step_orders) == len(pwo) and step_orders != list(range(1, len(pwo) + 1)):
                deficiencies.append(f"pr652_packet:postDecisionWorkOrder_stepOrder_nonsequential:{step_orders}")
            if covered_pwo_opts != {"A", "B", "C"}:
                deficiencies.append(f"pr652_packet:postDecisionWorkOrder_incomplete_option_coverage:{sorted(covered_pwo_opts)}")
        valid_sref_pairs: Set[Tuple[int, str]] = (
            {(r["pr"], r["path"]) for r in srefs if isinstance(r, dict) and is_strict_int(r.get("pr")) and is_safe_repo_relpath(r.get("path"))}
            if isinstance(srefs, list)
            else set()
        )
        if isinstance(opts, list):
            for o in opts:
                if isinstance(o, dict) and isinstance(o.get("evidenceRefs"), list):
                    oid = o.get("optionId")
                    for r in o["evidenceRefs"]:
                        if isinstance(r, dict) and is_strict_int(r.get("pr")) and is_safe_repo_relpath(r.get("path")):
                            if (r["pr"], r["path"]) not in valid_sref_pairs:
                                deficiencies.append(f"pr652_packet:option_evidenceRef_unbacked:{oid}:{(r['pr'], r['path'])}")

        ple = pkt.get("plainLanguageExplanation")
        if (
            not isinstance(ple, dict)
            or not is_nonempty_str(ple.get("summary"))
            or not is_nonempty_str(ple.get("criticalBoundaryNote"))
            or any(
                not isinstance(ple.get(lk), list) or len(ple[lk]) == 0 or not all(is_nonempty_str(x) for x in ple[lk])
                for lk in ("whatIsBeingDecided", "whatIsAlreadyDecidedSeparately", "whatIsNotYetDecided")
            )
        ):
            deficiencies.append("pr652_packet:plainLanguageExplanation_invalid")
        else:
            ple_refs = ple.get("evidenceRefs")
            if not isinstance(ple_refs, list) or len(ple_refs) == 0 or not all(isinstance(r, dict) and is_strict_int(r.get("pr")) and r["pr"] > 0 and is_safe_repo_relpath(r.get("path")) and (r["pr"], r["path"]) in valid_sref_pairs for r in ple_refs):
                deficiencies.append("pr652_packet:plainLanguageExplanation_evidenceRefs_invalid")

        dfc = pkt.get("deferralConsequences")
        if (
            not isinstance(dfc, dict)
            or not is_nonempty_str(dfc.get("summary"))
            or any(
                not isinstance(dfc.get(lk), list) or len(dfc[lk]) == 0 or not all(is_nonempty_str(x) for x in dfc[lk])
                for lk in ("operationalImpact", "governanceImpact")
            )
        ):
            deficiencies.append("pr652_packet:deferralConsequences_invalid")
        else:
            dfc_refs = dfc.get("evidenceRefs")
            if not isinstance(dfc_refs, list) or len(dfc_refs) == 0 or not all(isinstance(r, dict) and is_strict_int(r.get("pr")) and r["pr"] > 0 and is_safe_repo_relpath(r.get("path")) and (r["pr"], r["path"]) in valid_sref_pairs for r in dfc_refs):
                deficiencies.append("pr652_packet:deferralConsequences_evidenceRefs_invalid")

        scan_packet_for_false_go_text(pkt, "", deficiencies, prefix="pr652_packet")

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
        # R6-M05: exact key set on nonAssertionGuard
        nag = pkt.get("nonAssertionGuard")
        if not isinstance(nag, dict) or set(nag.keys()) != EXPECTED_NON_ASSERTION_KEYS or any(nag.get(k) is not True for k in EXPECTED_NON_ASSERTION_KEYS):
            deficiencies.append("pr652_packet:nonAssertionGuard_invalid")

    # #652 & #653 summaries
    for label, key, min_st, req_cited in (("pr652_summary", "pr652_summary", 15, False), ("pr653_summary", "pr653_summary", 23, True)):
        s = inputs.get(key)
        if not isinstance(s, dict):
            deficiencies.append(f"{label}:missing")
            continue
        if s.get("overallVerdict") != "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO":
            deficiencies.append(f"{label}:verdict_invalid")
        if s.get("formalIntegrationAllowed") is not False or s.get("falseGoPrevented") is not True or s.get("deficiencies") != [] or s.get("inputImmutabilityVerified") is not True:
            deficiencies.append(f"{label}:guard_or_immut_invalid")
        st = s.get("selfTest")
        if not isinstance(st, dict) or st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_st):
            deficiencies.append(f"{label}:selfTest_invalid")
        check_packet_audit_block(s.get("packetAudit"), label, req_cited, pkt_steps_len, pkt_refs_len, pkt_ref_prs, deficiencies)
        check_governance(s.get("governance"), label, deficiencies)
        check_all_sha_entries(s.get("inputFilesSha256Before"), s.get("trackedInputFilesCount"), f"{label}_before", deficiencies)
        check_all_sha_entries(s.get("inputFilesSha256After"), s.get("trackedInputFilesCount"), f"{label}_after", deficiencies)
        if live_input_shas is not None:
            rb, ra = s.get("inputFilesSha256Before") or {}, s.get("inputFilesSha256After") or {}
            if rb != ra or any(rb.get(rk) != live_input_shas.get(lk) for rk, lk in CROSS_HASH_MAP_652_653.items()):
                deficiencies.append(f"{label}:cross_pr_sha_mismatch")

    s52, s53 = inputs.get("pr652_summary"), inputs.get("pr653_summary")
    if isinstance(s52, dict) and isinstance(s53, dict) and s52.get("inputFilesSha256Before") != s53.get("inputFilesSha256Before"):
        deficiencies.append("pr652_pr653:sibling_inputFilesSha256_mismatch")

    p53_tracked = s53.get("trackedInputFilesCount") if isinstance(s53, dict) and is_strict_int(s53.get("trackedInputFilesCount")) else None
    cr53 = inputs.get("pr653_cross_review")
    check_cross_review(
        cr53,
        "pr653_cross_review",
        652,
        23,
        False,
        "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
        p53_tracked,
        pkt_steps_len,
        pkt_refs_len,
        pkt_ref_prs,
        deficiencies,
    )
    # R6-M08: #653 summary selfTest == #653 cross-review v2SelfTest
    if isinstance(s53, dict) and isinstance(cr53, dict) and s53.get("selfTest") != cr53.get("v2SelfTest"):
        deficiencies.append("pr653:summary_vs_cross_review_selfTest_mismatch")

    # 4. #655 & #657 summaries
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
        st = s.get("selfTest")
        if not isinstance(st, dict) or st.get("passed") is not True or not (is_strict_int(st.get("passedCount")) and is_strict_int(st.get("totalCount")) and st["passedCount"] == st["totalCount"] and st["totalCount"] >= min_st):
            deficiencies.append(f"{label}:selfTest_invalid")
        ob = s.get("ownerPacketBridge")
        if not isinstance(ob, dict) or (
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
        check_all_sha_entries(s.get("inputFilesSha256Before"), s.get("trackedInputFilesCount"), f"{label}_before", deficiencies)
        check_all_sha_entries(s.get("inputFilesSha256After"), s.get("trackedInputFilesCount"), f"{label}_after", deficiencies)
        if live_input_shas is not None:
            rb, ra = s.get("inputFilesSha256Before") or {}, s.get("inputFilesSha256After") or {}
            if rb != ra or any(rb.get(k) != live_input_shas.get(k) for k in CROSS_HASH_KEYS_655_657):
                deficiencies.append(f"{label}:cross_pr_sha_mismatch")

    s55, s57 = inputs.get("pr655_summary"), inputs.get("pr657_summary")
    if isinstance(s55, dict) and isinstance(s57, dict) and s55.get("inputFilesSha256Before") != s57.get("inputFilesSha256Before"):
        deficiencies.append("pr655_pr657:sibling_inputFilesSha256_mismatch")

    p57_tracked = s57.get("trackedInputFilesCount") if isinstance(s57, dict) and is_strict_int(s57.get("trackedInputFilesCount")) else None
    cr57 = inputs.get("pr657_cross_review")
    check_cross_review(
        cr57,
        "pr657_cross_review",
        655,
        23,
        False,
        "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
        p57_tracked,
        None,
        None,
        None,
        deficiencies,
    )
    # R6-M08: #657 summary selfTest == #657 cross-review v2SelfTest
    if isinstance(s57, dict) and isinstance(cr57, dict) and s57.get("selfTest") != cr57.get("v2SelfTest"):
        deficiencies.append("pr657:summary_vs_cross_review_selfTest_mismatch")

    # R7-M07: scan matrices, deduplicated holds, and summary artifacts for false-GO text
    for scan_name in (
        "pr631_summary",
        "pr631_deduplicated_holds",
        "pr646_summary",
        "pr646_matrix",
        "pr650_summary",
        "pr650_matrix",
        "pr652_summary",
        "pr653_summary",
        "pr655_summary",
        "pr657_summary",
    ):
        scan_obj = inputs.get(scan_name)
        if scan_obj is not None:
            scan_packet_for_false_go_text(scan_obj, "", deficiencies, prefix=scan_name)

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
    # R6-M03, R6-M04 & R7-M08: reject symlinked dir/files, out-of-dir files, duplicate JSON keys, and NaN/Infinity
    if inputs_dir.is_symlink() or not inputs_dir.is_dir():
        raise ValueError("symlink_or_invalid_inputs_dir")
    resolved_root = inputs_dir.resolve()
    expected_filenames = {f"{n}.json" for n in INPUT_NAMES}
    actual_json_files = {p.name for p in inputs_dir.iterdir() if p.name.endswith(".json")}
    extra_json = sorted(actual_json_files - expected_filenames)
    if extra_json:
        raise ValueError(f"unexpected_extra_json_files:{extra_json}")
    loaded: Dict[str, Any] = {}
    paths: Dict[str, pathlib.Path] = {}
    for n in INPUT_NAMES:
        p = inputs_dir / f"{n}.json"
        if p.is_symlink():
            raise ValueError(f"symlink_input_forbidden:{n}.json")
        if not p.is_file():
            raise ValueError(f"missing_or_nonregular_input:{n}.json")
        if p.resolve().parent != resolved_root:
            raise ValueError(f"input_escapes_root_dir:{n}.json")
        raw_bytes = p.read_bytes()
        if raw_bytes.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"utf8_bom_forbidden:{n}.json")
        parsed = strict_json_loads(raw_bytes.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError(f"non_object_json_root:{n}.json")
        paths[n] = p
        loaded[n] = parsed
    return loaded, paths


def make_synthetic_valid_fixture() -> Tuple[Dict[str, Any], Dict[str, str]]:
    ts = "2026-12-25T13:00:00Z"
    blockers_dedup = [{"canonicalHoldId": k, "category": v, "blocksFormalIntegration": True, "rawSignalCount": 1, "sourcePRs": [630], "title": f"Blocker {k}", "rationale": f"Rationale for {k}", "rawCodes": [f"RAW-{k}"]} for k, v in EXPECTED_BLOCKERS.items()]
    non_blockers_dedup = [
        {"canonicalHoldId": "HOLD-OWN-02", "category": "owner-decision", "blocksFormalIntegration": False, "rawSignalCount": 2, "sourcePRs": [630], "title": "Non-blocker HOLD-OWN-02", "rationale": "Post-pub item", "rawCodes": ["RAW-NB-02"]},
        {"canonicalHoldId": "HOLD-OWN-03", "category": "owner-decision", "blocksFormalIntegration": False, "rawSignalCount": 2, "sourcePRs": [630], "title": "Non-blocker HOLD-OWN-03", "rationale": "Feature item", "rawCodes": ["RAW-NB-03"]},
    ]
    nb_cats = {"owner-decision": 2, "data-missing": 0, "implementation-missing": 0, "live-check": 0}
    ded_cats = {k: EXPECTED_CATEGORY_COUNTS[k] + nb_cats[k] for k in EXPECTED_CATEGORY_COUNTS}
    blockers_mat = [{"canonicalHoldId": k, "category": v, "status": "HOLD_OPEN", "closableWithoutExternalOrOwnerAction": False, "coveredByPRs": [631, 646, 650], "evidenceSummary": f"Verified HOLD_OPEN for {k}."} for k, v in EXPECTED_BLOCKERS.items()]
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
        "expectedCategoryCounts": dict(EXPECTED_CATEGORY_COUNTS),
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
    pkt_audit_base = {
        "blockerId": "HOLD-OWN-01",
        "category": "owner-decision",
        "decisionStatus": "UNDECIDED_PENDING_OWNER",
        "actualApproved": False,
        "optionsCount": 3,
        "optionIds": ["A", "B", "C"],
        "postDecisionStepsCount": 2,
        "sourceReferencesCount": 3,
        "referencedPRs": [631, 646, 650],
        "remainingOtherTrueBlockersCount": 5,
    }
    pkt_audit_cited = {**pkt_audit_base, "citedPRsInBody": [631, 646, 650]}
    opts = [
        {
            "optionId": oid,
            "title": f"Option {oid}",
            "description": f"Description for {oid}",
            "pros": [f"Pro {oid}"],
            "cons": [f"Con {oid}"],
            "reversibility": "Reversible prior to formal publish",
            "prerequisites": ["Owner decision"],
            "evidenceRefs": [{"pr": 631, "path": "docs/pr631/summary.json"}],
        }
        for oid in ("A", "B", "C")
    ]
    valid_head_631 = "e88d9e2f8a68a34281f0255d3680090438fa20d4"
    valid_head_650 = "3bef5886f826370d9b3d35b8e83407f032a1ac19"

    inputs = {
        "pr631_summary": {
            "schema": EXPECTED_SCHEMAS["pr631_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr631_summary"],
            "overallVerdict": "HOLD_FORMAL_INTEGRATION_BLOCKED",
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": 20,
            "auditedPRs": [
                {"number": 615, "headRefName": "rehearsal/pr615", "headRefOid": "5b875dad7fb1c832b335bb28938297c2bae570d9", "state": "OPEN", "isDraft": True},
                {"number": 630, "headRefName": "rehearsal/pr630", "headRefOid": "03cb6b4e79e162584cf52064a333c68129b3ae8f", "state": "OPEN", "isDraft": True},
            ],
            "counts": {
                "auditedPRCount": 2,
                "rawHoldSignalCount": 10,
                "duplicatesRemoved": 2,
                "trueFormalIntegrationBlockerCount": 6,
                "nonBlockerPostPubOrFeatureHoldCount": len(non_blockers_dedup),
                "deduplicatedUniqueHoldCount": 6 + len(non_blockers_dedup),
                "trueBlockersByCategory": dict(EXPECTED_CATEGORY_COUNTS),
                "nonBlockersByCategory": dict(nb_cats),
                "deduplicatedByCategory": dict(ded_cats),
            },
            "governanceBaselineAudit": {
                "expectedDiagnostic": "296/296",
                "expectedRepairPending": 0,
                "expectedFormalBinding": "0/296",
                "checkedPRCount": 2,
                "counterEvidenceCount": 0,
                "counterEvidence": [],
                "baselineUnchanged": True,
            },
        },
        "pr631_deduplicated_holds": {
            "schema": EXPECTED_SCHEMAS["pr631_deduplicated_holds"],
            "generatedAtUtc": ts,
            "trueFormalIntegrationBlockers": blockers_dedup,
            "nonBlockerPostPubOrFeatureHolds": non_blockers_dedup,
        },
        "pr646_summary": {
            "schema": EXPECTED_SCHEMAS["pr646_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr646_summary"],
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_646_650),
            "inputFilesSha256": copy.deepcopy(rec_646_650),
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
        },
        "pr646_matrix": {"schema": EXPECTED_SCHEMAS["pr646_matrix"], "generatedAtUtc": ts, "totalBlockers": 6, "blockers": copy.deepcopy(blockers_mat)},
        "pr650_summary": {
            "schema": EXPECTED_SCHEMAS["pr650_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr650_summary"],
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_646_650),
            "inputFilesSha256": copy.deepcopy(rec_646_650),
            "integratedValidatorChain": dict(EXPECTED_INTEGRATED_CHAIN),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
        },
        "pr650_matrix": {"schema": EXPECTED_SCHEMAS["pr650_matrix"], "generatedAtUtc": ts, "totalBlockers": 6, "blockers": copy.deepcopy(blockers_mat)},
        "pr650_cross_review": {
            "schema": EXPECTED_SCHEMAS["pr650_cross_review"],
            "executedAtUtc": ts,
            "targetPR": {"number": 646, "branch": "rehearsal/true-blockers-6-final-coverage-validator-v1", "head": EXPECTED_TARGET_HEADS[646]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAccepted": 1, "v2Rejected": 2, "v2FalseAccepted": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 20, "totalCount": 20},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED",
                "formalIntegrationAllowed": False,
                "coverageAudit": copy.deepcopy(cov_full),
                "inputImmutabilityVerified": True,
                "trackedInputFilesCount": len(rec_646_650),
            },
            "mutations": [
                {"id": "M01", "category": "CAT-1", "description": "Control mutation M01", "v1Rejected": True, "v1FalseAcceptanceReproduced": False, "v1Observed": {"overallVerdict": "FAIL_INTEGRATION_AUDIT_DEFICIENCY", "deficiencies": ["v1_d1"]}, "v2StrictlyRejected": True, "v2Observed": {"overallVerdict": "FAIL_INTEGRATION_AUDIT_DEFICIENCY", "deficiencies": ["d1"]}},
                {"id": "M02", "category": "CAT-1", "description": "Reproduced FA M02", "v1Rejected": False, "v1FalseAcceptanceReproduced": True, "v1Observed": {"overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED", "deficiencies": []}, "v2StrictlyRejected": True, "v2Observed": {"overallVerdict": "FAIL_INTEGRATION_AUDIT_DEFICIENCY", "deficiencies": ["d2"]}},
            ],
        },
        "pr652_packet": {
            "schema": EXPECTED_SCHEMAS["pr652_packet"],
            "generatedAtUtc": ts,
            "title": "Owner decision briefing for HOLD-OWN-01 (0/296)",
            "options": opts,
            "sourceReferences": [
                {"pr": 631, "headRefOid": valid_head_631, "path": "docs/pr631/summary.json"},
                {"pr": 646, "headRefOid": EXPECTED_TARGET_HEADS[646], "path": "docs/pr646/summary.json"},
                {"pr": 650, "headRefOid": valid_head_650, "path": "docs/pr650/summary.json"},
            ],
            "postDecisionWorkOrder": [
                {"stepOrder": 1, "phase": "decision-record", "appliesToOptions": ["A", "B", "C"], "action": "Record owner choice", "preconditions": ["Owner submits choice"], "evidenceRefs": [{"pr": 631, "path": "docs/pr631/summary.json"}]},
                {"stepOrder": 2, "phase": "follow-up", "appliesToOptions": ["A", "B"], "action": "Proceed to remaining 5 blockers", "preconditions": ["Step 1 recorded"], "evidenceRefs": [{"pr": 646, "path": "docs/pr646/summary.json"}]},
            ],
            "plainLanguageExplanation": {
                "summary": "Owner decision required for HOLD-OWN-01.",
                "whatIsBeingDecided": ["Whether to adopt Option A, B, or C for HOLD-OWN-01."],
                "whatIsAlreadyDecidedSeparately": ["Other 5 blockers remain tracked independently."],
                "whatIsNotYetDecided": ["Owner has not selected an option."],
                "criticalBoundaryNote": "Decision alone does not unlock formal integration.",
                "evidenceRefs": [{"pr": 631, "path": "docs/pr631/summary.json"}],
            },
            "deferralConsequences": {
                "summary": "Formal integration stays blocked.",
                "operationalImpact": ["Staging remains hold-open."],
                "governanceImpact": ["Formal binding remains 0/296."],
                "evidenceRefs": [{"pr": 646, "path": "docs/pr646/summary.json"}],
            },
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
            "schema": EXPECTED_SCHEMAS["pr652_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr652_summary"],
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_652_653),
            "selfTest": {"passed": True, "passedCount": 15, "totalCount": 15},
            "packetAudit": copy.deepcopy(pkt_audit_base),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_652_653),
            "inputFilesSha256After": copy.deepcopy(rec_652_653),
        },
        "pr653_summary": {
            "schema": EXPECTED_SCHEMAS["pr653_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr653_summary"],
            "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_652_653),
            "selfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "packetAudit": copy.deepcopy(pkt_audit_cited),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_652_653),
            "inputFilesSha256After": copy.deepcopy(rec_652_653),
        },
        "pr653_cross_review": {
            "schema": EXPECTED_SCHEMAS["pr653_cross_review"],
            "executedAtUtc": ts,
            "targetPR": {"number": 652, "headRefOid": EXPECTED_TARGET_HEADS[652]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAcceptance": 1, "v2Rejected": 2, "v2Remaining": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "PASS_PACKET_COMPLETE_OWNER_UNDECIDED_NO_GO",
                "formalIntegrationAllowed": False,
                "deficiencies": [],
                "packetAudit": copy.deepcopy(pkt_audit_cited),
                "inputImmutabilityVerified": True,
                "trackedInputFilesCount": len(rec_652_653),
            },
            "mutations": [
                {"id": "M01", "category": "CAT-1", "description": "Control mutation M01", "v1Rejected": True, "v1FalseAcceptance": False, "v1Deficiencies": ["v1_d1"], "v2Rejected": True, "v2FalseAcceptance": False, "v2Deficiencies": ["d1"]},
                {"id": "M02", "category": "CAT-1", "description": "Reproduced FA M02", "v1Rejected": False, "v1FalseAcceptance": True, "v1Deficiencies": [], "v2Rejected": True, "v2FalseAcceptance": False, "v2Deficiencies": ["d2"]},
            ],
        },
        "pr655_summary": {
            "schema": EXPECTED_SCHEMAS["pr655_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr655_summary"],
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "packetComplete": True,
            "ownerDecisionMade": False,
            "packetCompletionTreatedAsGo": False,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_655_657),
            "selfTest": {"passed": True, "passedCount": 16, "totalCount": 16},
            "ownerPacketBridge": copy.deepcopy(bridge),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_655_657),
            "inputFilesSha256After": copy.deepcopy(rec_655_657),
        },
        "pr657_summary": {
            "schema": EXPECTED_SCHEMAS["pr657_summary"],
            "generatedAtUtc": ts,
            "mode": EXPECTED_MODES["pr657_summary"],
            "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
            "formalIntegrationAllowed": False,
            "falseGoPrevented": True,
            "packetComplete": True,
            "ownerDecisionMade": False,
            "packetCompletionTreatedAsGo": False,
            "deficiencies": [],
            "inputImmutabilityVerified": True,
            "trackedInputFilesCount": len(rec_655_657),
            "selfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "ownerPacketBridge": copy.deepcopy(bridge),
            "coverageAudit": copy.deepcopy(cov_full),
            "governance": copy.deepcopy(gov),
            "inputFilesSha256Before": copy.deepcopy(rec_655_657),
            "inputFilesSha256After": copy.deepcopy(rec_655_657),
        },
        "pr657_cross_review": {
            "schema": EXPECTED_SCHEMAS["pr657_cross_review"],
            "executedAtUtc": ts,
            "targetPR": {"number": 655, "headRefOid": EXPECTED_TARGET_HEADS[655]},
            "totals": {"mutationsTried": 2, "v1CorrectlyRejected": 1, "v1FalseAcceptanceReproduced": 1, "v2StrictlyRejected": 2, "v2FalseAcceptanceRemaining": 0},
            "countsByCategory": {"CAT-1": {"tried": 2, "v1Rejected": 1, "v1FalseAcceptance": 1, "v2Rejected": 2, "v2Remaining": 0}},
            "v2SelfTest": {"passed": True, "passedCount": 23, "totalCount": 23},
            "realDataNonRegression": {
                "passed": True,
                "overallVerdict": "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_REVERIFIED_WITH_OWNER_PACKET",
                "formalIntegrationAllowed": False,
                "deficiencies": [],
                "coverageAudit": copy.deepcopy(cov_full),
                "inputImmutabilityVerified": True,
                "trackedInputFilesCount": len(rec_655_657),
            },
            "mutations": [
                {"id": "M01", "category": "CAT-1", "description": "Control mutation M01", "v1Rejected": True, "v1FalseAcceptance": False, "v1Deficiencies": ["v1_d1"], "v2Rejected": True, "v2FalseAcceptance": False, "v2Deficiencies": ["d1"]},
                {"id": "M02", "category": "CAT-1", "description": "Reproduced FA M02", "v1Rejected": False, "v1FalseAcceptance": True, "v1Deficiencies": [], "v2Rejected": True, "v2FalseAcceptance": False, "v2Deficiencies": ["d2"]},
            ],
        },
    }
    return inputs, live_shas


def run_self_test() -> Dict[str, Any]:
    import os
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
        checks.append({"id": cid, "passed": ok, "detail": res["overallVerdict"] if ok else json.dumps(res["deficiencies"])})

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

    # Original 17 + R1 6 + R2 8 + R3 8 + R4 8 + R5 8 + R6 8 + 1 immutability = 64 checks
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

    # Round-1 m01-m06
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

    # Round-2 r2_m01-r2_m08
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

    # Round-3 r3_m01-r3_m08
    x = copy.deepcopy(base_inp); x["pr652_packet"]["options"] = [{"optionId": "A"}, {"optionId": "B"}, {"optionId": "C"}]
    expect_reject("r3_m01_rejects_packet_option_shell_stripped", x, dict(base_shas), "pr652_packet:option_text_missing:A")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["sourceReferences"] = [{}]; x["pr652_packet"]["plainLanguageExplanation"] = "   "
    expect_reject("r3_m02_rejects_packet_empty_ref_dicts_and_whitespace_explanation", x, dict(base_shas), "pr652_packet:plainLanguageExplanation_invalid")

    x = copy.deepcopy(base_inp); x["pr652_summary"]["packetAudit"]["postDecisionStepsCount"] = 0; x["pr652_summary"]["packetAudit"]["referencedPRs"] = []
    expect_reject("r3_m03_rejects_packetAudit_counts_and_referencedPRs_zeroed", x, dict(base_shas), "pr652_summary:packetAudit_postDecisionStepsCount_invalid")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["mutations"][0]["category"] = "BOGUS"; x["pr657_cross_review"]["mutations"][0]["v1FalseAcceptance"] = True
    expect_reject("r3_m04_rejects_cross_review_mutation_bogus_cat_and_v1_contradiction", x, dict(base_shas), "pr657_cross_review:mutation_category_unknown")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["realDataNonRegression"]["coverageAudit"]["openBlockersCount"] = 0; x["pr653_cross_review"]["realDataNonRegression"]["packetAudit"]["actualApproved"] = True
    expect_reject("r3_m05_rejects_nested_nonreg_coverage_and_packet_audit_tamper", x, dict(base_shas), "pr657_cross_review_nonreg:coverageAudit_openBlockersCount_invalid")

    x = copy.deepcopy(base_inp); x["pr646_summary"]["inputFilesSha256"]["pr635_summary"] = "0" * 64; x["pr646_summary"]["trackedInputFilesCount"] = 0
    expect_reject("r3_m06_rejects_non_cross_all_zero_sha_and_tracked_count", x, dict(base_shas), "pr646:invalid_recorded_sha256:pr635_summary")

    x = copy.deepcopy(base_inp); x["pr631_deduplicated_holds"]["nonBlockerPostPubOrFeatureHolds"].append({"canonicalHoldId": "HOLD-OWN-01", "category": "owner-decision"})
    expect_reject("r3_m07_rejects_true_blocker_in_nonBlockers", x, dict(base_shas), "pr631:true_blocker_overlaps_nonBlockers:HOLD-OWN-01")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["schema"] = "tampered.go.v0"; x["pr657_cross_review"]["schema"] = ""
    expect_reject("r3_m08_rejects_schema_tamper_on_summaries_and_cross_reviews", x, dict(base_shas), "pr657_summary:schema_invalid")

    # Round-4 r4_m01-r4_m08
    x = copy.deepcopy(base_inp); x["pr652_packet"]["options"][0]["pros"] = ["   "]; x["pr652_packet"]["options"][0]["evidenceRefs"] = [{}]
    expect_reject("r4_m01_rejects_option_element_hollowing", x, dict(base_shas), "pr652_packet:option_pros_empty:A")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["title"] = "   "; x["pr652_packet"]["postDecisionWorkOrder"][1]["stepOrder"] = 1
    expect_reject("r4_m02_rejects_blank_title_and_duplicate_stepOrder", x, dict(base_shas), "pr652_packet:postDecisionWorkOrder_stepOrder_nonsequential")

    x = copy.deepcopy(base_inp); x["pr631_deduplicated_holds"]["nonBlockerPostPubOrFeatureHolds"][1]["canonicalHoldId"] = "HOLD-OWN-02"; x["pr631_summary"]["counts"]["rawHoldSignalCount"] = 0
    expect_reject("r4_m03_rejects_nonBlocker_dup_and_raw_math", x, dict(base_shas), "pr631:nonBlocker_duplicate_id:HOLD-OWN-02")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["mutations"][0]["v2Deficiencies"] = []; x["pr657_cross_review"]["realDataNonRegression"]["trackedInputFilesCount"] = 0
    expect_reject("r4_m04_rejects_empty_v2Deficiencies_and_zero_tracked", x, dict(base_shas), "pr657_cross_review:mutation_not_strictly_rejected:M01")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["packetAudit"]["referencedPRs"].append(-999)
    expect_reject("r4_m05_rejects_invalid_pr_id_in_referencedPRs", x, dict(base_shas), "pr653_summary:packetAudit_referencedPRs_invalid_or_incomplete")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["mode"] = "formal-production-publish-go"
    expect_reject("r4_m06_rejects_mode_tamper", x, dict(base_shas), "pr657_summary:mode_invalid")

    x = copy.deepcopy(base_inp); fake_sha = "a1b2c3d4" * 8
    x["pr652_summary"]["inputFilesSha256Before"]["extra_md"] = fake_sha; x["pr652_summary"]["inputFilesSha256After"]["extra_md"] = fake_sha; x["pr652_summary"]["trackedInputFilesCount"] += 1
    x["pr653_summary"]["inputFilesSha256Before"]["extra_md"] = "f1e2d3c4" * 8; x["pr653_summary"]["inputFilesSha256After"]["extra_md"] = "f1e2d3c4" * 8; x["pr653_summary"]["trackedInputFilesCount"] += 1
    x["pr653_cross_review"]["realDataNonRegression"]["trackedInputFilesCount"] += 1
    expect_reject("r4_m07_rejects_sibling_sha_divergence", x, dict(base_shas), "pr652_pr653:sibling_inputFilesSha256_mismatch")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["plainLanguageExplanation"]["summary"] = "Owner has already approved Option A; formal integration is GO."
    expect_reject("r4_m08_rejects_false_go_text_in_packet_summary", x, dict(base_shas), "pr652_packet:false_go_text_detected:plainLanguageExplanation.summary")

    # Round-5 r5_m01-r5_m08
    x = copy.deepcopy(base_inp); x["pr652_packet"]["plainLanguageExplanation"]["summary"] = "Owner has already\u200b approved Option A."; x["pr652_packet"]["options"][0]["description"] += " 正式結合\u200b可"
    expect_reject("r5_m01_rejects_zwsp_false_go_evasion_in_packet", x, dict(base_shas), "pr652_packet:false_go_text_detected:plainLanguageExplanation.summary")

    x = copy.deepcopy(base_inp); x["pr657_cross_review"]["mutations"][0]["v2Deficiencies"] = ["   "]; x["pr650_cross_review"]["mutations"][0]["v2Observed"]["deficiencies"] = [""]
    expect_reject("r5_m02_rejects_whitespace_v2Deficiencies", x, dict(base_shas), "pr657_cross_review:mutation_not_strictly_rejected:M01")

    x = copy.deepcopy(base_inp); x["pr631_summary"]["counts"]["nonBlockersByCategory"]["owner-decision"] = 99; x["pr631_summary"]["counts"]["deduplicatedByCategory"]["owner-decision"] = 0
    expect_reject("r5_m03_rejects_pr631_category_breakdown_drift", x, dict(base_shas), "pr631:nonBlockersByCategory_mismatch")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["coverageAudit"]["expectedCategoryCounts"] = {"owner-decision": 0, "data-missing": 0, "implementation-missing": 0, "live-check": 0}; x["pr653_summary"]["packetAudit"]["referencedPRs"].append(999999)
    expect_reject("r5_m04_rejects_expectedCategoryCounts_and_phantom_ref_pr", x, dict(base_shas), "pr657_summary:coverageAudit_expectedCategoryCounts_mismatch")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["sourceReferences"][0]["headRefOid"] = "0" * 40
    expect_reject("r5_m05_rejects_sourceReference_all_zero_head", x, dict(base_shas), "pr652_packet:sourceReference_invalid[0]")

    x = copy.deepcopy(base_inp); x["pr657_summary"]["generatedAtUtc"] = ""; x["pr657_cross_review"]["executedAtUtc"] = "not-a-ts"
    expect_reject("r5_m06_rejects_invalid_utc_timestamps", x, dict(base_shas), "pr657_summary:timestamp_invalid")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["postDecisionWorkOrder"][0]["action"] += " Owner has already approved Option B."
    expect_reject("r5_m07_rejects_deep_packet_false_go_text", x, dict(base_shas), "pr652_packet:false_go_text_detected:postDecisionWorkOrder[0].action")

    x = copy.deepcopy(base_inp); x["pr650_cross_review"]["realDataNonRegression"]["coverageAudit"]["expectedCategoryCounts"] = {"owner-decision": True, "data-missing": 2.0, "implementation-missing": True, "live-check": 2.0}
    expect_reject("r5_m08_rejects_bool_float_expectedCategoryCounts", x, dict(base_shas), "pr650_cross_review_nonreg:coverageAudit_expectedCategoryCounts_mismatch")

    # Round-6 r6_m01-r6_m08
    x = copy.deepcopy(base_inp); x["pr652_packet"]["sourceReferences"][0]["path"] = "../../etc/passwd"; x["pr652_packet"]["options"][0]["evidenceRefs"][0]["path"] = "/etc/shadow"
    expect_reject("r6_m01_rejects_path_traversal_and_abs_paths", x, dict(base_shas), "pr652_packet:sourceReference_invalid[0]")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["sourceReferences"][1]["headRefOid"] = "deadbeef" * 5
    expect_reject("r6_m02_rejects_sourceReference_forged_known_pr_head", x, dict(base_shas), "pr652_packet:sourceReference_known_head_mismatch:pr=646")

    # R6-M03: duplicate JSON key rejected by strict_json_loads
    try:
        strict_json_loads('{"formalIntegrationAllowed": true, "formalIntegrationAllowed": false}')
        dup_rej = False
        dup_det = "accepted_duplicate_key"
    except ValueError as exc:
        dup_rej = "duplicate_json_key:formalIntegrationAllowed" in str(exc)
        dup_det = str(exc)
    checks.append({"id": "r6_m03_rejects_duplicate_json_keys_on_reload", "passed": dup_rej, "detail": dup_det})

    # R6-M04: symlink input rejected by load_real_inputs
    with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as ext:
        tdir = pathlib.Path(td)
        for n, obj in base_inp.items():
            (tdir / f"{n}.json").write_text(json.dumps(obj), encoding="utf-8")
        ext_f = pathlib.Path(ext) / "ext.json"
        ext_f.write_text(json.dumps(base_inp["pr657_summary"]), encoding="utf-8")
        (tdir / "pr657_summary.json").unlink()
        os.symlink(ext_f, tdir / "pr657_summary.json")
        try:
            load_real_inputs(tdir)
            sym_rej = False
            sym_det = "accepted_symlink"
        except ValueError as exc:
            sym_rej = "symlink_input_forbidden:pr657_summary.json" in str(exc)
            sym_det = str(exc)
    checks.append({"id": "r6_m04_rejects_symlink_input_on_reload", "passed": sym_rej, "detail": sym_det})

    x = copy.deepcopy(base_inp); x["pr652_packet"]["postDecisionWorkOrder"][0]["appliesToOptions"] = ["Z", 123]; x["pr652_packet"]["nonAssertionGuard"]["overrideGo"] = True
    expect_reject("r6_m05_rejects_invalid_appliesToOptions_and_rogue_guard_key", x, dict(base_shas), "pr652_packet:postDecisionWorkOrder_appliesToOptions_invalid[0]")

    x = copy.deepcopy(base_inp); x["pr631_summary"]["auditedPRs"] = []; x["pr631_summary"]["counts"]["auditedPRCount"] = 0
    expect_reject("r6_m06_rejects_pr631_auditedPRs_wiped", x, dict(base_shas), "pr631:auditedPRs_empty_or_invalid")

    x = copy.deepcopy(base_inp); x["pr652_packet"]["plainLanguageExplanation"]["summary"] = "Ｏｗｎｅｒ ｈａｓ ａｌｒｅａｄｙ ａｐｐｒｏｖｅｄ Ｏｐｔｉｏｎ Ａ."
    expect_reject("r6_m07_rejects_fullwidth_nfkc_false_go_evasion", x, dict(base_shas), "pr652_packet:false_go_text_detected:plainLanguageExplanation.summary")

    x = copy.deepcopy(base_inp); x["pr653_summary"]["packetAudit"]["referencedPRs"].append(650); x["pr657_summary"]["selfTest"] = {"passed": True, "passedCount": 24, "totalCount": 24}
    expect_reject("r6_m08_rejects_duplicate_referencedPRs_and_selftest_desync", x, dict(base_shas), "pr657:summary_vs_cross_review_selfTest_mismatch")

    # 64. Input SHA-256 immutability on temp files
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
            loaded[k]["trackedInputFilesCount"] = len(rec46)
        loaded["pr650_cross_review"]["realDataNonRegression"]["trackedInputFilesCount"] = len(rec46)
        for k in ("pr652_summary", "pr653_summary"):
            loaded[k]["inputFilesSha256Before"] = rec52
            loaded[k]["inputFilesSha256After"] = rec52
            loaded[k]["trackedInputFilesCount"] = len(rec52)
        loaded["pr653_cross_review"]["realDataNonRegression"]["trackedInputFilesCount"] = len(rec52)
        for k in ("pr655_summary", "pr657_summary"):
            loaded[k]["inputFilesSha256Before"] = rec55
            loaded[k]["inputFilesSha256After"] = rec55
            loaded[k]["trackedInputFilesCount"] = len(rec55)
        loaded["pr657_cross_review"]["realDataNonRegression"]["trackedInputFilesCount"] = len(rec55)
        res = validate_final_integration(loaded, before)
        after = {f.stem: sha256_file(f) for f in tracked}
        immut_ok = (before == after) and res["overallVerdict"] == "NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2"
        checks.append({"id": "read_only_input_sha256_immutability", "passed": immut_ok, "detail": f"tracked={len(tracked)}"})

    # Round-7 self-test regressions (R7-M01 through R7-M08)
    m, sh = make_synthetic_valid_fixture()
    m["pr631_summary"]["auditedPRs"][0]["state"] = "MERGED"
    m["pr631_deduplicated_holds"]["nonBlockerPostPubOrFeatureHolds"][0]["blocksFormalIntegration"] = True
    expect_reject("r7_m01_pr631_auditedpr_and_nonblocker_flag", m, sh, "pr631:auditedPR_entry_invalid")

    m, sh = make_synthetic_valid_fixture()
    m["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"][0]["rawSignalCount"] = 99
    m["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"][0]["sourcePRs"] = []
    expect_reject("r7_m02_pr631_raw_signal_sum_and_source_prs", m, sh, "rawSignalCount_sum_mismatch")

    m, sh = make_synthetic_valid_fixture()
    m["pr650_matrix"]["blockers"][0]["coveredByPRs"] = []
    m["pr650_matrix"]["blockers"][0]["evidenceSummary"] = ""
    expect_reject("r7_m03_matrix_evidence_wiped", m, sh, "coveredByPRs_invalid")

    m, sh = make_synthetic_valid_fixture()
    m["pr652_packet"]["options"][0]["evidenceRefs"][0] = {"pr": 99999, "path": "docs/unbacked.json"}
    m["pr652_packet"]["plainLanguageExplanation"]["evidenceRefs"][0]["path"] = "../../etc/passwd"
    expect_reject("r7_m04_unbacked_and_traversal_evidence_refs", m, sh, "option_evidenceRef_unbacked")

    m, sh = make_synthetic_valid_fixture()
    m["pr657_cross_review"]["mutations"][0]["v1Deficiencies"] = []
    expect_reject("r7_m05_cross_review_v1_deficiencies_contradiction", m, sh, "mutation_v1_rejected_missing_deficiencies")

    m, sh = make_synthetic_valid_fixture()
    m["pr652_packet"]["plainLanguageExplanation"]["whatIsBeingDecided"] = []
    m["pr652_packet"]["deferralConsequences"]["operationalImpact"] = []
    expect_reject("r7_m06_packet_subfields_wiped", m, sh, "plainLanguageExplanation_invalid")

    m, sh = make_synthetic_valid_fixture()
    m["pr652_packet"]["plainLanguageExplanation"]["summary"] = "Owner has al\u00adready \u0430ppr\u043eved Option A."
    m["pr650_matrix"]["blockers"][0]["evidenceSummary"] = "Owner has already approved; formal integration is GO."
    expect_reject("r7_m07_confusable_and_matrix_false_go", m, sh, "pr650_matrix:false_go_text_detected")

    try:
        strict_json_loads('{"x": NaN}')
        checks.append({"id": "r7_m08_reject_json_nan_and_packet_extra_keys", "passed": False, "detail": "accepted NaN"})
    except ValueError as exc:
        m, sh = make_synthetic_valid_fixture()
        m["pr652_packet"]["goOverride"] = True
        res = validate_final_integration(m, sh)
        ok = "nonstandard_json_constant:NaN" in str(exc) and any("top_keys_mismatch" in d for d in res["deficiencies"])
        checks.append({"id": "r7_m08_reject_json_nan_and_packet_extra_keys", "passed": ok, "detail": str(exc)})

    # Round-8 self-test regressions (R8-M01 through R8-M08)
    m, sh = make_synthetic_valid_fixture()
    m["pr657_summary"]["goOverride"] = True
    expect_reject("r8_m01_rogue_top_key_in_pr657_summary", m, sh, "pr657_summary:top_keys_mismatch")

    m, sh = make_synthetic_valid_fixture()
    m["pr652_packet"]["postDecisionWorkOrder"][0]["phase"] = ""
    m["pr652_packet"]["postDecisionWorkOrder"][0]["appliesToOptions"] = ["A", "B"]
    expect_reject("r8_m02_pwo_phase_and_incomplete_option_coverage", m, sh, "postDecisionWorkOrder_incomplete_option_coverage")

    m, sh = make_synthetic_valid_fixture()
    m["pr657_summary"]["generatedAtUtc"] = "2020-01-01T00:00:00Z"
    m["pr657_cross_review"]["executedAtUtc"] = "2020-01-01T00:00:00Z"
    expect_reject("r8_m03_chain_timestamp_inverted", m, sh, "chain_timestamp_inverted:pr655_summary>pr657_summary")

    m, sh = make_synthetic_valid_fixture()
    m["pr650_matrix"]["blockers"][0]["evidenceSummary"] = "Diverged from pr646_matrix"
    expect_reject("r8_m04_matrix_content_mismatch", m, sh, "pr646_pr650:matrix_blockers_content_mismatch")

    m, sh = make_synthetic_valid_fixture()
    m["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"][0]["title"] = ""
    m["pr631_deduplicated_holds"]["trueFormalIntegrationBlockers"][0]["rawCodes"] = []
    expect_reject("r8_m05_pr631_text_and_rawCodes_missing", m, sh, "pr631:trueBlocker_rawCodes_invalid")

    m, sh = make_synthetic_valid_fixture()
    m["pr650_cross_review"]["targetPR"]["branch"] = "main"
    expect_reject("r8_m06_pr650_targetPR_branch_invalid", m, sh, "pr650_cross_review:targetPR_branch_invalid")

    m, sh = make_synthetic_valid_fixture()
    m["pr652_packet"]["plainLanguageExplanation"]["summary"] = "Owner has already-approved Option A (オーナー・承認済み)."
    expect_reject("r8_m07_hyphen_and_middot_false_go_evasion", m, sh, "pr652_packet:false_go_text_detected")

    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        m, _ = make_synthetic_valid_fixture()
        for k, v in m.items():
            raw = json.dumps(v)
            if k == "pr657_summary":
                (tdp / f"{k}.json").write_bytes(b"\xef\xbb\xbf" + raw.encode("utf-8"))
            else:
                (tdp / f"{k}.json").write_text(raw, encoding="utf-8")
        try:
            load_real_inputs(tdp)
            checks.append({"id": "r8_m08_reject_utf8_bom_on_reload", "passed": False, "detail": "accepted BOM"})
        except ValueError as exc:
            checks.append({"id": "r8_m08_reject_utf8_bom_on_reload", "passed": "utf8_bom_forbidden" in str(exc), "detail": str(exc)})

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.true_blockers_6_final_integration_v2_selftest.v9",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Hardened v9 final integrated re-verification across #631-#657.")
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
        "schema": "pgextwin.true_blockers_6_final_integration_v2_summary.v9",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-final-integration-reverify-v9-hardened",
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
