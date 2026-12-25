#!/usr/bin/env python3
"""
Read-only Formal-Integration Pre-HOLD Aggregation Validator.

Mechanically aggregates HOLD items across draft PRs #616-#630 on
pgextwin/pgextwin-build-staging, classifies every item into:
  - owner-decision
  - data-missing
  - implementation-missing
  - live-check
deduplicates overlapping HOLD signals into canonical unique HOLDs, isolates
true formal-integration blockers vs post-publication/web/feature HOLDs, and
audits for any counter-evidence against the baseline (diagnostic 296/296,
repairPending 0, formalBinding 0/296).

Governance & Safety:
- Zero new external lookups, zero fabrication, read-only with SHA-256 input
  immutability verification.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

ALLOWED_CATEGORIES = (
    "owner-decision",
    "data-missing",
    "implementation-missing",
    "live-check",
)

# Canonical deduplication registry: maps canonical_id -> (category, blocks_formal_integration, title, rationale)
CANONICAL_HOLDS: dict[str, dict[str, Any]] = {
    "HOLD-OWN-01": {
        "category": "owner-decision",
        "blocksFormalIntegration": True,
        "title": "Per-frame genuine owner approval & final formal binding authorization (0/296)",
        "rationale": "All 45 priority rows and all rehearsal PRs (#616-#630) hold formalBindingCount=0 pending genuine per-frame owner approval after actual final build & readback.",
    },
    "HOLD-OWN-02": {
        "category": "owner-decision",
        "blocksFormalIntegration": False,
        "title": "Post-publication per-contact upstream outreach approval (79 rows)",
        "rationale": "PR #624 confirms all 79 outreach rows (54 permission + 25 contribution) remain contactAuthorized=false pending formal publication and individual per-contact owner approval.",
    },
    "HOLD-OWN-03": {
        "category": "owner-decision",
        "blocksFormalIntegration": False,
        "title": "Owner scope decision on 4 research-only candidate items for non-included-29 page",
        "rationale": "PR #627 shows hll, ip4r, pg_uuidv7, semver have complete EN/JA rationale, lastReviewed, and https:// release URLs, but status='candidate' requires owner scope confirmation.",
    },
    "HOLD-DATA-01": {
        "category": "data-missing",
        "blocksFormalIntegration": True,
        "title": "Trusted Windows host originals & SDK/local source intake unsupplied",
        "rationale": "PR #630 (45/45 rows: MUSE_TRUSTED_HOST_ORIGINALS, sdkActualHostIntake=null) and PR #618 (actualHostAdmissions=0) confirm actual trusted host originals are not yet supplied.",
    },
    "HOLD-DATA-02": {
        "category": "data-missing",
        "blocksFormalIntegration": True,
        "title": "Actual final private candidate outputs, recipe SHA-256 bindings & 83-slot final NOTICE ZIPs unsupplied",
        "rationale": "PR #630 (45/45 rows), PR #616, PR #617 (0/83 final production ZIPs), PR #618 (actualFinalOutputs=0), and PR #628 (newActualFinalProductionClosure=0) confirm final outputs do not exist yet.",
    },
    "HOLD-DATA-03": {
        "category": "data-missing",
        "blocksFormalIntegration": False,
        "title": "Private authoritative master & private-only staging assets not exported to public staging",
        "rationale": "Aggregates private-only gaps across PR #623/#627 (6 non-included-29 remainder slots + pg_stat_kcache hint), PR #624 (79-row private outreach master), PR #621 (private staging site repos), and PR #619 (11 private-candidate-only smoke files).",
    },
    "HOLD-DATA-04": {
        "category": "data-missing",
        "blocksFormalIntegration": False,
        "title": "Missing lastVerified/lastReviewed date field in site/data/not-included.json",
        "rationale": "PR #623 reports 0/13 items in site/data/not-included.json have a direct lastVerified/lastReviewed field.",
    },
    "HOLD-DATA-05": {
        "category": "data-missing",
        "blocksFormalIntegration": False,
        "title": "Residual 6/54 permission rows lack confirmed public upstream repo/issue reference",
        "rationale": "PR #624 records RESIDUAL-A..F (6/54) without public repo/issue reference (closed against further search per #613).",
    },
    "HOLD-IMPL-01": {
        "category": "implementation-missing",
        "blocksFormalIntegration": False,
        "title": "PGPORT dynamic-range (49152-65535) production updates & script guards pending",
        "rationale": "PR #619 records 6/6 metadata/postgresql.json rows still using testPort 55432, 2 install scripts lacking dynamic-range guards, and 3 smoke scripts retaining local fallback (deferred per post-publication order).",
    },
    "HOLD-IMPL-02": {
        "category": "implementation-missing",
        "blocksFormalIntegration": False,
        "title": "Canonical --parity (C/N/D/R/P) end-to-end implementation missing across catalog, CLI & Website",
        "rationale": "PR #625 records 4 missing parity layers: packages/*.json field, CLI --parity option, Website filters.json field, and #parity-filter UI control.",
    },
    "HOLD-IMPL-03": {
        "category": "implementation-missing",
        "blocksFormalIntegration": True,
        "title": "Candidate/rehearsal verifier & manifest fixes remain unmerged draft PRs not applied to private formal workflow",
        "rationale": "Draft PRs #616 (plpgsql_check manifest/reader), #617/#628 (NOTICE verifier), #618/#622 (single-slot review), and #620/#626/#629 (bridge verifier) are OPEN draft rehearsal proposals (mergedPRs=0) awaiting integration into the authorized private formal workflow.",
    },
    "HOLD-LIVE-01": {
        "category": "live-check",
        "blocksFormalIntegration": True,
        "title": "Actual final runtime & 28-edge dependency-bridge witness execution unobserved",
        "rationale": "PR #630 (12/45 rows: ACTUAL_BRIDGE_RUNTIME_EVIDENCE), PR #616, PR #618 (newRuntimeRuns=0), PR #620/#626/#629 (actualFinalPositiveExecution/ReviewableEdges=0), and PR #628 (actualRuntime=0) confirm no final live runtime/bridge run has executed.",
    },
    "HOLD-LIVE-02": {
        "category": "live-check",
        "blocksFormalIntegration": True,
        "title": "Live Windows host TCP dynamic/excluded port range (netsh), bind & PostgreSQL start unobserved",
        "rationale": "PR #619 (WINDOWS_HOST_DYNAMIC_AND_EXCLUDED_PORT_RANGE_UNOBSERVED) and PR #622 (actualWindowsHostObserved=false, actualBindPerformed=false, actualPGStart=false) confirm live Windows host port observation is pending.",
    },
    "HOLD-LIVE-03": {
        "category": "live-check",
        "blocksFormalIntegration": False,
        "title": "Live GitHub Pages HTTP status/headers & external/official URL HTTP 200 reachability unobserved",
        "rationale": "PR #621 (5,770 external URLs + GitHub Pages HTTP) and PR #623 (official non-included URL HTTP 200) were offline static checks only.",
    },
    "HOLD-LIVE-04": {
        "category": "live-check",
        "blocksFormalIntegration": False,
        "title": "2 existing-record-only permission references (#612: 71->73) not live-rechecked",
        "rationale": "PR #624 records TWO_EXISTING_RECORD_REFS_NOT_LIVE_RECHECKED pending live verification.",
    },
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


def aggregate_holds(inputs_dir: Path) -> dict[str, Any]:
    manifest_path = inputs_dir / "pr_manifest_616_630.json"
    manifest = load_json(manifest_path)

    # Track all input files for SHA-256 immutability verification
    tracked_files = sorted(p for p in inputs_dir.rglob("*") if p.is_file())
    pre_hashes = {str(p): sha256_file(p) for p in tracked_files}

    raw_signals: list[dict[str, Any]] = []
    governance_checks: list[dict[str, Any]] = []
    counter_evidence: list[dict[str, Any]] = []

    def add_signal(
        pr: int,
        source_file: str,
        raw_code: str,
        canonical_id: str,
        detail: str,
        observed_count: int | str | None = None,
    ) -> None:
        meta = CANONICAL_HOLDS[canonical_id]
        raw_signals.append(
            {
                "pr": pr,
                "sourceFile": source_file,
                "rawCode": raw_code,
                "canonicalHoldId": canonical_id,
                "category": meta["category"],
                "blocksFormalIntegration": meta["blocksFormalIntegration"],
                "observedCount": observed_count,
                "detail": detail,
            }
        )

    def check_gov(
        pr: int,
        source_file: str,
        diagnostic: int | None,
        repair_pending: int | None,
        formal_binding: int | None,
        dispatches: int | None = None,
    ) -> None:
        rec = {
            "pr": pr,
            "sourceFile": source_file,
            "diagnostic": diagnostic,
            "repairPending": repair_pending,
            "formalBinding": formal_binding,
            "dispatches": dispatches,
            "matchesBaseline": True,
        }
        if diagnostic is not None and diagnostic != 296:
            rec["matchesBaseline"] = False
            counter_evidence.append({"pr": pr, "field": "diagnostic", "observed": diagnostic, "expected": 296})
        if repair_pending is not None and repair_pending != 0:
            rec["matchesBaseline"] = False
            counter_evidence.append({"pr": pr, "field": "repairPending", "observed": repair_pending, "expected": 0})
        if formal_binding is not None and formal_binding != 0:
            rec["matchesBaseline"] = False
            counter_evidence.append({"pr": pr, "field": "formalBinding", "observed": formal_binding, "expected": 0})
        if dispatches is not None and dispatches != 0:
            rec["matchesBaseline"] = False
            counter_evidence.append({"pr": pr, "field": "dispatches", "observed": dispatches, "expected": 0})
        governance_checks.append(rec)

    # --- PR #616 ---
    p616_md = inputs_dir / "pr616" / "README.md"
    if p616_md.is_file():
        txt = p616_md.read_text(encoding="utf-8")
        diag = 296 if "Diagnosis 296/296" in txt else None
        rep = 0 if "repair 0" in txt else None
        fb = 0 if "formal 0/296" in txt else None
        check_gov(616, "pr616/README.md", diag, rep, fb)
        if "No actual final output" in txt:
            add_signal(616, "pr616/README.md", "PR616_NO_ACTUAL_FINAL_OUTPUT", "HOLD-DATA-02", "Implementation proposal only; no actual final output or build.")
            add_signal(616, "pr616/README.md", "PR616_NO_RUNTIME_OR_CI", "HOLD-LIVE-01", "No actual runtime or CI run executed for plpgsql_check 5 slots.")
            add_signal(616, "pr616/README.md", "PR616_UNMERGED_CANDIDATE_PROPOSAL", "HOLD-IMPL-03", "Candidate manifest correction & output reader remain unmerged draft PR #616.")

    # --- PR #617 ---
    p617 = inputs_dir / "pr617" / "summary.json"
    if p617.is_file():
        d = load_json(p617)
        gov = d.get("governance", {})
        cnt = d.get("counts", {})
        check_gov(617, "pr617/summary.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        if cnt.get("finalProductionZipClosedSlots", 0) == 0:
            add_signal(617, "pr617/summary.json", "PR617_FINAL_PRODUCTION_NOTICE_CLOSURE_0_OF_83", "HOLD-DATA-02", "finalProductionZipClosedSlots=0/83 (78 direct + 5 repo-supplement in retained historical audit only).", "0/83")
            add_signal(617, "pr617/summary.json", "PR617_VERIFIER_UNMERGED_DRAFT", "HOLD-IMPL-03", "NOTICE 83-slot verifier remains unmerged draft PR #617.")

    # --- PR #618 ---
    p618 = inputs_dir / "pr618" / "offline-results.json"
    if p618.is_file():
        d = load_json(p618)
        check_gov(618, "pr618/offline-results.json", None, None, d.get("formalBindingCount"), d.get("dispatches"))
        if d.get("actualHostAdmissions", 0) == 0:
            add_signal(618, "pr618/offline-results.json", "PR618_ACTUAL_HOST_ADMISSIONS_ZERO", "HOLD-DATA-01", "actualHostAdmissions=0.", 0)
        if d.get("actualFinalOutputs", 0) == 0:
            add_signal(618, "pr618/offline-results.json", "PR618_ACTUAL_FINAL_OUTPUTS_ZERO", "HOLD-DATA-02", "actualFinalOutputs=0.", 0)
        if d.get("newRuntimeRuns", 0) == 0:
            add_signal(618, "pr618/offline-results.json", "PR618_NEW_RUNTIME_RUNS_ZERO", "HOLD-LIVE-01", "newRuntimeRuns=0.", 0)

    # --- PR #619 ---
    p619 = inputs_dir / "pr619" / "summary.json"
    if p619.is_file():
        d = load_json(p619)
        gov = d.get("governance", {})
        check_gov(619, "pr619/summary.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        code_map_619 = {
            "WINDOWS_HOST_DYNAMIC_AND_EXCLUDED_PORT_RANGE_UNOBSERVED": "HOLD-LIVE-02",
            "METADATA_TESTPORT_PRODUCTION_UPDATE_PENDING": "HOLD-IMPL-01",
            "INSTALL_SCRIPT_DYNAMIC_RANGE_GUARD_PENDING": "HOLD-IMPL-01",
            "SMOKE_LOCAL_FALLBACK_REMOVAL_PENDING": "HOLD-IMPL-01",
            "PRIVATE_CANDIDATE_ONLY_SMOKE_FILES_UNOBSERVED_IN_PUBLIC_STAGING": "HOLD-DATA-03",
        }
        for mi in d.get("missingInputs", []):
            c = mi.get("code", "")
            if c in code_map_619:
                add_signal(619, "pr619/summary.json", c, code_map_619[c], mi.get("detail", ""))

    # --- PR #620 ---
    p620 = inputs_dir / "pr620" / "offline-results.json"
    if p620.is_file():
        d = load_json(p620)
        check_gov(620, "pr620/offline-results.json", None, None, d.get("formalBindingCount"), d.get("dispatches"))
        if d.get("actualFinalPositiveExecution", 0) == 0:
            add_signal(620, "pr620/offline-results.json", "PR620_ACTUAL_FINAL_POSITIVE_EXECUTION_ZERO", "HOLD-LIVE-01", "actualFinalPositiveExecution=0 across 28 dependency edges.", 0)

    # --- PR #621 ---
    p621 = inputs_dir / "pr621" / "seo-validation-report.json"
    if p621.is_file():
        d = load_json(p621)
        gov = d.get("governance", {})
        check_gov(621, "pr621/seo-validation-report.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        code_map_621 = {
            "LIVE_GITHUB_PAGES_HTTP_AND_EXTERNAL_LINKS_UNOBSERVED": "HOLD-LIVE-03",
            "PRIVATE_STAGING_SITE_NOT_EXPORTED_TO_PUBLIC_STAGING": "HOLD-DATA-03",
        }
        for mi in d.get("missingInputs", []):
            c = mi.get("code", "")
            if c in code_map_621:
                add_signal(621, "pr621/seo-validation-report.json", c, code_map_621[c], mi.get("detail", ""))

    # --- PR #622 ---
    p622 = inputs_dir / "pr622" / "pgport-cross-offline-results.json"
    if p622.is_file():
        d = load_json(p622)
        check_gov(622, "pr622/pgport-cross-offline-results.json", None, None, d.get("formalBindingCount"), d.get("dispatches"))
        if not (d.get("actualWindowsHostObserved") and d.get("actualBindPerformed") and d.get("actualPGStart")):
            add_signal(622, "pr622/pgport-cross-offline-results.json", "PR622_ACTUAL_HOST_BIND_PGSTART_UNOBSERVED", "HOLD-LIVE-02", "actualWindowsHostObserved=false, actualBindPerformed=false, actualPGStart=false.")

    # --- PR #623 ---
    p623 = inputs_dir / "pr623" / "not-included-29-report.json"
    if p623.is_file():
        d = load_json(p623)
        gov = d.get("governance", {})
        check_gov(623, "pr623/not-included-29-report.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        code_map_623 = {
            "TARGET_29_REMAINING_ITEMS_UNMATERIALIZED_IN_PUBLIC_CATALOG": "HOLD-DATA-03",
            "LAST_VERIFIED_DATE_SCHEMA_FIELD_MISSING_IN_NOT_INCLUDED_JSON": "HOLD-DATA-04",
            "LIVE_OFFICIAL_URL_HTTP_CHECK_NOT_EXECUTED": "HOLD-LIVE-03",
        }
        for mi in d.get("missingInputs", []):
            c = mi.get("code", "")
            if c in code_map_623:
                add_signal(623, "pr623/not-included-29-report.json", c, code_map_623[c], mi.get("detail", ""))

    # --- PR #624 ---
    p624 = inputs_dir / "pr624" / "permission54-outreach-report.json"
    if p624.is_file():
        d = load_json(p624)
        gov = d.get("governance", {})
        check_gov(624, "pr624/permission54-outreach-report.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        code_map_624 = {
            "PRIVATE_MASTER_ROW_BINDING_UNOBSERVED_IN_PUBLIC_STAGING": "HOLD-DATA-03",
            "RESIDUAL_SIX_PERMISSION_ROWS_UNIDENTIFIED": "HOLD-DATA-05",
            "TWO_EXISTING_RECORD_REFS_NOT_LIVE_RECHECKED": "HOLD-LIVE-04",
            "ALL_79_ROWS_HELD_PENDING_PUBLICATION_AND_PER_CONTACT_APPROVAL": "HOLD-OWN-02",
        }
        for hi in d.get("holdItems", []):
            c = hi.get("code", "")
            if c in code_map_624:
                add_signal(624, "pr624/permission54-outreach-report.json", c, code_map_624[c], hi.get("detail", ""), hi.get("count"))

    # --- PR #625 ---
    p625 = inputs_dir / "pr625" / "parity-and-site-filters-report.json"
    if p625.is_file():
        d = load_json(p625)
        gov = d.get("governance", {})
        check_gov(625, "pr625/parity-and-site-filters-report.json", gov.get("diagnosticSlots"), gov.get("repairPendingSlots"), gov.get("formalBindingSlots"))
        for fnd in d.get("findings", []):
            c = fnd.get("code", "")
            if c:
                add_signal(625, "pr625/parity-and-site-filters-report.json", c, "HOLD-IMPL-02", fnd.get("detail", ""))

    # --- PR #626 ---
    p626 = inputs_dir / "pr626" / "cross-offline-results.json"
    if p626.is_file():
        d = load_json(p626)
        check_gov(626, "pr626/cross-offline-results.json", None, None, d.get("formalBindingCount"), d.get("dispatches"))
        if d.get("actualFinalReviewableEdges", 0) == 0:
            add_signal(626, "pr626/cross-offline-results.json", "PR626_ACTUAL_FINAL_REVIEWABLE_EDGES_ZERO", "HOLD-LIVE-01", "actualFinalPositiveExecution=0, actualFinalReviewableEdges=0.", 0)

    # --- PR #627 ---
    p627 = inputs_dir / "pr627" / "summary.json"
    if p627.is_file():
        d = load_json(p627)
        gb = d.get("governanceBaseline", {})
        diag = int(str(gb.get("diagnostic", "296/296")).split("/")[0])
        fb = int(str(gb.get("formalBinding", "0/296")).split("/")[0])
        check_gov(627, "pr627/summary.json", diag, gb.get("repairPending"), fb)
        code_map_627 = {
            "UNIDENTIFIED_REMAINDER_HOLD": "HOLD-DATA-03",
            "CANDIDATE_INCLUSION_SCOPE_HOLD": "HOLD-OWN-03",
            "STAGING_HINT_UNMATERIALIZED_IN_PUBLIC_CATALOG": "HOLD-DATA-03",
        }
        for hi in d.get("holds", []):
            c = hi.get("holdCode", "")
            if c in code_map_627:
                add_signal(627, "pr627/summary.json", c, code_map_627[c], hi.get("summary", ""), hi.get("count"))

    # --- PR #628 ---
    p628 = inputs_dir / "pr628" / "correction-offline-results.json"
    if p628.is_file():
        d = load_json(p628)
        check_gov(628, "pr628/correction-offline-results.json", None, None, d.get("formalBindingCount"), d.get("actualDispatch"))
        if d.get("newActualFinalProductionClosure", 0) == 0:
            add_signal(628, "pr628/correction-offline-results.json", "PR628_NEW_ACTUAL_FINAL_PRODUCTION_CLOSURE_ZERO", "HOLD-DATA-02", "newActualFinalProductionClosure=0, exactScope.actualFinal=0/83.", "0/83")
        if d.get("actualRuntime", 0) == 0:
            add_signal(628, "pr628/correction-offline-results.json", "PR628_ACTUAL_RUNTIME_ZERO", "HOLD-LIVE-01", "actualRuntime=0.", 0)

    # --- PR #629 ---
    p629 = inputs_dir / "pr629" / "connected-offline-results.json"
    if p629.is_file():
        d = load_json(p629)
        check_gov(629, "pr629/connected-offline-results.json", None, None, d.get("formalBindingCount"), d.get("dispatches"))
        if d.get("actualFinalReviewableEdges", 0) == 0:
            add_signal(629, "pr629/connected-offline-results.json", "PR629_ACTUAL_FINAL_REVIEWABLE_EDGES_ZERO", "HOLD-LIVE-01", "actualFinalProduced=0, actualFinalReviewableEdges=0.", 0)
            add_signal(629, "pr629/connected-offline-results.json", "PR629_BRIDGE_PRODUCER_UNMERGED_DRAFT", "HOLD-IMPL-03", "Corrected producer & connected bridge verifier remain unmerged draft PR #629.")

    # --- PR #630 ---
    p630 = inputs_dir / "pr630" / "summary.json"
    if p630.is_file():
        d = load_json(p630)
        gb = d.get("governanceBaseline", {})
        diag = int(str(gb.get("diagnostic", "296/296")).split("/")[0])
        fb = int(str(gb.get("formalBinding", "0/296")).split("/")[0])
        check_gov(630, "pr630/summary.json", diag, gb.get("repairPending"), fb, gb.get("dispatchCount"))
        hs = (d.get("counts") or {}).get("holdSubjects", {})
        subj_map_630 = {
            "MUSE_TRUSTED_HOST_ORIGINALS": "HOLD-DATA-01",
            "ACTUAL_PRIVATE_CANDIDATE_AND_STANDARD_WORKFLOW": "HOLD-DATA-02",
            "ACTUAL_FINAL_OUTPUT_AND_RECIPE_BINDING": "HOLD-DATA-02",
            "TRUE_APPROVAL_PER_ACTUAL_FRAME": "HOLD-OWN-01",
            "ACTUAL_BRIDGE_RUNTIME_EVIDENCE": "HOLD-LIVE-01",
        }
        for subj, cid in subj_map_630.items():
            if hs.get(subj, 0) > 0:
                add_signal(630, "pr630/summary.json", f"PR630_{subj}", cid, f"{subj} holds {hs[subj]}/45 priority action rows.", hs[subj])

    # Deduplicate into canonical HOLD records
    grouped: dict[str, list[dict[str, Any]]] = {}
    for sig in raw_signals:
        grouped.setdefault(sig["canonicalHoldId"], []).append(sig)

    canonical_list: list[dict[str, Any]] = []
    raw_by_cat: Counter[str] = Counter()
    dedup_by_cat: Counter[str] = Counter()
    blockers_by_cat: Counter[str] = Counter()
    non_blockers_by_cat: Counter[str] = Counter()

    for sig in raw_signals:
        raw_by_cat[sig["category"]] += 1

    for cid in sorted(grouped.keys()):
        meta = CANONICAL_HOLDS[cid]
        sigs = grouped[cid]
        cat = meta["category"]
        blocks = bool(meta["blocksFormalIntegration"])
        dedup_by_cat[cat] += 1
        if blocks:
            blockers_by_cat[cat] += 1
        else:
            non_blockers_by_cat[cat] += 1
        canonical_list.append(
            {
                "canonicalHoldId": cid,
                "category": cat,
                "blocksFormalIntegration": blocks,
                "title": meta["title"],
                "rationale": meta["rationale"],
                "rawSignalCount": len(sigs),
                "sourcePRs": sorted({s["pr"] for s in sigs}),
                "rawCodes": [f"#{s['pr']}:{s['rawCode']}" for s in sigs],
            }
        )

    true_blockers = [h for h in canonical_list if h["blocksFormalIntegration"]]
    non_blockers = [h for h in canonical_list if not h["blocksFormalIntegration"]]

    post_hashes = {str(p): sha256_file(p) for p in tracked_files}
    immutability_verified = pre_hashes == post_hashes

    summary = {
        "schema": "pgextwin.formal_prehold_aggregation_summary.v1",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-no-external-lookup",
        "overallVerdict": (
            "HOLD_FORMAL_INTEGRATION_BLOCKED" if true_blockers else "READY_NO_FORMAL_BLOCKERS"
        ),
        "inputImmutabilityVerified": immutability_verified,
        "trackedInputFilesCount": len(pre_hashes),
        "auditedPRs": [
            {"number": m["number"], "headRefName": m["headRefName"], "headRefOid": m["headRefOid"], "state": m["state"], "isDraft": m["isDraft"]}
            for m in manifest
        ],
        "governanceBaselineAudit": {
            "expectedDiagnostic": "296/296",
            "expectedRepairPending": 0,
            "expectedFormalBinding": "0/296",
            "checkedPRCount": len(governance_checks),
            "counterEvidenceCount": len(counter_evidence),
            "counterEvidence": counter_evidence,
            "baselineUnchanged": len(counter_evidence) == 0,
        },
        "counts": {
            "auditedPRCount": len(manifest),
            "rawHoldSignalCount": len(raw_signals),
            "deduplicatedUniqueHoldCount": len(canonical_list),
            "duplicatesRemoved": len(raw_signals) - len(canonical_list),
            "trueFormalIntegrationBlockerCount": len(true_blockers),
            "nonBlockerPostPubOrFeatureHoldCount": len(non_blockers),
            "rawByCategory": {c: raw_by_cat.get(c, 0) for c in ALLOWED_CATEGORIES},
            "deduplicatedByCategory": {c: dedup_by_cat.get(c, 0) for c in ALLOWED_CATEGORIES},
            "trueBlockersByCategory": {c: blockers_by_cat.get(c, 0) for c in ALLOWED_CATEGORIES},
            "nonBlockersByCategory": {c: non_blockers_by_cat.get(c, 0) for c in ALLOWED_CATEGORIES},
        },
    }

    return {
        "summary": summary,
        "deduplicatedHolds": {
            "schema": "pgextwin.formal_prehold_deduplicated_holds.v1",
            "generatedAtUtc": summary["generatedAtUtc"],
            "trueFormalIntegrationBlockers": true_blockers,
            "nonBlockerPostPubOrFeatureHolds": non_blockers,
        },
        "rawSignals": {
            "schema": "pgextwin.formal_prehold_raw_signals.v1",
            "generatedAtUtc": summary["generatedAtUtc"],
            "totalRawSignals": len(raw_signals),
            "signals": raw_signals,
        },
    }


def run_self_test() -> dict[str, Any]:
    """Run synthetic self-tests verifying extraction, 4-category classification, dedup, blocker separation, and counter-evidence detection."""
    checks: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="holdagg_selftest_") as tmp:
        root = Path(tmp)
        (root / "pr619").mkdir()
        (root / "pr622").mkdir()
        (root / "pr624").mkdir()
        (root / "pr625").mkdir()
        (root / "pr630").mkdir()

        manifest = [
            {"number": n, "headRefName": f"b-{n}", "headRefOid": "a" * 40, "state": "OPEN", "isDraft": True}
            for n in (619, 622, 624, 625, 630)
        ]
        (root / "pr_manifest_616_630.json").write_text(json.dumps(manifest), encoding="utf-8")

        # PR 619 + PR 622 both emit HOLD-LIVE-02 (tests deduplication!)
        (root / "pr619" / "summary.json").write_text(
            json.dumps({
                "governance": {"diagnosticSlots": 296, "repairPendingSlots": 0, "formalBindingSlots": 0},
                "missingInputs": [
                    {"code": "WINDOWS_HOST_DYNAMIC_AND_EXCLUDED_PORT_RANGE_UNOBSERVED", "detail": "netsh unobserved"},
                    {"code": "METADATA_TESTPORT_PRODUCTION_UPDATE_PENDING", "detail": "55432"},
                ],
            }),
            encoding="utf-8",
        )
        (root / "pr622" / "pgport-cross-offline-results.json").write_text(
            json.dumps({
                "formalBindingCount": 0,
                "dispatches": 0,
                "actualWindowsHostObserved": False,
                "actualBindPerformed": False,
                "actualPGStart": False,
            }),
            encoding="utf-8",
        )
        (root / "pr624" / "permission54-outreach-report.json").write_text(
            json.dumps({
                "governance": {"diagnosticSlots": 296, "repairPendingSlots": 0, "formalBindingSlots": 0},
                "holdItems": [
                    {"code": "ALL_79_ROWS_HELD_PENDING_PUBLICATION_AND_PER_CONTACT_APPROVAL", "count": 79, "detail": "held"},
                ],
            }),
            encoding="utf-8",
        )
        (root / "pr625" / "parity-and-site-filters-report.json").write_text(
            json.dumps({
                "governance": {"diagnosticSlots": 296, "repairPendingSlots": 0, "formalBindingSlots": 0},
                "findings": [
                    {"code": "CATALOG_PARITY_FIELD_MISSING", "detail": "missing"},
                    {"code": "CLI_PARITY_FLAG_MISSING", "detail": "missing"},
                ],
            }),
            encoding="utf-8",
        )
        # Deliberately inject formalBinding=1/296 in synthetic PR 630 to test counter-evidence detector
        (root / "pr630" / "summary.json").write_text(
            json.dumps({
                "governanceBaseline": {"diagnostic": "296/296", "repairPending": 0, "formalBinding": "1/296", "dispatchCount": 0},
                "counts": {"holdSubjects": {"MUSE_TRUSTED_HOST_ORIGINALS": 45, "TRUE_APPROVAL_PER_ACTUAL_FRAME": 45}},
            }),
            encoding="utf-8",
        )

        res = aggregate_holds(root)
        c = res["summary"]["counts"]
        gov = res["summary"]["governanceBaselineAudit"]

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case("raw_signals_extracted", c["rawHoldSignalCount"] == 8, f"got {c['rawHoldSignalCount']}")
        assert_case("deduplication_merges_overlapping_holds", c["deduplicatedUniqueHoldCount"] == 6 and c["duplicatesRemoved"] == 2, f"unique={c['deduplicatedUniqueHoldCount']}, removed={c['duplicatesRemoved']}")
        assert_case("all_four_categories_populated", all(c["deduplicatedByCategory"][k] >= 1 for k in ALLOWED_CATEGORIES), f"byCat={c['deduplicatedByCategory']}")
        assert_case("true_blockers_separated_from_non_blockers", c["trueFormalIntegrationBlockerCount"] == 3 and c["nonBlockerPostPubOrFeatureHoldCount"] == 3, f"blockers={c['trueFormalIntegrationBlockerCount']}, non={c['nonBlockerPostPubOrFeatureHoldCount']}")
        assert_case("counter_evidence_detected_when_formal_nonzero", gov["counterEvidenceCount"] == 1 and gov["baselineUnchanged"] is False, f"counterEvidence={gov['counterEvidence']}")
        assert_case("overall_verdict_blocked", res["summary"]["overallVerdict"] == "HOLD_FORMAL_INTEGRATION_BLOCKED", f"verdict={res['summary']['overallVerdict']}")
        assert_case("read_only_immutability", res["summary"]["inputImmutabilityVerified"] is True, f"immutability={res['summary']['inputImmutabilityVerified']}")
        assert_case("category_totals_sum_to_unique", sum(c["deduplicatedByCategory"].values()) == c["deduplicatedUniqueHoldCount"], f"sum={sum(c['deduplicatedByCategory'].values())}")

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.formal_prehold_aggregation_selftest.v1",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate, classify, and deduplicate pre-HOLD items across PRs #616-#630."
    )
    parser.add_argument("--self-test", action="store_true", help="Run built-in synthetic self-tests.")
    parser.add_argument("--inputs-dir", type=Path, help="Directory containing read-only PR #616-#630 input JSONs.")
    parser.add_argument("--out-dir", type=Path, help="Directory to write JSON outputs.")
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

    if not args.inputs_dir:
        parser.error("--inputs-dir is required unless --self-test is set.")

    result = aggregate_holds(args.inputs_dir)
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "summary.json").write_text(
            json.dumps(result["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.out_dir / "deduplicated-holds.json").write_text(
            json.dumps(result["deduplicatedHolds"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.out_dir / "raw-hold-signals.json").write_text(
            json.dumps(result["rawSignals"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    print(json.dumps(result["summary"]["counts"], ensure_ascii=False, indent=2))
    print("overallVerdict:", result["summary"]["overallVerdict"])
    print("baselineUnchanged:", result["summary"]["governanceBaselineAudit"]["baselineUnchanged"])
    print("counterEvidenceCount:", result["summary"]["governanceBaselineAudit"]["counterEvidenceCount"])
    print("inputImmutabilityVerified:", result["summary"]["inputImmutabilityVerified"])
    print("trackedInputFilesCount:", result["summary"]["trackedInputFilesCount"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
