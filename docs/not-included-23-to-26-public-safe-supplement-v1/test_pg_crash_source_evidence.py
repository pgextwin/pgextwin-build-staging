#!/usr/bin/env python3
"""Offline source-byte and exact non-GitHub asset/source identity join."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_pg_crash_source_evidence_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog", "source-doc-root"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    obs = json.loads(m.OBSERVATION.read_text(encoding="utf-8"))
    docs = {}
    for d in obs["documents"]:
        raw = (a.source_doc_root / d["path"]).read_bytes()
        assert len(raw) == d["bytes"] and hashlib.sha256(raw).hexdigest() == d["sha256"]
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest() == d["gitBlobSha"]
        docs[d["path"]] = raw
    assert len(docs) == 3
    n = 1
    assert b"Works with Postgres >= 11" in docs["README.md"]
    assert b"MODULE_big = pg_crash" in docs["Makefile"]
    assert obs["releaseTag"] == "v0.3" and obs["sourceIdentity"]["versionFromResolvedTag"] == "0.3"
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.shared.prepare(*args)
    original = copy.deepcopy(before)
    result = m.shared.bind(before, obs)
    target = [r for r in result["routeCandidates"] if r["name"] == "pg_crash"]
    assert len(target) == 4 and {r["asset"]["pgMajor"] for r in target} == {15, 16, 17, 18}
    assert before["externalSourceEvidenceInputsResolved"] == 5 and result["externalSourceEvidenceInputsResolved"] == 9
    n += 1
    for r in target:
        assert r["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
        assert r["providerCandidate"]["githubRepository"] is None and r["providerCandidate"]["githubRepositoryId"] is None
        assert r["providerCandidate"]["sourceUrl"] is None and r["providerCandidate"]["hosts"] == ["repository.cybertec.at"]
        assert r["observedUpstreamSource"]["sourceRepositoryId"] == 108394655
        assert r["observedUpstreamSource"]["sourceRepository"] == obs["repository"]
        assert all(r["asset"][k] is None for k in ("repositoryId", "releaseId", "assetId"))
        pin = next(x for x in obs["historicalAssetPins"] if x["pgMajor"] == r["asset"]["pgMajor"])
        assert all(r["asset"][k] == pin[k] for k in ("assetName", "downloadUrl", "bytes", "sha256"))
        assert "providerIdSourceUrlAndRoutePriority" in r["missingFormalInputs"]
    n += 1
    restored = copy.deepcopy(result)
    restored["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], restored["routeCandidates"]):
        if new["name"] == "pg_crash":
            new["evidenceRefs"] = old["evidenceRefs"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert restored == original and before == original
    n += 1
    assert all(r["approval"]["status"] == "pending" and not r["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
               and not r["observedUpstreamSource"]["currentRawAssetReverified"] for r in target)
    assert result["standaloneIdentityInputsResolved"] == 3 and result["formalBindingCount"] == result["formalAdoptedRouteCount"] == 0
    assert not result["releaseEligible"] and result["finalCleanRegistryIds"] is None
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual pg_crash source hashes 3/3; four directory assets linked to exact GitHub source, "
          "asset IDs remain null; source evidence 5/23 -> 9/23, formal0")


if __name__ == "__main__":
    main()

