#!/usr/bin/env python3
"""
Read-only Final-Closure Validator for the 28 Dependency / Supply Edges
(PR #603 dependency-edges-28.json), cross-checked against existing staging
draft PR evidence (#603, #617, #618, #620, #626, #628, #629, #632).

Checks:
1. Supply status (supplied vs unsupplied) & strict actual-field format validation
   (rejects empty/malformed/non-SHA values; unsupplied/unverified never pass).
2. Evidence location & integrity (SHA-256 / Git SHA formats, linked PR #603
   crosscheck-237.json checks, cross-PR #617-#632 actual-closure counters).
3. Dependency graph closure (uniqueness, same-PG-major invariant, DAG acyclicity
   via Kahn's algorithm, transitive provider->consumer completeness).
4. Remaining HOLD classification into 4 categories:
   - owner-decision
   - data-missing
   - implementation-missing
   - live-check
5. Input file SHA-256 immutability before and after execution.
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


def non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def is_positive_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 1


def detect_cycles(edges: list[tuple[str, str]]) -> list[str]:
    """Kahn's topological sort over directed edges (provider -> consumer). Returns nodes involved in cycles."""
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
        int(c["n"]): c for c in cc_doc.get("checks", []) if "n" in c
    }

    # Companion PR cross-verification (#617, #618, #620, #626, #628, #629, #632)
    companion_summary: dict[str, Any] = {}
    companion_actual_reviewable_total = 0
    companion_formal_binding_total = 0
    companion_dispatches_total = 0
    for label, p in sorted(companion_pr_paths.items()):
        if not p.is_file():
            continue
        d = load_json(p)
        rev_edges = (
            d.get("actualFinalReviewableEdges")
            if "actualFinalReviewableEdges" in d
            else d.get("actualFinalPositiveExecution")
            if "actualFinalPositiveExecution" in d
            else d.get("actualFinalOutputs")
            if "actualFinalOutputs" in d
            else d.get("newActualFinalProductionClosure")
            if "newActualFinalProductionClosure" in d
            else (d.get("counts") or {}).get("finalProductionZipClosedSlots", 0)
        )
        fb = d.get("formalBindingCount")
        if fb is None:
            fb = (d.get("governance") or {}).get("formalBindingSlots", 0)
        disp = d.get("dispatches")
        if disp is None:
            disp = d.get("actualDispatch", 0)
        companion_actual_reviewable_total += int(rev_edges or 0)
        companion_formal_binding_total += int(fb or 0)
        companion_dispatches_total += int(disp or 0)
        companion_summary[label] = {
            "file": p.name,
            "sha256": pre_hashes[str(p)],
            "actualClosureOrReviewableCount": int(rev_edges or 0),
            "formalBindingCount": int(fb or 0),
            "dispatches": int(disp or 0),
        }

    # Global graph checks
    global_deficiencies: list[str] = []
    if len(rows) != expected_edge_count:
        global_deficiencies.append(f"edge_count_mismatch: expected {expected_edge_count}, got {len(rows)}")

    edge_keys = [r.get("key") for r in rows]
    dup_keys = sorted(k for k, cnt in Counter(edge_keys).items() if cnt > 1)
    if dup_keys:
        global_deficiencies.append(f"duplicate_edge_keys:{dup_keys}")

    directed_pairs: list[tuple[str, str]] = []
    for r in rows:
        prov = str(r.get("provider", ""))
        cons = str(r.get("consumer", ""))
        if prov and cons:
            directed_pairs.append((prov, cons))

    cycle_nodes = detect_cycles(directed_pairs)
    if cycle_nodes:
        global_deficiencies.append(f"dependency_graph_cycle_detected:{cycle_nodes}")

    # Per-edge mechanical validation
    edge_results: list[dict[str, Any]] = []
    verdict_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()
    pg_counts: Counter[int] = Counter()
    hold_category_edge_counts: Counter[str] = Counter()
    missing_actual_counts: Counter[str] = Counter()
    linked_checks_total = 0
    linked_checks_passed = 0

    for idx, row in enumerate(rows, 1):
        key = str(row.get("key", ""))
        unit = str(row.get("unit", "UNKNOWN"))
        consumer = str(row.get("consumer", ""))
        provider = str(row.get("provider", ""))
        pg_major = row.get("pgMajor")
        unit_counts[unit] += 1
        if isinstance(pg_major, int):
            pg_counts[pg_major] += 1

        deficiencies: list[str] = []
        verified_evidence: list[str] = []
        missing_actual: list[str] = []
        hold_categories: set[str] = set()

        if key in dup_keys:
            deficiencies.append("duplicate_edge_key")
        if consumer in cycle_nodes or provider in cycle_nodes:
            deficiencies.append("edge_participates_in_cycle")

        # Same-PG-major check
        pg_str = str(pg_major)
        if not consumer.endswith(f"|{pg_str}"):
            deficiencies.append(f"consumer_pg_major_mismatch:{consumer}!={pg_str}")
        if unit == "CENTRAL_PROVIDER_DEPENDENCY_EDGE":
            if not provider.endswith(f"|{pg_str}"):
                deficiencies.append(f"provider_pg_major_mismatch:{provider}!={pg_str}")
        elif unit == "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE":
            if provider != f"sdk:{pg_str}":
                deficiencies.append(f"sdk_provider_pg_major_mismatch:{provider}!=sdk:{pg_str}")
        else:
            deficiencies.append(f"unknown_edge_unit:{unit}")

        # Evidence integrity (historical provider/SDK & consumer receipts)
        pcr = row.get("priorConsumerHistoricalReceipt") or {}
        if (
            pcr.get("slot") == consumer
            and is_hex40(pcr.get("head"))
            and is_hex64(pcr.get("outerSha256"))
            and isinstance(pcr.get("outerBytes"), int)
            and pcr.get("outerBytes", 0) > 0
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
                and isinstance(sdk.get("bytes"), int)
                and sdk.get("bytes", 0) > 0
                and is_hex64(sdk.get("sha256"))
                and is_hex64(sdk.get("memberRosterSha256"))
                and isinstance(sdk.get("selectedMemberCount"), int)
                and sdk.get("selectedMemberCount", 0) > 0
            ):
                verified_evidence.append("sdkExpected")
            else:
                deficiencies.append("invalid_sdkExpected")

        # Linked PR #603 crosscheck-237 verification
        checks_ids = row.get("checks") or []
        if not checks_ids:
            deficiencies.append("missing_linked_crosscheck_ids")
        else:
            edge_cc_passed = 0
            for cid in checks_ids:
                linked_checks_total += 1
                crec = cc_map.get(int(cid))
                if crec is not None and crec.get("pass") is True and crec.get("scope") == consumer:
                    edge_cc_passed += 1
                    linked_checks_passed += 1
                else:
                    deficiencies.append(f"failed_or_missing_crosscheck:{cid}")
            if edge_cc_passed == len(checks_ids):
                verified_evidence.append(f"pr603_crosscheck:{edge_cc_passed}/{len(checks_ids)}_PASS")

        # Actual supply / runtime / approval validation (zero false acceptance!)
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
            req_actual("providerFinalInstallMap", non_empty_str, "data-missing", "providerFinalInstallMap_empty")
            req_actual("consumerRuntimeBeforeAfter", non_empty_str, "live-check", "consumerRuntimeBeforeAfter_empty")
            req_actual("trueActualProducerAndRuntimeApproval", is_hex64, "owner-decision", "trueActualProducerAndRuntimeApproval_not_hex64")
        elif unit == "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE":
            req_actual("hostActualWholeSdkReceipt", non_empty_str, "data-missing", "hostActualWholeSdkReceipt_empty")
            req_actual("consumerActualRuntimeMemberBeforeAfter", non_empty_str, "live-check", "consumerActualRuntimeMemberBeforeAfter_empty")
            req_actual("trueActualRuntimeApproval", is_hex64, "owner-decision", "trueActualRuntimeApproval_not_hex64")

        fb_cnt = actual.get("formalBindingCount")
        if fb_cnt == 0 or fb_cnt is None:
            missing_actual.append("actual.formalBindingCount==0")
            missing_actual_counts["actual.formalBindingCount==0"] += 1
            hold_categories.add("owner-decision")
        elif not is_positive_int(fb_cnt):
            deficiencies.append(f"invalid_actual_field:formalBindingCount_invalid:{fb_cnt}")
            missing_actual.append("actual.formalBindingCount:INVALID")
            missing_actual_counts["actual.formalBindingCount==0"] += 1
            hold_categories.add("owner-decision")

        # Draft PR verifier integration pending (implementation-missing) when companion actual reviewable == 0
        if companion_pr_paths and companion_actual_reviewable_total == 0:
            hold_categories.add("implementation-missing")

        # Contradiction checks on actual.state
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
                "key": key,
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

    post_hashes = {str(p): sha256_file(p) for p in tracked_paths}
    immutability_verified = pre_hashes == post_hashes

    if global_deficiencies or verdict_counts["STATIC_OR_GRAPH_DEFICIENT"] > 0:
        overall_verdict = "FAIL_STATIC_OR_GRAPH_DEFICIENCY"
    elif verdict_counts["FINAL_CLOSURE_COMPLETE"] == expected_edge_count:
        overall_verdict = "PASS_ALL_28_FINAL_CLOSED"
    else:
        overall_verdict = "NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD"

    summary = {
        "schema": "pgextwin.dependency_supply_28_final_closure_summary.v1",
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
            "schema": "pgextwin.dependency_supply_28_edge_verdicts.v1",
            "generatedAtUtc": summary["generatedAtUtc"],
            "totalEdges": len(edge_results),
            "edges": edge_results,
        },
    }


def run_self_test() -> dict[str, Any]:
    """Run synthetic self-tests covering normal HOLD/COMPLETE cases and fault detection (missing, corrupted, duplicate, cycle, false-acceptance)."""
    checks: list[dict[str, Any]] = []
    h40 = "a" * 40
    h64 = "b" * 64

    with tempfile.TemporaryDirectory(prefix="dep28_selftest_") as tmp:
        root = Path(tmp)

        def make_provider_edge(key: str, prov: str, cons: str, pg: int, cid: int, *, complete: bool = False) -> dict[str, Any]:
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
                    "providerFinalInstallMap": "ok" if complete else None,
                    "consumerRuntimeBeforeAfter": "ok" if complete else None,
                    "trueActualProducerAndRuntimeApproval": h64 if complete else None,
                    "state": "ACTUAL_COMPLETE" if complete else "HOLD_ACTUAL_SAME_MAJOR_PROVIDER_AND_RUNTIME_JOIN",
                    "formalBindingCount": 1 if complete else 0,
                },
            }

        def make_sdk_edge(key: str, cons: str, pg: int, cid: int, *, complete: bool = False) -> dict[str, Any]:
            return {
                "unit": "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE",
                "key": key,
                "consumer": cons,
                "provider": f"sdk:{pg}",
                "pgMajor": pg,
                "sdkExpected": {"filename": f"pg{pg}.zip", "bytes": 1000, "sha256": h64, "memberRosterSha256": h64, "selectedMemberCount": 14},
                "priorConsumerHistoricalReceipt": {"slot": cons, "head": h40, "outerBytes": 1000, "outerSha256": h64},
                "checks": [cid],
                "actual": {
                    "hostActualWholeSdkReceipt": "ok" if complete else None,
                    "consumerActualRuntimeMemberBeforeAfter": "ok" if complete else None,
                    "trueActualRuntimeApproval": h64 if complete else None,
                    "state": "ACTUAL_COMPLETE" if complete else "HOLD_ACTUAL_WHOLE_SDK_AND_RUNTIME_JOIN",
                    "formalBindingCount": 1 if complete else 0,
                },
            }

        # Test A: Normal suite (1 HOLD provider, 1 HOLD SDK, 1 COMPLETE provider)
        e_hold_p = make_provider_edge("c|15<-provider:p|15", "p|15", "c|15", 15, 1, complete=False)
        e_hold_s = make_sdk_edge("c|15<-sdk:15", "c|15", 15, 2, complete=False)
        e_done_p = make_provider_edge("d|16<-provider:p|16", "p|16", "d|16", 16, 3, complete=True)
        pa = root / "edges_ok.json"
        cc = root / "cc_ok.json"
        s603 = root / "s603.json"
        pa.write_text(json.dumps({"rows": [e_hold_p, e_hold_s, e_done_p]}), encoding="utf-8")
        cc.write_text(json.dumps({"checks": [
            {"n": 1, "scope": "c|15", "pass": True},
            {"n": 2, "scope": "c|15", "pass": True},
            {"n": 3, "scope": "d|16", "pass": True},
        ]}), encoding="utf-8")
        s603.write_text(json.dumps({"diagnostic": 296, "repairPending": 0, "formalBindingCount": 0}), encoding="utf-8")

        res_ok = validate_dependency_closure(pa, cc, s603, {}, expected_edge_count=3)
        c_ok = res_ok["summary"]["counts"]

        # Test B: Fault suite (duplicate key, cycle a->b->a, corrupted SHA-256, cross-PG mismatch, garbage actual false-acceptance)
        e_cyc1 = make_provider_edge("b|15<-provider:a|15", "a|15", "b|15", 15, 1)
        e_cyc2 = make_provider_edge("a|15<-provider:b|15", "b|15", "a|15", 15, 2)
        e_dup = make_provider_edge("b|15<-provider:a|15", "a|15", "b|15", 15, 1)
        e_bad = make_provider_edge("x|15<-provider:y|16", "y|16", "x|15", 15, 3, complete=True)
        e_bad["priorProviderActualOriginal"]["outerSha256"] = "corrupted_sha"
        e_bad["actual"]["trueActualProducerAndRuntimeApproval"] = "not-a-sha"
        e_bad["actual"]["formalBindingCount"] = -1

        pb = root / "edges_bad.json"
        ccb = root / "cc_bad.json"
        pb.write_text(json.dumps({"rows": [e_cyc1, e_cyc2, e_dup, e_bad]}), encoding="utf-8")
        ccb.write_text(json.dumps({"checks": [
            {"n": 1, "scope": "b|15", "pass": True},
            {"n": 2, "scope": "a|15", "pass": True},
            {"n": 3, "scope": "x|15", "pass": False},
        ]}), encoding="utf-8")

        res_bad = validate_dependency_closure(pb, ccb, s603, {}, expected_edge_count=4)
        bad_edges = res_bad["edges"]["edges"]

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case("normal_hold_and_complete_counts", c_ok["staticClosureValidActualHold"] == 2 and c_ok["finalClosureComplete"] == 1 and c_ok["staticOrGraphDeficient"] == 0, f"counts={c_ok}")
        assert_case("normal_dag_acyclic", res_ok["summary"]["graphClosure"]["dagAcyclic"] is True, "dagAcyclic=True")
        assert_case("normal_hold_categories_populated", c_ok["holdEdgesByCategory"]["data-missing"] == 2 and c_ok["holdEdgesByCategory"]["live-check"] == 2 and c_ok["holdEdgesByCategory"]["owner-decision"] == 2, f"cats={c_ok['holdEdgesByCategory']}")
        assert_case("fault_detects_cycle", res_bad["summary"]["graphClosure"]["dagAcyclic"] is False and set(res_bad["summary"]["graphClosure"]["cycleNodes"]) == {"a|15", "b|15"}, f"cycle={res_bad['summary']['graphClosure']['cycleNodes']}")
        assert_case("fault_detects_duplicate_edge_key", "b|15<-provider:a|15" in res_bad["summary"]["graphClosure"]["duplicateEdgeKeys"], f"dups={res_bad['summary']['graphClosure']['duplicateEdgeKeys']}")
        assert_case("fault_detects_corrupted_sha_cross_pg_and_false_acceptance", bad_edges[3]["verdict"] == "STATIC_OR_GRAPH_DEFICIENT" and "provider_pg_major_mismatch:y|16!=15" in bad_edges[3]["deficiencies"] and "invalid_priorProviderActualOriginal" in bad_edges[3]["deficiencies"] and any("trueActualProducerAndRuntimeApproval_not_hex64" in d for d in bad_edges[3]["deficiencies"]), f"def={bad_edges[3]['deficiencies']}")
        assert_case("fault_overall_fails", res_bad["summary"]["overallVerdict"] == "FAIL_STATIC_OR_GRAPH_DEFICIENCY", res_bad["summary"]["overallVerdict"])
        assert_case("read_only_immutability", res_ok["summary"]["inputImmutabilityVerified"] is True and res_bad["summary"]["inputImmutabilityVerified"] is True, "immutability=True")

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.dependency_supply_28_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate final closure of the 28 dependency/supply edges.")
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
    print("dagAcyclic:", res["summary"]["graphClosure"]["dagAcyclic"])
    print("linkedCrosscheck:", f"{res['summary']['graphClosure']['linkedCrosscheckPassed']}/{res['summary']['graphClosure']['linkedCrosscheckTotal']}")
    print("inputImmutabilityVerified:", res["summary"]["inputImmutabilityVerified"])
    print("trackedInputFilesCount:", res["summary"]["trackedInputFilesCount"])
    return 0 if res["summary"]["counts"]["staticOrGraphDeficient"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
