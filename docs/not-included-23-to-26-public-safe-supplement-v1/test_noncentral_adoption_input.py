#!/usr/bin/env python3
"""Offline tests of actual retained public and private candidate adoption inputs."""
import argparse
import hashlib
import json
from pathlib import Path

import prepare_noncentral_adoption_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        p.add_argument("--" + k, required=True, type=Path)
    a = p.parse_args()
    inputs = [a.central_ledger, a.projection, a.renderer,
              *[a.old_catalog / k for k in m.split.LEGACY_PINS],
              *list((a.candidate_repo / "registry/private").glob("*.json"))]
    before = {x: hashlib.sha256(x.read_bytes()).hexdigest() for x in inputs}
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    j = m.prepare(*args)
    assert j["schema"] == "pgextwin.private-noncentral-adoption-input/v1"
    assert (j["centralCandidatePackages"], j["centralCandidateSlots"], j["canonicalNonIncluded"],
            j["separateWatchNotes"]) == (63, 296, 29, 5)
    n = 1
    old = {r["originalProviderUrl"]: r for x in (m.OLD_DIRECT, m.OLD_STANDALONE)
           for r in json.loads((a.old_catalog / x).read_bytes())["records"]}
    rows = j["routeCandidates"]
    assert len(rows) == len(old) == 26
    assert j["externalAssetInputs"] == 23 and j["standaloneAssetInputs"] == 3
    n += 1
    for x in rows:
        z = x["asset"]
        o = old[z["downloadUrl"]]
        assert (z["assetName"], z["bytes"], z["sha256"], z["zipProfile"], x["license"],
                x["legacyLicenseEvidence"], x["upstreamVersion"]) == (
            o["assetName"], o["originalBytes"], o["originalSha256"], o.get("zipProfile"),
            o["license"], o["licenseEvidence"], o["upstreamVersion"])
        if x["origin"] == "external" and x["providerCandidate"]["githubRepository"]:
            assert (z["repositoryId"], z["releaseId"], z["assetId"]) == (
                o["repositoryId"], o["releaseId"], o["assetId"])
            assert x["providerCandidate"]["githubRepository"] == o["sourceRepo"]
            assert z["releaseTag"] == o["releaseTag"]
        elif x["origin"] == "external":
            assert [z[k] for k in ("repositoryId", "releaseId", "assetId")] == [None, None, None]
            assert x["legacySourceRepository"] == o["sourceRepo"]
            assert z["releaseTag"] == o["releaseTag"]
    n += 1

    assert len({(x["name"], x["asset"]["pgMajor"], x["asset"]["architecture"]) for x in rows}) == 26
    assert len({x["name"] for x in rows if x["origin"] == "external"}) == 6
    assert len({x["name"] for x in rows if x["origin"] == "standalone"}) == 2
    n += 1
    postgis = [x for x in rows if x["name"] == "postgis"]
    assert len(postgis) == 5
    for x in postgis:
        z = x["asset"]
        o = old[z["downloadUrl"]]
        assert z["aliases"] == [{"name": "pgrouting", "version": o["pgroutingVersion"]},
                                {"name": "pg_sphere", "version": o["pgSphereVersion"]}]
        assert [z[k] for k in ("repositoryId", "releaseId", "assetId")] == [None, None, None]
    n += 1
    standalone = [x for x in rows if x["origin"] == "standalone"]
    assert {(x["name"], x["asset"]["architecture"], x["asset"]["assetKind"]) for x in standalone} == {
        ("pgbouncer", "x64", "zip"), ("psqlodbc", "x64", "msi"), ("psqlodbc", "x86", "msi")}
    assert all(x["asset"]["pgMajor"] is None and x["missingFormalInputs"][-1] ==
               "githubRepositoryReleaseAssetIds" and all(x["asset"][k] is None for k in
               ("repositoryId", "releaseId", "assetId")) for x in standalone)
    n += 1
    assert [(r["name"], r["pgMajor"], r["historicalPreference"]) for r in j["overlappingCentralSlots"]] == [
        ("pg_show_plans", pg, "external") for pg in (15, 16, 17, 18)]
    candidate = m.central.bind_candidate(a.candidate_repo, a.central_ledger)
    assert ("pg_show_plans", 19) in candidate["slots"]
    assert not any(x["name"] == "pg_show_plans" and x["asset"]["pgMajor"] == 19 for x in rows)
    n += 1
    split = m.split.make_split_view(a.projection, a.renderer, a.old_catalog)
    route_names = {x["name"] for x in rows} | {y["name"] for x in rows for y in x["asset"]["aliases"]}
    assert not route_names.intersection(split["canonical_ids"] | split["watch_ids"])
    assert split["watch_ids"] <= candidate["names"]
    n += 1
    assert all(x["providerId"] is None and x["priority"] is None and x["packagingRevision"] is None and
               x["evidenceRefs"] is None and x["providerCandidate"]["sourceUrl"] is None and
               x["pgMajors"] == (None if x["origin"] == "standalone" else [x["asset"]["pgMajor"]]) for x in rows)
    assert all(x["approval"] == {"status": "pending", "reviewedAt": None, "reviewedBy": None, "reviewDigest": None}
               and x["asset"]["parityReview"] is None and "packagingRevision" in x["missingFormalInputs"]
               for x in rows)
    assert not j["releaseEligible"] and not j["productionSwitch"] and j["formalBindingCount"] == 0
    assert j["finalCleanRegistryIds"] is None and j["formalAdoptedRouteCount"] == 0
    n += 1
    assert j == m.prepare(*args)
    assert before == {x: hashlib.sha256(x.read_bytes()).hexdigest() for x in inputs}
    n += 1
    print(f"PASS {n}/{n}: actual external 23/23 + standalone 3/3 joins, exact asset pins 26/26, "
          "mixed route overlap 4, separate canonical 29 and watch 5 intact; formal routes 0, no site or feed changes")


if __name__ == "__main__":
    main()

