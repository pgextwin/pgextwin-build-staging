#!/usr/bin/env python3
"""Verify actual PostGIS 3.7.0 composite source files and all four exact historical bundle inputs."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_postgis_pg16_19_source_evidence_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog", "source-doc-root"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    obs = json.loads(m.OBSERVATION.read_text(encoding="utf-8"))
    docs = {}
    for d in obs["documents"]:
        raw = (a.source_doc_root / d["repository"] / d["path"]).read_bytes()
        assert len(raw) == d["bytes"] and hashlib.sha256(raw).hexdigest() == d["sha256"]
        assert hashlib.sha1(b"blob " + str(len(raw)).encode()+bytes([0])+raw).hexdigest() == d["gitBlobSha"]
        docs[(d["repository"], d["path"])] = raw
    assert len(docs) == 8
    n = 1
    conf = docs[("postgis/postgis", "Version.config")].decode("utf-8")
    assert all(s in conf for s in ("POSTGIS_MAJOR_VERSION=3", "POSTGIS_MINOR_VERSION=7", "POSTGIS_MICRO_VERSION=0"))
    assert b"PostgreSQL 14 and above" in docs[("postgis/postgis", "README.postgis")]
    assert b"default_version = '1.5.2'" in docs[("postgrespro/pgsphere", "pg_sphere.control")]
    assert len(obs["sourceIdentity"]["observedComponentSources"]) == 4
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    result = m.shared.bind(before, obs)
    target = [r for r in result["routeCandidates"] if r["name"] == "postgis" and r["asset"]["pgMajor"] in (16, 17, 18, 19)]
    assert len(target) == 4 and {r["asset"]["pgMajor"] for r in target} == {16, 17, 18, 19}
    assert before["externalSourceEvidenceInputsResolved"] == 19 and result["externalSourceEvidenceInputsResolved"] == 23
    n += 1
    observed = {(d["legacyReferenceUrl"], d["sha256"]) for d in obs["documents"] if d["kind"] == "license"}
    assert len(observed) == 4
    for r in target:
        assert observed == {(d["url"], d["sha256"]) for d in r["legacyLicenseEvidence"]}
        assert r["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
        pin = next(x for x in obs["historicalAssetPins"] if x["pgMajor"] == r["asset"]["pgMajor"])
        assert all(r["asset"][k] == pin[k] for k in ("assetName", "downloadUrl", "bytes", "sha256", "aliases"))
        assert r["asset"]["aliases"] == [{"name": "pgrouting", "version": "4.0.3"}, {"name": "pg_sphere", "version": "1.5.2"}]
        assert r["observedUpstreamSource"]["sourceRepositoryId"] == 4407129
        assert r["providerCandidate"]["sourceUrl"] is None and r["providerCandidate"]["githubRepositoryId"] is None
        assert all(r["asset"][k] is None for k in ("repositoryId", "releaseId", "assetId"))
    n += 1
    rebuilt = copy.deepcopy(result)
    rebuilt["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], rebuilt["routeCandidates"]):
        if new["name"] == "postgis" and new["asset"]["pgMajor"] in (16, 17, 18, 19):
            new["evidenceRefs"] = old["evidenceRefs"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert rebuilt == original and before == original
    n += 1
    external = [r for r in result["routeCandidates"] if r["origin"] == "external"]
    assert len(external) == 23 and all({d["kind"] for d in r["evidenceRefs"]} == {"license", "upstream"} for r in external)
    assert all(r["approval"]["status"] == "pending" and not r["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
               and not r["observedUpstreamSource"]["currentRawAssetReverified"] for r in external)
    assert result["formalBindingCount"] == result["formalAdoptedRouteCount"] == 0 and result["standaloneIdentityInputsResolved"] == 3
    assert result["finalCleanRegistryIds"] is None and not result["releaseEligible"]
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual source files 8/8; legacy license refs 16/16; four distinct bundle pins and aliases preserved; "
          "external source evidence 19/23 -> 23/23; original-get/current binary/approval remain pending; formal0")


if __name__ == "__main__":
    main()

