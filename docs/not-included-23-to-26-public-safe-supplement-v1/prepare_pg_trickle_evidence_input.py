#!/usr/bin/env python3
"""Fill the one PG18 external candidate's source/license evidence using exact public inputs.

Extends #937 only. The previous asset pin is not a new original-get receipt.
No network calls, binary retrieval, formal approval, or feed generation.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import prepare_standalone_identity_input as previous

OBSERVATION = Path(__file__).with_name("pg-trickle-source-evidence.public.json")


def bind(candidate, observation):
    if observation["schema"] != "pgextwin.public-pg-trickle-source-evidence/v1":
        raise ValueError("Expected observed fixed upstream source evidence")
    result = copy.deepcopy(candidate)
    pin = observation["historicalAssetPin"]
    rows = [r for r in result["routeCandidates"] if
            (r["origin"], r["name"], r["asset"]["pgMajor"], r["asset"]["architecture"])
            == ("external", pin["name"], pin["pgMajor"], pin["architecture"])]
    if len(rows) != 1 or (pin["name"], pin["pgMajor"]) != ("pg_trickle", 18):
        raise ValueError("Expected only the pre-existing pg_trickle PG18 route")
    row = rows[0]
    asset = row["asset"]
    provider = row["providerCandidate"]
    # A source document never substitutes for the old asset identity.
    fields = ("assetName", "downloadUrl", "bytes", "sha256", "repositoryId", "releaseId", "assetId")
    if any(asset[k] != pin[k] for k in fields):
        raise ValueError("Historical asset pin changed")
    manifest = observation["sourceManifest"]
    if ((provider["githubRepository"], provider["githubRepositoryId"], asset["releaseTag"])
        != (observation["repository"], observation["repositoryId"], observation["releaseTag"])
        or (row["name"], row["upstreamVersion"], row["license"])
        != (manifest["name"], manifest["version"], manifest["license"])):
        raise ValueError("Observed source belongs to another upstream release")
    docs = observation["documents"]
    license_doc = next(d for d in docs if d["kind"] == "license")
    if not any(r["url"] == license_doc["sourcePageUrl"] and r["sha256"] == license_doc["sha256"]
               for r in row["legacyLicenseEvidence"]):
        raise ValueError("Observed LICENSE does not match the original public license pin")
    if row["evidenceRefs"] is not None or provider["sourceUrl"] is not None or row["approval"]["status"] != "pending":
        raise ValueError("Expected previously unbound source evidence")
    # These three references are the actual observed source file SHA-256
    # digests at the tag's resolved commit, not digests of a JSON summary.
    row["evidenceRefs"] = [{"kind": d["kind"], "url": d["rawUrl"], "sha256": d["sha256"]} for d in docs]
    provider["sourceUrl"] = manifest["repository"]
    row["observedUpstreamSource"] = {
        "releaseTag": observation["releaseTag"],
        "commit": observation["resolvedCommit"],
        "commitUrl": observation["commitUrl"],
        "recordedAt": observation["recordedAt"],
        "verifiedSourceDocumentCount": len(docs),
        "originalGetEvidenceRefPresent": False,
        "currentRawAssetReverified": False,
    }
    needs = row["missingFormalInputs"]
    needs[needs.index("currentUpstreamOriginalGetEvidenceRefs")] = "currentOriginalGetEvidenceRefAndAssetReview"
    needs[needs.index("providerIdSourceUrlAndRoutePriority")] = "providerIdAndRoutePriority"
    result["externalSourceEvidenceInputsResolved"] = 1
    return result


def prepare(repo, ledger, projection, renderer, old_catalog):
    candidate = previous.prepare(repo, ledger, projection, renderer, old_catalog)
    return bind(candidate, json.loads(OBSERVATION.read_text(encoding="utf-8")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    j = prepare(a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog)
    print(json.dumps(j, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

