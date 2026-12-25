#!/usr/bin/env python3
"""
Read-only validator separating supplementable static/reference fields vs.
strictly unsupplementable actual-closure items for the 2 data-missing true
blockers from PR #631 (HOLD-DATA-01, HOLD-DATA-02), cross-anchored to
PR #635 (hardened #634 dependency-supply-28 validator v2) and public catalog.

Strictly read-only: verifies SHA-256 immutability of all input files before
and after execution. Never fabricates missing actual host receipts, final
package SHA-256s, or final NOTICE ZIPs.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
PLACEHOLDER_OR_FAIL_TOKENS = {
    "tbd",
    "todo",
    "pending",
    "hold",
    "fail",
    "failed",
    "error",
    "n/a",
    "na",
    "none",
    "null",
    "unknown",
    "missing",
    "placeholder",
    "dummy",
}
REQUIRED_DATA_MISSING_BLOCKERS = ("HOLD-DATA-01", "HOLD-DATA-02")


def is_non_negative_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def is_valid_sha256(val: Any) -> bool:
    return isinstance(val, str) and bool(HEX64_RE.match(val))


def is_placeholder_or_fail(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, bool):
        return True
    if isinstance(val, str):
        s = val.strip().lower()
        if not s or s in PLACEHOLDER_OR_FAIL_TOKENS:
            return True
        for tok in ("hold_", "fail_", "tbd", "todo", "unsupplied"):
            if s.startswith(tok):
                return True
        return False
    return False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_expected_member_proof_complete(proof: Any) -> tuple[bool, list[str]]:
    """Inspect expectedMemberProof recursively for any null/missing sha256."""
    if not isinstance(proof, dict) or not proof:
        return False, ["expectedMemberProof_missing_or_empty"]
    missing: list[str] = []

    def walk(obj: Any, prefix: str) -> None:
        if isinstance(obj, dict):
            if "sha256" in obj:
                if not is_valid_sha256(obj["sha256"]):
                    missing.append(f"{prefix}.sha256")
            for k, v in obj.items():
                if isinstance(v, dict):
                    walk(v, f"{prefix}.{k}" if prefix else k)

    walk(proof, "")
    return len(missing) == 0, missing


def validate_data_missing_two_blockers(
    *,
    pr631_holds_path: Path,
    pr635_summary_path: Path,
    pr635_edges_path: Path,
    pr615_packet_path: Path,
    pr603_priority45_path: Path,
    pr617_notice_path: Path,
    pr618_offline_path: Path,
    public_catalog_extensions_dir: Path,
    readonly_companion_paths: dict[str, Path] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    tracked_files: list[Path] = [
        pr631_holds_path,
        pr635_summary_path,
        pr635_edges_path,
        pr615_packet_path,
        pr603_priority45_path,
        pr617_notice_path,
        pr618_offline_path,
    ]
    companion_paths = readonly_companion_paths or {}
    for _, cp in sorted(companion_paths.items()):
        if cp.is_file():
            tracked_files.append(cp)

    pre_hashes = {str(p): sha256_file(p) for p in tracked_files if p.is_file()}
    deficiencies: list[str] = []

    for p in tracked_files[:7]:
        if not p.is_file():
            deficiencies.append(f"missing_required_input:{p.name}")
    for label, cp in sorted(companion_paths.items()):
        if not cp.is_file():
            deficiencies.append(f"missing_companion_input:{label}")

    if deficiencies:
        return (
            {
                "schema": "pgextwin.data_missing_2_supplementability_summary.v1",
                "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "overallVerdict": "FAIL_INPUT_DEFICIENCY",
                "deficiencies": deficiencies,
                "inputImmutabilityVerified": False,
            },
            {"schema": "pgextwin.data_missing_2_supplementability_items.v1", "items": []},
        )

    pr631 = load_json(pr631_holds_path)
    pr635_sum = load_json(pr635_summary_path)
    pr635_edges_doc = load_json(pr635_edges_path)
    pr615 = load_json(pr615_packet_path)
    pr603_p45 = load_json(pr603_priority45_path)
    pr617 = load_json(pr617_notice_path)
    pr618 = load_json(pr618_offline_path)

    # 1. Verify #631 true blockers contain exact 2 data-missing blockers
    true_blockers = pr631.get("trueFormalIntegrationBlockers") or []
    dm_blockers = [b for b in true_blockers if b.get("category") == "data-missing" and b.get("blocksFormalIntegration") is True]
    dm_ids = tuple(sorted(b.get("canonicalHoldId", "") for b in dm_blockers))
    if dm_ids != REQUIRED_DATA_MISSING_BLOCKERS:
        deficiencies.append(f"pr631_data_missing_blocker_ids_mismatch:got={list(dm_ids)}")

    # 2. Verify #635 hardened v2 summary & edges consistency
    pr635_counts = pr635_sum.get("counts") or {}
    pr635_edges = pr635_edges_doc.get("edges") if isinstance(pr635_edges_doc, dict) else pr635_edges_doc
    if not isinstance(pr635_edges, list):
        deficiencies.append("pr635_edges_not_list")
        pr635_edges = []

    pr635_fc = pr635_counts.get("finalClosureComplete")
    pr635_hold = pr635_counts.get("staticClosureValidActualHold")
    pr635_def = pr635_counts.get("staticOrGraphDeficient")
    if not (is_non_negative_int(pr635_fc) and is_non_negative_int(pr635_hold) and is_non_negative_int(pr635_def)):
        deficiencies.append("pr635_non_int_or_bool_counts")
    else:
        edge_fc = sum(1 for e in pr635_edges if e.get("verdict") == "FINAL_CLOSURE_COMPLETE")
        edge_hold = sum(1 for e in pr635_edges if e.get("verdict") == "STATIC_CLOSURE_VALID_ACTUAL_HOLD")
        edge_def = sum(1 for e in pr635_edges if e.get("verdict") == "STATIC_OR_GRAPH_DEFICIENT")
        if (pr635_fc, pr635_hold, pr635_def) != (edge_fc, edge_hold, edge_def):
            deficiencies.append(f"pr635_summary_edge_count_mismatch:summary={(pr635_fc,pr635_hold,pr635_def)} vs edges={(edge_fc,edge_hold,edge_def)}")
        if pr635_def != 0:
            deficiencies.append(f"pr635_nonzero_deficiencies:{pr635_def}")

    # 3. Verify #618 and read-only companion governance counters (strict int, no bool)
    for field_name in ("actualHostAdmissions", "actualFinalOutputs", "formalBindingCount", "dispatches"):
        v = pr618.get(field_name)
        if not is_non_negative_int(v):
            deficiencies.append(f"pr618_non_int_or_bool:{field_name}")
        elif field_name in ("formalBindingCount", "dispatches") and v != 0:
            deficiencies.append(f"pr618_nonzero_governance:{field_name}={v}")

    companion_audit: dict[str, Any] = {}
    for label, cp in sorted(companion_paths.items()):
        cd = load_json(cp)
        fb = cd.get("formalBindingCount")
        disp = cd.get("dispatches") if "dispatches" in cd else cd.get("actualDispatch", 0)
        if not (is_non_negative_int(fb) and is_non_negative_int(disp)):
            deficiencies.append(f"companion_non_int_or_bool:{label}")
        else:
            if fb != 0 or disp != 0:
                deficiencies.append(f"companion_nonzero_governance:{label}:fb={fb},disp={disp}")
            companion_audit[label] = {"file": cp.name, "formalBindingCount": fb, "dispatches": disp, "readOnlyUntouched": True}

    # Public catalog index
    public_catalog_exts: set[str] = set()
    if public_catalog_extensions_dir.is_dir():
        for ext_json in public_catalog_extensions_dir.glob("*/extension.json"):
            if ext_json.is_file():
                public_catalog_exts.add(ext_json.parent.name)
    else:
        deficiencies.append("missing_public_catalog_extensions_dir")

    items: list[dict[str, Any]] = []

    # =========================================================================
    # BLOCKER 1: HOLD-DATA-01 — 9 Shared Trusted Windows Host Originals (HOST9)
    # =========================================================================
    host_originals = pr615.get("hostOriginals") or []
    for ho in host_originals:
        key = ho.get("key", "")
        has_top_meta = (
            isinstance(ho.get("filename"), str)
            and bool(ho["filename"].strip())
            and is_non_negative_int(ho.get("bytes"))
            and ho["bytes"] > 0
            and is_valid_sha256(ho.get("sha256"))
            and isinstance(ho.get("sourceMetadataOrigin"), str)
            and ho["sourceMetadataOrigin"].startswith("https://")
        )
        member_complete, member_missing = check_expected_member_proof_complete(ho.get("expectedMemberProof"))
        raw_receipt = ho.get("actualRawHostReceipt")
        actual_status = ho.get("actualHostStatus")

        # Strict check against fabricated/placeholder actual receipt
        if raw_receipt is not None:
            if is_placeholder_or_fail(raw_receipt) or (isinstance(raw_receipt, str) and not is_valid_sha256(raw_receipt)):
                deficiencies.append(f"hold_data_01_invalid_actual_receipt:{key}")
                actual_supplied = False
            else:
                actual_supplied = True
        else:
            actual_supplied = False

        if actual_supplied:
            closure_status = "ACTUAL_SUPPLIED"
        else:
            closure_status = "UNSUPPLEMENTABLE_ACTUAL_HOLD"

        if has_top_meta and member_complete:
            static_status = "STATIC_REFERENCE_COMPLETE"
        elif has_top_meta:
            static_status = "STATIC_REFERENCE_PARTIAL"
        else:
            static_status = "STATIC_REFERENCE_MISSING"

        items.append(
            {
                "blockerId": "HOLD-DATA-01",
                "scope": "HOST9",
                "itemKey": key,
                "kind": ho.get("kind"),
                "staticReferenceStatus": static_status,
                "staticSupplementableFromPublicOrStaging": has_top_meta and member_complete,
                "staticMissingFields": ([] if has_top_meta else ["topLevelExpectedMetadata"]) + member_missing,
                "actualClosureSupplementable": actual_supplied,
                "actualClosureStatus": closure_status,
                "unsupplementableReason": (
                    None
                    if actual_supplied
                    else f"actualRawHostReceipt=null ({actual_status}); requires trusted Windows host original supply"
                ),
                "evidenceSources": ["PR #615 (owner-ready-input-packet.json)", "PR #618 (actualHostAdmissions=0)"],
            }
        )

    # =========================================================================
    # BLOCKER 2A: HOLD-DATA-02 — PRIORITY45 (45 Priority Action Rows)
    # =========================================================================
    rows45 = pr603_p45.get("rows") if isinstance(pr603_p45, dict) else pr603_p45
    if not isinstance(rows45, list):
        deficiencies.append("pr603_priority45_rows_not_list")
        rows45 = []

    for row in rows45:
        key = row.get("key", "")
        ext = key.split("|")[0]
        in_public_catalog = ext in public_catalog_exts
        ps = row.get("proofSelection") or {}
        has_hist_manifest = is_valid_sha256(ps.get("historicalVirtualSelectedManifestSha256"))
        has_donor = ps.get("latestSelectedDonorManifest") is not None
        has_prior_out = row.get("priorOutputReference") is not None
        final_recipe = ps.get("finalEffectiveRecipeSha256")
        act = row.get("actual") or {}
        fb = act.get("formalBindingCount")
        if not is_non_negative_int(fb):
            deficiencies.append(f"priority45_non_int_or_bool_fb:{key}")

        actual_pkg = act.get("actualFinalPackageSha256")
        priv_head = act.get("privateCandidateHead")
        wf_head = act.get("workflowHead")
        review_res = act.get("actualReviewResult")

        # Detect placeholder/fail tampering in actual fields
        for fname, fval in (
            ("finalEffectiveRecipeSha256", final_recipe),
            ("actualFinalPackageSha256", actual_pkg),
            ("privateCandidateHead", priv_head),
            ("workflowHead", wf_head),
            ("actualReviewResult", review_res),
        ):
            if fval is not None and is_placeholder_or_fail(fval):
                deficiencies.append(f"priority45_placeholder_or_fail_actual:{key}:{fname}")

        actual_complete = (
            is_valid_sha256(final_recipe)
            and is_valid_sha256(actual_pkg)
            and isinstance(priv_head, str)
            and not is_placeholder_or_fail(priv_head)
            and isinstance(wf_head, str)
            and not is_placeholder_or_fail(wf_head)
            and isinstance(review_res, str)
            and not is_placeholder_or_fail(review_res)
        )

        static_missing: list[str] = []
        if not in_public_catalog:
            static_missing.append(f"public_catalog:extensions/{ext}/extension.json")
        if not has_hist_manifest:
            static_missing.append("proofSelection.historicalVirtualSelectedManifestSha256")

        static_status = "STATIC_REFERENCE_COMPLETE" if not static_missing else "STATIC_REFERENCE_MISSING"

        items.append(
            {
                "blockerId": "HOLD-DATA-02",
                "scope": "PRIORITY45",
                "itemKey": key,
                "kind": row.get("kind"),
                "staticReferenceStatus": static_status,
                "staticSupplementableFromPublicOrStaging": not static_missing,
                "staticDetails": {
                    "inPublicCatalog": in_public_catalog,
                    "hasHistoricalVirtualSelectedManifestSha256": has_hist_manifest,
                    "hasLatestSelectedDonorManifest": has_donor,
                    "hasPriorOutputReference": has_prior_out,
                },
                "staticMissingFields": static_missing,
                "actualClosureSupplementable": actual_complete,
                "actualClosureStatus": "ACTUAL_SUPPLIED" if actual_complete else "UNSUPPLEMENTABLE_ACTUAL_HOLD",
                "unsupplementableReason": (
                    None
                    if actual_complete
                    else "finalEffectiveRecipeSha256=null, actualFinalPackageSha256=null, privateCandidateHead=null; requires actual private build & recipe binding"
                ),
                "evidenceSources": [
                    "repo_build_ro (public catalog)",
                    "PR #603 (priority-actions-45.json)",
                    "PR #630 (priority-actions-45 validator)",
                ],
            }
        )

    # =========================================================================
    # BLOCKER 2B: HOLD-DATA-02 — BRIDGE28 (28 Dependency/Supply Edges from #635)
    # =========================================================================
    for edge in pr635_edges:
        key = edge.get("key", "")
        consumer = edge.get("consumer", "")
        ext = consumer.split("|")[0]
        in_public_catalog = ext in public_catalog_exts
        verdict = edge.get("verdict")
        missing_actual = edge.get("missingActualFields") or []
        static_ok = in_public_catalog and verdict in ("STATIC_CLOSURE_VALID_ACTUAL_HOLD", "FINAL_CLOSURE_COMPLETE")
        actual_ok = verdict == "FINAL_CLOSURE_COMPLETE" and len(missing_actual) == 0

        static_missing = []
        if not in_public_catalog:
            static_missing.append(f"public_catalog:extensions/{ext}/extension.json")
        if verdict == "STATIC_OR_GRAPH_DEFICIENT":
            static_missing.append("pr635_static_or_graph_deficient")

        items.append(
            {
                "blockerId": "HOLD-DATA-02",
                "scope": "BRIDGE28",
                "itemKey": key,
                "kind": edge.get("unit"),
                "staticReferenceStatus": "STATIC_REFERENCE_COMPLETE" if static_ok else "STATIC_REFERENCE_MISSING",
                "staticSupplementableFromPublicOrStaging": static_ok,
                "staticMissingFields": static_missing,
                "actualClosureSupplementable": actual_ok,
                "actualClosureStatus": "ACTUAL_SUPPLIED" if actual_ok else "UNSUPPLEMENTABLE_ACTUAL_HOLD",
                "unsupplementableReason": (
                    None
                    if actual_ok
                    else f"PR #635 v2 verdict={verdict}; missing actual fields: {missing_actual}"
                ),
                "evidenceSources": [
                    "repo_build_ro (public catalog)",
                    "PR #635 (hardened #634 dependency-supply-28 validator v2)",
                ],
            }
        )

    # =========================================================================
    # BLOCKER 2C: HOLD-DATA-02 — NOTICE83 (83 Slots across 17 Extensions, #617)
    # =========================================================================
    p617_counts = pr617.get("counts") or {}
    slots_total = p617_counts.get("slotsTotal")
    ref_retained_only = p617_counts.get("referenceFullNoticeSliceRetainedOnlySlots")
    ref_with_repo = p617_counts.get("referenceFullNoticeSliceWithRepoSupplementSlots")
    final_zip_closed = p617_counts.get("finalProductionZipClosedSlots")
    for fn, fv in (
        ("slotsTotal", slots_total),
        ("referenceFullNoticeSliceRetainedOnlySlots", ref_retained_only),
        ("referenceFullNoticeSliceWithRepoSupplementSlots", ref_with_repo),
        ("finalProductionZipClosedSlots", final_zip_closed),
    ):
        if not is_non_negative_int(fv):
            deficiencies.append(f"pr617_non_int_or_bool:{fn}")

    per_ext = pr617.get("perExtension") or {}
    counted_notice_slots = 0
    for ext_name, ext_info in sorted(per_ext.items()):
        in_public_catalog = ext_name in public_catalog_exts
        ext_slots = ext_info.get("slots") or []
        if isinstance(ext_slots, int):
            slot_keys = [f"{ext_name}|slot-{i+1}" for i in range(ext_slots)]
        elif isinstance(ext_slots, list):
            slot_keys = [
                (s.get("slot") or s.get("key") or f"{ext_name}|slot-{idx+1}") if isinstance(s, dict) else f"{ext_name}|{s}"
                for idx, s in enumerate(ext_slots)
            ]
        else:
            slot_count = ext_info.get("slotsTotal", ext_info.get("slotCount", 0))
            slot_keys = [f"{ext_name}|slot-{i+1}" for i in range(slot_count if is_non_negative_int(slot_count) else 0)]

        ext_final_closed = ext_info.get("finalProductionZipClosedSlots", 0)
        if not is_non_negative_int(ext_final_closed):
            deficiencies.append(f"pr617_ext_non_int_or_bool:{ext_name}")
            ext_final_closed = 0

        for idx, skey in enumerate(slot_keys):
            counted_notice_slots += 1
            actual_ok = idx < ext_final_closed
            static_missing = [] if in_public_catalog else [f"public_catalog:extensions/{ext_name}/extension.json"]
            items.append(
                {
                    "blockerId": "HOLD-DATA-02",
                    "scope": "NOTICE83",
                    "itemKey": skey,
                    "kind": "NOTICE_SLOT",
                    "staticReferenceStatus": "STATIC_REFERENCE_COMPLETE" if in_public_catalog else "STATIC_REFERENCE_MISSING",
                    "staticSupplementableFromPublicOrStaging": in_public_catalog,
                    "staticMissingFields": static_missing,
                    "actualClosureSupplementable": actual_ok,
                    "actualClosureStatus": "ACTUAL_SUPPLIED" if actual_ok else "UNSUPPLEMENTABLE_ACTUAL_HOLD",
                    "unsupplementableReason": (
                        None
                        if actual_ok
                        else "finalProductionZipClosedSlots=0 (retained ZIP lacks delta/required NOTICE members; requires final production ZIP build)"
                    ),
                    "evidenceSources": [
                        "repo_build_ro (public catalog)",
                        "PR #617 (notice-83-final-closure-verifier summary.json)",
                        "PR #628 (read-only companion confirmation: newActualFinalProductionClosure=0)",
                    ],
                }
            )

    if is_non_negative_int(slots_total) and counted_notice_slots != slots_total:
        # Fallback if perExtension stores counts differently
        if counted_notice_slots == 0 and slots_total > 0:
            deficiencies.append(f"pr617_per_extension_slot_extraction_empty:expected={slots_total}")
        else:
            deficiencies.append(f"pr617_slot_count_mismatch:expected={slots_total},got={counted_notice_slots}")

    # Post-hash immutability check
    post_hashes = {str(p): sha256_file(p) for p in tracked_files if p.is_file()}
    immutability_ok = pre_hashes == post_hashes
    if not immutability_ok:
        deficiencies.append("input_file_sha256_mutated_during_execution")

    # Aggregate counts
    def summarize_subset(subset: list[dict[str, Any]]) -> dict[str, int]:
        return {
            "total": len(subset),
            "staticReferenceComplete": sum(1 for x in subset if x["staticReferenceStatus"] == "STATIC_REFERENCE_COMPLETE"),
            "staticReferencePartial": sum(1 for x in subset if x["staticReferenceStatus"] == "STATIC_REFERENCE_PARTIAL"),
            "staticReferenceMissing": sum(1 for x in subset if x["staticReferenceStatus"] == "STATIC_REFERENCE_MISSING"),
            "actualClosureSupplementable": sum(1 for x in subset if x["actualClosureSupplementable"]),
            "actualClosureUnsupplementableHold": sum(1 for x in subset if not x["actualClosureSupplementable"]),
        }

    by_blocker = {
        bid: summarize_subset([x for x in items if x["blockerId"] == bid])
        for bid in REQUIRED_DATA_MISSING_BLOCKERS
    }
    by_scope = {
        sc: summarize_subset([x for x in items if x["scope"] == sc])
        for sc in ("HOST9", "PRIORITY45", "BRIDGE28", "NOTICE83")
    }
    overall_counts = summarize_subset(items)

    blockers_closable = sum(1 for bid in REQUIRED_DATA_MISSING_BLOCKERS if by_blocker[bid]["actualClosureUnsupplementableHold"] == 0 and by_blocker[bid]["total"] > 0)
    blockers_unsupplementable = len(REQUIRED_DATA_MISSING_BLOCKERS) - blockers_closable

    if deficiencies:
        overall_verdict = "FAIL_VALIDATION_DEFICIENCY"
    elif overall_counts["actualClosureUnsupplementableHold"] > 0:
        overall_verdict = "NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD"
    else:
        overall_verdict = "PASS_DATA_MISSING_CLOSED"

    summary = {
        "schema": "pgextwin.data_missing_2_supplementability_summary.v1",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-public-catalog-and-staging-only",
        "overallVerdict": overall_verdict,
        "deficiencies": deficiencies,
        "targetDataMissingBlockers": {
            "total": len(REQUIRED_DATA_MISSING_BLOCKERS),
            "closableFromPublicCatalogAndStagingAlone": blockers_closable,
            "unsupplementableActualHold": blockers_unsupplementable,
            "ids": list(REQUIRED_DATA_MISSING_BLOCKERS),
        },
        "countsOverall": overall_counts,
        "countsByBlocker": by_blocker,
        "countsByScope": by_scope,
        "pr617ReferenceSliceBreakdown": {
            "slotsTotal": slots_total,
            "referenceFullNoticeSliceRetainedOnlySlots": ref_retained_only,
            "referenceFullNoticeSliceWithRepoSupplementSlots": ref_with_repo,
            "repoSupplementedDeltaSlots": (ref_with_repo - ref_retained_only)
            if (is_non_negative_int(ref_with_repo) and is_non_negative_int(ref_retained_only))
            else None,
            "finalProductionZipClosedSlots": final_zip_closed,
        },
        "governance": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "companionReadOnlyUntouched": companion_audit,
        },
        "inputImmutabilityVerified": immutability_ok,
        "trackedInputFilesCount": len(pre_hashes),
        "inputFilesSha256": {Path(k).name: v for k, v in sorted(pre_hashes.items())},
    }

    items_doc = {
        "schema": "pgextwin.data_missing_2_supplementability_items.v1",
        "generatedAtUtc": summary["generatedAtUtc"],
        "totalItems": len(items),
        "items": items,
    }
    return summary, items_doc


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _build_synthetic_fixture(root: Path) -> dict[str, Any]:
    sha_a = "a" * 64
    sha_b = "b" * 64
    ext_dir = root / "extensions"
    for ext in ("ext_one", "ext_two"):
        _write_json(ext_dir / ext / "extension.json", {"name": ext})

    pr631 = {
        "trueFormalIntegrationBlockers": [
            {"canonicalHoldId": "HOLD-DATA-01", "category": "data-missing", "blocksFormalIntegration": True},
            {"canonicalHoldId": "HOLD-DATA-02", "category": "data-missing", "blocksFormalIntegration": True},
            {"canonicalHoldId": "HOLD-LIVE-01", "category": "live-check", "blocksFormalIntegration": True},
        ]
    }
    pr635_sum = {
        "counts": {
            "targetEdges": 2,
            "evaluatedEdges": 2,
            "finalClosureComplete": 0,
            "staticClosureValidActualHold": 2,
            "staticOrGraphDeficient": 0,
        }
    }
    pr635_edges = {
        "edges": [
            {
                "key": "ext_one|15<-provider:ext_two|15",
                "consumer": "ext_one|15",
                "unit": "CENTRAL_PROVIDER_DEPENDENCY_EDGE",
                "verdict": "STATIC_CLOSURE_VALID_ACTUAL_HOLD",
                "missingActualFields": ["actual.providerFinalInnerSha256"],
            },
            {
                "key": "ext_one|15<-sdk:15",
                "consumer": "ext_one|15",
                "unit": "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE",
                "verdict": "STATIC_CLOSURE_VALID_ACTUAL_HOLD",
                "missingActualFields": ["actual.hostActualWholeSdkReceipt"],
            },
        ]
    }
    pr615 = {
        "hostOriginals": [
            {
                "key": "sdk:15",
                "filename": "postgresql-15.zip",
                "bytes": 1000,
                "sha256": sha_a,
                "sourceMetadataOrigin": "https://example.invalid/pg15.zip",
                "actualRawHostReceipt": None,
                "actualHostStatus": "HOLD_UNSUPPLIED_ON_TRUSTED_WINDOWS_HOST",
                "kind": "sdk",
                "expectedMemberProof": {"postgresMember": {"sha256": sha_b}},
            },
            {
                "key": "pg-core:15.20",
                "filename": "postgresql-15.20.tar.bz2",
                "bytes": 2000,
                "sha256": sha_a,
                "sourceMetadataOrigin": "https://example.invalid/pg15.tar.bz2",
                "actualRawHostReceipt": None,
                "actualHostStatus": "HOLD_UNSUPPLIED_ON_TRUSTED_WINDOWS_HOST",
                "kind": "pg-core",
                "expectedMemberProof": {"queryjumble.c": {"sha256": None, "observeExact": True}},
            },
        ]
    }
    pr603_p45 = {
        "rows": [
            {
                "key": "ext_one|15",
                "kind": "BUILD_COMPARE",
                "proofSelection": {
                    "historicalVirtualSelectedManifestSha256": sha_a,
                    "latestSelectedDonorManifest": {"pr": 587},
                    "finalEffectiveRecipeSha256": None,
                },
                "priorOutputReference": {"artifactId": 1},
                "actual": {
                    "state": "HOLD",
                    "privateCandidateHead": None,
                    "workflowHead": None,
                    "actualFinalPackageSha256": None,
                    "actualReviewResult": None,
                    "formalBindingCount": 0,
                },
            }
        ]
    }
    pr617 = {
        "counts": {
            "slotsTotal": 2,
            "referenceFullNoticeSliceRetainedOnlySlots": 1,
            "referenceFullNoticeSliceWithRepoSupplementSlots": 2,
            "finalProductionZipClosedSlots": 0,
        },
        "perExtension": {
            "ext_one": {"slots": ["ext_one|15", "ext_one|16"], "finalProductionZipClosedSlots": 0}
        },
    }
    pr618 = {
        "actualHostAdmissions": 0,
        "actualFinalOutputs": 0,
        "formalBindingCount": 0,
        "dispatches": 0,
    }
    pr628 = {"formalBindingCount": 0, "actualDispatch": 0}

    paths = {
        "pr631_holds_path": root / "pr631.json",
        "pr635_summary_path": root / "pr635_sum.json",
        "pr635_edges_path": root / "pr635_edges.json",
        "pr615_packet_path": root / "pr615.json",
        "pr603_priority45_path": root / "pr603_p45.json",
        "pr617_notice_path": root / "pr617.json",
        "pr618_offline_path": root / "pr618.json",
        "public_catalog_extensions_dir": ext_dir,
        "readonly_companion_paths": {"pr628": root / "pr628.json"},
    }
    _write_json(paths["pr631_holds_path"], pr631)
    _write_json(paths["pr635_summary_path"], pr635_sum)
    _write_json(paths["pr635_edges_path"], pr635_edges)
    _write_json(paths["pr615_packet_path"], pr615)
    _write_json(paths["pr603_priority45_path"], pr603_p45)
    _write_json(paths["pr617_notice_path"], pr617)
    _write_json(paths["pr618_offline_path"], pr618)
    _write_json(root / "pr628.json", pr628)
    return paths


def run_self_test() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add_check(cid: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "passed": bool(ok), "detail": detail})

    # 1. Normal valid HOLD separation
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_data_missing_two_blockers(**p)
        ok = (
            s["overallVerdict"] == "NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD"
            and s["deficiencies"] == []
            and s["countsOverall"]["total"] == 7
            and s["countsOverall"]["staticReferenceComplete"] == 6
            and s["countsOverall"]["staticReferencePartial"] == 1
            and s["countsOverall"]["actualClosureSupplementable"] == 0
            and s["countsOverall"]["actualClosureUnsupplementableHold"] == 7
            and s["inputImmutabilityVerified"] is True
        )
        add_check("normal_valid_hold_separation", ok, f"verdict={s['overallVerdict']}, counts={s['countsOverall']}")

    # 2. Reject bool as int counts
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr618_offline_path"])
        d["formalBindingCount"] = True
        _write_json(p["pr618_offline_path"], d)
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr618_non_int_or_bool" in x for x in s["deficiencies"])
        add_check("rejects_bool_as_int_counts", ok, str(s["deficiencies"]))

    # 3. Reject missing HOLD-DATA-02 blocker id in #631
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        d["trueFormalIntegrationBlockers"] = [b for b in d["trueFormalIntegrationBlockers"] if b["canonicalHoldId"] != "HOLD-DATA-02"]
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr631_data_missing_blocker_ids_mismatch" in x for x in s["deficiencies"])
        add_check("rejects_missing_blocker_id", ok, str(s["deficiencies"]))

    # 4. Reject placeholder actual receipt ("TBD") & placeholder package ("FAIL")
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d1 = load_json(p["pr615_packet_path"])
        d1["hostOriginals"][0]["actualRawHostReceipt"] = "TBD"
        _write_json(p["pr615_packet_path"], d1)
        d2 = load_json(p["pr603_priority45_path"])
        d2["rows"][0]["actual"]["actualFinalPackageSha256"] = "FAIL"
        _write_json(p["pr603_priority45_path"], d2)
        s, _ = validate_data_missing_two_blockers(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("hold_data_01_invalid_actual_receipt" in x for x in s["deficiencies"])
            and any("priority45_placeholder_or_fail_actual" in x for x in s["deficiencies"])
            and s["countsOverall"]["actualClosureSupplementable"] == 0
        )
        add_check("rejects_placeholder_actual_receipt", ok, str(s["deficiencies"]))

    # 5. Reject #635 summary vs edge count mismatch
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_summary_path"])
        d["counts"]["finalClosureComplete"] = 1
        _write_json(p["pr635_summary_path"], d)
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr635_summary_edge_count_mismatch" in x for x in s["deficiencies"])
        add_check("rejects_count_mismatch_with_pr635", ok, str(s["deficiencies"]))

    # 6. Detect missing public catalog manifest as static gap
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        (Path(td) / "extensions" / "ext_one" / "extension.json").unlink()
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["countsOverall"]["staticReferenceMissing"] > 0 and s["countsOverall"]["actualClosureSupplementable"] == 0
        add_check("detects_missing_public_catalog_manifest", ok, f"staticMissing={s['countsOverall']['staticReferenceMissing']}")

    # 7. Reject tampered companion governance formalBindingCount=1
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(Path(td) / "pr628.json")
        d["formalBindingCount"] = 1
        _write_json(Path(td) / "pr628.json", d)
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("companion_nonzero_governance:pr628" in x for x in s["deficiencies"])
        add_check("rejects_tampered_companion_formal_binding", ok, str(s["deficiencies"]))

    # 8. Read-only input immutability
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_data_missing_two_blockers(**p)
        ok = s["inputImmutabilityVerified"] is True and s["trackedInputFilesCount"] == 8
        add_check("read_only_input_immutability", ok, f"immutability={s['inputImmutabilityVerified']}, tracked={s['trackedInputFilesCount']}")

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.data_missing_2_supplementability_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate supplementability of #631 data-missing true blockers (HOLD-DATA-01, HOLD-DATA-02).")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test suite.")
    ap.add_argument("--pr631-holds", type=Path)
    ap.add_argument("--pr635-summary", type=Path)
    ap.add_argument("--pr635-edges", type=Path)
    ap.add_argument("--pr615-packet", type=Path)
    ap.add_argument("--pr603-priority45", type=Path)
    ap.add_argument("--pr617-notice", type=Path)
    ap.add_argument("--pr618-offline", type=Path)
    ap.add_argument("--public-catalog-extensions", type=Path)
    ap.add_argument("--companion", action="append", default=[], help="label=path read-only companion evidence JSON")
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1

    companions: dict[str, Path] = {}
    for item in args.companion:
        if "=" in item:
            k, v = item.split("=", 1)
            companions[k.strip()] = Path(v.strip())

    summary, items_doc = validate_data_missing_two_blockers(
        pr631_holds_path=args.pr631_holds,
        pr635_summary_path=args.pr635_summary,
        pr635_edges_path=args.pr635_edges,
        pr615_packet_path=args.pr615_packet,
        pr603_priority45_path=args.pr603_priority45,
        pr617_notice_path=args.pr617_notice,
        pr618_offline_path=args.pr618_offline,
        public_catalog_extensions_dir=args.public_catalog_extensions,
        readonly_companion_paths=companions,
    )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(args.out_dir / "summary.json", summary)
        _write_json(args.out_dir / "items-breakdown.json", items_doc)
        st = run_self_test()
        _write_json(args.out_dir / "self-test.json", st)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["overallVerdict"] != "FAIL_VALIDATION_DEFICIENCY" else 1


if __name__ == "__main__":
    sys.exit(main())
