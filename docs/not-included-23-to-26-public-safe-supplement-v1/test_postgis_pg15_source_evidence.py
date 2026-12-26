#!/usr/bin/env python3
"""Verify the actual four-source PostGIS PG15 observations, old pin, and bundled aliases."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_postgis_pg15_source_evidence_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog", "source-doc-root"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    obs = json.loads(m.OBSERVATION.read_text(encoding="utf-8"))
    docs = {}
    for d in obs["documents"]:
        b = (a.source_doc_root / d["repository"] / d["path"]).read_bytes()
        assert len(b) == d["bytes"] and hashlib.sha256(b).hexdigest() == d["sha256"]
        assert hashlib.sha1(b"blob " + str(len(b)).encode() + bytes([0]) + b).hexdigest() == d["gitBlobSha"]
        docs[(d["repository"], d["path"])] = b
    assert len(docs) == 8
    n = 1
    conf = docs[("postgis/postgis", "Version.config")].decode("utf-8")
    assert all(s in conf for s in ("POSTGIS_MAJOR_VERSION=3", "POSTGIS_MINOR_VERSION=6", "POSTGIS_MICRO_VERSION=2"))
    assert b"PostgreSQL 12 and above" in docs[("postgis/postgis", "README.postgis")]
    assert b"default_version = '1.5.2'" in docs[("postgrespro/pgsphere", "pg_sphere.control")]
    assert len(obs["sourceIdentity"]["observedComponentSources"]) == 4
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    after = m.shared.bind(before, obs)
    target = [r for r in after["routeCandidates"] if r["name"] == "postgis" and r["asset"]["pgMajor"] == 15]
    assert len(target) == 1 and before["externalSourceEvidenceInputsResolved"] == 18 and after["externalSourceEvidenceInputsResolved"] == 19
    n += 1
    row = target[0]
    observed = {(d["legacyReferenceUrl"], d["sha256"]) for d in obs["documents"] if d["kind"] == "license"}
    assert len(observed) == 4 and observed == {(d["url"], d["sha256"]) for d in row["legacyLicenseEvidence"]}
    assert row["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
    pin = obs["historicalAssetPins"][0]
    assert all(row["asset"][k] == pin[k] for k in ("assetName", "downloadUrl", "bytes", "sha256", "aliases"))
    assert row["asset"]["aliases"] == [{"name": "pgrouting", "version": "4.0.1"}, {"name": "pg_sphere", "version": "1.5.2"}]
    assert row["observedUpstreamSource"]["sourceRepositoryId"] == 4407129
    assert row["providerCandidate"]["githubRepositoryId"] is None and row["providerCandidate"]["sourceUrl"] is None
    assert all(row["asset"][k] is None for k in ("repositoryId", "releaseId", "assetId"))
    n += 1
    restored = copy.deepcopy(after)
    restored["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], restored["routeCandidates"]):
        if new["name"] == "postgis" and new["asset"]["pgMajor"] == 15:
            new["evidenceRefs"] = old["evidenceRefs"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert restored == original and before == original
    n += 1
    assert row["approval"]["status"] == "pending" and not row["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
    assert not row["observedUpstreamSource"]["currentRawAssetReverified"]
    assert after["formalBindingCount"] == after["formalAdoptedRouteCount"] == 0 and after["standaloneIdentityInputsResolved"] == 3
    assert not after["releaseEligible"] and after["finalCleanRegistryIds"] is None
    n += 1
    assert after == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: real source files 8/8 across 4 repositories, all 4 historical license refs exact, "
          "one bundle/2 component aliases preserved, source evidence 18/23 -> 19/23; formal0")


if __name__ == "__main__":
    main()

