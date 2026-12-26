#!/usr/bin/env python3
"""Offline test of the three public identity observations against the retained #935 inputs."""
import argparse
import copy
import json
from pathlib import Path

import prepare_standalone_identity_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.baseline.prepare(*args)
    original = copy.deepcopy(before)
    observation = json.loads(m.PUBLIC_OBSERVATION.read_text(encoding="utf-8"))
    result = m.bind(before, observation)
    ids = ("repositoryId", "releaseId", "assetId")
    standalone = [r for r in result["routeCandidates"] if r["origin"] == "standalone"]
    expected = {"pgbouncer-1.26.2-windows-x86_64.zip": (646423, 483195375, 885028044),
                "psqlodbc_x64.msi": (700309604, 495983686, 933958662),
                "psqlodbc_x86.msi": (700309604, 495983686, 933958406)}
    assert len(standalone) == result["standaloneIdentityInputsResolved"] == 3
    n = 1
    assert {r["asset"]["assetName"]: tuple(r["asset"][k] for k in ids) for r in standalone} == expected
    assert all(r["providerCandidate"]["githubRepositoryId"] == r["asset"]["repositoryId"] for r in standalone)
    n += 1
    assert all(r["publicGitHubIdentityObservation"]["apiDigestMatchesRetainedSha256"] is True
               and r["publicGitHubIdentityObservation"]["independentAssetBytesReverified"] is False
               and "githubRepositoryReleaseAssetIds" not in r["missingFormalInputs"] for r in standalone)
    n += 1
    # All remaining 23 external rows, all old asset pin fields, and the
    # pending approval/compatibility/repository-ID boundaries stay identical.
    reconstructed = copy.deepcopy(result)
    del reconstructed["standaloneIdentityInputsResolved"]
    for old, new in zip(original["routeCandidates"], reconstructed["routeCandidates"]):
        if new["origin"] == "standalone":
            for k in ids:
                new["asset"][k] = old["asset"][k]
            new["providerCandidate"]["githubRepositoryId"] = old["providerCandidate"]["githubRepositoryId"]
            new["missingFormalInputs"].append("githubRepositoryReleaseAssetIds")
            del new["publicGitHubIdentityObservation"]
    assert reconstructed == original and before == original
    n += 1
    assert result["formalAdoptedRouteCount"] == result["formalBindingCount"] == 0
    assert result["finalCleanRegistryIds"] is None and not result["releaseEligible"] and not result["productionSwitch"]
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual public identities 3/3, old route/pin joins and all admission boundaries preserved; formal0; no asset downloads")


if __name__ == "__main__":
    main()

