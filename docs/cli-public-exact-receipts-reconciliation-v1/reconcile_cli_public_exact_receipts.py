#!/usr/bin/env python3
"""Reconcile cli_public_exact_receipts against existing receipts, central signing jobs/claims, and weekly watch baselines.

Read-only offline reconciliation over checked-out repository files (no bulk re-fetch, no legacy asset archiving).
Workflow Run success alone is NEVER counted as recovery, publication, or genuine feed completion.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head(repo_dir: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def _extract_central_preview_slots(central_preview: dict[str, Any]) -> set[tuple[str, int]]:
    slots: set[tuple[str, int]] = set()
    for ext, info in central_preview.get("matrix", {}).items():
        if isinstance(info, list):
            majors = info
        elif isinstance(info, dict):
            majors = info.get("pgMajors") or info.get("majors") or list(info.keys())
        else:
            majors = []
        for m in majors:
            slots.add((ext, int(str(m).replace("pg", ""))))
    return slots


def _reconcile_external_records(records: list[dict[str, Any]], key_field: str) -> dict[str, Any]:
    missing_url = 0
    missing_sha = 0
    missing_license = 0
    strength_counts: Counter[str] = Counter()
    rows: list[dict[str, Any]] = []

    for r in records:
        item_id = r.get(key_field)
        url = r.get("originalProviderUrl")
        sha = r.get("originalSha256")
        lic_ev = r.get("licenseEvidence")
        if not url:
            missing_url += 1
        if not sha:
            missing_sha += 1
        if not lic_ev:
            missing_license += 1
        strength = (r.get("upstreamVerification") or {}).get("strength") or "unknown"
        strength_counts[strength] += 1
        rows.append(
            {
                "id": item_id,
                "pgMajor": r.get("pgMajor"),
                "upstreamVersion": r.get("upstreamVersion"),
                "assetName": r.get("assetName"),
                "originalProviderUrl": url,
                "originalSha256": sha,
                "originalBytes": r.get("originalBytes"),
                "license": r.get("license"),
                "licenseEvidenceCount": len(lic_ev) if isinstance(lic_ev, list) else (1 if lic_ev else 0),
                "verificationStrength": strength,
            }
        )

    return {
        "recordCount": len(records),
        "missingProviderUrlCount": missing_url,
        "missingSha256Count": missing_sha,
        "missingLicenseEvidenceCount": missing_license,
        "verificationStrengthCounts": dict(sorted(strength_counts.items())),
        "records": rows,
    }


def reconcile(
    catalog_dir: Path,
    build_dir: Path,
    catalog_clean_dir: Path,
    workflow_runs: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    dg_path = catalog_dir / "external" / "direct-get.json"
    sg_path = catalog_dir / "external" / "standalone-get.json"
    ow_base_path = catalog_dir / "external" / "official-windows-watch-baseline.json"
    cm_path = build_dir / "evidence" / "central-manifests" / "all" / "central-zip-t0-t3-manifest.json"
    cp_path = catalog_clean_dir / "site" / "data" / "central-preview.json"
    ow_clean_path = catalog_clean_dir / "site" / "data" / "official-watch.json"

    dg = json.loads(dg_path.read_text(encoding="utf-8"))
    sg = json.loads(sg_path.read_text(encoding="utf-8"))
    ow_base = json.loads(ow_base_path.read_text(encoding="utf-8"))
    cm = json.loads(cm_path.read_text(encoding="utf-8"))
    cp = json.loads(cp_path.read_text(encoding="utf-8"))
    ow_clean = json.loads(ow_clean_path.read_text(encoding="utf-8"))

    # 1. Central signing jobs/claims vs candidate 296 slots
    cp_slots = _extract_central_preview_slots(cp)
    cm_slots: dict[tuple[str, int], dict[str, Any]] = {}
    stage_counts: Counter[str] = Counter()
    verif_levels: Counter[str] = Counter()
    sig_true = 0
    prov_true = 0
    pub_true = 0
    missing_sha = 0

    for item in cm:
        ext = item["extension"]
        stage_counts[str(item.get("stageStatus"))] += 1
        for ent in item.get("entries", []):
            pg = int(ent["pgMajor"])
            cm_slots[(ext, pg)] = ent
            cr = ent.get("cliReceipt", {})
            verif_levels[str(cr.get("verificationLevel"))] += 1
            if cr.get("signatureVerified"):
                sig_true += 1
            if cr.get("provenanceVerified"):
                prov_true += 1
            if cr.get("publicationAuthorized"):
                pub_true += 1
            if not cr.get("sha256"):
                missing_sha += 1

    covered_slots = sorted(cp_slots & set(cm_slots.keys()))
    uncovered_slots = sorted(cp_slots - set(cm_slots.keys()))
    extra_manifest_slots = sorted(set(cm_slots.keys()) - cp_slots)

    uncovered_by_ext: dict[str, list[int]] = {}
    for ext, pg in uncovered_slots:
        uncovered_by_ext.setdefault(ext, []).append(pg)

    extra_by_ext: dict[str, list[int]] = {}
    for ext, pg in extra_manifest_slots:
        extra_by_ext.setdefault(ext, []).append(pg)

    # 2. External direct-get & standalone-get receipts & versioned license evidence
    dg_summary = _reconcile_external_records(dg.get("records", []), "extension")
    sg_summary = _reconcile_external_records(sg.get("records", []), "item")

    # 3. Weekly watch reconciliation
    base_watch_ids = sorted(ow_base.get("knownOfficial", {}).keys())
    clean_watch_ids = sorted(
        (it.get("id") if isinstance(it, dict) else str(it)) for it in ow_clean.get("items", [])
    )
    watch_only_in_baseline = sorted(set(base_watch_ids) - set(clean_watch_ids))
    watch_only_in_clean = sorted(set(clean_watch_ids) - set(base_watch_ids))

    total_uncovered_slots = len(uncovered_slots)
    total_uncovered_ext_records = (
        dg_summary["missingProviderUrlCount"]
        + dg_summary["missingSha256Count"]
        + dg_summary["missingLicenseEvidenceCount"]
        + sg_summary["missingProviderUrlCount"]
        + sg_summary["missingSha256Count"]
        + sg_summary["missingLicenseEvidenceCount"]
    )

    return {
        "schemaVersion": "pgextwin.cli-public-exact-receipts-reconciliation/v1",
        "policy": {
            "bulkRefetchExecuted": False,
            "legacyFullAssetPreservationExecuted": False,
            "runSuccessDoesNotCountAsRecoveryOrPublicationOrGenuineFeed": True,
            "formalInclusionExecuted": False,
            "publicReleaseExecuted": False,
            "realSigningExecuted": False,
            "mergeExecuted": False,
            "upstreamSendExecuted": False,
        },
        "sourceSnapshots": {
            "catalog": {
                "repo": "pgextwin/catalog",
                "head": _git_head(catalog_dir),
                "directGetSha256": _sha256_file(dg_path),
                "standaloneGetSha256": _sha256_file(sg_path),
                "officialWatchBaselineSha256": _sha256_file(ow_base_path),
            },
            "build": {
                "repo": "pgextwin/build",
                "head": _git_head(build_dir),
                "centralManifestSha256": _sha256_file(cm_path),
            },
            "catalogCleanCandidate": {
                "repo": "pgextwin/catalog-clean-candidate",
                "head": _git_head(catalog_clean_dir),
                "centralPreviewSha256": _sha256_file(cp_path),
                "officialWatchSha256": _sha256_file(ow_clean_path),
            },
        },
        "centralReceiptAndClaimsReconciliation": {
            "candidateCentralPreviewExtensionCount": len(cp.get("matrix", {})),
            "candidateCentralPreviewSlotCount": len(cp_slots),
            "candidateReleaseEligible": cp.get("releaseEligible"),
            "existingCentralManifestExtensionCount": len(cm),
            "existingCentralManifestSlotCount": len(cm_slots),
            "existingCentralManifestMissingSha256Count": missing_sha,
            "existingStageStatusCounts": dict(sorted(stage_counts.items())),
            "existingCliReceiptVerificationLevels": dict(sorted(verif_levels.items())),
            "existingCliReceiptSignatureVerifiedTrueCount": sig_true,
            "existingCliReceiptProvenanceVerifiedTrueCount": prov_true,
            "existingCliReceiptPublicationAuthorizedTrueCount": pub_true,
            "coveredExtensionCount": len({e for e, _ in covered_slots}),
            "coveredSlotCount": len(covered_slots),
            "uncoveredExtensionCount": len(uncovered_by_ext),
            "uncoveredSlotCount": total_uncovered_slots,
            "uncoveredSlotsByExtension": {k: sorted(v) for k, v in sorted(uncovered_by_ext.items())},
            "extraInExistingManifestNotInCandidateCount": len(extra_manifest_slots),
            "extraInExistingManifestByExtension": {k: sorted(v) for k, v in sorted(extra_by_ext.items())},
        },
        "externalReceiptsAndLicenseEvidence": {
            "directGet": dg_summary,
            "standaloneGet": sg_summary,
            "combinedExternalRecordCount": dg_summary["recordCount"] + sg_summary["recordCount"],
            "combinedExternalUncoveredCount": total_uncovered_ext_records,
        },
        "weeklyWatchReconciliation": {
            "existingBaselineCount": len(base_watch_ids),
            "existingBaselineIds": base_watch_ids,
            "cleanCandidateWatchCount": len(clean_watch_ids),
            "cleanCandidateWatchIds": clean_watch_ids,
            "inBaselineOnlyCount": len(watch_only_in_baseline),
            "inBaselineOnlyIds": watch_only_in_baseline,
            "inBaselineOnlyNote": "pg_show_plans is tracked under external/direct-get.json (PG 15-18, 4 slots) rather than catalog-clean-candidate/site/data/official-watch.json.",
            "inCleanOnlyCount": len(watch_only_in_clean),
            "inCleanOnlyIds": watch_only_in_clean,
        },
        "observedWorkflowRunsInformationalOnly": workflow_runs or {},
        "uncoveredSummary": {
            "centralReceiptUncoveredSlots": total_uncovered_slots,
            "centralReceiptUncoveredExtensions": len(uncovered_by_ext),
            "externalProviderOrLicenseUncoveredRecords": total_uncovered_ext_records,
            "weeklyWatchBaselineOnlyItems": len(watch_only_in_baseline),
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Reconcile cli_public_exact_receipts across catalog, build, and weekly watch.")
    ap.add_argument("--catalog-dir", required=True)
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--catalog-clean-dir", required=True)
    ap.add_argument("--workflow-runs-json", help="Optional JSON file containing informational latest workflow run metadata")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    wf_runs = None
    if args.workflow_runs_json:
        wf_runs = json.loads(Path(args.workflow_runs_json).read_text(encoding="utf-8"))

    report = reconcile(
        Path(args.catalog_dir).resolve(),
        Path(args.build_dir).resolve(),
        Path(args.catalog_clean_dir).resolve(),
        workflow_runs=wf_runs,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
