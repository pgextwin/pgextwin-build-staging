#!/usr/bin/env python3
"""Create local non-central route adoption inputs from the existing public intake ledger.

This extends the #928 private candidate. It never creates a release registry or feed,
changes the legacy v1 display rules, acquires an asset, or grants an approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import prepare_not_included_candidate as central
import prepare_not_included_split as split
import prepare_not_included_preview as preview

OLD_COMMIT = "69cebbe314d2f0ae44406d215c6184c30ded020b"
OLD_DIRECT = "external/direct-get.json"
OLD_STANDALONE = "external/standalone-get.json"


def route_row(record, origin, central_slots):
    standalone = origin == "standalone"
    name = record["item"] if standalone else record["extension"]
    pg = None if standalone else int(record["pgMajor"])
    url = record["originalProviderUrl"]
    p = urlsplit(url)
    asset = record["assetName"]
    kind = Path(asset).suffix[1:]
    # The existing Catalog/CLI acceptance baseline treats every PG-specific
    # direct ZIP as Windows x64; these standalone basenames encode architecture.
    if standalone:
        match = re.search(r"(?:[-_]x86_64|[-_]x64|[-_]x86)\.(?:zip|msi)$", asset)
        if not match:
            raise ValueError("No architecture in the retained standalone filename")
        arch = "x86" if match.group().startswith(("-x86.", "_x86.")) else "x64"
    else:
        arch = "x64"
    gh = p.hostname == "github.com"
    if gh:
        owner, repo, releases, download, tag, filename = p.path.strip("/").split("/")
        if (releases, download, filename) != ("releases", "download", asset):
            raise ValueError("Not the retained fixed GitHub Release URL")
        repository = owner + "/" + repo
        if not standalone and (record["sourceRepo"] != repository or record["releaseTag"] != tag):
            raise ValueError("Legacy repository/tag alias mismatch")
        ids = [record.get(k) for k in ("repositoryId", "releaseId", "assetId")]
        provider_key = "github:" + repository
    else:
        # The existing non-GitHub OSGeo and CYBERTEC assets have zero GitHub IDs;
        # registry/v1 uses null for those fields. Preserve the original URL.
        if standalone or (name, p.hostname) not in {("postgis", "download-cache.osgeo.org"),
                                                    ("pg_crash", "repository.cybertec.at"),
                                                    ("pg_show_plans", "repository.cybertec.at")}:
            raise ValueError("Unexpected source in the retained baseline")
        if any(record[k] != 0 for k in ("repositoryId", "releaseId", "assetId")):
            raise ValueError("Unexpected legacy non-GitHub IDs")
        repository = None
        ids = [None, None, None]
        tag = record["releaseTag"]
        provider_key = "https:" + p.hostname

    # Actual bundled component versions belong to the single PostGIS asset.
    aliases = ([{"name": "pgrouting", "version": record["pgroutingVersion"]},
                {"name": "pg_sphere", "version": record["pgSphereVersion"]}]
               if name == "postgis" else [])
    slot = (name, pg)
    overlap = slot in central_slots
    candidate_asset = {
        "pgMajor": pg, "architecture": arch, "assetKind": kind, "aliases": aliases,
        "releaseTag": tag, "assetName": asset, "downloadUrl": url,
        "sha256": record["originalSha256"], "bytes": record["originalBytes"],
        "zipProfile": record.get("zipProfile"),
        "repositoryId": ids[0], "releaseId": ids[1], "assetId": ids[2],
        "parity": None, "sourcePatch": None, "parityReasons": None, "parityReview": None,
    }
    needs = ["currentUpstreamOriginalGetEvidenceRefs", "packagingRevision",
             "providerIdSourceUrlAndRoutePriority", "displayMetadata", "parityReviewAndAxes",
             "exactNewRouteApproval"]
    if gh and any(v is None for v in ids):
        needs.append("githubRepositoryReleaseAssetIds")
    return {
        "name": name,
        "origin": origin,
        "category": record["category"] if standalone else ("spatial" if name == "postgis" else "extensions"),
        "providerKey": provider_key,
        "providerId": None,
        "priority": None,
        "pgMajors": None if standalone else [pg],
        "displayName": None,
        "summary": None,
        "legacySourceRepository": record.get("sourceRepo"),
        "providerCandidate": {
            "origin": origin, "sourceUrl": None, "githubRepository": repository,
            "githubRepositoryId": ids[0], "hosts": [p.hostname],
        },
        "upstreamVersion": record["upstreamVersion"],
        "packagingRevision": None,
        "evidenceRefs": None,
        "license": record["license"],
        "legacyLicenseEvidence": record["licenseEvidence"],
        "asset": candidate_asset,
        "overlapsCentralCandidate": overlap,
        "historicalRoutePreference": ("official-external-before-central" if overlap
                                    else "existing-noncentral-baseline"),
        "approval": {"status": "pending", "reviewedBy": None, "reviewedAt": None, "reviewDigest": None},
        "missingFormalInputs": needs,
    }


def prepare(repo: Path, ledger: Path, projection: Path, renderer: Path, old_catalog: Path):
    # Both existing candidate and legacy policy checks stay unchanged.
    candidate = central.bind_candidate(repo, ledger)
    display = split.make_split_view(projection, renderer, old_catalog)
    old = {path: preview.read_pinned(old_catalog / path, split.LEGACY_PINS[path])
           for path in (OLD_DIRECT, OLD_STANDALONE)}
    rows = [route_row(r, origin, candidate["slots"])
            for path, origin in ((OLD_DIRECT, "external"), (OLD_STANDALONE, "standalone"))
            for r in json.loads(old[path])["records"] if r["latest"] is True]
    slots = {(r["name"], r["asset"]["pgMajor"], r["asset"]["architecture"]) for r in rows}
    identities = {r["name"] for r in rows} | {a["name"] for r in rows for a in r["asset"]["aliases"]}
    overlap = {(r["name"], r["asset"]["pgMajor"]) for r in rows if r["overlapsCentralCandidate"]}
    # Retained catalog/CLI ACCEPTANCE documents the historic mixed route:
    # pg_show_plans external PG15-18 and central PG19. No new selection/priority.
    if overlap != {("pg_show_plans", pg) for pg in (15, 16, 17, 18)}:
        raise ValueError("The known mixed-route boundary needs a new adoption review")
    if len(rows) != 26 or len(slots) != len(rows):
        raise ValueError("Historic noncentral baseline is not the 23+3 admitted records")
    if identities & display["canonical_ids"] or identities & display["watch_ids"]:
        raise ValueError("Non-included/watch identities cannot be route adoption inputs")
    return {
        "schema": "pgextwin.private-noncentral-adoption-input/v1",
        "releaseEligible": False, "productionSwitch": False, "formalBindingCount": 0,
        "legacyCatalogCommit": OLD_COMMIT,
        "legacyInputSHA256": {path: hashlib.sha256(raw).hexdigest() for path, raw in old.items()},
        "centralCandidatePackages": len(candidate["names"]), "centralCandidateSlots": len(candidate["slots"]),
        "canonicalNonIncluded": len(display["canonical_ids"]), "separateWatchNotes": len(display["watch_ids"]),
        "externalAssetInputs": sum(r["origin"] == "external" for r in rows),
        "standaloneAssetInputs": sum(r["origin"] == "standalone" for r in rows),
        "overlappingCentralSlots": [{"name": n, "pgMajor": pg, "historicalPreference": "external"}
                                    for n, pg in sorted(overlap)],
        "formalAdoptedRouteCount": 0, "finalCleanRegistryIds": None,
        "routeCandidates": sorted(rows, key=lambda r: (r["origin"], r["name"],
                                 r["asset"]["pgMajor"] or 0, r["asset"]["architecture"])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    result = prepare(args.candidate_repo, args.central_ledger, args.projection, args.renderer, args.old_catalog)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

