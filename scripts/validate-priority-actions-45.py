#!/usr/bin/env python3
"""
Read-only validator for the 45 priority action rows (PR #603 priority-actions-45.json),
cross-checked against PR #603 summary.json / crosscheck-237.json, PR #615
owner-ready-input-packet.json, and public pgextwin/catalog identities & packages.

Governance & Safety:
- Zero new external lookups, zero network calls, zero fabrication.
- Read-only against all inputs (verifies SHA-256 immutability before/after).
- Keeps diagnostic 296/296, repairPending 0, formalBinding 0/296 untouched.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

ACTUAL_REQUIRED_FIELDS = (
    "sdkActualHostIntake",
    "privateCandidateHead",
    "workflowHead",
    "genuineApprovalSha256",
    "actualFinalPackageSha256",
    "actualReviewResult",
)

EXPECTED_HOLD_SUBJECTS_BASE = (
    "MUSE_TRUSTED_HOST_ORIGINALS",
    "ACTUAL_PRIVATE_CANDIDATE_AND_STANDARD_WORKFLOW",
    "ACTUAL_FINAL_OUTPUT_AND_RECIPE_BINDING",
    "TRUE_APPROVAL_PER_ACTUAL_FRAME",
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


def validate_priority_actions(
    priority_rows_path: Path,
    summary_path: Path,
    crosscheck_path: Path,
    catalog_dir: Path,
    pr615_packet_path: Path | None = None,
    expected_row_count: int = 45,
) -> dict[str, Any]:
    rows_doc = load_json(priority_rows_path)
    summary_doc = load_json(summary_path)
    crosscheck_doc = load_json(crosscheck_path)
    pr615_doc = load_json(pr615_packet_path) if (pr615_packet_path and pr615_packet_path.is_file()) else None

    rows: list[dict[str, Any]] = rows_doc.get("rows", [])
    cc_map: dict[int, dict[str, Any]] = {
        int(c["n"]): c for c in crosscheck_doc.get("checks", []) if "n" in c
    }

    # Gather all referenced catalog files for SHA-256 immutability tracking
    referenced_exts = sorted(
        {
            r.get("key", "").split("|", 1)[0]
            for r in rows
            if isinstance(r, dict) and "|" in str(r.get("key", ""))
        }
    )
    tracked_paths: list[Path] = [priority_rows_path, summary_path, crosscheck_path]
    if pr615_packet_path and pr615_packet_path.is_file():
        tracked_paths.append(pr615_packet_path)
    for ext in referenced_exts:
        for sub in ("identities", "packages"):
            p = catalog_dir / sub / f"{ext}.json"
            if p.is_file():
                tracked_paths.append(p)

    pre_hashes = {str(p): sha256_file(p) for p in tracked_paths}

    # Global structural checks
    global_deficiencies: list[str] = []
    if len(rows) != expected_row_count:
        global_deficiencies.append(
            f"row_count_mismatch: expected {expected_row_count}, got {len(rows)}"
        )

    seqs = [r.get("sequence") for r in rows]
    expected_seqs = list(range(1, len(rows) + 1))
    if seqs != expected_seqs:
        global_deficiencies.append("sequence_not_contiguous_1_to_N")

    keys = [r.get("key") for r in rows]
    if len(set(keys)) != len(keys):
        global_deficiencies.append("duplicate_row_keys_detected")

    summary_units = summary_doc.get("units", {})
    if summary_units.get("priorityActionRows") != len(rows):
        global_deficiencies.append(
            f"summary_row_count_mismatch: summary={summary_units.get('priorityActionRows')} vs rows={len(rows)}"
        )

    cc_total = crosscheck_doc.get("total", len(cc_map))
    cc_passed = crosscheck_doc.get("passed", sum(1 for c in cc_map.values() if c.get("pass") is True))
    if cc_total != len(cc_map) or cc_passed != cc_total:
        global_deficiencies.append(
            f"crosscheck_not_all_passed: passed={cc_passed}, total={cc_total}, mapLen={len(cc_map)}"
        )

    # Row-by-row mechanical evaluation
    row_verdicts: list[dict[str, Any]] = []
    verdict_counts: Counter[str] = Counter()
    kind_counts: Counter[str] = Counter()
    ext_counts: Counter[str] = Counter()
    pg_counts: Counter[str] = Counter()
    missing_actual_field_counts: Counter[str] = Counter()
    hold_subject_counts: Counter[str] = Counter()
    hold_subject_combo_counts: Counter[str] = Counter()
    join_state_counts: Counter[str] = Counter()
    runtime_policy_counts: Counter[str] = Counter()
    extra_local_source_counts: Counter[str] = Counter()
    notice83_counts: Counter[str] = Counter()
    donor_manifest_present_count = 0
    prior_output_ref_present_count = 0
    total_linked_crosschecks = 0
    total_linked_crosschecks_passed = 0

    for row in rows:
        key = str(row.get("key", ""))
        seq = row.get("sequence")
        kind = row.get("kind", "UNKNOWN")
        kind_counts[kind] += 1

        static_deficiencies: list[str] = []
        verified_evidence_fields: list[str] = []

        if row.get("unit") != "PRIORITY_ACTION_ROW":
            static_deficiencies.append("invalid_unit")
        else:
            verified_evidence_fields.append("unit")

        if "|" not in key:
            static_deficiencies.append("malformed_key")
            ext, pg_major = key, "unknown"
        else:
            ext, pg_major = key.split("|", 1)
            ext_counts[ext] += 1
            pg_counts[pg_major] += 1
            verified_evidence_fields.append("key")

        # Public catalog cross-check (no external lookup)
        id_file = catalog_dir / "identities" / f"{ext}.json"
        pkg_file = catalog_dir / "packages" / f"{ext}.json"
        cat_identity_ok = id_file.is_file()
        cat_package_ok = pkg_file.is_file()
        if cat_identity_ok:
            verified_evidence_fields.append(f"catalog:identities/{ext}.json")
        else:
            static_deficiencies.append(f"missing_public_catalog_identity:{ext}")
        if cat_package_ok:
            verified_evidence_fields.append(f"catalog:packages/{ext}.json")
        else:
            static_deficiencies.append(f"missing_public_catalog_package:{ext}")

        # Upstream pin
        if is_hex40(row.get("upstreamCommit")):
            verified_evidence_fields.append("upstreamCommit")
        else:
            static_deficiencies.append("invalid_or_missing_upstreamCommit")

        if non_empty_str(row.get("upstreamRef")):
            verified_evidence_fields.append("upstreamRef")
        else:
            static_deficiencies.append("missing_upstreamRef")

        # Proof selection
        ps = row.get("proofSelection") or {}
        if non_empty_str(ps.get("manifestPath")) and is_hex64(
            ps.get("historicalVirtualSelectedManifestSha256")
        ):
            verified_evidence_fields.append("proofSelection.historicalVirtualSelectedManifestSha256")
        else:
            static_deficiencies.append("invalid_proofSelection_historical_manifest")

        donor = ps.get("latestSelectedDonorManifest")
        if donor is not None:
            donor_manifest_present_count += 1
            if is_hex64(donor.get("sha256")) and is_hex40(donor.get("head")):
                verified_evidence_fields.append("proofSelection.latestSelectedDonorManifest")
            else:
                static_deficiencies.append("invalid_latestSelectedDonorManifest")

        # Expected SDK pin
        sdk = row.get("sdkExpected") or {}
        if (
            non_empty_str(sdk.get("key"))
            and non_empty_str(sdk.get("version"))
            and non_empty_str(sdk.get("filename"))
            and isinstance(sdk.get("bytes"), int)
            and sdk.get("bytes", 0) > 0
            and is_hex64(sdk.get("sha256"))
            and isinstance(sdk.get("entryCount"), int)
            and sdk.get("entryCount", 0) > 0
        ):
            verified_evidence_fields.append("sdkExpected")
        else:
            static_deficiencies.append("invalid_or_incomplete_sdkExpected")

        # Acceptance & policy criteria
        for fld in ("plannedScope", "runtimePolicy", "buildAcceptance", "witnessAcceptance"):
            if non_empty_str(row.get(fld)):
                verified_evidence_fields.append(fld)
            else:
                static_deficiencies.append(f"missing_{fld}")
        runtime_policy_counts[str(row.get("runtimePolicy"))] += 1

        # Kind-specific static evidence
        if kind == "BUILD_COMPARE":
            por = row.get("priorOutputReference")
            if isinstance(por, dict) and is_hex64(por.get("outerSha256")) and is_hex64(
                por.get("innerSha256")
            ):
                prior_output_ref_present_count += 1
                verified_evidence_fields.append("priorOutputReference")
            else:
                static_deficiencies.append("missing_or_invalid_priorOutputReference_for_BUILD_COMPARE")
        elif kind == "BRIDGE_WITNESS":
            if row.get("dependsOnProviderSlots") and isinstance(row.get("selectedSdkEdge"), bool):
                verified_evidence_fields.append("dependsOnProviderSlots+selectedSdkEdge")
            else:
                static_deficiencies.append("missing_bridge_dependency_or_sdk_edge_for_BRIDGE_WITNESS")
        else:
            static_deficiencies.append(f"unknown_kind:{kind}")

        # Prior review candidate
        prc = row.get("priorReviewCandidate")
        if isinstance(prc, dict) and non_empty_str(prc.get("pr")) and non_empty_str(
            prc.get("joinState")
        ):
            verified_evidence_fields.append("priorReviewCandidate")
            join_state_counts[str(prc.get("joinState"))] += 1
        else:
            static_deficiencies.append("missing_or_invalid_priorReviewCandidate")

        # Preparation & linked crosschecks
        prep = row.get("preparation") or {}
        prep_checks = prep.get("checks") or []
        if prep.get("state") == "EXISTING_PREPARATION_SUFFICIENT" and prep_checks:
            verified_evidence_fields.append("preparation.state")
        else:
            static_deficiencies.append("preparation_not_sufficient_or_empty_checks")

        linked_passed = 0
        linked_failed: list[int] = []
        linked_missing: list[int] = []
        for cid in prep_checks:
            total_linked_crosschecks += 1
            c_rec = cc_map.get(int(cid))
            if c_rec is None:
                linked_missing.append(int(cid))
            elif c_rec.get("pass") is True and c_rec.get("scope") == key:
                linked_passed += 1
                total_linked_crosschecks_passed += 1
            else:
                linked_failed.append(int(cid))
        if linked_missing:
            static_deficiencies.append(f"missing_crosscheck_ids:{linked_missing}")
        if linked_failed:
            static_deficiencies.append(f"failed_or_mismatched_crosscheck_ids:{linked_failed}")
        if prep_checks and not linked_missing and not linked_failed:
            verified_evidence_fields.append(f"crosscheck_linked:{len(prep_checks)}/{len(prep_checks)}_PASS")

        # Extra local sources & notice83 overlap
        extra_keys = list(row.get("physicalExtraLocalSourceKeys") or [])
        if extra_keys:
            for ek in extra_keys:
                extra_local_source_counts[ek] += 1
        else:
            extra_local_source_counts["none"] += 1
        notice83_counts["true" if row.get("notice83Overlap") is True else "false"] += 1

        # Actual-execution missing inputs & HOLD classification (zero fabrication)
        actual = row.get("actual") or {}
        missing_actual_fields: list[str] = []
        if ps.get("finalEffectiveRecipeSha256") is None:
            missing_actual_fields.append("proofSelection.finalEffectiveRecipeSha256")
            missing_actual_field_counts["proofSelection.finalEffectiveRecipeSha256"] += 1

        for af in ACTUAL_REQUIRED_FIELDS:
            if actual.get(af) is None:
                missing_actual_fields.append(f"actual.{af}")
                missing_actual_field_counts[f"actual.{af}"] += 1

        if actual.get("formalBindingCount", 0) == 0:
            missing_actual_fields.append("actual.formalBindingCount==0")
            missing_actual_field_counts["actual.formalBindingCount==0"] += 1

        hold_subjects = list(row.get("remainingSubjectKeys") or [])
        for hs in hold_subjects:
            hold_subject_counts[hs] += 1
        hold_subject_combo_counts["+".join(hold_subjects) if hold_subjects else "NONE"] += 1

        actual_state = actual.get("state")
        global_host_hold = bool(row.get("globalTrustedHostIntakeHoldApplies"))

        # Contradiction check: claims ready/non-HOLD while actual fields are missing
        if actual_state != "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION" and missing_actual_fields:
            static_deficiencies.append(
                f"ACTUAL_STATE_CONTRADICTION:state={actual_state}_with_missing_actual_fields"
            )

        # Final per-row verdict
        if static_deficiencies:
            verdict = "STATIC_EVIDENCE_DEFICIENT"
        elif missing_actual_fields or hold_subjects or global_host_hold:
            verdict = "STATIC_EVIDENCE_VALID_ACTUAL_HOLD"
        else:
            verdict = "ACTUAL_READY_NO_HOLD"

        verdict_counts[verdict] += 1

        row_verdicts.append(
            {
                "sequence": seq,
                "key": key,
                "extension": ext,
                "pgMajor": pg_major,
                "kind": kind,
                "verdict": verdict,
                "staticEvidenceComplete": len(static_deficiencies) == 0,
                "staticDeficiencies": static_deficiencies,
                "verifiedEvidenceFieldCount": len(verified_evidence_fields),
                "verifiedEvidenceFields": verified_evidence_fields,
                "linkedCrosscheckCount": len(prep_checks),
                "linkedCrosscheckPassed": linked_passed,
                "priorReviewJoinState": (prc or {}).get("joinState") if isinstance(prc, dict) else None,
                "runtimePolicy": row.get("runtimePolicy"),
                "physicalExtraLocalSourceKeys": extra_keys,
                "dependsOnProviderSlots": list(row.get("dependsOnProviderSlots") or []),
                "selectedSdkEdge": bool(row.get("selectedSdkEdge")),
                "notice83Overlap": bool(row.get("notice83Overlap")),
                "globalTrustedHostIntakeHoldApplies": global_host_hold,
                "actualState": actual_state,
                "missingActualFieldCount": len(missing_actual_fields),
                "missingActualFields": missing_actual_fields,
                "holdSubjectCount": len(hold_subjects),
                "holdSubjects": hold_subjects,
            }
        )

    post_hashes = {str(p): sha256_file(p) for p in tracked_paths}
    immutability_verified = pre_hashes == post_hashes

    # Overall verdict
    if global_deficiencies or verdict_counts["STATIC_EVIDENCE_DEFICIENT"] > 0:
        overall_verdict = "FAIL_STATIC_DEFICIENCY_DETECTED"
    elif verdict_counts["STATIC_EVIDENCE_VALID_ACTUAL_HOLD"] > 0:
        overall_verdict = "PASS_STATIC_EVIDENCE_45_OF_45_ACTUAL_ALL_HOLD"
    else:
        overall_verdict = "PASS_ALL_ACTUAL_READY"

    summary_out = {
        "schema": "pgextwin.priority_actions_45_validation_summary.v1",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-no-external-lookup",
        "overallVerdict": overall_verdict,
        "inputImmutabilityVerified": immutability_verified,
        "trackedInputFilesCount": len(pre_hashes),
        "sourceInputs": {
            "pr603PriorityActionsPath": "docs/priority-bridge-closure-cross-audit-v1/priority-actions-45.json",
            "pr603PriorityActionsSha256": pre_hashes[str(priority_rows_path)],
            "pr603SummarySha256": pre_hashes[str(summary_path)],
            "pr603Crosscheck237Sha256": pre_hashes[str(crosscheck_path)],
            "pr615PacketSha256": pre_hashes.get(str(pr615_packet_path)) if pr615_packet_path else None,
            "publicCatalogExtensionsVerified": len(referenced_exts),
        },
        "governanceBaseline": {
            "diagnostic": f"{summary_doc.get('diagnostic', 296)}/296",
            "repairPending": summary_doc.get("repairPending", 0),
            "formalBinding": f"{summary_doc.get('formalBindingCount', 0)}/296",
            "dispatchCount": summary_doc.get("dispatchCount", 0),
            "pr615Status": pr615_doc.get("status") if isinstance(pr615_doc, dict) else None,
            "noExternalLookup": True,
            "noFormalBindingOrPublication": True,
        },
        "globalDeficiencies": global_deficiencies,
        "counts": {
            "targetPriorityRows": expected_row_count,
            "evaluatedRows": len(rows),
            "staticEvidenceValidActualHold": verdict_counts["STATIC_EVIDENCE_VALID_ACTUAL_HOLD"],
            "staticEvidenceDeficient": verdict_counts["STATIC_EVIDENCE_DEFICIENT"],
            "actualReadyNoHold": verdict_counts["ACTUAL_READY_NO_HOLD"],
            "byKind": dict(sorted(kind_counts.items())),
            "byExtension": dict(sorted(ext_counts.items())),
            "byPgMajor": dict(sorted(pg_counts.items())),
            "priorOutputReferencePresent": prior_output_ref_present_count,
            "latestSelectedDonorManifestPresent": donor_manifest_present_count,
            "linkedCrosscheckTotal": total_linked_crosschecks,
            "linkedCrosscheckPassed": total_linked_crosschecks_passed,
            "pr603CrosscheckFileTotal": cc_total,
            "pr603CrosscheckFilePassed": cc_passed,
            "byPriorReviewJoinState": dict(sorted(join_state_counts.items())),
            "byRuntimePolicy": dict(sorted(runtime_policy_counts.items())),
            "byExtraLocalSource": dict(sorted(extra_local_source_counts.items())),
            "byNotice83Overlap": dict(sorted(notice83_counts.items())),
            "missingActualFields": dict(sorted(missing_actual_field_counts.items())),
            "holdSubjects": dict(sorted(hold_subject_counts.items())),
            "holdSubjectCombinations": dict(sorted(hold_subject_combo_counts.items())),
        },
    }

    hold_breakdown = {
        "schema": "pgextwin.priority_actions_45_hold_breakdown.v1",
        "generatedAtUtc": summary_out["generatedAtUtc"],
        "overallHoldRows": verdict_counts["STATIC_EVIDENCE_VALID_ACTUAL_HOLD"],
        "actualReadyRows": verdict_counts["ACTUAL_READY_NO_HOLD"],
        "missingActualFieldMatrix": dict(sorted(missing_actual_field_counts.items())),
        "holdSubjects": [
            {
                "subject": subj,
                "affectedRowCount": count,
                "affectedKeys": [r["key"] for r in row_verdicts if subj in r["holdSubjects"]],
            }
            for subj, count in sorted(hold_subject_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        "extraLocalSourceDependencies": [
            {
                "sourceKey": sk,
                "affectedRowCount": count,
                "affectedKeys": [
                    r["key"]
                    for r in row_verdicts
                    if (sk in r["physicalExtraLocalSourceKeys"])
                    or (sk == "none" and not r["physicalExtraLocalSourceKeys"])
                ],
            }
            for sk, count in sorted(extra_local_source_counts.items())
        ],
    }

    return {
        "summary": summary_out,
        "rowsVerdicts": {
            "schema": "pgextwin.priority_actions_45_row_verdicts.v1",
            "generatedAtUtc": summary_out["generatedAtUtc"],
            "totalRows": len(row_verdicts),
            "rows": row_verdicts,
        },
        "holdBreakdown": hold_breakdown,
    }


def run_self_test() -> dict[str, Any]:
    """Run deterministic synthetic self-tests covering PASS/HOLD, DEFICIENT, ACTUAL_READY, and immutability."""
    checks: list[dict[str, Any]] = []
    h40 = "a" * 40
    h64 = "b" * 64

    with tempfile.TemporaryDirectory(prefix="pa45_selftest_") as tmp:
        root = Path(tmp)
        cat = root / "catalog"
        (cat / "identities").mkdir(parents=True)
        (cat / "packages").mkdir(parents=True)
        for ext in ("ext_ok", "ext_bridge", "ext_ready"):
            (cat / "identities" / f"{ext}.json").write_text("{}", encoding="utf-8")
            (cat / "packages" / f"{ext}.json").write_text("{}", encoding="utf-8")

        def make_row(
            seq: int,
            key: str,
            kind: str,
            check_ids: list[int],
            *,
            actual_ready: bool = False,
            break_static: bool = False,
            contradict_actual: bool = False,
        ) -> dict[str, Any]:
            is_bridge = kind == "BRIDGE_WITNESS"
            hold_subjects = (
                []
                if actual_ready
                else (
                    list(EXPECTED_HOLD_SUBJECTS_BASE)
                    + (["ACTUAL_BRIDGE_RUNTIME_EVIDENCE"] if is_bridge else [])
                )
            )
            return {
                "unit": "PRIORITY_ACTION_ROW",
                "key": key,
                "sequence": seq,
                "kind": kind,
                "upstreamCommit": "bad_commit" if break_static else h40,
                "upstreamRef": "v1.0.0",
                "plannedScope": f"scope-{seq}",
                "proofSelection": {
                    "manifestPath": f"extensions/{key.split('|')[0]}/extension.json",
                    "historicalVirtualSelectedManifestSha256": h64,
                    "latestSelectedDonorManifest": None,
                    "finalEffectiveRecipeSha256": h64 if actual_ready else None,
                },
                "sdkExpected": {
                    "key": "sdk:17",
                    "version": "17.12",
                    "filename": "pg17.zip",
                    "bytes": 1000,
                    "sha256": h64,
                    "entryCount": 100,
                },
                "physicalExtraLocalSourceKeys": ["winflex"] if seq == 1 else [],
                "globalTrustedHostIntakeHoldApplies": not actual_ready,
                "dependsOnProviderSlots": ["ext_ok|17"] if is_bridge else [],
                "selectedSdkEdge": is_bridge,
                "notice83Overlap": seq == 1,
                "priorOutputReference": (
                    None if is_bridge else {"outerSha256": h64, "innerSha256": h64}
                ),
                "priorReviewCandidate": {
                    "pr": "556",
                    "run": "123",
                    "head": h40,
                    "joinState": "BOUNDED_CANARY_AND_REPORTED_TRUE_REHASH_JOINED",
                },
                "runtimePolicy": "IF_MATERIAL_DIFFERENCE_OR_PRIOR_PROOF_NOT_BOUND",
                "buildAcceptance": "build criteria",
                "witnessAcceptance": "witness criteria",
                "preparation": {
                    "state": "EXISTING_PREPARATION_SUFFICIENT",
                    "preparedAt": ["#592"],
                    "newIndependentClosureThisAudit": False,
                    "checks": check_ids,
                },
                "actual": {
                    "state": (
                        "ACTUAL_COMPLETE"
                        if (actual_ready or contradict_actual)
                        else "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION"
                    ),
                    "sdkActualHostIntake": "ok" if actual_ready else None,
                    "privateCandidateHead": h40 if actual_ready else None,
                    "workflowHead": h40 if actual_ready else None,
                    "genuineApprovalSha256": h64 if actual_ready else None,
                    "actualFinalPackageSha256": h64 if actual_ready else None,
                    "actualReviewResult": "PASS" if actual_ready else None,
                    "formalBindingCount": 1 if actual_ready else 0,
                },
                "remainingSubjectKeys": hold_subjects,
            }

        # Synthetic 4-row test suite
        rows = [
            make_row(1, "ext_ok|17", "BUILD_COMPARE", [1]),
            make_row(2, "ext_bridge|17", "BRIDGE_WITNESS", [2]),
            make_row(3, "ext_missing|17", "BUILD_COMPARE", [3], break_static=True, contradict_actual=True),
            make_row(4, "ext_ready|17", "BUILD_COMPARE", [4], actual_ready=True),
        ]
        pa_path = root / "pa.json"
        sum_path = root / "summary.json"
        cc_path = root / "cc.json"
        pa_path.write_text(json.dumps({"schema": "test", "rows": rows}), encoding="utf-8")
        sum_path.write_text(
            json.dumps(
                {
                    "units": {"priorityActionRows": 4},
                    "diagnostic": 296,
                    "repairPending": 0,
                    "formalBindingCount": 0,
                    "dispatchCount": 0,
                }
            ),
            encoding="utf-8",
        )
        cc_path.write_text(
            json.dumps(
                {
                    "total": 4,
                    "passed": 3,
                    "checks": [
                        {"n": 1, "scope": "ext_ok|17", "pass": True},
                        {"n": 2, "scope": "ext_bridge|17", "pass": True},
                        {"n": 3, "scope": "ext_missing|17", "pass": False},
                        {"n": 4, "scope": "ext_ready|17", "pass": True},
                    ],
                }
            ),
            encoding="utf-8",
        )

        res = validate_priority_actions(pa_path, sum_path, cc_path, cat, expected_row_count=4)
        rv = {r["key"]: r for r in res["rowsVerdicts"]["rows"]}
        c = res["summary"]["counts"]

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case(
            "build_compare_static_valid_actual_hold",
            rv["ext_ok|17"]["verdict"] == "STATIC_EVIDENCE_VALID_ACTUAL_HOLD"
            and rv["ext_ok|17"]["holdSubjectCount"] == 4
            and rv["ext_ok|17"]["missingActualFieldCount"] == 8,
            f"verdict={rv['ext_ok|17']['verdict']}, missing={rv['ext_ok|17']['missingActualFieldCount']}",
        )
        assert_case(
            "bridge_witness_5_hold_subjects",
            rv["ext_bridge|17"]["verdict"] == "STATIC_EVIDENCE_VALID_ACTUAL_HOLD"
            and "ACTUAL_BRIDGE_RUNTIME_EVIDENCE" in rv["ext_bridge|17"]["holdSubjects"]
            and rv["ext_bridge|17"]["holdSubjectCount"] == 5,
            f"holdSubjects={rv['ext_bridge|17']['holdSubjects']}",
        )
        assert_case(
            "deficient_row_catches_catalog_commit_crosscheck_contradiction",
            rv["ext_missing|17"]["verdict"] == "STATIC_EVIDENCE_DEFICIENT"
            and any("missing_public_catalog_identity" in d for d in rv["ext_missing|17"]["staticDeficiencies"])
            and any("invalid_or_missing_upstreamCommit" in d for d in rv["ext_missing|17"]["staticDeficiencies"])
            and any("failed_or_mismatched_crosscheck_ids" in d for d in rv["ext_missing|17"]["staticDeficiencies"])
            and any("ACTUAL_STATE_CONTRADICTION" in d for d in rv["ext_missing|17"]["staticDeficiencies"]),
            f"deficiencies={rv['ext_missing|17']['staticDeficiencies']}",
        )
        assert_case(
            "actual_ready_distinguished_from_hold",
            rv["ext_ready|17"]["verdict"] == "ACTUAL_READY_NO_HOLD"
            and rv["ext_ready|17"]["missingActualFieldCount"] == 0
            and rv["ext_ready|17"]["holdSubjectCount"] == 0,
            f"verdict={rv['ext_ready|17']['verdict']}",
        )
        assert_case(
            "overall_verdict_fails_on_deficiency",
            res["summary"]["overallVerdict"] == "FAIL_STATIC_DEFICIENCY_DETECTED",
            f"overall={res['summary']['overallVerdict']}",
        )
        assert_case(
            "verdict_count_totals_match_rows",
            c["staticEvidenceValidActualHold"] == 2
            and c["staticEvidenceDeficient"] == 1
            and c["actualReadyNoHold"] == 1,
            f"hold={c['staticEvidenceValidActualHold']}, def={c['staticEvidenceDeficient']}, ready={c['actualReadyNoHold']}",
        )
        assert_case(
            "extra_local_source_and_notice83_counted",
            c["byExtraLocalSource"].get("winflex") == 1 and c["byNotice83Overlap"].get("true") == 1,
            f"extra={c['byExtraLocalSource']}, notice83={c['byNotice83Overlap']}",
        )
        assert_case(
            "read_only_immutability_verified",
            res["summary"]["inputImmutabilityVerified"] is True,
            f"immutability={res['summary']['inputImmutabilityVerified']}",
        )

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.priority_actions_45_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the 45 priority action rows (PR #603) against existing public catalog & staging records only."
    )
    parser.add_argument("--self-test", action="store_true", help="Run built-in synthetic self-tests.")
    parser.add_argument("--priority-rows", type=Path, help="Path to PR #603 priority-actions-45.json.")
    parser.add_argument("--summary", type=Path, help="Path to PR #603 summary.json.")
    parser.add_argument("--crosscheck", type=Path, help="Path to PR #603 crosscheck-237.json.")
    parser.add_argument("--catalog-dir", type=Path, help="Path to read-only pgextwin/catalog clone.")
    parser.add_argument("--pr615-packet", type=Path, help="Optional path to PR #615 owner-ready-input-packet.json.")
    parser.add_argument("--out-dir", type=Path, help="Directory to write JSON results.")
    args = parser.parse_args()

    if args.self_test:
        st = run_self_test()
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "self-test.json").write_text(
                json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["passed"] else 1

    if not (args.priority_rows and args.summary and args.crosscheck and args.catalog_dir):
        parser.error("--priority-rows, --summary, --crosscheck, and --catalog-dir are required unless --self-test is set.")

    result = validate_priority_actions(
        args.priority_rows,
        args.summary,
        args.crosscheck,
        args.catalog_dir,
        pr615_packet_path=args.pr615_packet,
    )

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(
            json.dumps(result["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.out_dir / "rows-45-verdicts.json").write_text(
            json.dumps(result["rowsVerdicts"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.out_dir / "hold-breakdown.json").write_text(
            json.dumps(result["holdBreakdown"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    print(json.dumps(result["summary"]["counts"], ensure_ascii=False, indent=2))
    print("overallVerdict:", result["summary"]["overallVerdict"])
    print("inputImmutabilityVerified:", result["summary"]["inputImmutabilityVerified"])
    print("trackedInputFilesCount:", result["summary"]["trackedInputFilesCount"])
    return 0 if result["summary"]["counts"]["staticEvidenceDeficient"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
