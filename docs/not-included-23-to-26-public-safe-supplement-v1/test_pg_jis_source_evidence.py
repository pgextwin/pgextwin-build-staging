#!/usr/bin/env python3
"""Offline check all retained pg_jis license/data-notice source files and five route joins."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import prepare_pg_jis_source_evidence_input as m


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
    assert len(docs) == 10 and len(obs["legacyLicensePins"]) == 8
    n = 1
    readme = docs["README.md"].decode("utf-8")
    assert "PostgreSQL 15〜19" in readme and "Windows x64" in readme
    assert b"default_version = '1.0'" in docs["pg_jis.control"]
    assert obs["releaseTag"] == "v1.0.0" and obs["sourceIdentity"]["versionFromResolvedTag"] == "1.0.0"
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    result = m.previous.previous.shared.bind(before, obs)
    target = [r for r in result["routeCandidates"] if r["name"] == "pg_jis"]
    assert len(target) == 5 and {r["asset"]["pgMajor"] for r in target} == set(range(15, 20))
    assert before["externalSourceEvidenceInputsResolved"] == 13 and result["externalSourceEvidenceInputsResolved"] == 18
    n += 1
    observed_license = {(d["sourcePageUrl"], d["sha256"]) for d in obs["documents"] if d["kind"] == "license"}
    assert len(observed_license) == 8
    for row in target:
        assert observed_license == {(d["url"], d["sha256"]) for d in row["legacyLicenseEvidence"]}
        assert len(row["evidenceRefs"]) == 10 and {d["kind"] for d in row["evidenceRefs"]} == {"license", "upstream"}
        assert row["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in obs["documents"]]
        assert row["providerCandidate"]["sourceUrl"] == obs["repositoryUrl"]
        assert row["observedUpstreamSource"]["commit"] == obs["resolvedCommit"]
        pin = next(x for x in obs["historicalAssetPins"] if x["pgMajor"] == row["asset"]["pgMajor"])
        assert all(row["asset"][k] == pin[k] for k in ("assetName", "downloadUrl", "bytes", "sha256", "repositoryId", "releaseId", "assetId"))
    n += 1
    from compile_feed import strict, url, matches, SHA, KINDS
    for ref in target[0]["evidenceRefs"]:
        strict(ref, "kind url sha256")
        assert ref["kind"] in KINDS and matches(ref["sha256"], SHA)
        url(ref["url"])
    n += 1
    restored = copy.deepcopy(result)
    restored["externalSourceEvidenceInputsResolved"] = original["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], restored["routeCandidates"]):
        if new["name"] == "pg_jis":
            new["evidenceRefs"] = old["evidenceRefs"]
            new["providerCandidate"]["sourceUrl"] = old["providerCandidate"]["sourceUrl"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert restored == original and before == original
    n += 1
    assert all(r["approval"]["status"] == "pending" and not r["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
               and not r["observedUpstreamSource"]["currentRawAssetReverified"] for r in target)
    assert result["formalBindingCount"] == result["formalAdoptedRouteCount"] == 0 and result["standaloneIdentityInputsResolved"] == 3
    assert result["finalCleanRegistryIds"] is None and not result["releaseEligible"]
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: actual public source SHA+Git blob 10/10, all historical notice references 40/40, "
          "exact five pg_jis asset pins; source evidence 13/23 -> 18/23; formal0")


if __name__ == "__main__":
    main()

