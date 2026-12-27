#!/usr/bin/env python3
"""Migration download dependencies auditor across build, build-clean-candidate, catalog, and catalog-clean-candidate.

Reconciles:
  1. External download providers & versioned license evidence (direct-get.json + standalone-get.json)
  2. Build-time upstream & adapter.ps1 download dependencies across all 63 extensions in build-clean-candidate
  3. Legacy pgextwin archive27 / cutover URL dependencies inside catalog-clean-candidate
  4. Official Windows migration watch baseline (6) vs clean-candidate official-watch (5) & central-preview (63/296)
  5. Central signing jobs/claims coverage (250/296 covered, 46 uncovered slots across 11 extensions)

Read-only offline analysis (no bulk re-fetch, no legacy asset archiving, no signing/publication/merge).
Workflow Run success alone is NEVER counted as recovery, publication, or genuine feed completion.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s\"'<>`]+")
PGEXTWIN_URL_RE = re.compile(r"https://(?:github\.com/pgextwin/[A-Za-z0-9_.-]+|pgextwin\.github\.io/[A-Za-z0-9_./-]*)")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head(repo_dir: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def _extract_preview_slots(cp: dict[str, Any]) -> set[tuple[str, int]]:
    slots: set[tuple[str, int]] = set()
    for ext, info in cp.get("matrix", {}).items():
        majors = info if isinstance(info, list) else info.get("pgMajors") or info.get("majors") or list(info.keys())
        for m in majors:
            slots.add((ext, int(str(m).replace("pg", ""))))
    return slots


def audit_dependencies(
    build_dir: Path,
    build_clean_dir: Path,
    catalog_dir: Path,
    catalog_clean_dir: Path,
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

    # 1. External download dependencies (direct-get + standalone-get)
    provider_hosts: Counter[str] = Counter()
    ext_pgextwin_refs: list[str] = []
    ext_missing_url_sha_lic = 0
    for r in dg.get("records", []) + sg.get("records", []):
        url = r.get("originalProviderUrl") or ""
        if url:
            provider_hosts[urlparse(url).netloc] += 1
            if "pgextwin" in url.lower():
                ext_pgextwin_refs.append(url)
        if not (url and r.get("originalSha256") and r.get("licenseEvidence")):
            ext_missing_url_sha_lic += 1

    # 2. Build-time download dependencies in build-clean-candidate (63 extensions)
    upstream_hosts: Counter[str] = Counter()
    adapter_hardcoded_urls: dict[str, list[str]] = {}
    missing_source_or_license = 0
    for ext in sorted(cp.get("matrix", {}).keys()):
        ext_dir = build_clean_dir / "extensions" / ext
        ej_path = ext_dir / "extension.json"
        lic_dir = ext_dir / "licenses"
        if not ej_path.exists() or not lic_dir.exists() or not any(lic_dir.iterdir()):
            missing_source_or_license += 1
            continue
        ej = json.loads(ej_path.read_text(encoding="utf-8"))
        up = ej.get("upstream", {})
        upstream_hosts[up.get("host") or "github.com"] += 1
        if not (up.get("repository") and ej.get("license")):
            missing_source_or_license += 1
        ap = ext_dir / "adapter.ps1"
        if ap.exists():
            urls = sorted(set(URL_RE.findall(ap.read_text(encoding="utf-8", errors="ignore"))))
            if urls:
                adapter_hardcoded_urls[ext] = urls

    # 3. Cutover / legacy pgextwin URL references in catalog-clean-candidate
    pgextwin_url_counts: Counter[str] = Counter()
    legacy_archive_or_website_refs: list[dict[str, str]] = []
    allowed_cutover_urls = {
        "https://github.com/pgextwin/build",
        "https://github.com/pgextwin/catalog",
        "https://pgextwin.github.io/catalog/feed/v1/current.json",
    }
    for p in catalog_clean_dir.rglob("*"):
        if not p.is_file() or ".git" in p.parts:
            continue
        if p.suffix not in {".json", ".md", ".html", ".cs", ".py", ".yml"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for u in PGEXTWIN_URL_RE.findall(txt):
            clean_u = u.rstrip(".,);]")
            pgextwin_url_counts[clean_u] += 1
            if clean_u not in allowed_cutover_urls:
                legacy_archive_or_website_refs.append({"file": str(p.relative_to(catalog_clean_dir)), "url": clean_u})

    # 4. Official Windows migration watch reconciliation
    base_watch = sorted(ow_base.get("knownOfficial", {}).keys())
    clean_watch = sorted((it.get("id") if isinstance(it, dict) else str(it)) for it in ow_clean.get("items", []))
    watch_baseline_only = sorted(set(base_watch) - set(clean_watch))
    watch_entries = []
    dg_exts = {r.get("extension") for r in dg.get("records", [])}
    for ext in base_watch:
        info = ow_base["knownOfficial"][ext]
        watch_entries.append(
            {
                "extension": ext,
                "upstreamRepository": info.get("upstreamRepository"),
                "officialVersion": info.get("officialVersion"),
                "inCentralPreview": ext in cp.get("matrix", {}),
                "inDirectGet": ext in dg_exts,
                "inCleanOfficialWatch": ext in clean_watch,
                "hasHoldReason": bool(info.get("holdReason")),
            }
        )

    # 5. Central signing target coverage (296 candidate slots vs 255 legacy manifest slots)
    cp_slots = _extract_preview_slots(cp)
    cm_slots: set[tuple[str, int]] = set()
    for item in cm:
        ext = item["extension"]
        for ent in item.get("entries", []):
            cm_slots.add((ext, int(ent["pgMajor"])))

    covered_slots = sorted(cp_slots & cm_slots)
    uncovered_slots = sorted(cp_slots - cm_slots)
    uncovered_by_ext: dict[str, list[int]] = {}
    for ext, pg in uncovered_slots:
        uncovered_by_ext.setdefault(ext, []).append(pg)

    return {
        "schemaVersion": "pgextwin.migration-download-dependencies/v1",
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
        "externalDownloadDependencies": {
            "directGetCount": len(dg.get("records", [])),
            "standaloneGetCount": len(sg.get("records", [])),
            "totalExternalRecordCount": len(dg.get("records", [])) + len(sg.get("records", [])),
            "providerHostCounts": dict(sorted(provider_hosts.items())),
            "externalRecordsPointingToPgextwinCount": len(ext_pgextwin_refs),
            "missingProviderUrlShaOrLicenseCount": ext_missing_url_sha_lic,
        },
        "buildTimeDownloadDependencies": {
            "checkedExtensionCount": len(cp.get("matrix", {})),
            "upstreamHostCounts": dict(sorted(upstream_hosts.items())),
            "missingSourceOrLicenseCount": missing_source_or_license,
            "adapterHardcodedDownloadExtensionCount": len(adapter_hardcoded_urls),
            "adapterHardcodedDownloadUrls": adapter_hardcoded_urls,
        },
        "cutoverUrlDependenciesInCatalogClean": {
            "pgextwinUrlCounts": dict(sorted(pgextwin_url_counts.items())),
            "legacyArchive27OrWebsiteUrlRefCount": len(legacy_archive_or_website_refs),
            "legacyArchive27OrWebsiteUrlRefs": legacy_archive_or_website_refs,
            "postCutoverLiveFeedEndpointDependency": "https://pgextwin.github.io/catalog/feed/v1/current.json",
        },
        "officialWindowsMigrationWatch": {
            "baselineCount": len(base_watch),
            "cleanCandidateWatchCount": len(clean_watch),
            "baselineOnlyCount": len(watch_baseline_only),
            "baselineOnlyIds": watch_baseline_only,
            "entries": watch_entries,
        },
        "centralReceiptCoverage": {
            "candidateSlotCount": len(cp_slots),
            "coveredSlotCount": len(covered_slots),
            "uncoveredSlotCount": len(uncovered_slots),
            "uncoveredExtensionCount": len(uncovered_by_ext),
            "uncoveredSlotsByExtension": {k: sorted(v) for k, v in sorted(uncovered_by_ext.items())},
        },
        "uncoveredSummary": {
            "centralReceiptUncoveredSlots": len(uncovered_slots),
            "centralReceiptUncoveredExtensions": len(uncovered_by_ext),
            "externalDownloadOrLicenseUncoveredRecords": ext_missing_url_sha_lic,
            "buildTimeSourceOrLicenseUncoveredExtensions": missing_source_or_license,
            "legacyArchive27DownloadUrlDeps": len(legacy_archive_or_website_refs),
            "migrationWatchBaselineOnlyItems": len(watch_baseline_only),
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit migration_download_dependencies across pgextwin repos.")
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--build-clean-dir", required=True)
    ap.add_argument("--catalog-dir", required=True)
    ap.add_argument("--catalog-clean-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    report = audit_dependencies(
        Path(args.build_dir).resolve(),
        Path(args.build_clean_dir).resolve(),
        Path(args.catalog_dir).resolve(),
        Path(args.catalog_clean_dir).resolve(),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
