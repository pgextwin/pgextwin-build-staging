#!/usr/bin/env python3
"""
Permission-pending 54-item ledger vs. upstream outreach list consistency validator.

Read-only static validator checking across frozen public-safe records
(PR #610, #612, #613, #614, #615):
  1. Duplicate detection: row IDs, contribution repo URLs, existing watch thread URLs,
     and cross-list URL overlap.
  2. Missing-item detection: contiguous PERMISSION-01..54 (54) and CONTRIBUTION-01..25 (25),
     missing public references (8 in #610 frozen live baseline -> 6 residual in #612/#613).
  3. Classification consistency: PERMISSION-* must be PERMISSION_SCOPE_REVIEW (with
     priorWatchOnly subset == 6); CONTRIBUTION-* must be CONTRIBUTION_OR_REPORT_REVIEW
     (no priorWatchOnly, matching 25 contribution repo URLs).
  4. Cross-document arithmetic & authorization invariants: exact parity across
     #610/#612/#613/#614/#615 and contactAuthorized=false / actualContactSent=false.
  5. Explicit HOLD recording for private-master boundary & residual 6 unidentified rows
     (never fabricating private mappings or missing targets).

Includes built-in --self-test proving detection of duplicates, missing rows,
classification mismatches, cross-document drift, and authorization violations.
Zero external dependencies (Python 3 stdlib only). Read-only on all input files.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_valid_https_url(val: Any) -> bool:
    if not isinstance(val, str) or not val.strip():
        return False
    parsed = urlparse(val.strip())
    return parsed.scheme == "https" and bool(parsed.netloc) and "." in parsed.netloc


def validate_permission_and_outreach(
    pr610_path: Path,
    pr612_path: Path,
    pr613_path: Path,
    pr614_path: Path,
    pr615_path: Path | None = None,
) -> dict[str, Any]:
    input_paths = [p for p in [pr610_path, pr612_path, pr613_path, pr614_path, pr615_path] if p is not None]
    before_hashes = {p.name: sha256_file(p) for p in input_paths}

    d610 = json.loads(pr610_path.read_text(encoding="utf-8"))
    d612 = json.loads(pr612_path.read_text(encoding="utf-8"))
    d613 = json.loads(pr613_path.read_text(encoding="utf-8"))
    d614 = json.loads(pr614_path.read_text(encoding="utf-8"))
    d615 = json.loads(pr615_path.read_text(encoding="utf-8")) if pr615_path else None

    findings: list[dict[str, Any]] = []
    checks_executed = 0
    checks_passed = 0

    def record_check(
        ok: bool,
        category: str,
        code: str,
        target: str,
        detail: str,
    ) -> None:
        nonlocal checks_executed, checks_passed
        checks_executed += 1
        if ok:
            checks_passed += 1
        else:
            findings.append(
                {
                    "category": category,
                    "code": code,
                    "target": target,
                    "detail": detail,
                }
            )

    rows: list[dict[str, Any]] = d610.get("rowWorksheet", [])
    cur610 = d610.get("current", {})
    pub610 = d610.get("publicSourceEvidence", {})

    # --- 1. Duplicate checks ---
    row_ids = [str(r.get("row", "")) for r in rows]
    dup_row_ids = sorted(k for k, v in Counter(row_ids).items() if v > 1)
    record_check(
        len(dup_row_ids) == 0,
        "duplicate",
        "DUPLICATE_ROW_ID",
        "pr610.rowWorksheet",
        f"Duplicate row IDs detected: {dup_row_ids}",
    )

    contrib_urls: list[str] = pub610.get("contributionSourceRepositoryUrls", [])
    norm_contrib_urls = [u.strip().rstrip("/").lower() for u in contrib_urls]
    dup_contrib_urls = sorted(k for k, v in Counter(norm_contrib_urls).items() if v > 1)
    record_check(
        len(dup_contrib_urls) == 0,
        "duplicate",
        "DUPLICATE_CONTRIBUTION_URL",
        "pr610.publicSourceEvidence.contributionSourceRepositoryUrls",
        f"Duplicate contribution repository URLs: {dup_contrib_urls}",
    )

    watch_urls: list[str] = pub610.get("alreadyPublicExistingThreadUrls", [])
    norm_watch_urls = [u.strip().rstrip("/").lower() for u in watch_urls]
    dup_watch_urls = sorted(k for k, v in Counter(norm_watch_urls).items() if v > 1)
    record_check(
        len(dup_watch_urls) == 0,
        "duplicate",
        "DUPLICATE_WATCH_THREAD_URL",
        "pr610.publicSourceEvidence.alreadyPublicExistingThreadUrls",
        f"Duplicate existing thread URLs: {dup_watch_urls}",
    )

    cross_url_overlap = sorted(set(norm_contrib_urls) & set(norm_watch_urls))
    record_check(
        len(cross_url_overlap) == 0,
        "duplicate",
        "CROSS_LIST_URL_OVERLAP",
        "pr610.publicSourceEvidence",
        f"URLs appear in both contribution repo list and existing thread list: {cross_url_overlap}",
    )

    # --- 2. Missing-row & sequence completeness checks ---
    expected_perm_ids = [f"PERMISSION-{i:02d}" for i in range(1, 55)]
    expected_contrib_ids = [f"CONTRIBUTION-{i:02d}" for i in range(1, 26)]
    actual_perm_rows = [r for r in rows if str(r.get("row", "")).startswith("PERMISSION-")]
    actual_contrib_rows = [r for r in rows if str(r.get("row", "")).startswith("CONTRIBUTION-")]
    other_prefix_rows = [
        r.get("row")
        for r in rows
        if not str(r.get("row", "")).startswith(("PERMISSION-", "CONTRIBUTION-"))
    ]

    missing_perm_ids = sorted(set(expected_perm_ids) - {r.get("row") for r in actual_perm_rows})
    extra_perm_ids = sorted({r.get("row") for r in actual_perm_rows} - set(expected_perm_ids))
    missing_contrib_ids = sorted(set(expected_contrib_ids) - {r.get("row") for r in actual_contrib_rows})
    extra_contrib_ids = sorted({r.get("row") for r in actual_contrib_rows} - set(expected_contrib_ids))

    record_check(
        len(missing_perm_ids) == 0 and len(extra_perm_ids) == 0,
        "missing",
        "PERMISSION_54_SEQUENCE_MISMATCH",
        "pr610.rowWorksheet",
        f"Missing permission rows: {missing_perm_ids}; extra: {extra_perm_ids}",
    )
    record_check(
        len(missing_contrib_ids) == 0 and len(extra_contrib_ids) == 0,
        "missing",
        "CONTRIBUTION_25_SEQUENCE_MISMATCH",
        "pr610.rowWorksheet",
        f"Missing contribution rows: {missing_contrib_ids}; extra: {extra_contrib_ids}",
    )
    record_check(
        len(other_prefix_rows) == 0,
        "missing",
        "UNKNOWN_ROW_PREFIX",
        "pr610.rowWorksheet",
        f"Unexpected row prefixes: {other_prefix_rows}",
    )
    record_check(
        len(contrib_urls) == 25 and all(is_valid_https_url(u) for u in contrib_urls),
        "missing",
        "CONTRIBUTION_URL_COUNT_OR_SYNTAX_INVALID",
        "pr610.publicSourceEvidence.contributionSourceRepositoryUrls",
        f"Expected 25 valid HTTPS URLs, got {len(contrib_urls)}.",
    )
    record_check(
        len(watch_urls) == 4 and all(is_valid_https_url(u) for u in watch_urls),
        "missing",
        "PUBLIC_WATCH_URL_COUNT_OR_SYNTAX_INVALID",
        "pr610.publicSourceEvidence.alreadyPublicExistingThreadUrls",
        f"Expected 4 valid HTTPS thread URLs, got {len(watch_urls)}.",
    )

    # --- 3. Classification consistency checks (許可取得型 vs 貢献/報告型) ---
    perm_kind_mismatches = [
        r.get("row")
        for r in actual_perm_rows
        if r.get("kind") != "PERMISSION_SCOPE_REVIEW"
    ]
    contrib_kind_mismatches = [
        r.get("row")
        for r in actual_contrib_rows
        if r.get("kind") != "CONTRIBUTION_OR_REPORT_REVIEW"
    ]
    contrib_watch_violations = [
        r.get("row")
        for r in actual_contrib_rows
        if r.get("priorWatchOnly") is True
    ]
    perm_watch_rows = [
        r.get("row") for r in actual_perm_rows if r.get("priorWatchOnly") is True
    ]

    record_check(
        len(perm_kind_mismatches) == 0,
        "classification",
        "PERMISSION_ROW_KIND_MISMATCH",
        "pr610.rowWorksheet",
        f"PERMISSION-* rows with non-PERMISSION_SCOPE_REVIEW kind: {perm_kind_mismatches}",
    )
    record_check(
        len(contrib_kind_mismatches) == 0,
        "classification",
        "CONTRIBUTION_ROW_KIND_MISMATCH",
        "pr610.rowWorksheet",
        f"CONTRIBUTION-* rows with non-CONTRIBUTION_OR_REPORT_REVIEW kind: {contrib_kind_mismatches}",
    )
    record_check(
        len(contrib_watch_violations) == 0,
        "classification",
        "WATCH_FLAG_MISCLASSIFIED_IN_CONTRIBUTION",
        "pr610.rowWorksheet",
        f"CONTRIBUTION-* rows wrongly flagged priorWatchOnly=true: {contrib_watch_violations}",
    )
    record_check(
        len(perm_watch_rows) == 6,
        "classification",
        "PERMISSION_WATCH_SUBSET_COUNT_MISMATCH",
        "pr610.rowWorksheet",
        f"Expected 6 priorWatchOnly=true rows inside permission 54, found {len(perm_watch_rows)}: {perm_watch_rows}",
    )

    # Public reference flags inside #610 frozen live baseline
    perm_ref_true = [
        r.get("row") for r in actual_perm_rows if r.get("publicReferenceAvailableInPrivateMaster") is True
    ]
    perm_ref_false = [
        r.get("row") for r in actual_perm_rows if r.get("publicReferenceAvailableInPrivateMaster") is False
    ]
    contrib_ref_true = [
        r.get("row") for r in actual_contrib_rows if r.get("publicReferenceAvailableInPrivateMaster") is True
    ]
    contrib_ref_false = [
        r.get("row") for r in actual_contrib_rows if r.get("publicReferenceAvailableInPrivateMaster") is False
    ]

    record_check(
        len(perm_ref_true) == 46 and len(perm_ref_false) == 8,
        "cross_doc",
        "PR610_PERMISSION_PUBLIC_REF_COUNT_MISMATCH",
        "pr610.rowWorksheet",
        f"Expected 46 true / 8 false in PERMISSION-*, got {len(perm_ref_true)} true / {len(perm_ref_false)} false.",
    )
    record_check(
        len(contrib_ref_true) == 25 and len(contrib_ref_false) == 0,
        "cross_doc",
        "PR610_CONTRIBUTION_PUBLIC_REF_COUNT_MISMATCH",
        "pr610.rowWorksheet",
        f"Expected 25 true / 0 false in CONTRIBUTION-*, got {len(contrib_ref_true)} true / {len(contrib_ref_false)} false.",
    )

    # Authorization / safety invariants on all 79 rows
    auth_violations = [
        r.get("row")
        for r in rows
        if r.get("contactAuthorized") is not False
        or r.get("actualContactSent") is not False
        or r.get("approvalReceipt") is not None
        or r.get("lastActualActionReceipt") is not None
        or r.get("status") != "HOLD_POST_PUBLICATION_AND_SCOPE_APPROVAL"
    ]
    record_check(
        len(auth_violations) == 0,
        "authorization",
        "ROW_AUTHORIZATION_OR_HOLD_INVARIANT_BROKEN",
        "pr610.rowWorksheet",
        f"Rows violating HOLD/no-contact invariant: {auth_violations}",
    )

    # --- 4. Cross-document arithmetic reconciliation (#610 vs #612 vs #613 vs #614 vs #615) ---
    c612 = d612.get("counts", {})
    c613 = d613.get("counts", {})
    r614 = d614.get("registry", {})
    ref614 = d614.get("referenceClasses", {})

    record_check(
        cur610.get("permissionQueue54") == 54
        and cur610.get("contributionQueue25") == 25
        and cur610.get("distinctReviewRows") == 79
        and len(rows) == 79,
        "cross_doc",
        "PR610_SUMMARY_MISMATCH",
        "pr610.current",
        "PR #610 summary counts do not match 54 + 25 = 79.",
    )
    record_check(
        c612.get("registryRows") == 79
        and c612.get("permissionReviewRows") == 54
        and c612.get("contributionReviewRows") == 25
        and c612.get("priorCurrentPublicRepoOrIssueIdentityConfirmed") == 71
        and c612.get("additionalExactRepoReferencesIdentifiedFromExistingRecords") == 2
        and c612.get("identifiedReferencesByEitherEvidenceClass") == 73
        and c612.get("permissionReferenceCountByEitherClass") == 48
        and c612.get("contributionReferenceCountByEitherClass") == 25
        and c612.get("unidentifiedReferencesRemaining") == 6
        and sum(item.get("count", 0) for item in d612.get("reasons", [])) == 6,
        "cross_doc",
        "PR612_REASSESSMENT_ARITHMETIC_MISMATCH",
        "pr612.counts",
        "PR #612 counts (71 + 2 = 73, remaining 6 = 3+1+2) are inconsistent.",
    )

    disp_rows = d613.get("dispositionRows", [])
    disp_ids = [r.get("id") for r in disp_rows]
    record_check(
        c613.get("unifiedRows") == 79
        and c613.get("permissionRows") == 54
        and c613.get("contributionRows") == 25
        and c613.get("identifiedTotal") == 73
        and c613.get("residualStillUnidentified") == 6
        and len(disp_rows) == 6
        and len(set(disp_ids)) == 6
        and sum(g.get("count", 0) for g in d613.get("reasonGroupCounts", [])) == 6
        and all(
            r.get("contactAuthorized") is False
            and r.get("contactSent") is False
            and r.get("privateMappingPublished") is False
            for r in disp_rows
        ),
        "cross_doc",
        "PR613_DISPOSITION_MISMATCH",
        "pr613.dispositionRows",
        "PR #613 residual-6 anonymous dispositions or counts are inconsistent.",
    )

    record_check(
        r614.get("total") == 79
        and r614.get("permission") == 54
        and r614.get("contribution") == 25
        and r614.get("watchInsidePermission") == 6
        and ref614.get("frozenLive610", {}).get("total") == 71
        and ref614.get("recordOnlySupplement612", {}).get("total") == 2
        and ref614.get("aggregateIdentified", {}).get("total") == 73
        and ref614.get("remainingUnidentified", {}).get("total") == 6,
        "cross_doc",
        "PR614_CROSS_AUDIT_MISMATCH",
        "pr614",
        "PR #614 cross-audit registry/reference counts do not match #610/#612/#613.",
    )

    if d615 is not None:
        up615 = d615.get("relatedNoExtraRows", {}).get("upstream", {})
        diag615 = d615.get("diagnostic", {})
        record_check(
            up615.get("singlePrivateQueue") == 79
            and up615.get("permission54") == 54
            and up615.get("contribution25") == 25
            and up615.get("existingWatchWithinPermission6") == 6
            and up615.get("priorLive71") == 71
            and up615.get("existingSupplement2") == 2
            and up615.get("identified73") == 73
            and up615.get("unidentified6") == 6
            and diag615.get("diagnosed") == 296
            and diag615.get("repairPending") == 0
            and diag615.get("formal") == 0,
            "cross_doc",
            "PR615_OWNER_PACKET_MISMATCH",
            "pr615.relatedNoExtraRows.upstream",
            "PR #615 owner packet upstream/diagnostic counts do not match.",
        )

    after_hashes = {p.name: sha256_file(p) for p in input_paths}
    inputs_unchanged = before_hashes == after_hashes

    structural_pass = len(findings) == 0 and inputs_unchanged

    hold_items = [
        {
            "code": "PRIVATE_MASTER_ROW_BINDING_UNOBSERVED_IN_PUBLIC_STAGING",
            "count": 79,
            "detail": (
                "The authoritative private master (54 permission + 25 contribution = 79 rows, "
                "sourceRowsPublicExportFalse=79, sha256=bbcb6e440e43065e4c4d81cbfbd2cec1bc077e659dada369162c3a76d4f465c8) "
                "is not exported to public staging. Exact recipient/repo-level de-duplication between the 54 private "
                "permission rows and 25 public contribution repos cannot be independently re-verified from masked public ordinals alone."
            ),
        },
        {
            "code": "RESIDUAL_SIX_PERMISSION_ROWS_UNIDENTIFIED",
            "count": 6,
            "detail": (
                "6/54 permission rows (RESIDUAL-A..F in #613: 3 scope/repo absent, 1 package index only, "
                "2 private read-only watches) lack a confirmed public source repository or issue reference; "
                "not fabricated and closed against further search per #613."
            ),
        },
        {
            "code": "TWO_EXISTING_RECORD_REFS_NOT_LIVE_RECHECKED",
            "count": 2,
            "detail": (
                "2 permission references added in #612 (71 -> 73) are existing-record-only without live recheck; "
                "PR #610 frozen live snapshot retains 8 publicReferenceAvailableInPrivateMaster=false rows "
                f"({', '.join(perm_ref_false)})."
            ),
        },
        {
            "code": "ALL_79_ROWS_HELD_PENDING_PUBLICATION_AND_PER_CONTACT_APPROVAL",
            "count": 79,
            "detail": (
                "All 79 rows remain contactAuthorized=false, actualContactSent=false, "
                "status=HOLD_POST_PUBLICATION_AND_SCOPE_APPROVAL; outreach is gated behind formal publication, "
                "SEO/PGPORT, and individual per-contact owner approval."
            ),
        },
    ]

    return {
        "schema": "pgextwin.permission54-outreach-consistency-report/v1",
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "structuralCheckVerdict": "PASS" if structural_pass else "FAIL",
            "operationalReadinessVerdict": "HOLD",
            "inputsUnchanged": inputs_unchanged,
            "productionDataMutated": not inputs_unchanged,
        },
        "sourceInputs": {
            "filesAudited": len(before_hashes),
            "fileSha256": before_hashes,
        },
        "counts": {
            "checksExecuted": checks_executed,
            "checksPassed": checks_passed,
            "checksFailed": checks_executed - checks_passed,
            "findingsCount": len(findings),
            "unifiedRows": len(rows),
            "permissionRows": len(actual_perm_rows),
            "contributionRows": len(actual_contrib_rows),
            "watchSubsetInsidePermission": len(perm_watch_rows),
            "watchSubsetRowIds": perm_watch_rows,
            "duplicateRowIds": len(dup_row_ids),
            "duplicateContributionUrls": len(dup_contrib_urls),
            "duplicateWatchUrls": len(dup_watch_urls),
            "crossListUrlOverlap": len(cross_url_overlap),
            "missingPermissionRows": len(missing_perm_ids),
            "missingContributionRows": len(missing_contrib_ids),
            "classificationMismatches": (
                len(perm_kind_mismatches)
                + len(contrib_kind_mismatches)
                + len(contrib_watch_violations)
            ),
            "authorizationViolations": len(auth_violations),
            "pr610FrozenLivePublicRefTrue": len(perm_ref_true) + len(contrib_ref_true),
            "pr610FrozenLivePublicRefFalse": len(perm_ref_false) + len(contrib_ref_false),
            "pr610FrozenLiveMissingRowIds": perm_ref_false,
            "pr612RecordOnlyAdditionalRefs": c612.get("additionalExactRepoReferencesIdentifiedFromExistingRecords"),
            "aggregateIdentifiedRefs": c612.get("identifiedReferencesByEitherEvidenceClass"),
            "residualUnidentifiedRefs": c612.get("unidentifiedReferencesRemaining"),
            "holdItemCount": len(hold_items),
        },
        "holdItems": hold_items,
        "findings": findings,
    }


def _make_clean_fixture(base: Path) -> tuple[Path, Path, Path, Path, Path]:
    base.mkdir(parents=True, exist_ok=True)
    watch_ordinals = {5, 20, 24, 34, 43, 45}
    false_ordinals = {3, 4, 20, 24, 38, 40, 41, 48}
    rows = []
    for i in range(1, 55):
        rows.append(
            {
                "row": f"PERMISSION-{i:02d}",
                "kind": "PERMISSION_SCOPE_REVIEW",
                "publicReferenceAvailableInPrivateMaster": i not in false_ordinals,
                "contactAuthorized": False,
                "actualContactSent": False,
                "approvalReceipt": None,
                "lastActualActionReceipt": None,
                "status": "HOLD_POST_PUBLICATION_AND_SCOPE_APPROVAL",
                "priorWatchOnly": i in watch_ordinals,
            }
        )
    for i in range(1, 26):
        rows.append(
            {
                "row": f"CONTRIBUTION-{i:02d}",
                "kind": "CONTRIBUTION_OR_REPORT_REVIEW",
                "publicReferenceAvailableInPrivateMaster": True,
                "contactAuthorized": False,
                "actualContactSent": False,
                "approvalReceipt": None,
                "lastActualActionReceipt": None,
                "status": "HOLD_POST_PUBLICATION_AND_SCOPE_APPROVAL",
            }
        )
    d610 = {
        "current": {
            "permissionQueue54": 54,
            "contributionQueue25": 25,
            "distinctReviewRows": 79,
        },
        "publicSourceEvidence": {
            "contributionSourceRepositoryUrls": [f"https://github.com/org/repo-{i:02d}" for i in range(1, 26)],
            "alreadyPublicExistingThreadUrls": [f"https://github.com/org/watch-{i}/issues/{i}" for i in range(1, 5)],
        },
        "rowWorksheet": rows,
    }
    d612 = {
        "counts": {
            "registryRows": 79,
            "permissionReviewRows": 54,
            "contributionReviewRows": 25,
            "priorCurrentPublicRepoOrIssueIdentityConfirmed": 71,
            "additionalExactRepoReferencesIdentifiedFromExistingRecords": 2,
            "identifiedReferencesByEitherEvidenceClass": 73,
            "permissionReferenceCountByEitherClass": 48,
            "contributionReferenceCountByEitherClass": 25,
            "unidentifiedReferencesRemaining": 6,
        },
        "reasons": [{"count": 3}, {"count": 1}, {"count": 2}],
    }
    d613 = {
        "counts": {
            "unifiedRows": 79,
            "permissionRows": 54,
            "contributionRows": 25,
            "identifiedTotal": 73,
            "residualStillUnidentified": 6,
        },
        "dispositionRows": [
            {
                "id": f"RESIDUAL-{ch}",
                "contactAuthorized": False,
                "contactSent": False,
                "privateMappingPublished": False,
            }
            for ch in "ABCDEF"
        ],
        "reasonGroupCounts": [{"count": 3}, {"count": 1}, {"count": 2}],
    }
    d614 = {
        "registry": {"total": 79, "permission": 54, "contribution": 25, "watchInsidePermission": 6},
        "referenceClasses": {
            "frozenLive610": {"total": 71},
            "recordOnlySupplement612": {"total": 2},
            "aggregateIdentified": {"total": 73},
            "remainingUnidentified": {"total": 6},
        },
    }
    d615 = {
        "diagnostic": {"diagnosed": 296, "repairPending": 0, "formal": 0},
        "relatedNoExtraRows": {
            "upstream": {
                "singlePrivateQueue": 79,
                "permission54": 54,
                "contribution25": 25,
                "existingWatchWithinPermission6": 6,
                "priorLive71": 71,
                "existingSupplement2": 2,
                "identified73": 73,
                "unidentified6": 6,
            }
        },
    }
    paths = []
    for name, obj in [("610.json", d610), ("612.json", d612), ("613.json", d613), ("614.json", d614), ("615.json", d615)]:
        fp = base / name
        fp.write_text(json.dumps(obj), encoding="utf-8")
        paths.append(fp)
    return tuple(paths)  # type: ignore[return-value]


def run_self_test() -> dict[str, Any]:
    cases: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Clean pass (structural PASS, operational HOLD)
        p1 = _make_clean_fixture(root / "c1")
        r1 = validate_permission_and_outreach(*p1)
        assert r1["governance"]["structuralCheckVerdict"] == "PASS" and r1["governance"]["operationalReadinessVerdict"] == "HOLD", r1
        cases.append("pass_clean_54_plus_25_with_expected_hold")

        # 2. Duplicate row ID
        p2 = _make_clean_fixture(root / "c2")
        j = json.loads(p2[0].read_text())
        j["rowWorksheet"].append(copy.deepcopy(j["rowWorksheet"][0]))
        p2[0].write_text(json.dumps(j))
        r2 = validate_permission_and_outreach(*p2)
        assert r2["governance"]["structuralCheckVerdict"] == "FAIL"
        assert any(f["code"] == "DUPLICATE_ROW_ID" for f in r2["findings"])
        cases.append("detect_duplicate_row_id")

        # 3. Duplicate contribution URL
        p3 = _make_clean_fixture(root / "c3")
        j = json.loads(p3[0].read_text())
        j["publicSourceEvidence"]["contributionSourceRepositoryUrls"][1] = j["publicSourceEvidence"]["contributionSourceRepositoryUrls"][0]
        p3[0].write_text(json.dumps(j))
        r3 = validate_permission_and_outreach(*p3)
        assert any(f["code"] == "DUPLICATE_CONTRIBUTION_URL" for f in r3["findings"])
        cases.append("detect_duplicate_contribution_url")

        # 4. Missing permission row
        p4 = _make_clean_fixture(root / "c4")
        j = json.loads(p4[0].read_text())
        j["rowWorksheet"] = [r for r in j["rowWorksheet"] if r["row"] != "PERMISSION-54"]
        p4[0].write_text(json.dumps(j))
        r4 = validate_permission_and_outreach(*p4)
        assert any(f["code"] == "PERMISSION_54_SEQUENCE_MISMATCH" for f in r4["findings"])
        cases.append("detect_missing_permission_row")

        # 5. Classification mismatch (PERMISSION row with CONTRIBUTION kind & watch flag in CONTRIBUTION)
        p5 = _make_clean_fixture(root / "c5")
        j = json.loads(p5[0].read_text())
        j["rowWorksheet"][9]["kind"] = "CONTRIBUTION_OR_REPORT_REVIEW"
        j["rowWorksheet"][54]["priorWatchOnly"] = True
        p5[0].write_text(json.dumps(j))
        r5 = validate_permission_and_outreach(*p5)
        codes = {f["code"] for f in r5["findings"]}
        assert "PERMISSION_ROW_KIND_MISMATCH" in codes and "WATCH_FLAG_MISCLASSIFIED_IN_CONTRIBUTION" in codes
        cases.append("detect_classification_mismatch")

        # 6. Cross-document arithmetic mismatch
        p6 = _make_clean_fixture(root / "c6")
        j = json.loads(p6[1].read_text())
        j["counts"]["identifiedReferencesByEitherEvidenceClass"] = 74
        p6[1].write_text(json.dumps(j))
        r6 = validate_permission_and_outreach(*p6)
        assert any(f["code"] == "PR612_REASSESSMENT_ARITHMETIC_MISMATCH" for f in r6["findings"])
        cases.append("detect_cross_doc_count_mismatch")

        # 7. Authorization invariant violation
        p7 = _make_clean_fixture(root / "c7")
        j = json.loads(p7[0].read_text())
        j["rowWorksheet"][0]["contactAuthorized"] = True
        p7[0].write_text(json.dumps(j))
        r7 = validate_permission_and_outreach(*p7)
        assert any(f["code"] == "ROW_AUTHORIZATION_OR_HOLD_INVARIANT_BROKEN" for f in r7["findings"])
        cases.append("detect_unauthorized_contact_flag")

    return {"selfTest": "PASS", "caseCount": len(cases), "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate permission-54 vs upstream outreach consistency.")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--pr610", type=Path)
    parser.add_argument("--pr612", type=Path)
    parser.add_argument("--pr613", type=Path)
    parser.add_argument("--pr614", type=Path)
    parser.add_argument("--pr615", type=Path, default=None)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, ensure_ascii=False))
        return 0

    if not all([args.pr610, args.pr612, args.pr613, args.pr614]):
        parser.error("--pr610, --pr612, --pr613, and --pr614 are required unless --self-test is set.")

    report = validate_permission_and_outreach(
        args.pr610.resolve(),
        args.pr612.resolve(),
        args.pr613.resolve(),
        args.pr614.resolve(),
        args.pr615.resolve() if args.pr615 else None,
    )
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "governance": report["governance"],
                "counts": report["counts"],
                "findingsCount": len(report["findings"]),
                "holdCodes": [h["code"] for h in report["holdItems"]],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0 if report["governance"]["structuralCheckVerdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
