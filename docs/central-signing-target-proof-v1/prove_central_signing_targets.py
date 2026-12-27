#!/usr/bin/env python3
"""Central signing target proof auditor across build, build-clean-candidate, catalog, and catalog-clean-candidate.

Reconciles:
  1. Central signing target jobs/claims (build/evidence/central-manifests/all/central-zip-t0-t3-manifest.json)
     against candidate 63 extensions / 296 slots (catalog-clean-candidate/site/data/central-preview.json)
  2. Pinned upstream versions, source URLs, and versioned license files across all 63 extensions in build-clean-candidate
     and version drift against legacy build/extensions
  3. T0->T1->T2 handoff SHA-256 chain & cliReceipt verification flags
  4. External direct-get / standalone-get receipts & license evidence and weekly watch baselines

Read-only offline proof (no bulk re-fetch, no legacy asset archiving, no signing/publication/merge).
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


def _extract_upstream_summary(ext_json: dict[str, Any]) -> dict[str, Any]:
    up = ext_json.get("upstream", {})
    host = up.get("host") or "github.com"
    repo = up.get("repository")
    source_url = f"https://{host}/{repo}" if repo else None
    per_pg = up.get("perPostgresql")
    if isinstance(per_pg, dict) and per_pg:
        versions = {str(k): v.get("version") for k, v in sorted(per_pg.items())}
        commits = {str(k): v.get("commit") for k, v in sorted(per_pg.items())}
        complete = bool(repo) and all(v.get("version") and v.get("commit") for v in per_pg.values())
    else:
        versions = up.get("version")
        commits = up.get("commit")
        complete = bool(repo and versions and commits)
    return {
        "sourceUrl": source_url,
        "versions": versions,
        "commits": commits,
        "upstreamComplete": complete,
    }


def _extract_preview_slots(cp: dict[str, Any]) -> set[tuple[str, int]]:
    slots: set[tuple[str, int]] = set()
    for ext, info in cp.get("matrix", {}).items():
        majors = info if isinstance(info, list) else info.get("pgMajors") or info.get("majors") or list(info.keys())
        for m in majors:
            slots.add((ext, int(str(m).replace("pg", ""))))
    return slots


def build_proof(
    build_dir: Path,
    build_clean_dir: Path,
    catalog_dir: Path,
    catalog_clean_dir: Path,
) -> dict[str, Any]:
    cm_path = build_dir / "evidence" / "central-manifests" / "all" / "central-zip-t0-t3-manifest.json"
    cp_path = catalog_clean_dir / "site" / "data" / "central-preview.json"
    dg_path = catalog_dir / "external" / "direct-get.json"
    sg_path = catalog_dir / "external" / "standalone-get.json"
    ow_base_path = catalog_dir / "external" / "official-windows-watch-baseline.json"
    ow_clean_path = catalog_clean_dir / "site" / "data" / "official-watch.json"

    cm = json.loads(cm_path.read_text(encoding="utf-8"))
    cp = json.loads(cp_path.read_text(encoding="utf-8"))
    dg = json.loads(dg_path.read_text(encoding="utf-8"))
    sg = json.loads(sg_path.read_text(encoding="utf-8"))
    ow_base = json.loads(ow_base_path.read_text(encoding="utf-8"))
    ow_clean = json.loads(ow_clean_path.read_text(encoding="utf-8"))

    # 1. Central manifest signing targets & T0->T2 handoff chain
    cp_slots = _extract_preview_slots(cp)
    cm_slots: dict[tuple[str, int], dict[str, Any]] = {}
    unique_signing_runs: set[Any] = set()
    unique_od01_tags: set[Any] = set()
    handoff_identical_count = 0
    handoff_mutated_final_match_count = 0
    handoff_broken_count = 0
    handoff_mutated_by_ext: dict[str, list[int]] = {}
    sig_verified_true = 0
    prov_verified_true = 0
    pub_authorized_true = 0

    for item in cm:
        ext = item["extension"]
        unique_signing_runs.add(item.get("signingRunId"))
        unique_od01_tags.add(item.get("od01Tag"))
        for ent in item.get("entries", []):
            pg = int(ent["pgMajor"])
            cm_slots[(ext, pg)] = ent
            ho = ent.get("handoffs", {})
            t0 = (ho.get("T0") or {}).get("sha256")
            t1 = (ho.get("T1") or {}).get("sha256")
            t2 = (ho.get("T2") or {}).get("sha256")
            cr = ent.get("cliReceipt", {})
            cr_sha = cr.get("sha256")
            if cr.get("signatureVerified"):
                sig_verified_true += 1
            if cr.get("provenanceVerified"):
                prov_verified_true += 1
            if cr.get("publicationAuthorized"):
                pub_authorized_true += 1

            if t0 and t1 and t2 and cr_sha and (t0 == t1 == t2 == cr_sha):
                handoff_identical_count += 1
            elif t0 and t1 and t2 and cr_sha and (t2 == cr_sha):
                handoff_mutated_final_match_count += 1
                handoff_mutated_by_ext.setdefault(ext, []).append(pg)
            else:
                handoff_broken_count += 1

    covered_slots = sorted(cp_slots & set(cm_slots.keys()))
    uncovered_slots = sorted(cp_slots - set(cm_slots.keys()))
    extra_manifest_slots = sorted(set(cm_slots.keys()) - cp_slots)

    uncovered_by_ext: dict[str, list[int]] = {}
    for ext, pg in uncovered_slots:
        uncovered_by_ext.setdefault(ext, []).append(pg)
    extra_by_ext: dict[str, list[int]] = {}
    for ext, pg in extra_manifest_slots:
        extra_by_ext.setdefault(ext, []).append(pg)

    # 2. All 63 candidate extensions: pinned version, upstream URL, license field & files, and drift vs legacy build
    missing_upstream_exts: list[str] = []
    missing_license_field_exts: list[str] = []
    missing_license_file_exts: list[str] = []
    version_drift_legacy_vs_clean: list[dict[str, Any]] = []

    for ext in sorted(cp.get("matrix", {}).keys()):
        ej_path = build_clean_dir / "extensions" / ext / "extension.json"
        if not ej_path.exists():
            missing_upstream_exts.append(ext)
            missing_license_field_exts.append(ext)
            missing_license_file_exts.append(ext)
            continue
        ej = json.loads(ej_path.read_text(encoding="utf-8"))
        up_sum = _extract_upstream_summary(ej)
        if not up_sum["upstreamComplete"]:
            missing_upstream_exts.append(ext)
        if not ej.get("license"):
            missing_license_field_exts.append(ext)
        lic_dir = build_clean_dir / "extensions" / ext / "licenses"
        if not lic_dir.exists() or not any(lic_dir.iterdir()):
            missing_license_file_exts.append(ext)

        leg_ej_path = build_dir / "extensions" / ext / "extension.json"
        if leg_ej_path.exists():
            leg_up = _extract_upstream_summary(json.loads(leg_ej_path.read_text(encoding="utf-8")))
            if leg_up["versions"] != up_sum["versions"] or leg_up["commits"] != up_sum["commits"]:
                version_drift_legacy_vs_clean.append(
                    {
                        "extension": ext,
                        "legacyBuildVersion": leg_up["versions"],
                        "cleanCandidateVersion": up_sum["versions"],
                        "candidatePgMajors": sorted(int(str(m).replace("pg", "")) for m in (cp["matrix"][ext] if isinstance(cp["matrix"][ext], list) else cp["matrix"][ext].get("pgMajors", []))),
                    }
                )

    # 3. External receipts (direct-get + standalone-get) & weekly watch baselines
    dg_records = dg.get("records", [])
    sg_records = sg.get("records", [])
    ext_missing = sum(
        1
        for r in (dg_records + sg_records)
        if not (r.get("originalProviderUrl") and r.get("originalSha256") and r.get("licenseEvidence"))
    )
    base_watch = sorted(ow_base.get("knownOfficial", {}).keys())
    clean_watch = sorted((it.get("id") if isinstance(it, dict) else str(it)) for it in ow_clean.get("items", []))
    watch_baseline_only = sorted(set(base_watch) - set(clean_watch))

    return {
        "schemaVersion": "pgextwin.central-signing-target-proof/v1",
        "policy": {
            "bulkRefetchExecuted": False,
            "legacyFullAssetPreservationExecuted": False,
            "runSuccessDoesNotCountAsRecoveryOrPublicationOrGenuineFeed": True,
            "formalInclusionExecuted": False,
            "publicReleaseExecuted": False,
            "realSigningExecuted": False,
            "mergeExecuted": False,
            "repoMutationExecuted": False,
            "upstreamSendExecuted": False,
        },
        "sourceSnapshots": {
            "build": {"repo": "pgextwin/build", "head": _git_head(build_dir), "centralManifestSha256": _sha256_file(cm_path)},
            "buildCleanCandidate": {"repo": "pgextwin/build-clean-candidate", "head": _git_head(build_clean_dir)},
            "catalog": {"repo": "pgextwin/catalog", "head": _git_head(catalog_dir), "directGetSha256": _sha256_file(dg_path), "standaloneGetSha256": _sha256_file(sg_path)},
            "catalogCleanCandidate": {"repo": "pgextwin/catalog-clean-candidate", "head": _git_head(catalog_clean_dir), "centralPreviewSha256": _sha256_file(cp_path)},
        },
        "centralSigningTargets": {
            "candidateExtensionCount": len(cp.get("matrix", {})),
            "candidateSlotCount": len(cp_slots),
            "existingSignedManifestExtensionCount": len(cm),
            "existingSignedManifestSlotCount": len(cm_slots),
            "uniqueSigningRunIdCount": len(unique_signing_runs),
            "uniqueOd01TagCount": len(unique_od01_tags),
            "coveredExtensionCount": len({e for e, _ in covered_slots}),
            "coveredSlotCount": len(covered_slots),
            "uncoveredExtensionCount": len(uncovered_by_ext),
            "uncoveredSlotCount": len(uncovered_slots),
            "uncoveredSlotsByExtension": {k: sorted(v) for k, v in sorted(uncovered_by_ext.items())},
            "extraInLegacyManifestCount": len(extra_manifest_slots),
            "extraInLegacyManifestByExtension": {k: sorted(v) for k, v in sorted(extra_by_ext.items())},
            "handoffChain": {
                "t0EqT1EqT2EqCliReceiptCount": handoff_identical_count,
                "t0ToT2MutatedButT2EqCliReceiptCount": handoff_mutated_final_match_count,
                "mutatedByExtension": {k: sorted(v) for k, v in sorted(handoff_mutated_by_ext.items())},
                "brokenCount": handoff_broken_count,
            },
            "claimsAuthorizationFlags": {
                "signatureVerifiedTrueCount": sig_verified_true,
                "provenanceVerifiedTrueCount": prov_verified_true,
                "publicationAuthorizedTrueCount": pub_authorized_true,
            },
        },
        "candidate63MetadataAndLicenseProof": {
            "checkedExtensionCount": len(cp.get("matrix", {})),
            "missingUpstreamOrPinCount": len(missing_upstream_exts),
            "missingLicenseFieldCount": len(missing_license_field_exts),
            "missingLicenseFilesCount": len(missing_license_file_exts),
            "versionDriftLegacyVsCleanCount": len(version_drift_legacy_vs_clean),
            "versionDriftLegacyVsClean": version_drift_legacy_vs_clean,
        },
        "externalReceiptsAndWeeklyWatch": {
            "directGetCount": len(dg_records),
            "standaloneGetCount": len(sg_records),
            "externalMissingUrlShaOrLicenseCount": ext_missing,
            "weeklyWatchBaselineCount": len(base_watch),
            "cleanCandidateWatchCount": len(clean_watch),
            "weeklyWatchBaselineOnlyIds": watch_baseline_only,
        },
        "uncoveredSummary": {
            "centralSigningTargetUncoveredSlots": len(uncovered_slots),
            "centralSigningTargetUncoveredExtensions": len(uncovered_by_ext),
            "legacyVsCleanVersionDriftExtensions": len(version_drift_legacy_vs_clean),
            "candidate63LicenseOrSourceMissingExtensions": len(missing_upstream_exts) + len(missing_license_field_exts) + len(missing_license_file_exts),
            "externalReceiptMissingCount": ext_missing,
            "weeklyWatchBaselineOnlyCount": len(watch_baseline_only),
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build central_signing_target_proof report.")
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--build-clean-dir", required=True)
    ap.add_argument("--catalog-dir", required=True)
    ap.add_argument("--catalog-clean-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    proof = build_proof(
        Path(args.build_dir).resolve(),
        Path(args.build_clean_dir).resolve(),
        Path(args.catalog_dir).resolve(),
        Path(args.catalog_clean_dir).resolve(),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
