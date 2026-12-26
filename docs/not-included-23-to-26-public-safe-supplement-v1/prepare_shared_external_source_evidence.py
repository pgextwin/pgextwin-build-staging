#!/usr/bin/env python3
"""Bind a shared GitHub upstream source proof to its existing external asset inputs.

Uses the #939 partial adoption input. No downloads, approvals, actual adoption,
feed generation, public-site changes, or validation gates are added.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import prepare_pg_trickle_evidence_input as previous

OBSERVATION = Path(__file__).with_name("oracle-fdw-source-evidence.public.json")


def bind(candidate, observation):
    if observation["schema"] != "pgextwin.public-shared-external-source-evidence/v1":
        raise ValueError("Expected a bound shared public upstream source observation")
    result = copy.deepcopy(candidate)
    pins = {(p["name"], p["pgMajor"], p["architecture"]): p for p in observation["historicalAssetPins"]}
    fields = ("assetName", "downloadUrl", "bytes", "sha256", "repositoryId", "releaseId", "assetId")
    docs = observation["documents"]
    license_doc = next(d for d in docs if d["kind"] == "license")
    matched = set()
    for row in result["routeCandidates"]:
        asset = row["asset"]
        key = (row["name"], asset["pgMajor"], asset["architecture"])
        if key not in pins or row["origin"] != "external":
            continue
        pin = pins[key]
        provider = row["providerCandidate"]
        if any(asset[k] != pin[k] for k in fields) or ("aliases" in pin and asset["aliases"] != pin["aliases"]):
            raise ValueError("Historical asset pin changed")
        # A CYBERTEC-style directory asset and its GitHub source are distinct
        # identities. A source repository ID must never become an asset ID.
        distribution_host = observation.get("distributionHost")
        if distribution_host is None:
            correct_provider = ((provider["githubRepository"], provider["githubRepositoryId"], asset["releaseTag"])
                                == (observation["repository"], observation["repositoryId"], observation["releaseTag"]))
        else:
            correct_provider = (
                row["legacySourceRepository"] == observation["repository"]
                and provider["githubRepository"] is None and provider["githubRepositoryId"] is None
                and provider["hosts"] == [distribution_host]
                and all(asset[k] is None for k in ("repositoryId", "releaseId", "assetId"))
                and asset["releaseTag"] == observation["distributionReleaseTag"])
        if (not correct_provider or (row["name"], row["upstreamVersion"], row["license"])
            != (observation["name"], observation["upstreamVersion"], observation["license"])):
            raise ValueError("Observed source belongs to another route/release")
        if "legacyLicensePins" in observation:
            # A multi-notice source group needs every retained license pin,
            # not just its first LICENSE. All listed source files were observed.
            expected = {(r["url"], r["sha256"]) for r in observation["legacyLicensePins"]}
            observed = {(d.get("legacyReferenceUrl", d["sourcePageUrl"]), d["sha256"])
                        for d in docs if d["kind"] == "license"}
            retained = {(r["url"], r["sha256"]) for r in row["legacyLicenseEvidence"]}
            if expected != observed or expected != retained:
                raise ValueError("Observed license/notice set differs from historical pins")
        elif not any(r["url"] == observation["legacyLicenseUrl"] and r["sha256"] == license_doc["sha256"]
                     for r in row["legacyLicenseEvidence"]):
            raise ValueError("Observed LICENSE differs from historical pin")
        if row["evidenceRefs"] is not None or provider["sourceUrl"] is not None or row["approval"]["status"] != "pending":
            raise ValueError("Expected an unbound prior source input")
        row["evidenceRefs"] = [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in docs]
        if distribution_host is None:
            provider["sourceUrl"] = observation["repositoryUrl"]
        row["observedUpstreamSource"] = {
            "releaseTag": observation["releaseTag"], "commit": observation["resolvedCommit"],
            "commitUrl": observation["commitUrl"], "recordedAt": observation["recordedAt"],
            "verifiedSourceDocumentCount": len(docs), "sourceIdentity": observation["sourceIdentity"],
            "originalGetEvidenceRefPresent": False, "currentRawAssetReverified": False,
        }
        needs = row["missingFormalInputs"]
        needs[needs.index("currentUpstreamOriginalGetEvidenceRefs")] = "currentOriginalGetEvidenceRefAndAssetReview"
        if distribution_host is None:
            needs[needs.index("providerIdSourceUrlAndRoutePriority")] = "providerIdAndRoutePriority"
        else:
            row["observedUpstreamSource"].update(sourceRepository=observation["repository"],
                                                 sourceRepositoryId=observation["repositoryId"],
                                                 sourceRepositoryUrl=observation["repositoryUrl"],
                                                 distributionHost=distribution_host)
        matched.add(key)
    if matched != set(pins):
        raise ValueError("Exact shared-source historical asset inputs did not all match")

    result["externalSourceEvidenceInputsResolved"] = sum(
        row["origin"] == "external" and row.get("observedUpstreamSource") is not None
        for row in result["routeCandidates"])
    return result


def prepare(repo, ledger, projection, renderer, old_catalog):
    return bind(previous.prepare(repo, ledger, projection, renderer, old_catalog),
                json.loads(OBSERVATION.read_text(encoding="utf-8")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    j = prepare(a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    print(json.dumps(j, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

