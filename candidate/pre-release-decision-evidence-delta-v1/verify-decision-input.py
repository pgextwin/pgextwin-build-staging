#!/usr/bin/env python3
"""Offline consistency/readback for this fixed observation delta; not an adoption gate."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

HERE = Path(__file__).resolve().parent
NAMES = {"pg_jieba", "zhparser", "pg_tokenizer", "pg_graphql", "pg_jsonschema",
         "vectorscale", "wrappers", "pg_parquet"}
B4 = {"pg_graphql", "pg_jsonschema", "vectorscale", "wrappers"}


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def value_at(obj, key):
    for part in key.split("."):
        obj = obj[part]
    return obj


def readback(data):
    rows = {row["id"]: row for row in data["targets"]}
    need(set(rows) == NAMES and len(rows) == len(data["targets"]), "target drift")
    need(data["baseDecisionInput"]["outsideDeltaUnchanged"], "outside delta changed")
    need(set(data["baseDecisionInput"]["appliesOnlyTo"]) == NAMES, "scope drift")
    evidence = data["evidence"]
    used = [str(run) for row in rows.values() for run in row["runs"]]
    need(len(set(used)) == len(used) and set(used) == set(evidence), "receipt link drift")
    for run in used:
        b = evidence[run]
        need(b["conclusion"] == "success", "not a successful source observation")
        need(re.fullmatch("[a-f0-9]{40}", b["head"]), "head format")
        for h in [b["artifactSha256"], b["inner"]["sha256"]]:
            need(re.fullmatch("[a-f0-9]{64}", h), "digest format")
        need(re.fullmatch("[a-f0-9]{8}", b["inner"]["crc32"]), "CRC format")
        need(b["artifactBytes"] > 0 and b["inner"]["bytes"] > 0, "missing byte count")
        obs = b["observed"]
        need(obs["candidateOnly"], "noncandidate observation")
        need(obs.get("status", "pass").lower() == "pass" and obs.get("success", True),
             "receipt does not pass")
        for key, v in obs.items():
            if key in ("signature", "publication", "formalInclusion", "formalRedistribution",
                       "originalUpload", "rawPackageUploaded", "zip.uploaded",
                       "centralProductionApplied", "centralStatic.productionBuildChanged",
                       "centralStatic.productionGrantChanged", "centralStatic.productionCliChanged",
                       "centralStatic.centralZipUploaded", "centralStatic.formalCentralReady",
                       "staticLicenseSupply.formalPackageReady"):
                need(v is False, "candidate safety/status drift: " + key)
        for key in ("head", "candidateCommit"):
            if key in obs:
                need(obs[key] == b["head"], "receipt head drift")
    need(all(row["technical"]["productionApplied"] is False for row in rows.values()),
         "production applied")
    need(not data["limitations"]["formalDecisionsMade"], "decision invented")
    need(data["limitations"]["noNewDenominatorsOrGates"], "scope drift")
    policy = data["approvedLayoutPolicy"]
    for key in ("productionBuildChanged", "productionCatalogGrantChanged", "productionCliChanged",
                "allowGeneralTsearchData", "renameUpstreamPaths", "ownerDecisionRecordedHere"):
        need(policy[key] is False, "candidate-only layout decision changed")
    expected_paths = {
        "pg_jieba": ["share/tsearch_data/" + n for n in (
            "jieba.dict.utf8", "jieba.hmm_model.utf8", "jieba.user.dict.utf8", "jieba.stop", "jieba.idf.utf8")],
        "zhparser": ["share/tsearch_data/dict.utf8.xdb", "share/tsearch_data/rules.utf8.ini"],
    }
    need(data["actualEvidenceSummary"]["candidateApprovedExactPairs"] == expected_paths,
         "layout pair drift")
    j = evidence["52427035054"]["observed"]
    z = evidence["52427030368"]["observed"]
    t = evidence["52424611795"]["observed"]
    need(j["centralStatic.candidateExactPaths"] == expected_paths["pg_jieba"], "jieba path drift")
    need(set(expected_paths["zhparser"]) == {
            k for k in z["centralPackage.memberSha256"] if k.startswith("share/tsearch_data/")},
         "zhparser path drift")
    for name, obs, refs, positions, members in (
        ("pg_jieba", j, "centralStatic.staticLicenseReferences", "centralStatic.centralInstallPositions",
         "centralStatic.centralZipMembers"),
        ("zhparser", z, "k4VerifiedLicenses", "placedFiles", "centralPackage.entries")):
        tech = rows[name]["technical"]
        need(tech["staticReferencesMeasured"] == obs[refs] and tech["centralInstall"] == obs[positions]
             and tech["centralZipMembers"] == obs[members], "C1 receipt projection drift")
        need(tech["approvedExactPaths"] == expected_paths[name], "C1 pair drift")
    need(t["staticLicenseReferenceChecks"] == t["zipLicenseReferenceChecks"]
         == rows["pg_tokenizer"]["technical"]["staticReferencesMeasured"],
         "tokenizer static references drift")
    need(t["fullTransitiveNoticeClosure"] is False, "tokenizer closure status drift")
    aggregate_count = 0
    for name in B4:
        row = rows[name]
        pending = [x for x in row["unprovided"] if x["id"] == "aggregate_notice_bytes"]
        need(len(pending) == 1, "aggregate pending split drift")
        p = pending[0]
        need(p["persistentBytesSupplied"] is False and p["existingPersistentSupplyRoute"] is False,
             "aggregate supply invented")
        observed_hashes = [evidence[str(r)]["observed"].get("notices.noticeSha256") or
                           evidence[str(r)]["observed"].get("staticLicenseSupply.aggregateSha256")
                           for r in row["runs"]]
        need(p["observedSha256"] in observed_hashes, "aggregate SHA drift")
        need(row["technical"]["formalReady"] is False, "formal-ready overstated")
        aggregate_count += 1
    need(aggregate_count == data["actualEvidenceSummary"]["b4AggregateNoticePersistentInputsMissing"],
         "aggregate projection drift")
    p = evidence["52419530924"]["observed"]
    need(p["k4License"] and not p["redistributionNoticeComplete"] and p["cleanup"],
         "pg_parquet technical/license distinction drift")
    need(rows["pg_parquet"]["recordExistingResultOnly"], "prior record scope changed")
    unchanged = {"groupBCandidates": "14/26", "groupB4": "0/5", "groupC1": "0/3",
                 "pgStatsinfo": "0/1", "upstreamApproved": "24/79", "upstreamSent": "24/79",
                 "newDenominatorsOrGatesAdded": False}
    need(data["existingFormalNumeratorsUnchanged"] == unchanged, "existing formal counters changed")
    return len(used)


def verify_receipt(binding, raw):
    need(len(raw) == binding["artifactBytes"], "archive bytes mismatch")
    need(hashlib.sha256(raw).hexdigest() == binding["artifactSha256"], "archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None, "CRC mismatch")
        need(z.namelist() == [binding["inner"]["name"]], "unexpected receipt member")
        n = z.infolist()[0]
        content = z.read(n)
        inner = binding["inner"]
        need(len(content) == inner["bytes"] and f"{n.CRC:08x}" == inner["crc32"], "inner metadata mismatch")
        need(hashlib.sha256(content).hexdigest() == inner["sha256"], "inner digest mismatch")
        receipt = json.loads(content)
        for key, expected in binding["observed"].items():
            need(value_at(receipt, key) == expected, "receipt observation drift: " + key)


def self_test(data, raw=None):
    mutation_cases = [
        lambda a: a["targets"].pop(),
        lambda a: a["approvedLayoutPolicy"].update(allowGeneralTsearchData=True),
        lambda a: a["actualEvidenceSummary"]["candidateApprovedExactPairs"]["pg_jieba"].append(
            "share/tsearch_data/not-approved"),
        lambda a: a["targets"][3]["technical"].update(formalReady=True),
        lambda a: a["targets"][3]["unprovided"][0].update(persistentBytesSupplied=True),
        lambda a: a["limitations"].update(formalDecisionsMade=True),
    ]
    for mutation in mutation_cases:
        altered = copy.deepcopy(data)
        mutation(altered)
        try:
            readback(altered)
        except ValueError:
            continue
        raise AssertionError("overstatement or scope alteration accepted")
    if raw is not None:
        b, original = raw
        changed = bytearray(original)
        changed[-1] ^= 1
        try:
            verify_receipt(b, bytes(changed))
        except ValueError:
            pass
        else:
            raise AssertionError("tampered receipt accepted")
    return len(mutation_cases) + int(raw is not None)


def validate_pending(data):
    """Bind pending dispatch metadata separately from the 14 accepted receipt observations."""
    section = data["pendingCentralAdapterRuns"]
    entries = section["entries"]
    targets = {r["id"]: r for r in data["targets"]}
    expected = {"pg_jsonschema", "wrappers", "vectorscale"}
    need(len(entries) == 3 and {p["id"] for p in entries} == expected,
         "pending target scope changed")
    need(section["oldAcceptedEvidenceUnchanged"] and section["resultsPendingIndependentReadback"],
         "pending snapshot promoted")
    need(len({p["runId"] for p in entries}) == 3, "duplicate pending run")
    for p in entries:
        t = targets[p["id"]]
        need(str(p["runId"]) not in data["evidence"] and p["runId"] not in t["runs"],
             "pending run counted as accepted receipt")
        need({"pr": p["pr"], "head": p["head"]} in t["prs"], "candidate PR linkage drift")
        need(t["technical"]["pendingCentralRunId"] == p["runId"], "pending target linkage drift")
        need(t["technical"]["centralAdapterNativeMeasured"] is None, "unread native result promoted")
        need(p["inputs"]["expected_commit"] == p["head"] and re.fullmatch("[a-f0-9]{40}", p["head"]),
             "pending head drift")
        need(p["pgMajor"] == 18 and p["dispatchBy"] == "Muse", "dispatch scope drift")
        expected_inputs = {"expected_commit": p["head"]}
        if p["id"] == "wrappers":
            expected_inputs["probe_feature"] = "auth0_fdw"
            need(t["technical"]["fullCentralPackageInCandidateScope"] is False,
                 "Auth0 diagnostic promoted to full package")
        need(p["inputs"] == expected_inputs, "dispatch input drift")
        b = p["receipt"]
        need(not b["receiptVerified"] and not b["centralCandidateAccepted"] and
             b["artifactId"] is None and b["artifactSha256"] is None and b["artifactBytes"] is None,
             "pending receipt fabricated")
        need(not p["persistentAggregateSupplied"] and not p["formalPackageReady"],
             "aggregate/formal state promoted")
    return entries


def check_pending_run(p, run):
    """Validate the genuine run readback, never change the saved decision data."""
    for key, expected in (("id", p["runId"]), ("head_sha", p["head"]), ("head_branch", p["ref"]),
                          ("workflow_id", p["workflowId"]), ("event", "workflow_dispatch")):
        need(run.get(key) == expected, "pending run identity mismatch: " + key)
    need(run.get("repository", {}).get("id") == p["repositoryId"], "pending run repository mismatch")
    return {"id": p["id"], "runId": p["runId"], "head": p["head"], "scope": p["scope"],
            "jobStatus": run.get("status"), "jobConclusion": run.get("conclusion"),
            "runAttempt": run.get("run_attempt"), "receiptVerified": False,
            "candidateResultObserved": None, "formalDecision": False, "productionApplied": False}


def inspect_pending_receipt(p, artifact, raw):
    need(artifact.get("name") == p["receipt"]["artifactName"], "unexpected artifact name")
    need(artifact.get("expired") is False, "artifact expired or not observed")
    wr = artifact.get("workflow_run", {})
    for key, expected in (("id", p["runId"]), ("head_sha", p["head"]),
                          ("head_branch", p["ref"]), ("repository_id", p["repositoryId"])):
        need(wr.get(key) == expected, "artifact run identity mismatch: " + key)
    need(isinstance(artifact.get("id"), int), "artifact ID absent")
    digest = hashlib.sha256(raw).hexdigest()
    need(len(raw) == artifact.get("size_in_bytes"), "artifact bytes mismatch")
    need("sha256:" + digest == artifact.get("digest"), "artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None, "receipt ZIP CRC mismatch")
        need(z.namelist() == [p["receipt"]["member"]], "unexpected receipt member")
        n = z.infolist()[0]
        content = z.read(n)
        receipt = json.loads(content)
    # Early failures may have no source/head fields yet, which are reported as unobserved.
    if "extension" in receipt:
        need(receipt["extension"] == p["id"], "receipt extension identity mismatch")
    if "pgMajor" in receipt:
        need(receipt["pgMajor"] == p["pgMajor"], "receipt PG major mismatch")
    if "sourceCommit" in receipt:
        need(receipt["sourceCommit"] == p["receipt"]["sourceCommit"], "receipt source identity mismatch")
    head_field = p["receipt"]["headField"]
    if head_field and head_field in receipt:
        need(receipt[head_field] == p["head"], "receipt checkout HEAD mismatch")
    values, unobserved = {}, []
    for key in p["receipt"]["fieldsToRead"]:
        try:
            values[key] = value_at(receipt, key)
        except (KeyError, TypeError):
            unobserved.append(key)
    return {"artifactId": artifact["id"], "artifactName": artifact["name"],
            "artifactBytes": len(raw), "artifactSha256": digest,
            "inner": {"name": n.filename, "bytes": len(content),
                      "sha256": hashlib.sha256(content).hexdigest(), "crc32": f"{n.CRC:08x}"},
            "receiptVerified": True, "observed": values, "unobservedFields": unobserved,
            "receiptOutcome": receipt.get(p["receipt"]["outcomeField"]),
            "receiptStage": receipt.get(p["receipt"]["stageField"]),
            "receiptIdentityComplete": (receipt.get("extension") == p["id"] and
                                        receipt.get("pgMajor") == p["pgMajor"] and
                                        receipt.get("sourceCommit") == p["receipt"]["sourceCommit"] and
                                        (not head_field or receipt.get(head_field) == p["head"])),
            "receiptIdentityObserved": {"extension": receipt.get("extension"),
                                         "pgMajor": receipt.get("pgMajor"),
                                         "sourceCommit": receipt.get("sourceCommit"),
                                         "head": receipt.get(head_field) if head_field else None}}


def verify_pending_dir(entries, folder):
    """Consume already authorized gh API JSON and receipt archives; no download or dispatch."""
    output = []
    for p in entries:
        run_path = folder / ("run-" + str(p["runId"]) + ".json")
        if not run_path.is_file():
            output.append({"id": p["id"], "runId": p["runId"], "receiptVerified": False,
                           "candidateResultObserved": None, "readback": "run_metadata_not_supplied"})
            continue
        observed = check_pending_run(p, json.loads(run_path.read_bytes()))
        if observed["jobStatus"] != "completed":
            observed["readback"] = "run_not_completed"
            output.append(observed)
            continue
        artifacts_path = folder / ("artifacts-" + str(p["runId"]) + ".json")
        if not artifacts_path.is_file():
            observed["readback"] = "artifact_metadata_not_supplied"
            output.append(observed)
            continue
        artifacts = json.loads(artifacts_path.read_bytes())["artifacts"]
        matches = [a for a in artifacts if a.get("name") == p["receipt"]["artifactName"]]
        if len(matches) != 1:
            observed["readback"] = "artifact_missing_or_ambiguous"
            observed["matchingArtifactCount"] = len(matches)
            output.append(observed)
            continue
        artifact = matches[0]
        need(isinstance(artifact.get("id"), int), "artifact ID absent")
        blob_path = folder / (str(artifact["id"]) + ".zip")
        if not blob_path.is_file():
            observed["readback"] = "archive_bytes_not_supplied"
            output.append(observed)
            continue
        observed.update(inspect_pending_receipt(p, artifact, blob_path.read_bytes()))
        observed["readback"] = "verified_result_only"
        # Reflect the candidate's existing workflow outcome only; no formal status promotion.
        observed["candidateResultObserved"] = (observed["jobConclusion"] == "success" and
                                               observed["receiptOutcome"] is True and
                                               observed["receiptStage"] == "complete" and
                                               observed["receiptIdentityComplete"])
        output.append(observed)
    return output


def pending_self_test(data):
    """Negative structure/identity tests only, no invented successful receipt."""
    entries = validate_pending(data)
    mutations = [
        lambda a: a["pendingCentralAdapterRuns"]["entries"][0]["receipt"].update(receiptVerified=True),
        lambda a: a["pendingCentralAdapterRuns"]["entries"][1]["inputs"].update(probe_feature="all"),
        lambda a: a["pendingCentralAdapterRuns"]["entries"][2].update(persistentAggregateSupplied=True),
        lambda a: next(t for t in a["targets"] if t["id"] == "pg_jsonschema")["technical"].update(centralAdapterNativeMeasured=True),
    ]
    for f in mutations:
        altered = copy.deepcopy(data)
        f(altered)
        try:
            validate_pending(altered)
        except ValueError:
            continue
        raise AssertionError("pending state alteration accepted")
    p = entries[0]
    # A metadata-only queued fixture exercises exact identity, not a successful result.
    queued = {"id": p["runId"], "head_sha": p["head"], "head_branch": p["ref"],
              "workflow_id": p["workflowId"], "event": "workflow_dispatch",
              "repository": {"id": p["repositoryId"]}, "status": "queued", "conclusion": None,
              "run_attempt": 1}
    need(check_pending_run(p, queued)["candidateResultObserved"] is None, "queued result promoted")
    for key, tamper in (("head_sha", "0"*40), ("id", -1), ("workflow_id", -1)):
        wrong = {**queued, key: tamper}
        try:
            check_pending_run(p, wrong)
        except ValueError:
            continue
        raise AssertionError("wrong run identity accepted")
    return len(mutations) + 3

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=HERE / "decision-evidence-delta.json")
    parser.add_argument("--receipts-dir", type=Path,
                        help="Optional directory with already authorized receipt ZIPs named <artifactId>.zip")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--pending-run-dir", type=Path,
                        help="Optional local directory of genuine run-<runId>.json, artifacts-<runId>.json and <artifactId>.zip; no input is fetched")
    args = parser.parse_args()
    data = json.loads(args.input.read_bytes())
    linked = readback(data)
    pending = validate_pending(data)
    verified = 0
    last = None
    if args.receipts_dir is not None:
        for b in data["evidence"].values():
            raw = (args.receipts_dir / (str(b["artifactId"]) + ".zip")).read_bytes()
            verify_receipt(b, raw)
            verified += 1
            last = (b, raw)
    negatives = self_test(data, last) if args.self_test else None
    pending_negatives = pending_self_test(data) if args.self_test else None
    pending_readback = verify_pending_dir(pending, args.pending_run_dir) if args.pending_run_dir is not None else []
    print(json.dumps({"linkedReceipts": linked, "actualZipReceiptsVerified": verified,
                      "negativeReadbackCases": negatives, "pendingIdentityNegativeCases": pending_negatives,
                      "pendingCandidateRunsLinked": len(pending), "pendingRunReadback": pending_readback,
                      "formalDecision": False,
                      "productionApplied": False, "newGate": False}))


if __name__ == "__main__":
    main()
