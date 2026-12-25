#!/usr/bin/env python3
"""
Hardened v2 read-only mechanical boundary validator for PR #631 true blockers
in categories `implementation-missing` (HOLD-IMPL-03) and `live-check`
(HOLD-LIVE-01, HOLD-LIVE-02).

Hardened against 8 false-acceptance defects (M01, M03, M04, M05, M07, M08, M09, M10)
reproduced in adversarial cross-audit of PR #642 v1:
  - M01: Detect duplicate canonicalHoldId in #631 trueFormalIntegrationBlockers
  - M03: Reject #635 FINAL_CLOSURE_COMPLETE / #618 newRuntimeRuns>0 contradicting #620/#626=0
  - M04: Reject #619 liveNetshExecuted=True while windowsHostObserved=False
  - M05: Strictly validate non-negative int (no bool/str/neg) on #619 & #622 offline count fields
  - M07: Reject #630 ACTUAL_BRIDGE_RUNTIME_EVIDENCE empty/truncated affectedKeys (require >=1)
  - M08: Validate pr_manifest draft PR state==OPEN, isDraft==True, 40-hex headRefOid, non-empty allFiles
  - M09: Reject #635 non-empty globalDeficiencies, graphClosure.cycleNodes, or duplicateEdgeKeys
  - M10: Reject #619 productionCodeMutated=True (while guard unapplied) & baseline tamper (diagnosticSlots!=296, repairPendingSlots!=0)

Strictly read-only against existing staging records and public catalog.
Does NOT touch dot's PRs (#628/#629/#632/#636/#638/#643).
Verifies SHA-256 immutability of all input files before and after execution.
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
REQUIRED_IMPL_LIVE_BLOCKERS = {
    "HOLD-IMPL-03": "implementation-missing",
    "HOLD-LIVE-01": "live-check",
    "HOLD-LIVE-02": "live-check",
}
REQUIRED_OFFLINE_DRAFT_PRS = (616, 617, 618, 619, 620, 622, 626)


def is_non_negative_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def is_positive_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val > 0


def is_valid_git_sha40(val: Any) -> bool:
    return isinstance(val, str) and bool(HEX40_RE.match(val))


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


def validate_impl_live_boundary(
    *,
    pr631_holds_path: Path,
    pr_manifest_path: Path,
    pr618_offline_path: Path,
    pr619_summary_path: Path,
    pr620_offline_path: Path,
    pr622_pgport_path: Path,
    pr626_cross_path: Path,
    pr630_hold_path: Path,
    pr635_summary_path: Path,
    pr635_edges_path: Path,
    public_catalog_extensions_dir: Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    tracked_named = [
        ("pr631_deduplicated_holds", pr631_holds_path),
        ("pr_manifest_616_630", pr_manifest_path),
        ("pr618_offline_results", pr618_offline_path),
        ("pr619_summary", pr619_summary_path),
        ("pr620_offline_results", pr620_offline_path),
        ("pr622_pgport_cross", pr622_pgport_path),
        ("pr626_cross_offline", pr626_cross_path),
        ("pr630_hold_breakdown", pr630_hold_path),
        ("pr635_summary", pr635_summary_path),
        ("pr635_edges_28", pr635_edges_path),
    ]
    tracked_files = [p for _, p in tracked_named]
    pre_hashes = {lbl: sha256_file(p) for lbl, p in tracked_named if p.is_file()}
    deficiencies: list[str] = []

    for p in tracked_files:
        if not p.is_file():
            deficiencies.append(f"missing_required_input:{p.name}")

    if deficiencies:
        return (
            {
                "schema": "pgextwin.impl_live_boundary_summary.v2",
                "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "overallVerdict": "FAIL_INPUT_DEFICIENCY",
                "deficiencies": deficiencies,
                "inputImmutabilityVerified": False,
            },
            {"schema": "pgextwin.impl_live_boundary_items.v2", "items": []},
        )

    pr631 = load_json(pr631_holds_path)
    pr_manifest = load_json(pr_manifest_path)
    pr618 = load_json(pr618_offline_path)
    pr619 = load_json(pr619_summary_path)
    pr620 = load_json(pr620_offline_path)
    pr622 = load_json(pr622_pgport_path)
    pr626 = load_json(pr626_cross_path)
    pr630_hold = load_json(pr630_hold_path)
    pr635_sum = load_json(pr635_summary_path)
    pr635_edges_doc = load_json(pr635_edges_path)

    # 1. Verify #631 true blockers include exact implementation-missing (1) + live-check (2) with NO duplicates (M01)
    true_blockers = pr631.get("trueFormalIntegrationBlockers") or []
    all_blocker_ids = [norm_key(b.get("canonicalHoldId", "")) for b in true_blockers if isinstance(b, dict)]
    dup_blockers = sorted(k for k, c in Counter(all_blocker_ids).items() if c > 1)
    if dup_blockers:
        deficiencies.append(f"pr631_duplicate_blocker_ids:{dup_blockers}")

    found_entries = [
        (b.get("canonicalHoldId"), b.get("category"))
        for b in true_blockers
        if isinstance(b, dict)
        and b.get("blocksFormalIntegration") is True
        and b.get("category") in ("implementation-missing", "live-check")
    ]
    found_map = dict(found_entries)
    if len(found_entries) != len(found_map) or found_map != REQUIRED_IMPL_LIVE_BLOCKERS:
        deficiencies.append(f"pr631_impl_live_blockers_mismatch:got={found_entries}")

    # 2. Verify governance counters (strict int, no bool, zero formal/dispatch) (M10)
    for label, doc, fb_key, disp_key in (
        ("pr618", pr618, "formalBindingCount", "dispatches"),
        ("pr620", pr620, "formalBindingCount", "dispatches"),
        ("pr622", pr622, "formalBindingCount", "dispatches"),
        ("pr626", pr626, "formalBindingCount", "dispatches"),
    ):
        fb = doc.get(fb_key)
        disp = doc.get(disp_key)
        if not (is_non_negative_int(fb) and is_non_negative_int(disp)):
            deficiencies.append(f"governance_non_int_or_bool:{label}")
        elif fb != 0 or disp != 0:
            deficiencies.append(f"governance_nonzero:{label}:fb={fb},disp={disp}")

    pr619_gov = pr619.get("governance") or {}
    if not is_non_negative_int(pr619_gov.get("formalBindingSlots")):
        deficiencies.append("pr619_non_int_or_bool:formalBindingSlots")
    elif pr619_gov.get("formalBindingSlots") != 0:
        deficiencies.append(f"pr619_nonzero_formalBindingSlots:{pr619_gov.get('formalBindingSlots')}")

    if "diagnosticSlots" in pr619_gov:
        ds = pr619_gov.get("diagnosticSlots")
        if not is_non_negative_int(ds) or ds != 296:
            deficiencies.append(f"pr619_diagnosticSlots_baseline_mismatch:{ds}")
    if "repairPendingSlots" in pr619_gov:
        rp = pr619_gov.get("repairPendingSlots")
        if not is_non_negative_int(rp) or rp != 0:
            deficiencies.append(f"pr619_repairPendingSlots_baseline_mismatch:{rp}")

    # Public catalog check
    public_catalog_exts: set[str] = set()
    if public_catalog_extensions_dir.is_dir():
        for ext_json in public_catalog_extensions_dir.glob("*/extension.json"):
            if ext_json.is_file():
                public_catalog_exts.add(ext_json.parent.name)
    else:
        deficiencies.append("missing_public_catalog_extensions_dir")

    items: list[dict[str, Any]] = []

    # =========================================================================
    # BLOCKER 1: HOLD-IMPL-03 (implementation-missing) (M08, M10 hardened)
    # =========================================================================
    if not isinstance(pr_manifest, list):
        deficiencies.append("pr_manifest_not_list")
        pr_manifest = []
    manifest_by_num: dict[int, dict[str, Any]] = {}
    for entry in pr_manifest:
        num = entry.get("number")
        if is_non_negative_int(num):
            if num in manifest_by_num:
                deficiencies.append(f"pr_manifest_duplicate_number:{num}")
            manifest_by_num[num] = entry

    for pr_num in REQUIRED_OFFLINE_DRAFT_PRS:
        entry = manifest_by_num.get(pr_num)
        if not entry:
            deficiencies.append(f"pr_manifest_missing_required_pr:{pr_num}")
            continue
        is_draft = entry.get("isDraft")
        state = entry.get("state")
        head_oid = entry.get("headRefOid")
        all_files = entry.get("allFiles")
        if not isinstance(is_draft, bool) or not isinstance(state, str):
            deficiencies.append(f"pr_manifest_invalid_state_or_draft:{pr_num}")
            continue
        if state != "OPEN" or is_draft is not True:
            deficiencies.append(f"pr_manifest_not_open_draft:{pr_num}:state={state},isDraft={is_draft}")
        if not is_valid_git_sha40(head_oid):
            deficiencies.append(f"pr_manifest_invalid_head_sha40:{pr_num}")
        if not isinstance(all_files, list) or len(all_files) == 0:
            deficiencies.append(f"pr_manifest_empty_files:{pr_num}")
        items.append(
            {
                "blockerId": "HOLD-IMPL-03",
                "blockerCategory": "implementation-missing",
                "unitId": f"IMPL-OFFLINE-PR{pr_num}",
                "classification": "OFFLINE_IMPLEMENTABLE_AND_VERIFIABLE",
                "offlineCompletable": True,
                "liveEnvRequired": False,
                "observedStatus": f"state={state}, isDraft={is_draft}, files={len(all_files) if isinstance(all_files, list) else 0}",
                "rationale": f"Draft PR #{pr_num} ({entry.get('headRefName')}) implements and self-tests candidate verifier/manifest offline without live host or private repo mutation.",
                "evidenceSources": [f"PR #{pr_num} ({head_oid})"],
            }
        )

    pr619_policy = pr619.get("policy") or {}
    prod_mutated = pr619_policy.get("productionCodeMutated")
    guard_readiness = pr619_gov.get("repositoryGuardReadiness")
    if not isinstance(prod_mutated, bool):
        deficiencies.append("pr619_non_bool:productionCodeMutated")
    elif prod_mutated is True:
        deficiencies.append("pr619_unexpected_productionCodeMutated_true")

    pr619_counts = pr619.get("counts") or {}
    # M05 hardened: validate ALL offline scan count fields as strict non-negative ints
    for k in (
        "smokeFilesScanned",
        "entryScriptsScannedWithPgPort",
        "metadataRowsTotal",
        "entryScriptsMissingDynamicGuard",
        "smokeFilesWithLocalFallback",
        "metadataRowsFailedDynamicRange",
    ):
        if not is_non_negative_int(pr619_counts.get(k)):
            deficiencies.append(f"pr619_non_int_or_bool:{k}")

    items.append(
        {
            "blockerId": "HOLD-IMPL-03",
            "blockerCategory": "implementation-missing",
            "unitId": "IMPL-LIVE-PRIVATE-WORKFLOW-INTEGRATION",
            "classification": "LIVE_OR_PRIVATE_ENV_REQUIRED",
            "offlineCompletable": False,
            "liveEnvRequired": True,
            "observedStatus": "mergedPRs=0, formalBinding=0/296, draftProposalsUnmerged",
            "rationale": "Merging and applying approved candidate verifiers and manifests into the authorized private formal workflow requires owner authorization and private repository integration.",
            "evidenceSources": ["PR #631 (HOLD-IMPL-03)", "pr_manifest_616_630.json"],
        }
    )
    items.append(
        {
            "blockerId": "HOLD-IMPL-03",
            "blockerCategory": "implementation-missing",
            "unitId": "IMPL-LIVE-PGPORT-PRIVATE-GUARD-APPLY",
            "classification": "LIVE_OR_PRIVATE_ENV_REQUIRED",
            "offlineCompletable": False,
            "liveEnvRequired": True,
            "observedStatus": (
                f"productionCodeMutated={prod_mutated}, repositoryGuardReadiness={guard_readiness}, "
                f"entryMissing={pr619_counts.get('entryScriptsMissingDynamicGuard')}, "
                f"localFallback={pr619_counts.get('smokeFilesWithLocalFallback')}, "
                f"metadataDynamicFailed={pr619_counts.get('metadataRowsFailedDynamicRange')}"
            ),
            "rationale": "Applying PGPORT dynamic-range guard fixes to private/production entry scripts, smoke files, and metadata rows requires authorized repository mutation.",
            "evidenceSources": ["PR #619 (summary.json)", "PR #622 (pgport-cross-offline-results.json)"],
        }
    )

    # =========================================================================
    # BLOCKER 2: HOLD-LIVE-01 (live-check — runtime & 28-edge bridge witness)
    # =========================================================================
    # M09 hardened: check globalDeficiencies, cycleNodes, duplicateEdgeKeys
    gc = pr635_sum.get("graphClosure")
    dag_ok = gc.get("dagAcyclic") if isinstance(gc, dict) else pr635_sum.get("dagAcyclic")
    if dag_ok is not True:
        deficiencies.append(f"pr635_dag_not_acyclic:{dag_ok}")
    if isinstance(gc, dict):
        if gc.get("cycleNodes"):
            deficiencies.append(f"pr635_nonzero_cycleNodes:{gc.get('cycleNodes')}")
        if gc.get("duplicateEdgeKeys"):
            deficiencies.append(f"pr635_nonzero_duplicateEdgeKeys:{gc.get('duplicateEdgeKeys')}")
    if pr635_sum.get("globalDeficiencies"):
        deficiencies.append(f"pr635_nonzero_globalDeficiencies:{pr635_sum.get('globalDeficiencies')}")
    if pr635_sum.get("inputImmutabilityVerified") is not True:
        deficiencies.append(f"pr635_immutability_not_verified:{pr635_sum.get('inputImmutabilityVerified')}")

    pr635_edges = pr635_edges_doc.get("edges") if isinstance(pr635_edges_doc, dict) else pr635_edges_doc
    if not isinstance(pr635_edges, list) or len(pr635_edges) == 0:
        deficiencies.append("pr635_edges_missing_or_empty")
        pr635_edges = []

    pr635_counts = pr635_sum.get("counts") or {}
    pr635_target = pr635_counts.get("targetEdges")
    pr635_fc = pr635_counts.get("finalClosureComplete")
    pr635_hold = pr635_counts.get("staticClosureValidActualHold")
    pr635_def = pr635_counts.get("staticOrGraphDeficient")
    if not all(is_non_negative_int(x) for x in (pr635_target, pr635_fc, pr635_hold, pr635_def)):
        deficiencies.append("pr635_non_int_or_bool_counts")
    else:
        edge_fc = sum(1 for e in pr635_edges if e.get("verdict") == "FINAL_CLOSURE_COMPLETE")
        edge_hold = sum(1 for e in pr635_edges if e.get("verdict") == "STATIC_CLOSURE_VALID_ACTUAL_HOLD")
        edge_def = sum(1 for e in pr635_edges if e.get("verdict") == "STATIC_OR_GRAPH_DEFICIENT")
        if pr635_target != len(pr635_edges):
            deficiencies.append(f"pr635_target_edge_count_mismatch:target={pr635_target},got={len(pr635_edges)}")
        if (pr635_fc, pr635_hold, pr635_def) != (edge_fc, edge_hold, edge_def):
            deficiencies.append("pr635_summary_edge_count_mismatch")
        if pr635_def != 0:
            deficiencies.append(f"pr635_nonzero_deficiencies:{pr635_def}")

    dup_edges = sorted(k for k, c in Counter(norm_key(e.get("key", "")) for e in pr635_edges).items() if c > 1)
    if dup_edges:
        deficiencies.append(f"pr635_duplicate_edge_keys:{dup_edges}")

    # M03 hardened: bidirectional cross-consistency between #618/#620/#626/#635
    new_rt_runs = pr618.get("newRuntimeRuns")
    if not is_non_negative_int(new_rt_runs):
        deficiencies.append("pr618_non_int_or_bool:newRuntimeRuns")
    p620_pos = pr620.get("actualFinalPositiveExecution")
    p626_pos = pr626.get("actualFinalPositiveExecution")
    p626_rev = pr626.get("actualFinalReviewableEdges")
    if not isinstance(p620_pos, bool) or not isinstance(p626_pos, bool) or not is_non_negative_int(p626_rev):
        deficiencies.append("pr620_or_pr626_invalid_actual_flags")
    else:
        if (p620_pos or p626_pos or p626_rev > 0) and pr635_fc == 0:
            deficiencies.append("pr620_pr626_contradicts_pr635_zero_final_closure")
        if is_non_negative_int(pr635_fc) and pr635_fc > 0 and (not p620_pos or not p626_pos or p626_rev == 0):
            deficiencies.append(
                f"pr635_final_closure_contradicts_pr620_pr626:pr635_fc={pr635_fc},p620={p620_pos},p626={p626_pos},p626_rev={p626_rev}"
            )
        if is_non_negative_int(new_rt_runs) and new_rt_runs > 0 and (not p620_pos and not p626_pos and p626_rev == 0):
            deficiencies.append(
                f"pr618_newRuntimeRuns_contradicts_pr620_pr626:newRuntimeRuns={new_rt_runs},p620={p620_pos},p626_rev={p626_rev}"
            )

    bridge_live_allowed = (
        is_non_negative_int(new_rt_runs)
        and new_rt_runs > 0
        and p620_pos is True
        and p626_pos is True
        and is_non_negative_int(p626_rev)
        and p626_rev > 0
    )

    for edge in pr635_edges:
        ekey = edge.get("key", "")
        consumer_ext = edge.get("consumer", "").split("|")[0]
        in_cat = consumer_ext in public_catalog_exts
        verdict = edge.get("verdict")
        missing_actual = edge.get("missingActualFields") or []
        if not in_cat:
            deficiencies.append(f"bridge_consumer_missing_from_public_catalog:{consumer_ext}")

        items.append(
            {
                "blockerId": "HOLD-LIVE-01",
                "blockerCategory": "live-check",
                "unitId": f"BRIDGE-OFFLINE-PRECHECK:{ekey}",
                "classification": "OFFLINE_VERIFIABLE_ONLY",
                "offlineCompletable": True,
                "liveEnvRequired": False,
                "observedStatus": f"pr635_verdict={verdict}, inPublicCatalog={in_cat}, dagAcyclic={dag_ok}",
                "rationale": "Static DAG acyclicity, linked crosschecks, catalog manifest presence, and historical read-only replay are verifiable offline.",
                "evidenceSources": ["PR #635 (edges-28-verdicts.json)", "PR #620 (HISTORICAL_READ_ONLY)", "repo_build_ro"],
            }
        )
        live_done = bridge_live_allowed and verdict == "FINAL_CLOSURE_COMPLETE" and len(missing_actual) == 0
        items.append(
            {
                "blockerId": "HOLD-LIVE-01",
                "blockerCategory": "live-check",
                "unitId": f"BRIDGE-LIVE-RUNTIME:{ekey}",
                "classification": "LIVE_ENV_OBSERVED" if live_done else "LIVE_ENV_REQUIRED",
                "offlineCompletable": False,
                "liveEnvRequired": True,
                "observedStatus": f"pr635_verdict={verdict}, missingActualFields={missing_actual}, newRuntimeRuns={new_rt_runs}",
                "rationale": "Actual final provider/SDK install map and consumer before/after runtime witness require live Windows PostgreSQL execution.",
                "evidenceSources": ["PR #635 (edges-28-verdicts.json)", "PR #618 (newRuntimeRuns=0)", "PR #626"],
            }
        )

    # M07 hardened: require non-empty ACTUAL_BRIDGE_RUNTIME_EVIDENCE affectedKeys (affectedRowCount >= 1)
    hold_subjects = pr630_hold.get("holdSubjects") or []
    rt_subj = next((s for s in hold_subjects if s.get("subject") == "ACTUAL_BRIDGE_RUNTIME_EVIDENCE"), None)
    if not rt_subj:
        deficiencies.append("pr630_missing_ACTUAL_BRIDGE_RUNTIME_EVIDENCE_subject")
    else:
        aff_cnt = rt_subj.get("affectedRowCount")
        aff_keys = rt_subj.get("affectedKeys")
        if not is_positive_int(aff_cnt) or not isinstance(aff_keys, list) or len(aff_keys) == 0 or aff_cnt != len(aff_keys):
            deficiencies.append(
                f"pr630_runtime_subject_count_or_empty_mismatch:count={aff_cnt},len={len(aff_keys) if isinstance(aff_keys, list) else -1}"
            )
            aff_keys = aff_keys if isinstance(aff_keys, list) else []
        dup_rt = sorted(k for k, c in Counter(norm_key(x) for x in aff_keys).items() if c > 1)
        if dup_rt:
            deficiencies.append(f"pr630_runtime_subject_duplicate_keys:{dup_rt}")
        for rkey in aff_keys:
            ext = rkey.split("|")[0]
            if ext not in public_catalog_exts:
                deficiencies.append(f"pr630_runtime_row_missing_from_public_catalog:{ext}")
            items.append(
                {
                    "blockerId": "HOLD-LIVE-01",
                    "blockerCategory": "live-check",
                    "unitId": f"PRIORITY-LIVE-RUNTIME:{rkey}",
                    "classification": "LIVE_ENV_REQUIRED",
                    "offlineCompletable": False,
                    "liveEnvRequired": True,
                    "observedStatus": f"pr630_subject=ACTUAL_BRIDGE_RUNTIME_EVIDENCE, pr618_newRuntimeRuns={new_rt_runs}",
                    "rationale": "Bounded conditional runtime witness for this priority row requires live Windows PostgreSQL execution.",
                    "evidenceSources": ["PR #630 (hold-breakdown.json)", "PR #618 (newRuntimeRuns=0)"],
                }
            )

    # =========================================================================
    # BLOCKER 3: HOLD-LIVE-02 (live-check — Windows host netsh/bind/PG start)
    # =========================================================================
    win_obs_619 = pr619_policy.get("windowsHostObserved")
    netsh_619 = pr619_policy.get("liveNetshExecuted")
    win_obs_622 = pr622.get("actualWindowsHostObserved")
    bind_622 = pr622.get("actualBindPerformed")
    pgstart_622 = pr622.get("actualPGStart")
    snap_fix_622 = pr622.get("609HostSnapshotPolicyFixtures")
    num_cases_622 = pr622.get("619AdditionalNumericCases")

    # M05 hardened: validate #622 fixture/numeric counts as strict positive ints
    if not is_positive_int(snap_fix_622):
        deficiencies.append(f"pr622_non_positive_int:609HostSnapshotPolicyFixtures={snap_fix_622}")
    if not is_positive_int(num_cases_622):
        deficiencies.append(f"pr622_non_positive_int:619AdditionalNumericCases={num_cases_622}")

    # M04 hardened: reject liveNetshExecuted=True when windowsHostObserved=False
    if not (isinstance(win_obs_619, bool) and isinstance(netsh_619, bool) and isinstance(win_obs_622, bool)):
        deficiencies.append("pgport_non_bool_observation_flags")
    else:
        if win_obs_619 != win_obs_622:
            deficiencies.append(f"pgport_windows_observed_contradiction:pr619={win_obs_619},pr622={win_obs_622}")
        if netsh_619 is True and win_obs_619 is False:
            deficiencies.append("pr619_liveNetshExecuted_without_windowsHostObserved")

    if not (is_non_negative_int(bind_622) and is_non_negative_int(pgstart_622)):
        deficiencies.append("pr622_non_int_or_bool_bind_or_pgstart")
    elif (bind_622 > 0 or pgstart_622 > 0) and win_obs_622 is False:
        deficiencies.append(f"pr622_bind_or_pgstart_without_windows_host:bind={bind_622},pgstart={pgstart_622}")

    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-OFFLINE-STATIC-SCAN",
            "classification": "OFFLINE_VERIFIABLE_ONLY",
            "offlineCompletable": True,
            "liveEnvRequired": False,
            "observedStatus": (
                f"smokeFilesScanned={pr619_counts.get('smokeFilesScanned')}, "
                f"entryScriptsScannedWithPgPort={pr619_counts.get('entryScriptsScannedWithPgPort')}, "
                f"metadataRowsTotal={pr619_counts.get('metadataRowsTotal')}"
            ),
            "rationale": "Static PGPORT reference, fallback, and dynamic-range metadata checks are fully verifiable offline.",
            "evidenceSources": ["PR #619 (summary.json)"],
        }
    )
    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-OFFLINE-HOST-SNAPSHOT-FIXTURES",
            "classification": "OFFLINE_VERIFIABLE_ONLY",
            "offlineCompletable": True,
            "liveEnvRequired": False,
            "observedStatus": f"609HostSnapshotPolicyFixtures={snap_fix_622}",
            "rationale": "Saved host-snapshot policy fixture tests are verifiable offline without live Windows execution.",
            "evidenceSources": ["PR #622 (pgport-cross-offline-results.json)"],
        }
    )
    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-OFFLINE-NUMERIC-BOUNDARY-CASES",
            "classification": "OFFLINE_VERIFIABLE_ONLY",
            "offlineCompletable": True,
            "liveEnvRequired": False,
            "observedStatus": f"619AdditionalNumericCases={num_cases_622}",
            "rationale": "Numeric TCP port-range boundary and AST/parser regression cases are verifiable offline.",
            "evidenceSources": ["PR #622 (pgport-cross-offline-results.json)"],
        }
    )

    netsh_done = (win_obs_619 is True) and (netsh_619 is True) and (win_obs_622 is True)
    bind_done = is_non_negative_int(bind_622) and bind_622 > 0 and (win_obs_622 is True)
    pgstart_done = is_non_negative_int(pgstart_622) and pgstart_622 > 0 and (win_obs_622 is True)

    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-LIVE-WINDOWS-NETSH-EXCLUDED-RANGE",
            "classification": "LIVE_ENV_OBSERVED" if netsh_done else "LIVE_ENV_REQUIRED",
            "offlineCompletable": False,
            "liveEnvRequired": True,
            "observedStatus": f"pr619.windowsHostObserved={win_obs_619}, pr619.liveNetshExecuted={netsh_619}, pr622.actualWindowsHostObserved={win_obs_622}",
            "rationale": "Observing actual Windows dynamic & Hyper-V/WinNAT excluded TCP port ranges via netsh requires live Windows host execution.",
            "evidenceSources": ["PR #619 (summary.json)", "PR #622 (pgport-cross-offline-results.json)"],
        }
    )
    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-LIVE-WINDOWS-TCP-BIND",
            "classification": "LIVE_ENV_OBSERVED" if bind_done else "LIVE_ENV_REQUIRED",
            "offlineCompletable": False,
            "liveEnvRequired": True,
            "observedStatus": f"pr622.actualBindPerformed={bind_622}, pr622.actualWindowsHostObserved={win_obs_622}",
            "rationale": "Confirming actual Windows TCP socket bind on candidate non-dynamic port requires live Windows host execution.",
            "evidenceSources": ["PR #622 (pgport-cross-offline-results.json)"],
        }
    )
    items.append(
        {
            "blockerId": "HOLD-LIVE-02",
            "blockerCategory": "live-check",
            "unitId": "PGPORT-LIVE-WINDOWS-PG-START",
            "classification": "LIVE_ENV_OBSERVED" if pgstart_done else "LIVE_ENV_REQUIRED",
            "offlineCompletable": False,
            "liveEnvRequired": True,
            "observedStatus": f"pr622.actualPGStart={pgstart_622}, pr622.actualWindowsHostObserved={win_obs_622}",
            "rationale": "Confirming actual Windows PostgreSQL startup (pg_ctl/postgres.exe) on selected PGPORT requires live Windows host execution.",
            "evidenceSources": ["PR #622 (pgport-cross-offline-results.json)"],
        }
    )

    # Post-hash immutability check
    post_hashes = {lbl: sha256_file(p) for lbl, p in tracked_named if p.is_file()}
    immutability_ok = pre_hashes == post_hashes
    if not immutability_ok:
        deficiencies.append("input_file_sha256_mutated_during_execution")

    def summarize(subset: list[dict[str, Any]]) -> dict[str, int]:
        return {
            "total": len(subset),
            "offlineImplementableOrVerifiable": sum(1 for x in subset if x["offlineCompletable"]),
            "liveOrPrivateEnvRequiredPending": sum(
                1 for x in subset if x["liveEnvRequired"] and x["classification"] in ("LIVE_ENV_REQUIRED", "LIVE_OR_PRIVATE_ENV_REQUIRED")
            ),
            "liveEnvObserved": sum(1 for x in subset if x["classification"] == "LIVE_ENV_OBSERVED"),
        }

    by_blocker = {
        bid: summarize([x for x in items if x["blockerId"] == bid])
        for bid in ("HOLD-IMPL-03", "HOLD-LIVE-01", "HOLD-LIVE-02")
    }
    by_category = {
        cat: summarize([x for x in items if x["blockerCategory"] == cat])
        for cat in ("implementation-missing", "live-check")
    }
    overall = summarize(items)

    blockers_closable_offline = (
        0
        if deficiencies
        else sum(
            1
            for bid in ("HOLD-IMPL-03", "HOLD-LIVE-01", "HOLD-LIVE-02")
            if by_blocker[bid]["liveOrPrivateEnvRequiredPending"] == 0 and by_blocker[bid]["total"] > 0
        )
    )
    blockers_requiring_live = 3 - blockers_closable_offline

    if deficiencies:
        overall_verdict = "FAIL_VALIDATION_DEFICIENCY"
    elif overall["liveOrPrivateEnvRequiredPending"] > 0:
        overall_verdict = "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV"
    else:
        overall_verdict = "PASS_IMPL_LIVE_OBSERVED"

    summary = {
        "schema": "pgextwin.impl_live_boundary_summary.v2",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-public-catalog-and-staging-only",
        "overallVerdict": overall_verdict,
        "deficiencies": deficiencies,
        "targetBlockers": {
            "total": 3,
            "closableOfflineAlone": blockers_closable_offline,
            "requiringLiveOrPrivateEnv": blockers_requiring_live,
            "byId": REQUIRED_IMPL_LIVE_BLOCKERS,
        },
        "countsOverall": overall,
        "countsByCategory": by_category,
        "countsByBlocker": by_blocker,
        "governance": {
            "diagnosed": 296,
            "repairPending": 0,
            "formalBinding": 0,
            "dispatches": 0,
            "dotPRsUntouched": [628, 629, 632, 636, 638, 643],
        },
        "inputImmutabilityVerified": immutability_ok,
        "trackedInputFilesCount": len(pre_hashes),
        "inputFilesSha256": dict(sorted(pre_hashes.items())),
    }
    items_doc = {
        "schema": "pgextwin.impl_live_boundary_items.v2",
        "generatedAtUtc": summary["generatedAtUtc"],
        "totalItems": len(items),
        "items": items,
    }
    return summary, items_doc


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _build_synthetic_fixture(root: Path) -> dict[str, Path]:
    ext_dir = root / "extensions"
    for ext in ("ext_one", "ext_two"):
        _write_json(ext_dir / ext / "extension.json", {"name": ext})

    pr631 = {
        "trueFormalIntegrationBlockers": [
            {"canonicalHoldId": "HOLD-IMPL-03", "category": "implementation-missing", "blocksFormalIntegration": True},
            {"canonicalHoldId": "HOLD-LIVE-01", "category": "live-check", "blocksFormalIntegration": True},
            {"canonicalHoldId": "HOLD-LIVE-02", "category": "live-check", "blocksFormalIntegration": True},
        ]
    }
    pr_manifest = [
        {"number": n, "state": "OPEN", "isDraft": True, "headRefName": f"rehearsal/pr-{n}", "headRefOid": "a" * 40, "allFiles": ["a.py"]}
        for n in REQUIRED_OFFLINE_DRAFT_PRS
    ]
    pr618 = {"formalBindingCount": 0, "dispatches": 0, "newRuntimeRuns": 0}
    pr619 = {
        "policy": {"windowsHostObserved": False, "liveNetshExecuted": False, "productionCodeMutated": False},
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "repositoryGuardReadiness": "HOLD_NOT_YET_APPLIED",
        },
        "counts": {
            "smokeFilesScanned": 53,
            "entryScriptsScannedWithPgPort": 4,
            "metadataRowsTotal": 6,
            "entryScriptsMissingDynamicGuard": 2,
            "smokeFilesWithLocalFallback": 3,
            "metadataRowsFailedDynamicRange": 6,
        },
    }
    pr620 = {"formalBindingCount": 0, "dispatches": 0, "actualFinalPositiveExecution": False}
    pr622 = {
        "formalBindingCount": 0,
        "dispatches": 0,
        "actualWindowsHostObserved": False,
        "actualBindPerformed": 0,
        "actualPGStart": 0,
        "609HostSnapshotPolicyFixtures": 9,
        "619AdditionalNumericCases": 14,
    }
    pr626 = {"formalBindingCount": 0, "dispatches": 0, "actualFinalPositiveExecution": False, "actualFinalReviewableEdges": 0}
    pr630_hold = {
        "holdSubjects": [
            {"subject": "ACTUAL_BRIDGE_RUNTIME_EVIDENCE", "affectedRowCount": 2, "affectedKeys": ["ext_one|15", "ext_two|16"]}
        ]
    }
    pr635_sum = {
        "graphClosure": {"dagAcyclic": True, "cycleNodes": [], "duplicateEdgeKeys": []},
        "globalDeficiencies": [],
        "inputImmutabilityVerified": True,
        "counts": {"targetEdges": 2, "finalClosureComplete": 0, "staticClosureValidActualHold": 2, "staticOrGraphDeficient": 0},
    }
    pr635_edges = {
        "edges": [
            {
                "key": "ext_one|15<-provider:ext_two|15",
                "consumer": "ext_one|15",
                "verdict": "STATIC_CLOSURE_VALID_ACTUAL_HOLD",
                "missingActualFields": ["actual.consumerRuntimeBeforeAfter"],
            },
            {
                "key": "ext_one|15<-sdk:15",
                "consumer": "ext_one|15",
                "verdict": "STATIC_CLOSURE_VALID_ACTUAL_HOLD",
                "missingActualFields": ["actual.consumerActualRuntimeMemberBeforeAfter"],
            },
        ]
    }

    paths = {
        "pr631_holds_path": root / "pr631.json",
        "pr_manifest_path": root / "pr_manifest.json",
        "pr618_offline_path": root / "pr618.json",
        "pr619_summary_path": root / "pr619.json",
        "pr620_offline_path": root / "pr620.json",
        "pr622_pgport_path": root / "pr622.json",
        "pr626_cross_path": root / "pr626.json",
        "pr630_hold_path": root / "pr630_hold.json",
        "pr635_summary_path": root / "pr635_sum.json",
        "pr635_edges_path": root / "pr635_edges.json",
        "public_catalog_extensions_dir": ext_dir,
    }
    _write_json(paths["pr631_holds_path"], pr631)
    _write_json(paths["pr_manifest_path"], pr_manifest)
    _write_json(paths["pr618_offline_path"], pr618)
    _write_json(paths["pr619_summary_path"], pr619)
    _write_json(paths["pr620_offline_path"], pr620)
    _write_json(paths["pr622_pgport_path"], pr622)
    _write_json(paths["pr626_cross_path"], pr626)
    _write_json(paths["pr630_hold_path"], pr630_hold)
    _write_json(paths["pr635_summary_path"], pr635_sum)
    _write_json(paths["pr635_edges_path"], pr635_edges)
    return paths


def run_self_test() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(cid: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "passed": bool(ok), "detail": detail})

    # 1. Normal valid boundary separation
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV"
            and s["deficiencies"] == []
            and s["countsOverall"]["offlineImplementableOrVerifiable"] == 12
            and s["countsOverall"]["liveOrPrivateEnvRequiredPending"] == 9
            and s["inputImmutabilityVerified"] is True
        )
        add("normal_valid_boundary_separation", ok, f"verdict={s['overallVerdict']}, counts={s['countsOverall']}")

    # 2. Reject bool as int in governance/runtime counts
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr618_offline_path"])
        d["newRuntimeRuns"] = True
        _write_json(p["pr618_offline_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr618_non_int_or_bool:newRuntimeRuns" in x for x in s["deficiencies"])
        add("rejects_bool_as_int_counts", ok, str(s["deficiencies"]))

    # 3. Reject missing HOLD-LIVE-02 in #631
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        d["trueFormalIntegrationBlockers"] = [b for b in d["trueFormalIntegrationBlockers"] if b["canonicalHoldId"] != "HOLD-LIVE-02"]
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr631_impl_live_blockers_mismatch" in x for x in s["deficiencies"])
        add("rejects_missing_impl_live_blocker", ok, str(s["deficiencies"]))

    # 4. Reject #619 vs #622 windowsHostObserved contradiction
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr619_summary_path"])
        d["policy"]["windowsHostObserved"] = True
        _write_json(p["pr619_summary_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pgport_windows_observed_contradiction" in x for x in s["deficiencies"])
        add("rejects_pgport_windows_observed_contradiction", ok, str(s["deficiencies"]))

    # 5. Reject #622 bind>0 without windowsHostObserved
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr622_pgport_path"])
        d["actualBindPerformed"] = 1
        _write_json(p["pr622_pgport_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr622_bind_or_pgstart_without_windows_host" in x for x in s["deficiencies"])
        add("rejects_bind_without_windows_host", ok, str(s["deficiencies"]))

    # 6. Reject #635 dagAcyclic=False & summary/edge count mismatch
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_summary_path"])
        d["graphClosure"]["dagAcyclic"] = False
        d["counts"]["finalClosureComplete"] = 1
        _write_json(p["pr635_summary_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("pr635_dag_not_acyclic" in x for x in s["deficiencies"])
            and any("pr635_summary_edge_count_mismatch" in x for x in s["deficiencies"])
        )
        add("rejects_pr635_dag_false_and_count_mismatch", ok, str(s["deficiencies"]))

    # 7. Reject #635 case/whitespace duplicate edge key
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_edges_path"])
        d["edges"][1]["key"] = "EXT_ONE|15<-provider:ext_two|15 "
        _write_json(p["pr635_edges_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr635_duplicate_edge_keys" in x for x in s["deficiencies"])
        add("rejects_pr635_case_ws_duplicate_edge", ok, str(s["deficiencies"]))

    # 8. Reject #630 ACTUAL_BRIDGE_RUNTIME_EVIDENCE count mismatch
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr630_hold_path"])
        d["holdSubjects"][0]["affectedRowCount"] = 99
        _write_json(p["pr630_hold_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr630_runtime_subject_count_or_empty_mismatch" in x for x in s["deficiencies"])
        add("rejects_pr630_runtime_count_mismatch", ok, str(s["deficiencies"]))

    # 9. Reject nonzero governance formalBindingCount
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr626_cross_path"])
        d["formalBindingCount"] = 1
        _write_json(p["pr626_cross_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("governance_nonzero:pr626" in x for x in s["deficiencies"])
        add("rejects_nonzero_governance_formal_binding", ok, str(s["deficiencies"]))

    # 10. M01: Reject duplicate canonicalHoldId in #631
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr631_holds_path"])
        d["trueFormalIntegrationBlockers"].append(dict(d["trueFormalIntegrationBlockers"][0]))
        _write_json(p["pr631_holds_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr631_duplicate_blocker_ids" in x for x in s["deficiencies"])
        add("m01_rejects_duplicate_blocker_id", ok, str(s["deficiencies"]))

    # 11. M03: Reject #635 FINAL_CLOSURE_COMPLETE + newRuntimeRuns=1 contradicting #620/#626=0
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        ds = load_json(p["pr635_summary_path"])
        ds["counts"]["finalClosureComplete"] = 1
        ds["counts"]["staticClosureValidActualHold"] = 1
        _write_json(p["pr635_summary_path"], ds)
        de = load_json(p["pr635_edges_path"])
        de["edges"][0]["verdict"] = "FINAL_CLOSURE_COMPLETE"
        de["edges"][0]["missingActualFields"] = []
        _write_json(p["pr635_edges_path"], de)
        d18 = load_json(p["pr618_offline_path"])
        d18["newRuntimeRuns"] = 1
        _write_json(p["pr618_offline_path"], d18)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and s["countsOverall"]["liveEnvObserved"] == 0
        add("m03_rejects_bridge_live_promotion_contradiction", ok, str(s["deficiencies"]))

    # 12. M04: Reject liveNetshExecuted=True without windowsHostObserved
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr619_summary_path"])
        d["policy"]["liveNetshExecuted"] = True
        _write_json(p["pr619_summary_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr619_liveNetshExecuted_without_windowsHostObserved" in x for x in s["deficiencies"])
        add("m04_rejects_liveNetsh_without_windowsHost", ok, str(s["deficiencies"]))

    # 13. M05: Reject bool/str/neg in #619 & #622 offline counts
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d19 = load_json(p["pr619_summary_path"])
        d19["counts"]["smokeFilesScanned"] = True
        d19["counts"]["metadataRowsTotal"] = "6"
        _write_json(p["pr619_summary_path"], d19)
        d22 = load_json(p["pr622_pgport_path"])
        d22["609HostSnapshotPolicyFixtures"] = False
        d22["619AdditionalNumericCases"] = -14
        _write_json(p["pr622_pgport_path"], d22)
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("pr619_non_int_or_bool:smokeFilesScanned" in x for x in s["deficiencies"])
            and any("pr622_non_positive_int:619AdditionalNumericCases" in x for x in s["deficiencies"])
        )
        add("m05_rejects_bool_str_neg_in_pr619_pr622", ok, str(s["deficiencies"]))

    # 14. M07: Reject #630 ACTUAL_BRIDGE_RUNTIME_EVIDENCE empty/zeroed
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr630_hold_path"])
        d["holdSubjects"][0]["affectedRowCount"] = 0
        d["holdSubjects"][0]["affectedKeys"] = []
        _write_json(p["pr630_hold_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY" and any("pr630_runtime_subject_count_or_empty_mismatch" in x for x in s["deficiencies"])
        add("m07_rejects_pr630_empty_runtime_rows", ok, str(s["deficiencies"]))

    # 15. M08: Reject pr_manifest MERGED/non-draft/bad-sha/empty-files
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr_manifest_path"])
        d[0]["state"] = "MERGED"
        d[0]["isDraft"] = False
        d[0]["headRefOid"] = "bad"
        d[0]["allFiles"] = []
        _write_json(p["pr_manifest_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("pr_manifest_not_open_draft" in x for x in s["deficiencies"])
            and any("pr_manifest_invalid_head_sha40" in x for x in s["deficiencies"])
            and any("pr_manifest_empty_files" in x for x in s["deficiencies"])
        )
        add("m08_rejects_pr_manifest_tamper", ok, str(s["deficiencies"]))

    # 16. M09: Reject #635 globalDeficiencies & cycleNodes
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr635_summary_path"])
        d["globalDeficiencies"] = ["err"]
        d["graphClosure"]["cycleNodes"] = ["x"]
        _write_json(p["pr635_summary_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("pr635_nonzero_globalDeficiencies" in x for x in s["deficiencies"])
            and any("pr635_nonzero_cycleNodes" in x for x in s["deficiencies"])
        )
        add("m09_rejects_pr635_globalDef_and_cycles", ok, str(s["deficiencies"]))

    # 17. M10: Reject #619 productionCodeMutated=True & governance baseline tamper
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        d = load_json(p["pr619_summary_path"])
        d["policy"]["productionCodeMutated"] = True
        d["governance"]["diagnosticSlots"] = 999
        d["governance"]["repairPendingSlots"] = 5
        _write_json(p["pr619_summary_path"], d)
        s, _ = validate_impl_live_boundary(**p)
        ok = (
            s["overallVerdict"] == "FAIL_VALIDATION_DEFICIENCY"
            and any("pr619_unexpected_productionCodeMutated_true" in x for x in s["deficiencies"])
            and any("pr619_diagnosticSlots_baseline_mismatch" in x for x in s["deficiencies"])
            and any("pr619_repairPendingSlots_baseline_mismatch" in x for x in s["deficiencies"])
        )
        add("m10_rejects_pr619_prodMutated_and_baseline_tamper", ok, str(s["deficiencies"]))

    # 18. Read-only input SHA-256 immutability
    with tempfile.TemporaryDirectory() as td:
        p = _build_synthetic_fixture(Path(td))
        s, _ = validate_impl_live_boundary(**p)
        ok = s["inputImmutabilityVerified"] is True and s["trackedInputFilesCount"] == 10
        add("read_only_input_immutability", ok, f"immutability={s['inputImmutabilityVerified']}, tracked={s['trackedInputFilesCount']}")

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "schema": "pgextwin.impl_live_boundary_selftest.v2",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Hardened v2 boundary validator for #631 implementation-missing & live-check true blockers.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in 18-check self-test suite.")
    ap.add_argument("--pr631-holds", type=Path)
    ap.add_argument("--pr-manifest", type=Path)
    ap.add_argument("--pr618-offline", type=Path)
    ap.add_argument("--pr619-summary", type=Path)
    ap.add_argument("--pr620-offline", type=Path)
    ap.add_argument("--pr622-pgport", type=Path)
    ap.add_argument("--pr626-cross", type=Path)
    ap.add_argument("--pr630-hold", type=Path)
    ap.add_argument("--pr635-summary", type=Path)
    ap.add_argument("--pr635-edges", type=Path)
    ap.add_argument("--public-catalog-extensions", type=Path)
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1

    summary, items_doc = validate_impl_live_boundary(
        pr631_holds_path=args.pr631_holds,
        pr_manifest_path=args.pr_manifest,
        pr618_offline_path=args.pr618_offline,
        pr619_summary_path=args.pr619_summary,
        pr620_offline_path=args.pr620_offline,
        pr622_pgport_path=args.pr622_pgport,
        pr626_cross_path=args.pr626_cross,
        pr630_hold_path=args.pr630_hold,
        pr635_summary_path=args.pr635_summary,
        pr635_edges_path=args.pr635_edges,
        public_catalog_extensions_dir=args.public_catalog_extensions,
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
