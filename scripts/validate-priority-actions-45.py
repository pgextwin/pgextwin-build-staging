#!/usr/bin/env python3
"""
Read-only validator for the 45 priority action rows (PR #603 priority-actions-45.json),
cross-checked against PR #603 summary.json / crosscheck-237.json, PR #615
owner-ready-input-packet.json, and public pgextwin/catalog identities & packages.

Hardened (v2 cross-review fix):
- Strict format & value validation on ALL actual-execution fields (64-hex SHA-256,
  40-hex git commit, non-empty host intake, actualReviewResult=='PASS', positive int
  formalBindingCount>=1); rejects garbage/empty/FAIL values instead of false-accepting
  as ACTUAL_READY_NO_HOLD.
- Strict actual.state HOLD guard: any state != 'ACTUAL_COMPLETE' (or containing 'HOLD')
  can never be classified as ACTUAL_READY_NO_HOLD; flags HOLD-state contradictions.
- Strict sdkExpected.key == f'sdk:{pg_major}' binding and dependsOnProviderSlots
  existence + same-PG-major verification.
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


def is_positive_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 1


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
    all_row_keys: set[str] = {str(r.get("key", "")) for r in rows if isinstance(r, dict)}
    cc_map: dict[int, dict[str, Any]] = {
        int(c["n"]): c for c in crosscheck_doc.get("checks", []) if "n" in c
    }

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

    global_deficiencies: list[str] = []
    if len(rows) != expected_row_count:
        global_deficiencies.append(f"row_count_mismatch: expected {expected_row_count}, got {len(rows)}")
    seqs = [r.get("sequence") for r in rows]
    if seqs != list(range(1, len(rows) + 1)):
        global_deficiencies.append("sequence_not_contiguous_1_to_N")
    keys = [r.get("key") for r in rows]
    if len(set(keys)) != len(keys):
        global_deficiencies.append("duplicate_row_keys_detected")
    if summary_doc.get("units", {}).get("priorityActionRows") != len(rows):
        global_deficiencies.append("summary_row_count_mismatch")
    cc_total = crosscheck_doc.get("total", len(cc_map))
    cc_passed = crosscheck_doc.get("passed", sum(1 for c in cc_map.values() if c.get("pass") is True))
    if cc_total != len(cc_map) or cc_passed != cc_total:
        global_deficiencies.append("crosscheck_not_all_passed")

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

        # Public catalog cross-check
        if (catalog_dir / "identities" / f"{ext}.json").is_file():
            verified_evidence_fields.append(f"catalog:identities/{ext}.json")
        else:
            static_deficiencies.append(f"missing_public_catalog_identity:{ext}")
        if (catalog_dir / "packages" / f"{ext}.json").is_file():
            verified_evidence_fields.append(f"catalog:packages/{ext}.json")
        else:
            static_deficiencies.append(f"missing_public_catalog_package:{ext}")

        if is_hex40(row.get("upstreamCommit")):
            verified_evidence_fields.append("upstreamCommit")
        else:
            static_deficiencies.append("invalid_or_missing_upstreamCommit")

        if non_empty_str(row.get("upstreamRef")):
            verified_evidence_fields.append("upstreamRef")
        else:
            static_deficiencies.append("missing_upstreamRef")

        ps = row.get("proofSelection") or {}
        if non_empty_str(ps.get("manifestPath")) and is_hex64(ps.get("historicalVirtualSelectedManifestSha256")):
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
            # Hardened 630-D3: verify sdkExpected.key matches row's PG major
            if pg_major != "unknown" and sdk.get("key") != f"sdk:{pg_major}":
                static_deficiencies.append(f"sdkExpected_pg_major_mismatch:{sdk.get('key')}!=sdk:{pg_major}")
        else:
            static_deficiencies.append("invalid_or_incomplete_sdkExpected")

        for fld in ("plannedScope", "runtimePolicy", "buildAcceptance", "witnessAcceptance"):
            if non_empty_str(row.get(fld)):
                verified_evidence_fields.append(fld)
            else:
                static_deficiencies.append(f"missing_{fld}")
        runtime_policy_counts[str(row.get("runtimePolicy"))] += 1

        # Hardened 630-D3: validate dependsOnProviderSlots existence & same PG major
        dep_slots = list(row.get("dependsOnProviderSlots") or [])
        for dep in dep_slots:
            if not isinstance(dep, str) or "|" not in dep:
                static_deficiencies.append(f"malformed_provider_slot:{dep}")
                continue
            dep_ext, dep_pg = dep.split("|", 1)
            if dep_pg != pg_major:
                static_deficiencies.append(f"provider_slot_pg_major_mismatch:{dep}!={pg_major}")
            if dep not in all_row_keys and not (catalog_dir / "identities" / f"{dep_ext}.json").is_file():
                static_deficiencies.append(f"unknown_provider_slot:{dep}")

        if kind == "BUILD_COMPARE":
            por = row.get("priorOutputReference")
            if isinstance(por, dict) and is_hex64(por.get("outerSha256")) and is_hex64(por.get("innerSha256")):
                prior_output_ref_present_count += 1
                verified_evidence_fields.append("priorOutputReference")
            else:
                static_deficiencies.append("missing_or_invalid_priorOutputReference_for_BUILD_COMPARE")
        elif kind == "BRIDGE_WITNESS":
            if dep_slots and isinstance(row.get("selectedSdkEdge"), bool):
                verified_evidence_fields.append("dependsOnProviderSlots+selectedSdkEdge")
            else:
                static_deficiencies.append("missing_bridge_dependency_or_sdk_edge_for_BRIDGE_WITNESS")
        else:
            static_deficiencies.append(f"unknown_kind:{kind}")

        prc = row.get("priorReviewCandidate")
        if isinstance(prc, dict) and non_empty_str(prc.get("pr")) and non_empty_str(prc.get("joinState")):
            verified_evidence_fields.append("priorReviewCandidate")
            join_state_counts[str(prc.get("joinState"))] += 1
        else:
            static_deficiencies.append("missing_or_invalid_priorReviewCandidate")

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

        extra_keys = list(row.get("physicalExtraLocalSourceKeys") or [])
        if extra_keys:
            for ek in extra_keys:
                extra_local_source_counts[ek] += 1
        else:
            extra_local_source_counts["none"] += 1
        notice83_counts["true" if row.get("notice83Overlap") is True else "false"] += 1

        # Hardened 630-D1: strict format/value validation on ALL actual-execution fields
        actual = row.get("actual") or {}
        missing_actual_fields: list[str] = []

        def check_actual_field(field_label: str, val: Any, validator_fn, err_code: str) -> None:
            if val is None:
                missing_actual_fields.append(field_label)
                missing_actual_field_counts[field_label] += 1
            elif not validator_fn(val):
                static_deficiencies.append(f"invalid_actual_field:{err_code}")
                missing_actual_fields.append(f"{field_label}:INVALID")
                missing_actual_field_counts[field_label] += 1

        check_actual_field("proofSelection.finalEffectiveRecipeSha256", ps.get("finalEffectiveRecipeSha256"), is_hex64, "finalEffectiveRecipeSha256_not_hex64")
        check_actual_field("actual.sdkActualHostIntake", actual.get("sdkActualHostIntake"), non_empty_str, "sdkActualHostIntake_empty")
        check_actual_field("actual.privateCandidateHead", actual.get("privateCandidateHead"), is_hex40, "privateCandidateHead_not_hex40")
        check_actual_field("actual.workflowHead", actual.get("workflowHead"), is_hex40, "workflowHead_not_hex40")
        check_actual_field("actual.genuineApprovalSha256", actual.get("genuineApprovalSha256"), is_hex64, "genuineApprovalSha256_not_hex64")
        check_actual_field("actual.actualFinalPackageSha256", actual.get("actualFinalPackageSha256"), is_hex64, "actualFinalPackageSha256_not_hex64")
        check_actual_field("actual.actualReviewResult", actual.get("actualReviewResult"), lambda v: v == "PASS", "actualReviewResult_not_PASS")

        fb_cnt = actual.get("formalBindingCount")
        if fb_cnt == 0 or fb_cnt is None:
            missing_actual_fields.append("actual.formalBindingCount==0")
            missing_actual_field_counts["actual.formalBindingCount==0"] += 1
        elif not is_positive_int(fb_cnt):
            static_deficiencies.append(f"invalid_actual_field:formalBindingCount_invalid:{fb_cnt}")
            missing_actual_fields.append("actual.formalBindingCount:INVALID")
            missing_actual_field_counts["actual.formalBindingCount==0"] += 1

        hold_subjects = list(row.get("remainingSubjectKeys") or [])
        for hs in hold_subjects:
            hold_subject_counts[hs] += 1
        hold_subject_combo_counts["+".join(hold_subjects) if hold_subjects else "NONE"] += 1

        actual_state = actual.get("state")
        global_host_hold = bool(row.get("globalTrustedHostIntakeHoldApplies"))

        # Hardened 630-D2: bidirectional actual.state vs HOLD contradiction checks
        if actual_state != "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION" and missing_actual_fields:
            static_deficiencies.append(f"ACTUAL_STATE_CONTRADICTION:state={actual_state}_with_missing_actual_fields")
        if actual_state == "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION" and not (missing_actual_fields or hold_subjects or global_host_hold):
            static_deficiencies.append("ACTUAL_HOLD_STATE_CONTRADICTION:HOLD_state_with_no_hold_reasons")

        if static_deficiencies:
            verdict = "STATIC_EVIDENCE_DEFICIENT"
        elif (
            missing_actual_fields
            or hold_subjects
            or global_host_hold
            or actual_state != "ACTUAL_COMPLETE"
        ):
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
                "dependsOnProviderSlots": dep_slots,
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

    if global_deficiencies or verdict_counts["STATIC_EVIDENCE_DEFICIENT"] > 0:
        overall_verdict = "FAIL_STATIC_DEFICIENCY_DETECTED"
    elif verdict_counts["STATIC_EVIDENCE_VALID_ACTUAL_HOLD"] > 0:
        overall_verdict = "PASS_STATIC_EVIDENCE_45_OF_45_ACTUAL_ALL_HOLD"
    else:
        overall_verdict = "PASS_ALL_ACTUAL_READY"

    summary_out = {
        "schema": "pgextwin.priority_actions_45_validation_summary.v2",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-no-external-lookup",
        "overallVerdict": overall_verdict,
        "inputImmutabilityVerified": immutability_verified,
        "trackedInputFilesCount": len(pre_hashes),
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

    return {
        "summary": summary_out,
        "rowsVerdicts": {
            "schema": "pgextwin.priority_actions_45_row_verdicts.v2",
            "generatedAtUtc": summary_out["generatedAtUtc"],
            "totalRows": len(row_verdicts),
            "rows": row_verdicts,
        },
    }


def run_self_test() -> dict[str, Any]:
    """Run synthetic self-tests including adversarial false-acceptance counter-examples (630-D1/D2/D3)."""
    checks: list[dict[str, Any]] = []
    h40 = "a" * 40
    h64 = "b" * 64

    with tempfile.TemporaryDirectory(prefix="pa45_selftest_v2_") as tmp:
        root = Path(tmp)
        cat = root / "catalog"
        (cat / "identities").mkdir(parents=True)
        (cat / "packages").mkdir(parents=True)
        for ext in ("ext_ok", "ext_bridge", "ext_ready", "ext_bad_actual", "ext_hold_contra", "ext_bad_dep"):
            (cat / "identities" / f"{ext}.json").write_text("{}", encoding="utf-8")
            (cat / "packages" / f"{ext}.json").write_text("{}", encoding="utf-8")

        def make_row(seq: int, key: str, kind: str, check_ids: list[int], *, actual_ready: bool = False) -> dict[str, Any]:
            is_bridge = kind == "BRIDGE_WITNESS"
            pg = key.split("|")[1]
            return {
                "unit": "PRIORITY_ACTION_ROW",
                "key": key,
                "sequence": seq,
                "kind": kind,
                "upstreamCommit": h40,
                "upstreamRef": "v1.0.0",
                "plannedScope": f"scope-{seq}",
                "proofSelection": {
                    "manifestPath": f"extensions/{key.split('|')[0]}/extension.json",
                    "historicalVirtualSelectedManifestSha256": h64,
                    "latestSelectedDonorManifest": None,
                    "finalEffectiveRecipeSha256": h64 if actual_ready else None,
                },
                "sdkExpected": {
                    "key": f"sdk:{pg}",
                    "version": f"{pg}.12",
                    "filename": f"pg{pg}.zip",
                    "bytes": 1000,
                    "sha256": h64,
                    "entryCount": 100,
                },
                "physicalExtraLocalSourceKeys": ["winflex"] if seq == 1 else [],
                "globalTrustedHostIntakeHoldApplies": not actual_ready,
                "dependsOnProviderSlots": [f"ext_ok|{pg}"] if is_bridge else [],
                "selectedSdkEdge": is_bridge,
                "notice83Overlap": seq == 1,
                "priorOutputReference": None if is_bridge else {"outerSha256": h64, "innerSha256": h64},
                "priorReviewCandidate": {"pr": "556", "run": "123", "head": h40, "joinState": "BOUNDED_CANARY_AND_REPORTED_TRUE_REHASH_JOINED"},
                "runtimePolicy": "IF_MATERIAL_DIFFERENCE_OR_PRIOR_PROOF_NOT_BOUND",
                "buildAcceptance": "build criteria",
                "witnessAcceptance": "witness criteria",
                "preparation": {"state": "EXISTING_PREPARATION_SUFFICIENT", "preparedAt": ["#592"], "newIndependentClosureThisAudit": False, "checks": check_ids},
                "actual": {
                    "state": "ACTUAL_COMPLETE" if actual_ready else "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION",
                    "sdkActualHostIntake": "ok" if actual_ready else None,
                    "privateCandidateHead": h40 if actual_ready else None,
                    "workflowHead": h40 if actual_ready else None,
                    "genuineApprovalSha256": h64 if actual_ready else None,
                    "actualFinalPackageSha256": h64 if actual_ready else None,
                    "actualReviewResult": "PASS" if actual_ready else None,
                    "formalBindingCount": 1 if actual_ready else 0,
                },
                "remainingSubjectKeys": [] if actual_ready else (list(EXPECTED_HOLD_SUBJECTS_BASE) + (["ACTUAL_BRIDGE_RUNTIME_EVIDENCE"] if is_bridge else [])),
            }

        r1 = make_row(1, "ext_ok|17", "BUILD_COMPARE", [1])
        r2 = make_row(2, "ext_bridge|17", "BRIDGE_WITNESS", [2])
        r3 = make_row(3, "ext_ready|17", "BUILD_COMPARE", [3], actual_ready=True)

        # Counter-example 630-D1: garbage/FAIL actuals must NOT pass as ACTUAL_READY_NO_HOLD
        r4 = make_row(4, "ext_bad_actual|17", "BUILD_COMPARE", [4], actual_ready=True)
        r4["proofSelection"]["finalEffectiveRecipeSha256"] = "not-a-sha"
        r4["actual"]["sdkActualHostIntake"] = ""
        r4["actual"]["privateCandidateHead"] = "TBD"
        r4["actual"]["actualReviewResult"] = "FAIL"
        r4["actual"]["formalBindingCount"] = -1

        # Counter-example 630-D2: HOLD state with non-nulls and empty holdSubjects must NOT pass as ACTUAL_READY_NO_HOLD
        r5 = make_row(5, "ext_hold_contra|17", "BUILD_COMPARE", [5], actual_ready=True)
        r5["actual"]["state"] = "HOLD_UNSUPPLIED_ACTUAL_FINAL_DECISION"

        # Counter-example 630-D3: cross-PG-major provider slot + sdkExpected.key mismatch
        r6 = make_row(6, "ext_bad_dep|16", "BRIDGE_WITNESS", [6])
        r6["dependsOnProviderSlots"] = ["ext_ok|15", "nonexistent_ext|16"]
        r6["sdkExpected"]["key"] = "sdk:19"

        rows = [r1, r2, r3, r4, r5, r6]
        pa_path = root / "pa.json"
        sum_path = root / "summary.json"
        cc_path = root / "cc.json"
        pa_path.write_text(json.dumps({"schema": "test", "rows": rows}), encoding="utf-8")
        sum_path.write_text(json.dumps({"units": {"priorityActionRows": 6}, "diagnostic": 296, "repairPending": 0, "formalBindingCount": 0, "dispatchCount": 0}), encoding="utf-8")
        cc_path.write_text(json.dumps({"total": 6, "passed": 6, "checks": [{"n": i + 1, "scope": r["key"], "pass": True} for i, r in enumerate(rows)]}), encoding="utf-8")

        res = validate_priority_actions(pa_path, sum_path, cc_path, cat, expected_row_count=6)
        rv = {r["key"]: r for r in res["rowsVerdicts"]["rows"]}

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case("build_compare_hold", rv["ext_ok|17"]["verdict"] == "STATIC_EVIDENCE_VALID_ACTUAL_HOLD", rv["ext_ok|17"]["verdict"])
        assert_case("bridge_witness_hold", rv["ext_bridge|17"]["verdict"] == "STATIC_EVIDENCE_VALID_ACTUAL_HOLD", rv["ext_bridge|17"]["verdict"])
        assert_case("valid_actual_ready", rv["ext_ready|17"]["verdict"] == "ACTUAL_READY_NO_HOLD", rv["ext_ready|17"]["verdict"])
        assert_case(
            "rejects_630_D1_garbage_and_FAIL_actuals",
            rv["ext_bad_actual|17"]["verdict"] == "STATIC_EVIDENCE_DEFICIENT"
            and any("actualReviewResult_not_PASS" in d for d in rv["ext_bad_actual|17"]["staticDeficiencies"])
            and any("formalBindingCount_invalid" in d for d in rv["ext_bad_actual|17"]["staticDeficiencies"]),
            f"def={rv['ext_bad_actual|17']['staticDeficiencies']}",
        )
        assert_case(
            "rejects_630_D2_hold_state_contradiction",
            rv["ext_hold_contra|17"]["verdict"] == "STATIC_EVIDENCE_DEFICIENT"
            and any("ACTUAL_HOLD_STATE_CONTRADICTION" in d for d in rv["ext_hold_contra|17"]["staticDeficiencies"]),
            f"def={rv['ext_hold_contra|17']['staticDeficiencies']}",
        )
        assert_case(
            "rejects_630_D3_cross_pg_provider_and_sdk_mismatch",
            rv["ext_bad_dep|16"]["verdict"] == "STATIC_EVIDENCE_DEFICIENT"
            and any("sdkExpected_pg_major_mismatch" in d for d in rv["ext_bad_dep|16"]["staticDeficiencies"])
            and any("provider_slot_pg_major_mismatch" in d for d in rv["ext_bad_dep|16"]["staticDeficiencies"])
            and any("unknown_provider_slot" in d for d in rv["ext_bad_dep|16"]["staticDeficiencies"]),
            f"def={rv['ext_bad_dep|16']['staticDeficiencies']}",
        )
        assert_case("read_only_immutability", res["summary"]["inputImmutabilityVerified"] is True, str(res["summary"]["inputImmutabilityVerified"]))

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.priority_actions_45_selftest.v2",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the 45 priority action rows (v2 hardened).")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--priority-rows", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--crosscheck", type=Path)
    parser.add_argument("--catalog-dir", type=Path)
    parser.add_argument("--pr615-packet", type=Path)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()

    if args.self_test:
        st = run_self_test()
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "self-test.json").write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["passed"] else 1

    if not (args.priority_rows and args.summary and args.crosscheck and args.catalog_dir):
        parser.error("--priority-rows, --summary, --crosscheck, and --catalog-dir are required unless --self-test is set.")

    result = validate_priority_actions(
        args.priority_rows, args.summary, args.crosscheck, args.catalog_dir, pr615_packet_path=args.pr615_packet
    )
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(json.dumps(result["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out_dir / "rows-45-verdicts.json").write_text(json.dumps(result["rowsVerdicts"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"]["counts"], ensure_ascii=False, indent=2))
    print("overallVerdict:", result["summary"]["overallVerdict"])
    return 0 if result["summary"]["counts"]["staticEvidenceDeficient"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
