#!/usr/bin/env python3
"""Verify the actual source docs, four exact directory assets and mixed-route preservation."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_pg_show_plans_source_evidence_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog", "source-doc-root"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    obs = json.loads(m.OBSERVATION.read_text(encoding="utf-8"))
    docs = {}
    for d in obs["documents"]:
        b = (a.source_doc_root / d["path"]).read_bytes()
        assert len(b) == d["bytes"] and hashlib.sha256(b).hexdigest() == d["sha256"]
        assert hashlib.sha1(b"blob " + str(len(b)).encode() + bytes([0]) + b).hexdigest() == d["gitBlobSha"]
        docs[d["path"]] = b
    assert len(docs) == 4
    n = 1
    assert b"PostgreSQL versions 14 and newer" in docs["README.md"]
    assert b"`2.1.7`" in docs["README.md"] and b"default_version = '2.1'" in docs["pg_show_plans.control"]
    assert b"MODULE_big = pg_show_plans" in docs["Makefile"]
    assert obs["releaseTag"] == "v2.1.8" and obs["distributionReleaseTag"] == "cybertec-v2.1.8-1"
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    result = m.previous.shared.bind(before, obs)
    target = [r for r in result["routeCandidates"] if r["name"] == "pg_show_plans"]
    assert len(target) == 4 and {r["asset"]["pgMajor"] for r in target} == {15, 16, 17, 18}
    assert before["externalSourceEvidenceInputsResolved"] == 9 and result["externalSourceEvidenceInputsResolved"] == 13
    n += 1
    for row in target:
        assert row["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
        pin = next(x for x in obs["historicalAssetPins"] if x["pgMajor"] == row["asset"]["pgMajor"])
        assert all(row["asset"][k] == pin[k] for k in ("assetName", "downloadUrl", "bytes", "sha256", "repositoryId", "releaseId", "assetId"))
        assert row["asset"]["releaseTag"] == obs["distributionReleaseTag"]
        assert row["observedUpstreamSource"]["releaseTag"] == obs["releaseTag"]
        assert row["observedUpstreamSource"]["sourceRepositoryId"] == 203267660
        assert row["providerCandidate"]["githubRepositoryId"] is None and row["providerCandidate"]["sourceUrl"] is None
        assert all(row["asset"][k] is None for k in ("repositoryId", "releaseId", "assetId"))
        assert row["historicalRoutePreference"] == "official-external-before-central"
    n += 1
    rebuilt = copy.deepcopy(result)
    rebuilt["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], rebuilt["routeCandidates"]):
        if new["name"] == "pg_show_plans":
            new["evidenceRefs"] = old["evidenceRefs"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert rebuilt == original and before == original
    n += 1
    assert all(r["approval"]["status"] == "pending" and not r["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
               and not r["observedUpstreamSource"]["currentRawAssetReverified"] for r in target)
    assert result["formalBindingCount"] == result["formalAdoptedRouteCount"] == 0 and result["standaloneIdentityInputsResolved"] == 3
    assert result["overlappingCentralSlots"] == original["overlappingCentralSlots"]
    assert not result["releaseEligible"] and result["finalCleanRegistryIds"] is None
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual source docs 4/4, four directory-provider evidence joins; source tag and "
          "distribution tag distinct, historical mixed-route selection unchanged; source evidence 9/23 -> 13/23, formal0")


if __name__ == "__main__":
    main()

