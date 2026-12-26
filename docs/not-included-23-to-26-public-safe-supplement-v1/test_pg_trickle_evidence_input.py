#!/usr/bin/env python3
"""Rehash actual retained public source files and test the one new route-evidence input."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import tomllib

import prepare_pg_trickle_evidence_input as m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog", "source-doc-root"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    observed = json.loads(m.OBSERVATION.read_text(encoding="utf-8"))
    actual_docs = {}
    for d in observed["documents"]:
        raw = (a.source_doc_root / d["path"]).read_bytes()
        assert len(raw) == d["bytes"] and hashlib.sha256(raw).hexdigest() == d["sha256"]
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest() == d["gitBlobSha"]
        actual_docs[d["path"]] = raw
    assert len(actual_docs) == 3
    n = 1
    cargo = tomllib.loads(actual_docs["Cargo.toml"].decode("utf-8"))
    manifest = observed["sourceManifest"]
    assert all(cargo["package"][k] == manifest[k] for k in ("name", "version", "license", "repository"))
    assert "pg18" in cargo["features"] and b"PostgreSQL 18" in actual_docs["README.md"]
    n += 1
    args = (a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    before = m.previous.prepare(*args)
    original = copy.deepcopy(before)
    result = m.bind(before, observed)
    target = next(r for r in result["routeCandidates"] if r["name"] == "pg_trickle" and r["asset"]["pgMajor"] == 18)
    assert result["externalSourceEvidenceInputsResolved"] == 1
    assert len(target["evidenceRefs"]) == 3 and {r["kind"] for r in target["evidenceRefs"]} == {"upstream", "license"}
    assert target["evidenceRefs"] == [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]}
                                    for d in observed["documents"]]
    n += 1
    # Apply the existing compiler's evidence-field contract, not a new gate.
    from compile_feed import strict, url, matches, SHA, KINDS
    for ref in target["evidenceRefs"]:
        strict(ref, "kind url sha256")
        assert ref["kind"] in KINDS and matches(ref["sha256"], SHA)
        url(ref["url"])
    assert target["providerCandidate"]["sourceUrl"] == manifest["repository"]
    assert target["observedUpstreamSource"]["commit"] == observed["resolvedCommit"]
    n += 1
    restored = copy.deepcopy(result)
    del restored["externalSourceEvidenceInputsResolved"]
    for old, new in zip(original["routeCandidates"], restored["routeCandidates"]):
        if new["name"] == "pg_trickle":
            new["evidenceRefs"] = old["evidenceRefs"]
            new["providerCandidate"]["sourceUrl"] = old["providerCandidate"]["sourceUrl"]
            new["missingFormalInputs"] = old["missingFormalInputs"]
            del new["observedUpstreamSource"]
    assert restored == original and before == original
    n += 1
    assert target["approval"]["status"] == "pending"
    assert not target["observedUpstreamSource"]["originalGetEvidenceRefPresent"]
    assert not target["observedUpstreamSource"]["currentRawAssetReverified"]
    assert result["standaloneIdentityInputsResolved"] == 3
    assert result["formalAdoptedRouteCount"] == result["formalBindingCount"] == 0
    assert result["finalCleanRegistryIds"] is None and not result["releaseEligible"]
    n += 1
    assert result == m.prepare(*args)
    n += 1
    print(f"PASS {n}/{n}: real source file hashes 3/3, pg_trickle upstream/license evidence kinds 2/3, "
          "exact source repository/version/PG18, all other rows and formal0 unchanged")


if __name__ == "__main__":
    main()

