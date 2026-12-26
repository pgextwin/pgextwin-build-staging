#!/usr/bin/env python3
"""Offline exact shared-source join on the actual retained source text and adoption inputs."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_shared_external_source_evidence as m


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
    assert b'ORACLE_FDW_VERSION "2.9.0"' in docs["oracle_fdw.h"]
    assert b"default_version = '1.2'" in docs["oracle_fdw.control"]
    assert b"Building oracle_fdw on Windows" in docs["README.oracle_fdw"]
    assert b"PostgreSQL 9.3 or better" in docs["README.oracle_fdw"]
    assert obs["sourceIdentity"]["version"] == "2.9.0" and obs["sourceIdentity"]["sqlControlDefaultVersion"] == "1.2"
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    after = m.bind(before, obs)
    target = [r for r in after["routeCandidates"] if r["name"] == "oracle_fdw"]
    assert len(target) == 4 and {r["asset"]["pgMajor"] for r in target} == {15, 16, 17, 18}
    assert before["externalSourceEvidenceInputsResolved"] == 1 and after["externalSourceEvidenceInputsResolved"] == 5
    n += 1
    for row in target:
        assert len(row["evidenceRefs"]) == 4 and {r["kind"] for r in row["evidenceRefs"]} == {"license", "upstream"}
        assert row["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
        assert row["providerCandidate"]["sourceUrl"] == obs["repositoryUrl"]
        assert row["observedUpstreamSource"]["commit"] == obs["resolvedCommit"]
        old_pin = next(pin for pin in obs["historicalAssetPins"] if pin["pgMajor"] == row["asset"]["pgMajor"])
        assert all(row["asset"][k] == old_pin[k] for k in
                   ("assetName", "downloadUrl", "bytes", "sha256", "repositoryId", "releaseId", "assetId"))
    n += 1
    from compile_feed import strict, url, matches, SHA, KINDS
    for ref in target[0]["evidenceRefs"]:
        strict(ref, "kind url sha256")
        assert ref["kind"] in KINDS and matches(ref["sha256"], SHA)
        url(ref["url"])
    n += 1
    rebuilt = copy.deepcopy(after)
    rebuilt["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], rebuilt["routeCandidates"]):
        if new["name"] == "oracle_fdw":
            new["evidenceRefs"] = old["evidenceRefs"]
            new["providerCandidate"]["sourceUrl"] = old["providerCandidate"]["sourceUrl"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert rebuilt == original and before == original
    n += 1
    assert all(r["approval"]["status"] == "pending" and not r["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
               and not r["observedUpstreamSource"]["currentRawAssetReverified"] for r in target)
    assert after["standaloneIdentityInputsResolved"] == 3
    assert after["formalBindingCount"] == after["formalAdoptedRouteCount"] == 0 and not after["releaseEligible"]
    assert after["finalCleanRegistryIds"] is None
    n += 1
    assert after == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual source file SHA/Git blob 4/4, shared oracle_fdw source joined PG15-18 4/4, "
          "prior external source-evidence 1/23 -> 5/23; unrelated rows and formal0 unchanged")


if __name__ == "__main__":
    main()

