#!/usr/bin/env python3
"""Bind three existing standalone adoption inputs to observed public GitHub identities.

Consumes the #935 historical asset-pin rows, not a release registry. No network
access, binary retrieval, owner approval, publication, or signing.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import prepare_noncentral_adoption_input as baseline

PUBLIC_OBSERVATION = Path(__file__).with_name("standalone-asset-identities.public.json")


def bind(candidate, observation):
    # Retain the entire #935 input, changing only its missing standalone
    # GitHub identity fields and recording the actual metadata provenance.
    if observation["schema"] != "pgextwin.public-github-standalone-identities/v1":
        raise ValueError("Expected observed public standalone identities")
    result = copy.deepcopy(candidate)
    rows = result["routeCandidates"]
    records = observation["records"]
    by_url = {r["downloadUrl"]: r for r in records}
    standalone = [r for r in rows if r["origin"] == "standalone"]
    if len(standalone) != 3 or len(records) != 3 or len(by_url) != 3:
        raise ValueError("The observed identity inputs cover exactly three standalone assets")
    for route in standalone:
        asset = route["asset"]
        provider = route["providerCandidate"]
        record = by_url[asset["downloadUrl"]]
        actual = (provider["githubRepository"], asset["releaseTag"], asset["assetName"],
                  asset["bytes"], asset["sha256"], asset["downloadUrl"])
        observed = tuple(record[k] for k in ("repository", "releaseTag", "assetName",
                                               "bytes", "sha256", "downloadUrl"))
        if actual != observed:
            raise ValueError("Observed metadata does not match the retained asset pin")
        ids = ("repositoryId", "releaseId", "assetId")
        if any(type(record[k]) is not int or record[k] <= 0 for k in ids):
            raise ValueError("Missing actual GitHub numeric identity")
        if (provider["githubRepositoryId"] is not None or any(asset[k] is not None for k in ids)
                or route["approval"]["status"] != "pending"):
            raise ValueError("Expected the existing unbound standalone inputs")
        asset.update({k: record[k] for k in ids})
        provider["githubRepositoryId"] = record["repositoryId"]
        route["missingFormalInputs"].remove("githubRepositoryReleaseAssetIds")
        route["publicGitHubIdentityObservation"] = {
            "recordedAt": observation["recordedAt"],
            "repositoryMetadataUrl": record["repositoryMetadataUrl"],
            "releaseMetadataUrl": record["releaseMetadataUrl"],
            "assetMetadataUrl": record["assetMetadataUrl"],
            "apiDigestMatchesRetainedSha256": True,
            "independentAssetBytesReverified": False,
        }
    result["standaloneIdentityInputsResolved"] = len(standalone)
    return result


def prepare(repo, ledger, projection, renderer, old_catalog):
    initial = baseline.prepare(repo, ledger, projection, renderer, old_catalog)
    return bind(initial, json.loads(PUBLIC_OBSERVATION.read_text(encoding="utf-8")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    j = prepare(a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    print(json.dumps(j, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

