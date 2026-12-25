#!/usr/bin/env python3
"""
Read-only Final-Closure Validator for the 28 Dependency / Supply Edges (v2 hardened).

Hardened against 7 reproduced adversarial false-acceptance counter-examples from PR #634:
- CE-1: Rejects Python bools (True/False) passed as integer fields (pgMajor, bytes,
  outerBytes, selectedMemberCount, formalBindingCount, companion PR counts).
- CE-2: Normalizes whitespace/case for duplicate-edge detection and enforces canonical
  key == f"{consumer}<-provider:{provider}" (or f"{consumer}<-{provider}" for SDK).
- CE-3: Detects self-loops and case/whitespace-evaded cycles via normalized DAG sort.
- CE-4: Cross-checks pr603_summary.json edge counts, unit dimensions, and
  formalBindingCount against the 28-edge ledger.
- CE-5: Requires all declared companion PR evidence files to exist and flags
  formalBindingCount / dispatches / reviewable-edge contradictions.
- CE-6: Rejects placeholder/failure/HOLD tokens ('TBD', 'FAIL', 'HOLD', 'NO-GO', etc.)
  in actual.* receipt fields so they can never pass as FINAL_CLOSURE_COMPLETE.
- CE-7: Flags SDK actualWholeSdkOriginalPreviouslyVerified==True when
  actual.hostActualWholeSdkReceipt is missing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any

HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

HOLD_CATEGORIES = (
    "owner-decision",
    "data-missing",
    "implementation-missing",
    "live-check",
)

FORBIDDEN_ACTUAL_TOKENS = {
    "tbd", "todo", "n/a", "na", "fail", "failed", "error", "hold",
    "pending", "unknown", "none", "null", "no-go", "nogo", "false", "-",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def is_hex40(val: Any) -> bool:
    return isinstance(val, str) and bool(HEX40_RE.match(val))


def is_hex64(val: Any) -> bool:
    return isinstance(val, str) and bool(HEX64_RE.match(val))


def is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def is_positive_int(val: Any) -> bool:
    return is_strict_int(val) and val >= 1


def is_non_negative_int(val: Any) -> bool:
    return is_strict_int(val) and val >= 0


def non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def is_valid_actual_receipt_str(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s:
        return False
    low = s.lower()
    if low in FORBIDDEN_ACTUAL_TOKENS:
        return False
    if low.startswith("hold_") or low.startswith("fail_") or low.startswith("no-go"):
        return False
    return True


def norm_id(val: Any) -> str:
    return str(val).strip().lower()


def detect_cycles(edges: list[tuple[str, str]]) -> list[str]:
    """Kahn's topological sort over normalized directed edges (provider -> consumer)."""
    nodes: set[str] = set()
    adj: dict[str, list[str]] = defaultdict(list)
    indeg: dict[str, int] = defaultdict(int)
    for src, dst in edges:
        nodes.add(src)
        nodes.add(dst)
        adj[src].append(dst)
        indeg[dst] += 1
        indeg.setdefault(src, 0)

    q = deque(sorted(n for n in nodes if indeg[n] == 0))
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    if visited == len(nodes):
        return []
    return sorted(n for n in nodes if indeg[n] > 0)


def validate_dependency_closure(
    edges_path: Path,
    crosscheck_path: Path,
    pr603_summary_path: Path,
    companion_pr_paths: dict[str, Path],
    expected_edge_count: int = 28,
) -> dict[str, Any]:
    tracked_paths = [edges_path, crosscheck_path, pr603_summary_path] + [
        p for p in companion_pr_paths.values() if p.is_file()
    ]
    pre_hashes = {str(p): sha256_file(p) for p in tracked_paths}

    edges_doc = load_json(edges_path)
    cc_doc = load_json(crosscheck_path)
    s603_doc = load_json(pr603_summary_path)

    rows: list[dict[str, Any]] = edges_doc.get("rows", [])
    cc_map: dict[int, dict[str, Any]] = {
        int(c["n"]): c for c in cc_doc.get("checks", []) if "n" in c and is_strict_int(c["n"])
    }

    global_deficiencies: list[str] = []

    # CE-5: Require every declared companion PR evidence file to exist & validate strict int fields
    companion_summary: dict[str, Any] = {}
    companion_actual_reviewable_total = 0
    companion_formal_binding_total = 0
    companion_dispatches_total = 0
    for label, p in sorted(companion_pr_paths.items()):
        if not p.is_file():
            global_deficiencies.append(f"missing_companion_pr_evidence:{label}")
            continue
        d = load_json(p)
        if "actualFinalReviewableEdges" in d:
            rev_raw = d.get("actualFinalReviewableEdges")
        elif isinstance((d.get("actualHistoricalExecution") or {}).get("positive"), dict) and "actualFinalReviewableEdges" in d["actualHistoricalExecution"]["positive"]:
            rev_raw = d["actualHistoricalExecution"]["positive"].get("actualFinalReviewableEdges")
        elif "actualFinalOutputs" in d:
            rev_raw = d.get("actualFinalOutputs")
        elif "newActualFinalProductionClosure" in d:
            rev_raw = d.get("newActualFinalProductionClosure")
        else:
            rev_raw = (d.get("counts") or {}).get("finalProductionZipClosedSlots", 0)
        if "actualFinalPositiveExecution" in d:
            pos_flag = d.get("actualFinalPositiveExecution")
            if not isinstance(pos_flag, bool):
                global_deficiencies.append(f"companion_pr_non_bool_positive_flag:{label}")
            elif pos_flag is True:
                global_deficiencies.append(f"companion_pr_unexpected_positive_execution:{label}")
        fb_raw = d.get("formalBindingCount")
        if fb_raw is None:
            fb_raw = (d.get("governance") or {}).get("formalBindingSlots", 0)
        disp_raw = d.get("dispatches")
        if disp_raw is None:
            disp_raw = d.get("actualDispatch", 0)

        if not (is_non_negative_int(rev_raw) and is_non_negative_int(fb_raw) and is_non_negative_int(disp_raw)):
            global_deficiencies.append(f"companion_pr_non_int_or_bool_count:{label}")
            rev_val, fb_val, disp_val = 0, 0, 0
        else:
            rev_val, fb_val, disp_val = int(rev_raw), int(fb_raw), int(disp_raw)

        companion_actual_reviewable_total += rev_val
        companion_formal_binding_total += fb_val
        companion_dispatches_total += disp_val
        if disp_val != 0:
            global_deficiencies.append(f"companion_pr_nonzero_dispatches:{label}={disp_val}")
        companion_summary[label] = {
            "file": p.name,
            "sha256": pre_hashes[str(p)],
            "actualClosureOrReviewableCount": rev_val,
            "formalBindingCount": fb_val,
            "dispatches": disp_val,
        }

    if len(rows) != expected_edge_count:
        global_deficiencies.append(f"edge_count_mismatch: expected {expected_edge_count}, got {len(rows)}")

    # CE-2: Normalized duplicate-edge key detection (catches case & whitespace evasion)
    norm_keys = [norm_id(r.get("key", "")) for r in rows]
    dup_keys = sorted(k for k, cnt in Counter(norm_keys).items() if cnt > 1)
    if dup_keys:
        global_deficiencies.append(f"duplicate_edge_keys:{dup_keys}")

    # CE-3: Normalized DAG cycle detection (catches self-loops and case/whitespace-evaded cycles)
    directed_pairs: list[tuple[str, str]] = []
    for r in rows:
        prov = norm_id(r.get("provider", ""))
        cons = norm_id(r.get("consumer", ""))
        if prov and cons:
            directed_pairs.append((prov, cons))

    cycle_nodes = detect_cycles(directed_pairs)
    if cycle_nodes:
        global_deficiencies.append(f"dependency_graph_cycle_detected:{cycle_nodes}")

    edge_results: list[dict[str, Any]] = []
    verdict_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()
    pg_counts: Counter[int] = Counter()
    hold_category_edge_counts: Counter[str] = Counter()
    missing_actual_counts: Counter[str] = Counter()
    linked_checks_total = 0
    linked_checks_passed = 0
    sum_edge_formal_binding = 0

    for idx, row in enumerate(rows, 1):
        raw_key = str(row.get("key", ""))
        key_n = norm_id(raw_key)
        unit = str(row.get("unit", "UNKNOWN"))
        consumer = str(row.get("consumer", ""))
        provider = str(row.get("provider", ""))
        cons_n = norm_id(consumer)
        prov_n = norm_id(provider)
        pg_major = row.get("pgMajor")
        unit_counts[unit] += 1

        deficiencies: list[str] = []
        verified_evidence: list[str] = []
        missing_actual: list[str] = []
        hold_categories: set[str] = set()

        # CE-1: strict int check for pgMajor (rejects bool!)
        if not is_positive_int(pg_major):
            deficiencies.append(f"invalid_pgMajor:{pg_major!r}")
            pg_str = "INVALID"
        else:
            pg_counts[pg_major] += 1
            pg_str = str(pg_major)

        # CE-2: whitespace/case & canonical key == consumer/provider check
        if raw_key != raw_key.strip() or consumer != consumer.strip() or provider != provider.strip():
            deficiencies.append("leading_or_trailing_whitespace_in_identifiers")
        if raw_key != key_n or consumer != cons_n or provider != prov_n:
            deficiencies.append("non_canonical_case_in_identifiers")
        if key_n in dup_keys:
            deficiencies.append("duplicate_edge_key")

        # CE-3: explicit self-loop & cycle check
        if prov_n == cons_n:
            deficiencies.append(f"self_loop_detected:{cons_n}")
        if cons_n in cycle_nodes or prov_n in cycle_nodes:
            deficiencies.append("edge_participates_in_cycle")

        if not consumer.endswith(f"|{pg_str}"):
            deficiencies.append(f"consumer_pg_major_mismatch:{consumer}!={pg_str}")

        if unit == "CENTRAL_PROVIDER_DEPENDENCY_EDGE":
            expected_key = f"{consumer}<-provider:{provider}"
            if raw_key != expected_key:
                deficiencies.append(f"canonical_key_mismatch:{raw_key}!={expected_key}")
            if not provider.endswith(f"|{pg_str}"):
                deficiencies.append(f"provider_pg_major_mismatch:{provider}!={pg_str}")
        elif unit == "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE":
            expected_key = f"{consumer}<-{provider}"
            if raw_key != expected_key:
                deficiencies.append(f"canonical_key_mismatch:{raw_key}!={expected_key}")
            if provider != f"sdk:{pg_str}":
                deficiencies.append(f"sdk_provider_pg_major_mismatch:{provider}!=sdk:{pg_str}")
        else:
            deficiencies.append(f"unknown_edge_unit:{unit}")

        # CE-1: strict positive int on outerBytes, bytes, selectedMemberCount
        pcr = row.get("priorConsumerHistoricalReceipt") or {}
        if (
            pcr.get("slot") == consumer
            and is_hex40(pcr.get("head"))
            and is_hex64(pcr.get("outerSha256"))
            and is_positive_int(pcr.get("outerBytes"))
        ):
            verified_evidence.append("priorConsumerHistoricalReceipt")
        else:
            deficiencies.append("invalid_priorConsumerHistoricalReceipt")

        if unit == "CENTRAL_PROVIDER_DEPENDENCY_EDGE":
            ppo = row.get("priorProviderActualOriginal") or {}
            if (
                is_hex40(ppo.get("head"))
                and is_hex64(ppo.get("outerSha256"))
                and is_hex64(ppo.get("innerSha256"))
                and is_hex64(ppo.get("installRosterSha256"))
            ):
                verified_evidence.append("priorProviderActualOriginal")
            else:
                deficiencies.append("invalid_priorProviderActualOriginal")
        elif unit == "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE":
            sdk = row.get("sdkExpected") or {}
            if (
                non_empty_str(sdk.get("filename"))
                and is_positive_int(sdk.get("bytes"))
                and is_hex64(sdk.get("sha256"))
                and is_hex64(sdk.get("memberRosterSha256"))
                and is_positive_int(sdk.get("selectedMemberCount"))
            ):
                verified_evidence.append("sdkExpected")
            else:
                deficiencies.append("invalid_sdkExpected")

        checks_ids = row.get("checks") or []
        if not checks_ids:
            deficiencies.append("missing_linked_crosscheck_ids")
        else:
            edge_cc_passed = 0
            for cid in checks_ids:
                linked_checks_total += 1
                if not is_strict_int(cid):
                    deficiencies.append(f"non_int_crosscheck_id:{cid!r}")
                    continue
                crec = cc_map.get(cid)
                if crec is not None and crec.get("pass") is True and crec.get("scope") == consumer:
                    edge_cc_passed += 1
                    linked_checks_passed += 1
                else:
                    deficiencies.append(f"failed_or_missing_crosscheck:{cid}")
            if edge_cc_passed == len(checks_ids):
                verified_evidence.append(f"pr603_crosscheck:{edge_cc_passed}/{len(checks_ids)}_PASS")

        # CE-6 & CE-1: strict actual-field validation
        actual = row.get("actual") or {}
        actual_state = actual.get("state")

        def req_actual(field: str, validator_fn, category: str, err_code: str) -> None:
            val = actual.get(field)
            if val is None:
                missing_actual.append(f"actual.{field}")
                missing_actual_counts[f"actual.{field}"] += 1
                hold_categories.add(category)
            elif not validator_fn(val):
                deficiencies.append(f"invalid_actual_field:{err_code}")
                missing_actual.append(f"actual.{field}:INVALID")
                missing_actual_counts[f"actual.{field}"] += 1
                hold_categories.add(category)

        if unit == "CENTRAL_PROVIDER_DEPENDENCY_EDGE":
            req_actual("providerFinalInnerSha256", is_hex64, "data-missing", "providerFinalInnerSha256_not_hex64")
            req_actual("consumerFinalInnerSha256", is_hex64, "data-missing", "consumerFinalInnerSha256_not_hex64")
            req_actual("providerFinalInstallMap", is_valid_actual_receipt_str, "data-missing", "providerFinalInstallMap_invalid")
            req_actual("consumerRuntimeBeforeAfter", is_valid_actual_receipt_str, "live-check", "consumerRuntimeBeforeAfter_invalid")
            req_actual("trueActualProducerAndRuntimeApproval", is_hex64, "owner-decision", "trueActualProducerAndRuntimeApproval_not_hex64")
        elif unit == "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE":
            req_actual("hostActualWholeSdkReceipt", is_valid_actual_receipt_str, "data-missing", "hostActualWholeSdkReceipt_invalid")
            req_actual("consumerActualRuntimeMemberBeforeAfter", is_valid_actual_receipt_str, "live-check", "consumerActualRuntimeMemberBeforeAfter_invalid")
            req_actual("trueActualRuntimeApproval", is_hex64, "owner-decision", "trueActualRuntimeApproval_not_hex64")
            # CE-7: SDK previously verified flag contradicts missing host receipt
            if row.get("actualWholeSdkOriginalPreviouslyVerified") is True and actual.get("hostActualWholeSdkReceipt") is None:
                deficiencies.append("sdk_previously_verified_without_host_receipt")

        # CE-1: Reject bool for formalBindingCount BEFORE checking == 0
        fb_cnt = actual.get("formalBindingCount")
        if isinstance(fb_cnt, bool):
            deficiencies.append(f"invalid_actual_field:formalBindingCount_bool_rejected:{fb_cnt!r}")
            missing_actual.append("actual.formalBindingCount:INVALID_BOOL")
            missing_actual_counts["actual.formalBindingCount==0"] += 1
            hold_categories.add("owner-decision")
        elif fb_cnt is None or fb_cnt == 0:
            missing_actual.append("actual.formalBindingCount==0")
            missing_actual_counts["actual.formalBindingCount==0"] += 1
            hold_categories.add("owner-decision")
        elif not is_positive_int(fb_cnt):
            deficiencies.append(f"invalid_actual_field:formalBindingCount_invalid:{fb_cnt!r}")
            missing_actual.append("actual.formalBindingCount:INVALID")
            missing_actual_counts["actual.formalBindingCount==0"] += 1
            hold_categories.add("owner-decision")
        else:
            sum_edge_formal_binding += fb_cnt

        if companion_pr_paths and companion_actual_reviewable_total == 0:
            hold_categories.add("implementation-missing")

        is_hold_state = isinstance(actual_state, str) and actual_state.startswith("HOLD_")
        if not is_hold_state and missing_actual:
            deficiencies.append(f"ACTUAL_STATE_CONTRADICTION:state={actual_state}_with_missing_actual")
        if is_hold_state and not missing_actual:
            deficiencies.append(f"ACTUAL_HOLD_STATE_CONTRADICTION:state={actual_state}_with_no_missing_actual")

        if deficiencies:
            verdict = "STATIC_OR_GRAPH_DEFICIENT"
        elif missing_actual or is_hold_state or actual_state != "ACTUAL_COMPLETE":
            verdict = "STATIC_CLOSURE_VALID_ACTUAL_HOLD"
        else:
            verdict = "FINAL_CLOSURE_COMPLETE"

        verdict_counts[verdict] += 1
        if verdict != "FINAL_CLOSURE_COMPLETE":
            for hc in hold_categories:
                hold_category_edge_counts[hc] += 1

        edge_results.append(
            {
                "index": idx,
                "key": raw_key,
                "unit": unit,
                "pgMajor": pg_major,
                "provider": provider,
                "consumer": consumer,
                "supplyStatus": "SUPPLIED_AND_CLOSED" if verdict == "FINAL_CLOSURE_COMPLETE" else "UNSUPPLIED_HOLD",
                "verdict": verdict,
                "deficiencies": deficiencies,
                "verifiedEvidence": verified_evidence,
                "missingActualFields": missing_actual,
                "holdCategories": sorted(hold_categories),
                "actualState": actual_state,
                "formalBindingCount": fb_cnt,
            }
        )

    # CE-4: Cross-check pr603_summary.json counts & formalBindingCount against the 28-edge ledger
    s_units = s603_doc.get("units") or {}
    if "dependencyEdges" in s_units:
        if not is_strict_int(s_units["dependencyEdges"]) or s_units["dependencyEdges"] != len(rows):
            global_deficiencies.append(f"summary_dependencyEdges_mismatch:{s_units['dependencyEdges']!r}!={len(rows)}")
    s_dims = s603_doc.get("dimensions") or {}
    if "centralProviderEdges20" in s_dims:
        if not is_strict_int(s_dims["centralProviderEdges20"]) or s_dims["centralProviderEdges20"] != unit_counts["CENTRAL_PROVIDER_DEPENDENCY_EDGE"]:
            global_deficiencies.append(f"summary_centralProviderEdges_mismatch:{s_dims['centralProviderEdges20']!r}!={unit_counts['CENTRAL_PROVIDER_DEPENDENCY_EDGE']}")
    if "selectedSdkEdges8" in s_dims:
        if not is_strict_int(s_dims["selectedSdkEdges8"]) or s_dims["selectedSdkEdges8"] != unit_counts["SELECTED_SDK_MEMBER_DEPENDENCY_EDGE"]:
            global_deficiencies.append(f"summary_selectedSdkEdges_mismatch:{s_dims['selectedSdkEdges8']!r}!={unit_counts['SELECTED_SDK_MEMBER_DEPENDENCY_EDGE']}")
    s_fb = s603_doc.get("formalBindingCount")
    if not is_non_negative_int(s_fb) or s_fb != sum_edge_formal_binding:
        global_deficiencies.append(f"summary_formalBindingCount_mismatch:{s_fb!r}!={sum_edge_formal_binding}")

    # CE-5: Cross-check companion PR totals against edge closure totals
    if companion_formal_binding_total != sum_edge_formal_binding:
        global_deficiencies.append(f"companion_pr_formalBindingCount_mismatch:{companion_formal_binding_total}!={sum_edge_formal_binding}")
    if companion_actual_reviewable_total > 0 and verdict_counts["FINAL_CLOSURE_COMPLETE"] == 0:
        global_deficiencies.append(f"companion_pr_reviewable_edges_contradiction:{companion_actual_reviewable_total}>0_while_closed==0")

    post_hashes = {str(p): sha256_file(p) for p in tracked_paths}
    immutability_verified = pre_hashes == post_hashes

    if global_deficiencies or verdict_counts["STATIC_OR_GRAPH_DEFICIENT"] > 0:
        overall_verdict = "FAIL_STATIC_OR_GRAPH_DEFICIENCY"
    elif verdict_counts["FINAL_CLOSURE_COMPLETE"] == expected_edge_count:
        overall_verdict = "PASS_ALL_28_FINAL_CLOSED"
    else:
        overall_verdict = "NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD"

    summary = {
        "schema": "pgextwin.dependency_supply_28_final_closure_summary.v2",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-no-external-lookup",
        "overallVerdict": overall_verdict,
        "inputImmutabilityVerified": immutability_verified,
        "trackedInputFilesCount": len(pre_hashes),
        "inputFileSha256": {Path(k).name: v for k, v in pre_hashes.items()},
        "governanceBaseline": {
            "diagnostic": f"{s603_doc.get('diagnostic', 296)}/296",
            "repairPending": s603_doc.get("repairPending", 0),
            "formalBinding": f"{s603_doc.get('formalBindingCount', 0)}/296",
            "companionFormalBindingTotal": companion_formal_binding_total,
            "companionDispatchesTotal": companion_dispatches_total,
            "companionActualClosureOrReviewableTotal": companion_actual_reviewable_total,
        },
        "graphClosure": {
            "dagAcyclic": len(cycle_nodes) == 0,
            "cycleNodes": cycle_nodes,
            "duplicateEdgeKeys": dup_keys,
            "linkedCrosscheckTotal": linked_checks_total,
            "linkedCrosscheckPassed": linked_checks_passed,
        },
        "globalDeficiencies": global_deficiencies,
        "counts": {
            "targetEdges": expected_edge_count,
            "evaluatedEdges": len(rows),
            "finalClosureComplete": verdict_counts["FINAL_CLOSURE_COMPLETE"],
            "staticClosureValidActualHold": verdict_counts["STATIC_CLOSURE_VALID_ACTUAL_HOLD"],
            "staticOrGraphDeficient": verdict_counts["STATIC_OR_GRAPH_DEFICIENT"],
            "byUnit": dict(sorted(unit_counts.items())),
            "byPgMajor": {str(k): v for k, v in sorted(pg_counts.items())},
            "holdEdgesByCategory": {c: hold_category_edge_counts.get(c, 0) for c in HOLD_CATEGORIES},
            "missingActualFields": dict(sorted(missing_actual_counts.items())),
        },
        "companionPREvidence": companion_summary,
    }

    return {
        "summary": summary,
        "edges": {
            "schema": "pgextwin.dependency_supply_28_edge_verdicts.v2",
            "generatedAtUtc": summary["generatedAtUtc"],
            "totalEdges": len(edge_results),
            "edges": edge_results,
        },
    }


def run_self_test() -> dict[str, Any]:
    """Run synthetic self-tests covering normal cases and all 7 adversarial false-acceptance counter-examples (CE-1..CE-7)."""
    checks: list[dict[str, Any]] = []
    h40 = "a" * 40
    h64 = "b" * 64

    with tempfile.TemporaryDirectory(prefix="dep28_selftest_v2_") as tmp:
        root = Path(tmp)

        def make_p(key: str, prov: str, cons: str, pg: Any, cid: int, *, complete: bool = False) -> dict[str, Any]:
            return {
                "unit": "CENTRAL_PROVIDER_DEPENDENCY_EDGE",
                "key": key,
                "consumer": cons,
                "provider": prov,
                "pgMajor": pg,
                "priorProviderActualOriginal": {"head": h40, "outerSha256": h64, "innerSha256": h64, "installRosterSha256": h64},
                "priorConsumerHistoricalReceipt": {"slot": cons, "head": h40, "outerBytes": 1000, "outerSha256": h64},
                "checks": [cid],
                "actual": {
                    "providerFinalInnerSha256": h64 if complete else None,
                    "consumerFinalInnerSha256": h64 if complete else None,
                    "providerFinalInstallMap": "verified-map-v1" if complete else None,
                    "consumerRuntimeBeforeAfter": "verified-runtime-v1" if complete else None,
                    "trueActualProducerAndRuntimeApproval": h64 if complete else None,
                    "state": "ACTUAL_COMPLETE" if complete else "HOLD_ACTUAL_SAME_MAJOR_PROVIDER_AND_RUNTIME_JOIN",
                    "formalBindingCount": 1 if complete else 0,
                },
            }

        def make_s(key: str, cons: str, pg: int, cid: int) -> dict[str, Any]:
            return {
                "unit": "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE",
                "key": key,
                "consumer": cons,
                "provider": f"sdk:{pg}",
                "pgMajor": pg,
                "sdkExpected": {"filename": f"pg{pg}.zip", "bytes": 1000, "sha256": h64, "memberRosterSha256": h64, "selectedMemberCount": 14},
                "priorConsumerHistoricalReceipt": {"slot": cons, "head": h40, "outerBytes": 1000, "outerSha256": h64},
                "actualWholeSdkOriginalPreviouslyVerified": False,
                "checks": [cid],
                "actual": {
                    "hostActualWholeSdkReceipt": None,
                    "consumerActualRuntimeMemberBeforeAfter": None,
                    "trueActualRuntimeApproval": None,
                    "state": "HOLD_ACTUAL_WHOLE_SDK_AND_RUNTIME_JOIN",
                    "formalBindingCount": 0,
                },
            }

        # Normal suite
        pa = root / "ok.json"
        cc = root / "cc_ok.json"
        s603 = root / "s603_ok.json"
        pa.write_text(json.dumps({"rows": [
            make_p("c|15<-provider:p|15", "p|15", "c|15", 15, 1, complete=False),
            make_s("c|15<-sdk:15", "c|15", 15, 2),
            make_p("d|16<-provider:p|16", "p|16", "d|16", 16, 3, complete=True),
        ]}), encoding="utf-8")
        cc.write_text(json.dumps({"checks": [
            {"n": 1, "scope": "c|15", "pass": True},
            {"n": 2, "scope": "c|15", "pass": True},
            {"n": 3, "scope": "d|16", "pass": True},
        ]}), encoding="utf-8")
        s603.write_text(json.dumps({"units": {"dependencyEdges": 3}, "diagnostic": 296, "repairPending": 0, "formalBindingCount": 1}), encoding="utf-8")
        res_ok = validate_dependency_closure(pa, cc, s603, {}, expected_edge_count=3)

        # Adversarial suite covering CE-1..CE-7
        e1 = make_p("c|15<-provider:p|15", "p|15", "c|15", 15, 1)
        e1["priorConsumerHistoricalReceipt"]["outerBytes"] = True
        e1["actual"]["formalBindingCount"] = False
        e2 = make_p("p|15<-provider:c|15", "p|15", "c|15", 15, 2)  # swapped key
        e3 = make_p("c|15<-provider:p|15 ", "p|15", "c|15", 15, 1)  # trailing whitespace dup
        e4 = make_p("x|15<-provider:X|15", "X|15", "x|15", 15, 3)  # case-evaded self-loop
        e5 = make_p("z|15<-provider:p|15", "p|15", "z|15", 15, 4, complete=True)
        e5["actual"]["providerFinalInstallMap"] = "TBD"
        e5["actual"]["consumerRuntimeBeforeAfter"] = "FAIL"
        e6 = make_s("c|15<-sdk:15", "c|15", 15, 5)
        e6["actualWholeSdkOriginalPreviouslyVerified"] = True

        pb = root / "bad.json"
        ccb = root / "cc_bad.json"
        s603_bad = root / "s603_bad.json"
        pb.write_text(json.dumps({"rows": [e1, e2, e3, e4, e5, e6]}), encoding="utf-8")
        ccb.write_text(json.dumps({"checks": [
            {"n": 1, "scope": "c|15", "pass": True},
            {"n": 2, "scope": "c|15", "pass": True},
            {"n": 3, "scope": "x|15", "pass": True},
            {"n": 4, "scope": "z|15", "pass": True},
            {"n": 5, "scope": "c|15", "pass": True},
        ]}), encoding="utf-8")
        s603_bad.write_text(json.dumps({"units": {"dependencyEdges": 99}, "diagnostic": 296, "repairPending": 0, "formalBindingCount": 5}), encoding="utf-8")
        res_bad = validate_dependency_closure(pb, ccb, s603_bad, {"missing_pr": root / "nope.json"}, expected_edge_count=6)
        be = res_bad["edges"]["edges"]
        gd = res_bad["summary"]["globalDeficiencies"]

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case("normal_suite_passes", res_ok["summary"]["counts"]["staticClosureValidActualHold"] == 2 and res_ok["summary"]["counts"]["finalClosureComplete"] == 1 and res_ok["summary"]["counts"]["staticOrGraphDeficient"] == 0, str(res_ok["summary"]["counts"]))
        assert_case("ce1_rejects_bool_as_int", "invalid_priorConsumerHistoricalReceipt" in be[0]["deficiencies"] and any("formalBindingCount_bool_rejected" in d for d in be[0]["deficiencies"]), str(be[0]["deficiencies"]))
        assert_case("ce2_rejects_key_swap_and_whitespace_dup", any("canonical_key_mismatch" in d for d in be[1]["deficiencies"]) and "duplicate_edge_key" in be[2]["deficiencies"] and "leading_or_trailing_whitespace_in_identifiers" in be[2]["deficiencies"], f"e2={be[1]['deficiencies']}, e3={be[2]['deficiencies']}")
        assert_case("ce3_rejects_case_evaded_self_loop", any("self_loop_detected" in d for d in be[3]["deficiencies"]) and res_bad["summary"]["graphClosure"]["dagAcyclic"] is False, str(be[3]["deficiencies"]))
        assert_case("ce4_rejects_summary_count_and_fb_tamper", any("summary_dependencyEdges_mismatch" in d for d in gd) and any("summary_formalBindingCount_mismatch" in d for d in gd), str(gd))
        assert_case("ce5_rejects_missing_companion_pr", any("missing_companion_pr_evidence:missing_pr" in d for d in gd), str(gd))
        assert_case("ce6_rejects_TBD_and_FAIL_actuals", be[4]["verdict"] == "STATIC_OR_GRAPH_DEFICIENT" and any("providerFinalInstallMap_invalid" in d for d in be[4]["deficiencies"]) and any("consumerRuntimeBeforeAfter_invalid" in d for d in be[4]["deficiencies"]), str(be[4]["deficiencies"]))
        assert_case("ce7_rejects_sdk_verified_without_receipt", "sdk_previously_verified_without_host_receipt" in be[5]["deficiencies"], str(be[5]["deficiencies"]))
        assert_case("read_only_immutability", res_ok["summary"]["inputImmutabilityVerified"] is True and res_bad["summary"]["inputImmutabilityVerified"] is True, "immutability=True")

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.dependency_supply_28_selftest.v2",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate final closure of the 28 dependency/supply edges (v2 hardened).")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--inputs-dir", type=Path)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()

    if args.self_test:
        st = run_self_test()
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "self-test.json").write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["passed"] else 1

    if not args.inputs_dir:
        parser.error("--inputs-dir is required unless --self-test is set.")

    d = args.inputs_dir
    companion = {
        "pr617": d / "pr617_summary.json",
        "pr618": d / "pr618_offline-results.json",
        "pr620": d / "pr620_offline-results.json",
        "pr626": d / "pr626_cross-offline-results.json",
        "pr628": d / "pr628_correction-offline-results.json",
        "pr629": d / "pr629_connected-offline-results.json",
        "pr632": d / "pr632_runtime-boundary-results.json",
    }
    res = validate_dependency_closure(
        d / "pr603_dependency-edges-28.json",
        d / "pr603_crosscheck-237.json",
        d / "pr603_summary.json",
        companion,
    )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(json.dumps(res["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out_dir / "edges-28-verdicts.json").write_text(json.dumps(res["edges"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(res["summary"]["counts"], ensure_ascii=False, indent=2))
    print("overallVerdict:", res["summary"]["overallVerdict"])
    print("inputImmutabilityVerified:", res["summary"]["inputImmutabilityVerified"])
    return 0 if res["summary"]["overallVerdict"] != "FAIL_STATIC_OR_GRAPH_DEFICIENCY" else 1


if __name__ == "__main__":
    sys.exit(main())
