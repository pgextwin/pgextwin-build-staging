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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=HERE / "decision-evidence-delta.json")
    parser.add_argument("--receipts-dir", type=Path,
                        help="Optional directory with already authorized receipt ZIPs named <artifactId>.zip")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = json.loads(args.input.read_bytes())
    linked = readback(data)
    verified = 0
    last = None
    if args.receipts_dir is not None:
        for b in data["evidence"].values():
            raw = (args.receipts_dir / (str(b["artifactId"]) + ".zip")).read_bytes()
            verify_receipt(b, raw)
            verified += 1
            last = (b, raw)
    negatives = self_test(data, last) if args.self_test else None
    print(json.dumps({"linkedReceipts": linked, "actualZipReceiptsVerified": verified,
                      "negativeReadbackCases": negatives, "formalDecision": False,
                      "productionApplied": False, "newGate": False}))


if __name__ == "__main__":
    main()
