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
    # Extra observed evidence for the already-existing B6 candidate is not
    # part of the original eight-target decision delta or any formal numerator.
    extra = data.get("existingB6TechnicalObservations", [])
    need(len(extra) <= 1 and all(x["id"] == "pgsodium" and x["group"] == "B6" for x in extra),
         "supplementary B6 observation scope drift")
    for x in extra:
        b = evidence[str(x["runId"])]
        o = b["observed"]
        m = x["technical"]
        need(x["head"] == b["head"] == o["head"] and x["pr"] == b["pr"] and
             x["artifactId"] == b["artifactId"] and x["pgMajor"] == o["pgMajor"] == 17 and
             x["candidateOnly"] is True and x["formalCounterChanged"] is False and
             x["existingTargetScopeChanged"] is False and x["formalReady"] is False,
             "supplementary B6 candidate identity/scope drift")
        need(all(o[k] == m[k] for k in ("centralAdapterBoundary", "centralSmokeBoundary",
                 "existingK4", "centralResolverUsed", "licenseReferences", "installMembers",
                 "zipMembers", "zipSha256", "keyManagementTested", "originalUpload", "formalRedistribution")),
             "supplementary B6 receipt projection drift")
        need(o["centralAdapterBoundary"] and o["centralSmokeBoundary"] and o["existingK4"] and
             o["centralResolverUsed"] and o["keyManagementTested"] is False and
             o["originalUpload"] is False and o["formalRedistribution"] is False and
             all(x["unprovided"].values()),
             "supplementary B6 candidate/formal distinction drift")
        used.append(str(x["runId"]))
    # Supplemental observation for an existing B2 target, separate from the
    # original decision delta; not a formal coverage increase.
    b2 = data.get("existingB2TechnicalObservations", [])
    need(len(b2) <= 1 and all(x["id"] == "redis_fdw" and x["group"] == "B2" for x in b2),
         "supplementary B2 observation scope drift")
    for x in b2:
        b = evidence[str(x["runId"])]
        o, m = b["observed"], x["technical"]
        need(x["head"] == b["head"] == o["head"] and x["pr"] == b["pr"] and
             x["artifactId"] == b["artifactId"] and x["pgMajor"] == o["pgMajor"] == 18 and
             str(x["runId"]) == o["runId"] and x["candidateOnly"] is True and
             x["formalCounterChanged"] is False and x["existingTargetScopeChanged"] is False and
             x["formalReady"] is False and o["phase"] == "complete",
             "supplementary B2 receipt identity/scope drift")
        need(all(o[k] == m[k] for k in ("buildBase", "installCount", "zipCount", "zipBytes", "zipSha256",
                 "k4LicenseCount", "k4Licenses", "nativeSmoke", "historicalAggregateOriginalSupplied",
                 "rawPackageUploaded", "formalRedistribution", "signature", "formalInclusion", "cleanup")),
             "supplementary B2 receipt projection drift")
        n = o["nativeSmoke"]
        need(n["status"] == "pass" and n["pgMajor"] == o["pgMajor"] and
             len(n["functionalAssertions"]) == len(set(n["functionalAssertions"])) and
             n["fixtureStopped"] and n["pgScratchRemoved"] and not n["liveRedisServiceTested"] and
             n["respLoopback"]["rejected"] == 0 and n["respLoopback"]["writePresent"] is False and
             o["k4LicenseCount"] == len(o["k4Licenses"]) and o["cleanup"] and
             o["historicalAggregateOriginalSupplied"] is False and o["rawPackageUploaded"] is False and
             o["formalRedistribution"] is False and o["signature"] is False and o["formalInclusion"] is False and
             all(x["unprovided"].values()),
             "supplementary B2 candidate/functional/formal distinction drift")
        used.append(str(x["runId"]))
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
    jt = rows["pg_jieba"]["technical"]
    if "followupCentralReceiptRun" in jt:
        follow = evidence[str(jt["followupCentralReceiptRun"])]
        f = follow["observed"]
        need(jt["followupCentralReceiptRun"] in rows["pg_jieba"]["runs"] and
             {"pr": follow["pr"], "head": follow["head"]} in rows["pg_jieba"]["prs"] and
             f["candidateCommit"] == follow["head"] and f["pgMajor"] == 18 and
             f["isolatedCentralAdapter"] and f["isolatedCentralSmoke"] and
             f["functionalOwnedServerStopped"] and f["cleanup"] and not f["originalUpload"] and
             jt["commonCredentialFreeBoundaryMeasured"] is True and jt["followupNativeMeasured"] is True and
             jt["functionalOwnedServerStopped"] is True, "pg_jieba follow-up boundary observation drift")
        need(f["functionalChecksPassed"] == j["functionalChecksPassed"] and
             f["functionalScenarioCount"] == j["functionalScenarioCount"] and
             f["centralStatic.staticLicenseReferences"] == j["centralStatic.staticLicenseReferences"] ==
             f["centralStatic.exactZipLicenseBytes"] and
             f["centralStatic.candidateExactPaths"] == expected_paths["pg_jieba"] and
             f["centralStatic.approvedPairDefinitionCount"] == j["centralStatic.approvedPairDefinitionCount"] and
             f["centralStatic.rejectedOutOfScopePairs"] == j["centralStatic.rejectedOutOfScopePairs"] and
             jt["centralSdkInstallPositions"] == f["centralStatic.centralSdkInstallPositions"] ==
             f["centralStatic.centralInstallPositions"] == jt["centralInstall"] and
             jt["followupCentralZipMembers"] == f["centralStatic.centralZipMembers"] == jt["centralZipMembers"] and
             jt["followupCentralZipBytes"] == f["centralStatic.centralZipBytes"] and
             jt["followupCentralZipSha256"] == f["centralStatic.centralZipSha256"] and
             f["centralStatic.centralZipCrcPassed"] and f["centralStatic.centralPackageGenerated"] and
             f["centralStatic.formalLicenseSelection"] is False and
             f["centralStatic.formalCentralReady"] is False and f["centralStatic.formalRedistribution"] is False,
             "pg_jieba follow-up SDK placement/license/formal projection drift")
    zt = rows["zhparser"]["technical"]
    if "followupCentralReceiptRun" in zt:
        follow = evidence[str(zt["followupCentralReceiptRun"])]
        f = follow["observed"]
        need(zt["followupCentralReceiptRun"] in rows["zhparser"]["runs"] and
             {"pr": follow["pr"], "head": follow["head"]} in rows["zhparser"]["prs"] and
             f["head"] == follow["head"] and f["pgMajor"] == 18 and
             f["commonAdapterExecuted"] and f["commonSmokeExecuted"] and
             f["commonBoundaryBlob"] == zt["followupCommonBoundaryBlob"] and
             f["cleanup"] and not f["originalUpload"] and not f["formalRedistribution"] and
             not f["centralProductionApplied"] and zt["commonCredentialFreeBoundaryMeasured"] is True and
             zt["followupNativeMeasured"] is True, "zhparser follow-up boundary observation drift")
        need(f["scenarios"] == z["scenarios"] and f["functionalSmokePassed"] and f["contractValidated"] and
             f["baselineSmokeChecks"] == z["baselineSmokeChecks"] and f["centralResolverUsed"] and
             f["centralRejectedCases"] == z["centralRejectedCases"] and
             zt["followupK4Licenses"] == f["k4VerifiedLicenses"] == f["k4PackagedLicenses"] ==
             f["centralPackage.k4PackagedLicenses"] == z["k4VerifiedLicenses"] and
             zt["followupCentralInstall"] == f["placedFiles"] == zt["centralInstall"] and
             zt["followupCentralZipMembers"] == f["centralPackage.entries"] == zt["centralZipMembers"] and
             zt["followupCentralZipBytes"] == f["centralPackage.size"] and
             zt["followupCentralZipSha256"] == f["centralPackage.sha256"] and
             f["centralPackage.metadata"] == "candidate-package-info-text-only",
             "zhparser follow-up placement/functional/K4 observation drift")
        old_members = z["centralPackage.memberSha256"]
        new_members = f["centralPackage.memberSha256"]
        need(set(old_members) == set(new_members) and
             all(new_members[path] == old_members[path] for path in old_members if path != "lib/zhparser.dll") and
             new_members["lib/zhparser.dll"] == f["dllSha256"] and
             set(expected_paths["zhparser"]) == {path for path in new_members if path.startswith("share/tsearch_data/")} and
             f["dictSha256"] == new_members["share/tsearch_data/dict.utf8.xdb"] and
             f["rulesSha256"] == new_members["share/tsearch_data/rules.utf8.ini"],
             "zhparser follow-up fixed dictionary/member observation drift")
        run = zt["followupBuildRun"]
        need(run["fixedInputBlobsMatched"] == f["inputBlobsMatched"] and
             run["fixedStaticBlobsMatched"] == f["staticBlobsMatched"] and
             run["testContractValidated"] == f["contractValidated"] and
             run["functionalScenarios"] == len(f["scenarios"]),
             "zhparser follow-up static observation drift")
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
    jieba = next(t for t in data["targets"] if t["id"] == "pg_jieba")
    if "followupCentralReceiptRun" in jieba["technical"]:
        jk = str(jieba["technical"]["followupCentralReceiptRun"])
        mutation_cases.extend([
            lambda a: next(t for t in a["targets"] if t["id"] == "pg_jieba")["technical"].update(centralSdkInstallPositions=9),
            lambda a: a["evidence"][jk]["observed"].update(isolatedCentralSmoke=False),
            lambda a: a["evidence"][jk]["observed"].update({"centralStatic.formalLicenseSelection":True}),
        ])
    zhparser = next(t for t in data["targets"] if t["id"] == "zhparser")
    if "followupCentralReceiptRun" in zhparser["technical"]:
        zk = str(zhparser["technical"]["followupCentralReceiptRun"])
        mutation_cases.extend([
            lambda a: next(t for t in a["targets"] if t["id"] == "zhparser")["technical"].update(followupCentralInstall=14),
            lambda a: a["evidence"][zk]["observed"].update(commonSmokeExecuted=False),
            lambda a: a["evidence"][zk]["observed"].update(centralProductionApplied=True),
        ])
    if data.get("existingB6TechnicalObservations"):
        bk = str(data["existingB6TechnicalObservations"][0]["runId"])
        mutation_cases.extend([
            lambda a: a["existingB6TechnicalObservations"][0].update(formalCounterChanged=True),
            lambda a: a["evidence"][bk]["observed"].update(keyManagementTested=True),
            lambda a: a["existingB6TechnicalObservations"][0]["technical"].update(zipMembers=32),
        ])
    if data.get("existingB2TechnicalObservations"):
        rk = str(data["existingB2TechnicalObservations"][0]["runId"])
        mutation_cases.extend([
            lambda a: a["existingB2TechnicalObservations"][0].update(formalCounterChanged=True),
            lambda a: a["evidence"][rk]["observed"]["nativeSmoke"].update(liveRedisServiceTested=True),
            lambda a: a["existingB2TechnicalObservations"][0]["technical"].update(zipCount=13),
        ])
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
    """Keep accepted, failed-history, not-yet-dispatched and pending observations separate."""
    section = data["pendingCentralAdapterRuns"]
    pending = section["entries"]
    followups = section.get("followupPendingEntries", [])
    verified_followups = section.get("followupVerifiedEntries", [])
    verified = section.get("verifiedEntries", [])
    awaiting = section.get("awaitingDispatch", [])
    failed = section.get("failedRunHistory", [])
    targets = {r["id"]: r for r in data["targets"]}
    expected = B4
    active = pending + verified + awaiting
    need(len(active) == len(expected) and {p["id"] for p in active} == expected,
         "central candidate target scope changed")
    need(section["oldAcceptedEvidenceUnchanged"], "old accepted evidence changed")
    known_run_ids = [p["runId"] for p in pending + followups + verified + verified_followups + failed]
    need(all(isinstance(i, int) for i in known_run_ids) and len(set(known_run_ids)) == len(known_run_ids),
         "central candidate run identity drift")

    def identity(p):
        t = targets[p["id"]]
        need({"pr": p["pr"], "head": p["head"]} in t["prs"], "candidate PR linkage drift")
        need(p["inputs"]["expected_commit"] == p["head"] and re.fullmatch("[a-f0-9]{40}", p["head"]),
             "candidate head drift")
        need(p["pgMajor"] == 18 and p["dispatchBy"] == "Muse", "dispatch scope drift")
        expected_inputs = {"expected_commit": p["head"]}
        if p["id"] == "wrappers":
            expected_inputs["probe_feature"] = "auth0_fdw"
            need(t["technical"]["fullCentralPackageInCandidateScope"] is False,
                 "Auth0 diagnostic promoted to full package")
        need(p["inputs"] == expected_inputs, "dispatch input drift")
        need(not p["persistentAggregateSupplied"] and not p["formalPackageReady"],
             "aggregate/formal state promoted")
        return t

    def unverified_receipt(p):
        b = p["receipt"]
        need(not b["receiptVerified"] and not b["centralCandidateAccepted"] and
             b["artifactId"] is None and b["artifactSha256"] is None and b["artifactBytes"] is None,
             "unverified receipt fabricated")

    for p in pending:
        t = identity(p)
        need(str(p["runId"]) not in data["evidence"] and p["runId"] not in t["runs"],
             "pending run counted as accepted receipt")
        need(t["technical"]["pendingCentralRunId"] == p["runId"], "pending target linkage drift")
        need(t["technical"]["centralAdapterNativeMeasured"] is None, "unread native result promoted")
        if "previousFailedRunId" in p:
            need(any(x["runId"] == p["previousFailedRunId"] and x["id"] == p["id"] and
                     x["retryHead"] == p["head"] for x in failed), "retry history not bound")
        unverified_receipt(p)

    for p in verified:
        t = identity(p)
        if "previousFailedRunId" in p:
            need(any(x["runId"] == p["previousFailedRunId"] and x["id"] == p["id"] and
                     x["retryHead"] == p["head"] for x in failed), "verified retry history not bound")
        need(p["observedRun"]["status"] == "completed" and p["observedRun"]["conclusion"] == "success",
             "verified candidate Run state drift")
        b = p["receipt"]
        e = data["evidence"][str(p["runId"])]
        need(b["receiptVerified"] and b["centralCandidateAccepted"] and
             e["pr"] == p["pr"] and e["head"] == p["head"] and e["conclusion"] == "success" and
             b["artifactId"] == e["artifactId"] and b["artifactBytes"] == e["artifactBytes"] and
             b["artifactSha256"] == e["artifactSha256"], "accepted receipt binding drift")
        need(p["verifiedReadback"]["inner"] == e["inner"] and
             p["verifiedReadback"]["receiptOutcome"] is True and
             p["verifiedReadback"]["receiptStage"] == "complete" and
             p["verifiedReadback"]["receiptIdentityComplete"], "accepted receipt evidence drift")
        need(p["runId"] in t["runs"] and t["technical"]["centralAdapterNativeMeasured"] is True,
             "accepted receipt not linked to target")
        # Explicitly distinguish technical candidate success from formal supply/readiness.
        if p["id"] == "pg_jsonschema":
            o = e["observed"]
            need(o["centralContract.persistentAggregateSupplied"] is False and
                 o["centralContract.formalPackageReady"] is False and
                 not t["technical"]["formalReady"], "pg_jsonschema formal supply overstated")
            need(t["technical"]["centralInstall"] == o["centralContract.exactInstallPlacements"] and
                 t["technical"]["centralZipMembers"] == o["centralContract.exactZipPlacements"] and
                 t["technical"]["sameRunnerExactLicenseReferences"] == o["centralContract.verifiedSameRunnerReferences"],
                 "pg_jsonschema verified placement projection drift")
            need(t["technical"]["staticValidation"] == p["verifiedReadback"]["staticValidation"] and
                 t["technical"]["staticValidation"]["conclusion"] == "success",
                 "static validation observation drift")

        if p["id"] == "pg_graphql":
            o = e["observed"]
            need(o["centralEntry.adapterBoundaryUsed"] and o["centralEntry.smokeBoundaryUsed"] and
                 o["centralContract.smokePassed"] and o["centralEntry.productionApplied"] is False and
                 o["centralEntry.fullCentralDriverExecuted"] is False and
                 o["centralEntry.productionSdkMeasured"] is False and
                 o["centralContract.actualFinalizerExecuted"] is False and
                 o["staticLicenseSupply.persistentAggregateSupplied"] is False and
                 o["staticLicenseSupply.formalPackageReady"] is False and not t["technical"]["formalReady"],
                 "pg_graphql native candidate/formal distinction drift")
            need(t["technical"]["centralInstall"] == o["centralContract.exactInstallPlacements"] and
                 t["technical"]["centralZipMembers"] == o["centralContract.exactZipPlacements"] and
                 t["technical"]["centralDriverStageMembers"] == o["centralContract.actualDriverStageMembers"] and
                 t["technical"]["centralDriverStagePackageInfo"] == o["centralContract.actualDriverStagePackageInfo"] and
                 t["technical"]["persistentExactLicenseReferences"] == o["centralEntry.persistentK4References"] and
                 t["technical"]["sameRunnerExactLicenseReferences"] == o["staticLicenseSupply.exactPayloadReferences"] and
                 t["technical"]["functionalScenarios"] == o["centralContract.functionalScenarios"],
                 "pg_graphql native placement projection drift")
            need(t["technical"]["staticValidation"] == p["verifiedReadback"]["staticValidation"] and
                 t["technical"]["staticValidation"]["conclusion"] == "success",
                 "pg_graphql static observation drift")
        if p["id"] == "wrappers":
            o = e["observed"]
            need(o["adapterConnectionPassed"] and o["completeCentralPackageVerified"] is False and
                 o["zipUploaded"] is False and o["aggregateNoticeOriginalSupplied"] is False and
                 not t["technical"]["formalReady"] and t["technical"]["centralCandidatePackageMeasured"] is False and
                 t["technical"]["centralZipMembers"] is None, "Auth0-only evidence overstated")
            need(t["technical"]["centralInstall"] == o["installFiles"] and
                 t["technical"]["sameRunnerSourceK4References"] == o["k4SourceLicenses"] and
                 t["technical"]["functionalAssertionsPassed"] == o["functional.passed"] == o["functional.count"] and
                 o["functional.tlsPositiveVerified"] is False, "wrappers placement/functional projection drift")
            latest = next(x for x in t["unprovided"] if x["id"] == "aggregate_notice_bytes")
            m = latest.get("priorCentralCandidateObservation", latest["latestCandidateObservation"])
            n = o["adapter"]["notices"]
            need(m["runId"] == p["runId"] and m["observedSha256"] == n["noticeSha256"] and
                 m["licenseTexts"] == n["licenseTexts"] and
                 m["nonDevDependencyClosure"] == o["adapter"]["dependencyGraph"]["nonDevClosureCount"] and
                 m["matchesHistoricalObservation"] == n["matchesPriorObservation"] is False and
                 m["observedSha256"] != latest["observedSha256"] and m["persistentBytesSupplied"] is False,
                 "wrappers distinct historical/current notice observation drift")
            need(t["technical"]["staticValidation"] == p["verifiedReadback"]["staticValidation"] and
                 t["technical"]["staticValidation"]["conclusion"] == "success",
                 "wrappers static observation drift")

        if p["id"] == "vectorscale":
            o = e["observed"]
            m = t["technical"]
            need(o["centralContract.existingK4"] and o["centralContract.centralResolverUsed"] and
                 o["centralContract.zipCrcPassed"] and o["cleanup"] and
                 o["centralContract.productionApplied"] is False and
                 o["centralContract.formalRedistribution"] is False and
                 o["centralContract.distributedClosureApproved"] is False and
                 o["centralContract.persistentAggregateSupplied"] is False and
                 o["centralContract.formalPackageReady"] is False and
                 o["centralContract.sourceTextExported"] is False and
                 o["centralContract.zipUploaded"] is False and o["zip.uploaded"] is False and
                 o["centralContract.prerequisiteBundled"] is False and not m["formalReady"],
                 "vectorscale candidate/formal distinction drift")
            need(m["centralInstall"] == o["centralContract.installMembers"] == o["centralContract.exactInstallPlacements"] and
                 m["centralZipMembers"] == o["centralContract.zipMembers"] == o["centralContract.exactZipPlacements"] and
                 m["separateScratchZipMembers"] == o["zip.members"] and
                 m["sameRunnerExactLicenseReferences"] == o["centralContract.sameRunnerVerifiedLicenseReferences"] and
                 m["persistentUpstreamLicenseReferences"] == o["centralContract.persistentUpstreamReferences"] and
                 m["centralZipCrcPassed"] == o["centralContract.zipCrcPassed"],
                 "vectorscale central/separate ZIP placement projection drift")
            need(m["lockEntries"] == o["lock"]["packages"] and o["lock"]["historicalMatch"] is True and
                 o["lock"]["historicalBitflagsRestored"] is True and
                 o["upgrade.actualOldBinaryUpgrade"] is False and m["actualOldBinaryUpgradeMeasured"] is False and
                 m["functionalAssertionsPassed"] == o["functional.passed"] == o["functional.count"] ==
                 len(o["functional.caseIds"]) == len(set(o["functional.caseIds"])) and
                 o["functional.serverStopped"] and o["functional.txRolledBack"] and o["functional.loopbackOnly"] and
                 o["functional.usedExistingProbeServer"] is False and o["simdHost"]["avx2"] and o["simdHost"]["fma"],
                 "vectorscale functional and historical-lock projection drift")
            latest = next(x for x in t["unprovided"] if x["id"] == "aggregate_notice_bytes")
            n = latest.get("priorCentralCandidateObservation", latest["latestCandidateObservation"])
            need(n["runId"] == p["runId"] and n["observedSha256"] == o["notices.noticeSha256"] ==
                 o["centralContract.aggregateSameRunnerSha256"] and n["licenseTexts"] == o["notices.licenseTexts"] and
                 n["matchesHistoricalObservation"] == o["centralContract.historicalAggregateNoticeMatch"] is False and
                 n["observedSha256"] != latest["observedSha256"] and n["persistentBytesSupplied"] is False,
                 "vectorscale historical/current notice observation drift")
            static = p["verifiedReadback"]["staticValidation"]
            need(m["staticValidation"] == static and static["conclusion"] == "success" and
                 m["directAdapterAndSmokeEntryMeasured"] is True and
                 m.get("directRunCommonCredentialFreeBoundaryMeasured", m["commonCredentialFreeBoundaryMeasured"]) is False and
                 static["commonCredentialFreeBoundaryMeasured"] is False and
                 static["directAdapterArguments"] == 4 and static["directSmokeArguments"] == 3 and
                 static["smokeSqlLogObserved"] is True and m["functionalScenarios"] == static["contractScenarios"],
                 "vectorscale direct candidate boundary observation drift")

    # A later candidate Run does not erase or supersede an earlier verified receipt
    # until its own result is independently read back.
    for p in followups:
        t = identity(p)
        need(p["id"] in {x["id"] for x in verified} and
             any(x["id"] == p["id"] and x["runId"] == p["previousVerifiedRunId"] for x in verified),
             "follow-up prior verified identity drift")
        need(str(p["runId"]) not in data["evidence"] and p["runId"] not in t["runs"],
             "follow-up Run counted as accepted receipt")
        need(t["technical"]["pendingFollowupRunId"] == p["runId"] and
             t["technical"]["pendingFollowupNativeMeasured"] is None,
             "follow-up observation promoted")
        unverified_receipt(p)

    # Later verified evidence is linked independently; the original accepted run remains unchanged.
    for p in verified_followups:
        t = identity(p)
        need(any(x["id"] == p["id"] and x["runId"] == p["previousVerifiedRunId"] for x in verified),
             "verified follow-up prior identity drift")
        need(p["observedRun"]["status"] == "completed" and p["observedRun"]["conclusion"] == "success",
             "verified follow-up Run state drift")
        b = p["receipt"]
        e = data["evidence"][str(p["runId"])]
        need(b["receiptVerified"] and b["centralCandidateAccepted"] and
             e["pr"] == p["pr"] and e["head"] == p["head"] and e["conclusion"] == "success" and
             b["artifactId"] == e["artifactId"] and b["artifactBytes"] == e["artifactBytes"] and
             b["artifactSha256"] == e["artifactSha256"], "accepted follow-up receipt binding drift")
        need(p["verifiedReadback"]["inner"] == e["inner"] and
             p["verifiedReadback"]["receiptOutcome"] is True and
             p["verifiedReadback"]["receiptStage"] == "complete" and
             p["verifiedReadback"]["receiptIdentityComplete"], "accepted follow-up readback drift")
        need(p["runId"] in t["runs"] and t["technical"]["followupCentralReceiptRun"] == p["runId"] and
             t["technical"]["followupNativeMeasured"] is True, "verified follow-up not linked to target")
        if p["id"] == "pg_jsonschema":
            o = e["observed"]
            prior = data["evidence"][str(p["previousVerifiedRunId"])]["observed"]
            need(o["isolatedCentralAdapter"] is True and o["isolatedCentralSmoke"] is True and
                 o["functional.usedExistingProbeServer"] is False and o["functional.loopbackOnly"] is True and
                 o["functional.serverStopped"] is True and o["functional.txRolledBack"] is True and
                 t["technical"]["adapterAndSmokeBoundaryMeasured"] is True, "isolated native boundary observation drift")
            need(o["functional.passed"] == o["functional.count"] == len(o["functional.caseIds"]) ==
                 len(set(o["functional.caseIds"])) == prior["functional.passed"] == t["technical"]["functionalAssertionsPassed"] and
                 o["centralContract.functionalAssertions"] == prior["centralContract.functionalAssertions"] and
                 o["centralContract.functionalScenarios"] == prior["centralContract.functionalScenarios"],
                 "isolated native functional projection drift")
            for k in ("centralContract.exactInstallPlacements", "centralContract.exactZipPlacements",
                      "centralContract.verifiedSameRunnerReferences", "centralContract.sameRunnerAggregateSha256",
                      "notices.licenseTexts", "notices.noticeSha256"):
                need(o[k] == prior[k], "prior native placement/notice drift: " + k)
            need(o["centralContract.existingK4"] is True and o["centralContract.existingCentralMap"] is True and
                 o["centralContract.persistentAggregateSupplied"] is False and
                 o["centralContract.formalPackageReady"] is False and o["zip.uploaded"] is False and
                 not t["technical"]["formalReady"], "isolated native candidate/formal distinction drift")
            static = p["verifiedReadback"]["staticValidation"]
            need(t["technical"]["followupStaticValidation"] == static and static["conclusion"] == "success" and
                 static["caseIdsMatch"] is True and static["windowsSqlSha256"] == o["functional.sqlSha256"],
                 "isolated native static observation drift")

        if p["id"] == "wrappers":
            o = e["observed"]
            prior = data["evidence"][str(p["previousVerifiedRunId"])]["observed"]
            tech, z = t["technical"], o["candidateZip"]
            need(o["candidateOnly"] and o["cleanup"] and o["adapterConnectionPassed"] and
                 o["completeCentralPackageVerified"] is False and o["aggregateNoticeOriginalSupplied"] is False and
                 o["zipUploaded"] is False and o["formalInclusion"] is False and o["signature"] is False and
                 z["candidateOnly"] and z["partialCandidateZip"] and z["zipCrcPassed"] and
                 not tech["centralCandidatePackageMeasured"] and tech["centralZipMembers"] is None and
                 not tech["formalReady"], "wrappers partial candidate/formal distinction drift")
            for key in ("completeCentralPackageVerified", "persistentAggregateSupplied",
                        "aggregateNoticeOriginalSupplied", "formalRedistribution",
                        "additionalNamedNoticeCoverageEstablished", "zipUploaded", "formalIncluded", "signature"):
                need(z[key] is False, "wrappers partial ZIP scope promoted: " + key)
            need(tech["partialCandidateZipMeasured"] is True and
                 tech["partialCandidateZipMembers"] == z["zipMembers"] == z["exactZipPlacements"] and
                 tech["partialCandidateZipBytes"] == z["zipBytes"] > 0 and
                 tech["partialCandidateZipSha256"] == z["zipSha256"] and
                 tech["partialCandidateZipCrcPassed"] == z["zipCrcPassed"] and
                 tech["partialCandidateSameRunnerK4References"] == z["sameRunnerVerifiedLicenseRefs"] ==
                 z["sourceLicenseRefs"] + z["sameRunGeneratedNoticeRefs"] and
                 z["sourceLicenseRefs"] == prior["k4SourceLicenses"] == o["k4SourceLicenses"] and
                 o["installFiles"] == prior["installFiles"] == tech["centralInstall"] and
                 tech["completeCentralPackageVerified"] is False and
                 tech["additionalNamedNoticeCoverageEstablished"] is False,
                 "wrappers partial candidate ZIP placement or K4 projection drift")
            need(o["functional.count"] == o["functional.passed"] ==
                 prior["functional.passed"] == tech["functionalAssertionsPassed"] ==
                 len(o["functional.caseIds"]) == len(set(o["functional.caseIds"])) and
                 set(o["functional.caseIds"]) == set(prior["functional.caseIds"]) and
                 o["functional.loopbackOnly"] and not o["functional.usedExistingProbeServer"] and
                 o["functional.serverStopped"] and o["functional.txRolledBack"] and
                 not o["functional.tlsPositiveVerified"] and not o["functional.liveService"],
                 "wrappers follow-up functional scope drift")
            a = next(x for x in t["unprovided"] if x["id"] == "aggregate_notice_bytes")
            latest, old = a["latestCandidateObservation"], a["priorCentralCandidateObservation"]
            n = o["adapter"]["notices"]
            need(latest["runId"] == p["runId"] and old["runId"] == p["previousVerifiedRunId"] and
                 latest["observedSha256"] == z["noticeSha256"] == n["noticeSha256"] and
                 latest["noticeBytes"] == z["noticeBytes"] > 0 and
                 latest["licenseTexts"] == n["licenseTexts"] and
                 latest["nonDevDependencyClosure"] == o["adapter"]["dependencyGraph"]["nonDevClosureCount"] and
                 a["observedSha256"] == z["historicalFunctionalNoticeSha256"] and
                 old["observedSha256"] == z["priorCentralNoticeSha256"] and
                 latest["observedSha256"] not in (a["observedSha256"], old["observedSha256"]) and
                 latest["matchesHistoricalObservation"] == z["matchesHistoricalFunctionalNotice"] is False and
                 latest["matchesPriorCentralObservation"] == z["matchesPriorCentralNotice"] is False and
                 latest["persistentBytesSupplied"] is False and n["originalSupplied"] is False,
                 "wrappers distinct same-run aggregate observations drift")
            static = p["verifiedReadback"]["staticValidation"]
            need(tech["followupStaticValidation"] == static and static["conclusion"] == "success" and
                 static["caseIdsMatch"] is True and static["windowsSqlSha256"] == o["functional.sqlSha256"],
                 "wrappers follow-up static observation drift")

        if p["id"] == "vectorscale":
            o = e["observed"]
            prior = data["evidence"][str(p["previousVerifiedRunId"])]["observed"]
            tech = t["technical"]
            need(o["isolatedCentralAdapter"] is True and o["isolatedCentralSmoke"] is True and
                 tech["commonCredentialFreeBoundaryMeasured"] is True and
                 tech["directRunCommonCredentialFreeBoundaryMeasured"] is False and
                 o["cleanup"] and o["functional.serverStopped"] and o["functional.txRolledBack"] and
                 o["functional.loopbackOnly"] and o["functional.usedExistingProbeServer"] is False,
                 "vectorscale common boundary observation drift")
            need(p["previousFailedRunId"] == tech["followupPreviousFailedRunId"] and
                 any(x["id"] == p["id"] and x["runId"] == p["previousFailedRunId"] and
                     x["retryHead"] == p["head"] for x in failed),
                 "vectorscale common boundary retry history drift")
            for k in ("centralContract.installMembers", "centralContract.exactInstallPlacements",
                      "centralContract.zipMembers", "centralContract.exactZipPlacements",
                      "centralContract.sameRunnerVerifiedLicenseReferences", "centralContract.persistentUpstreamReferences",
                      "functional.passed", "functional.count", "functional.caseIds", "functional.sqlSha256",
                      "lock", "upgradeAliases", "windowsReloptionPatch"):
                need(o[k] == prior[k], "vectorscale prior fixed observation drift: " + k)
            need(o["lock"]["historicalMatch"] and o["lock"]["historicalBitflagsRestored"] and
                 o["centralContract.zipCrcPassed"] and o["centralContract.existingK4"] and
                 o["centralContract.centralResolverUsed"] and o["simdHost"]["avx2"] and o["simdHost"]["fma"] and
                 o["upgrade.actualOldBinaryUpgrade"] is False and not tech["formalReady"] and
                 tech["followupCentralZipBytes"] == o["centralContract.zipBytes"] and
                 tech["followupCentralZipSha256"] == o["centralContract.zipSha256"] and
                 tech["followupSeparateScratchZipBytes"] == o["zip.bytes"] and
                 tech["followupSeparateScratchZipSha256"] == o["zip.sha256"],
                 "vectorscale common boundary result projection drift")
            for k in ("centralContract.productionApplied", "centralContract.formalRedistribution",
                      "centralContract.distributedClosureApproved", "centralContract.persistentAggregateSupplied",
                      "centralContract.formalPackageReady", "centralContract.sourceTextExported",
                      "centralContract.zipUploaded", "zip.uploaded", "centralContract.prerequisiteBundled"):
                need(o[k] is False, "vectorscale common boundary formal/safety drift: " + k)
            a = next(x for x in t["unprovided"] if x["id"] == "aggregate_notice_bytes")
            n, prev = a["latestCandidateObservation"], a["priorCentralCandidateObservation"]
            need(n["runId"] == p["runId"] and prev["runId"] == p["previousVerifiedRunId"] and
                 n["observedSha256"] == o["notices.noticeSha256"] ==
                 o["centralContract.aggregateSameRunnerSha256"] == prev["observedSha256"] and
                 n["matchesPriorCentralObservation"] is True and
                 n["matchesHistoricalObservation"] == o["centralContract.historicalAggregateNoticeMatch"] is False and
                 n["observedSha256"] != a["observedSha256"] and n["persistentBytesSupplied"] is False,
                 "vectorscale common boundary aggregate observation drift")
            static = p["verifiedReadback"]["staticValidation"]
            need(static == tech["followupStaticValidation"] and static["conclusion"] == "success" and
                 static["commonCredentialFreeBoundaryMeasured"] and static["isolatedCentralAdapter"] and
                 static["isolatedCentralSmoke"] and static["windowsSqlSha256"] == o["functional.sqlSha256"],
                 "vectorscale common boundary static observation drift")

    for p in failed:
        need(p["observedRun"]["status"] == "completed" and p["observedRun"]["conclusion"] == "failure",
             "historical failed run status drift")
        need(str(p["runId"]) not in data["evidence"] and p["runId"] not in targets[p["id"]]["runs"],
             "failed run counted")
        unverified_receipt(p)

    for p in awaiting:
        t = identity(p)
        need(p["runId"] is None and p["observedRun"]["status"] == "dispatch_number_not_supplied",
             "undispatched Run identity invented")
        need(t["technical"]["pendingCentralRunId"] is None and t["technical"]["awaitingCentralRetryDispatch"],
             "retry dispatch state drift")
        need(t["technical"]["centralAdapterNativeMeasured"] is None, "retry result promoted")
        if "previousFailedRunId" in p:
            need(any(x["runId"] == p["previousFailedRunId"] and x["id"] == p["id"] and
                     x["retryHead"] == p["head"] for x in failed), "retry history not bound")
        unverified_receipt(p)
    return pending + followups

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
    validate_pending(data)
    section = data["pendingCentralAdapterRuns"]
    entries = section["entries"]
    followups = section.get("followupPendingEntries", [])
    mutations = []
    if entries:
        ident = entries[0]["id"]
        mutations.extend([
            lambda a: a["pendingCentralAdapterRuns"]["entries"][0]["receipt"].update(receiptVerified=True),
            lambda a: a["pendingCentralAdapterRuns"]["entries"][0].update(persistentAggregateSupplied=True),
            lambda a: next(t for t in a["targets"] if t["id"] == ident)["technical"].update(centralAdapterNativeMeasured=True),
        ])
    if followups:
        ident = followups[0]["id"]
        mutations.extend([
            lambda a: a["pendingCentralAdapterRuns"]["followupPendingEntries"][0]["receipt"].update(receiptVerified=True),
            lambda a: next(t for t in a["targets"] if t["id"] == ident)["technical"].update(pendingFollowupNativeMeasured=True),
            lambda a: a["pendingCentralAdapterRuns"]["followupPendingEntries"][0].update(previousVerifiedRunId=-1),
        ])
    wrappers_pending = next((r for r in entries if r["id"] == "wrappers"), None)
    if wrappers_pending:
        mutations.append(lambda a: next(r for r in a["pendingCentralAdapterRuns"]["entries"] if r["id"] == "wrappers")["inputs"].update(probe_feature="all"))
    awaiting = section.get("awaitingDispatch", [])
    if awaiting:
        mutations.append(lambda a: a["pendingCentralAdapterRuns"]["awaitingDispatch"][0]["inputs"].update(expected_commit="0"*40))
    verified = section.get("verifiedEntries", [])
    if verified:
        mutations.append(lambda a: a["pendingCentralAdapterRuns"]["verifiedEntries"][0]["receipt"].update(artifactSha256="0"*64))
    if section.get("failedRunHistory"):
        mutations.append(lambda a: a["pendingCentralAdapterRuns"]["failedRunHistory"][0]["observedRun"].update(conclusion="success"))
    verified_followups = section.get("followupVerifiedEntries", [])
    if verified_followups:
        first = verified_followups[0]
        key = str(first["runId"])
        mutations.extend([
            lambda a: a["pendingCentralAdapterRuns"]["followupVerifiedEntries"][0]["receipt"].update(artifactSha256="0"*64),
            lambda a: a["pendingCentralAdapterRuns"]["followupVerifiedEntries"][0].update(previousVerifiedRunId=-1),
            lambda a: a["evidence"][key]["observed"].update(isolatedCentralAdapter=False),
            lambda a: a["evidence"][key]["observed"].update(isolatedCentralSmoke=False),
            lambda a: a["evidence"][key]["observed"].update({"functional.usedExistingProbeServer":True}),
            lambda a: a["evidence"][key]["observed"].update({"centralContract.persistentAggregateSupplied":True}),
        ])
    wrappers_followup = next((r for r in verified_followups if r["id"] == "wrappers"), None)
    if wrappers_followup:
        wk = str(wrappers_followup["runId"])
        mutations.extend([
            lambda a: next(t for t in a["targets"] if t["id"] == "wrappers")["technical"].update(centralCandidatePackageMeasured=True),
            lambda a: next(t for t in a["targets"] if t["id"] == "wrappers")["technical"].update(partialCandidateZipMembers=9),
            lambda a: a["evidence"][wk]["observed"]["candidateZip"].update(persistentAggregateSupplied=True),
            lambda a: a["evidence"][wk]["observed"]["candidateZip"].update(matchesPriorCentralNotice=True),
        ])
    vectorscale_verified = next((r for r in verified if r["id"] == "vectorscale"), None)
    if vectorscale_verified:
        vk = str(vectorscale_verified["runId"])
        mutations.extend([
            lambda a: next(r for r in a["targets"] if r["id"] == "vectorscale")["technical"].update(directRunCommonCredentialFreeBoundaryMeasured=True),
            lambda a: next(r for r in a["targets"] if r["id"] == "vectorscale")["technical"].update(centralZipMembers=94),
            lambda a: a["evidence"][vk]["observed"].update({"centralContract.persistentAggregateSupplied":True}),
            lambda a: a["evidence"][vk]["observed"].update({"centralContract.historicalAggregateNoticeMatch":True}),
        ])
    vectorscale_followup = next((r for r in verified_followups if r["id"] == "vectorscale"), None)
    if vectorscale_followup:
        vk = str(vectorscale_followup["runId"])
        mutations.extend([
            lambda a: next(t for t in a["targets"] if t["id"] == "vectorscale")["technical"].update(commonCredentialFreeBoundaryMeasured=False),
            lambda a: a["evidence"][vk]["observed"].update(isolatedCentralAdapter=False),
            lambda a: a["evidence"][vk]["observed"].update(isolatedCentralSmoke=False),
            lambda a: a["evidence"][vk]["observed"].update({"centralContract.persistentAggregateSupplied":True}),
        ])
    for f in mutations:
        altered = copy.deepcopy(data)
        f(altered)
        try:
            validate_pending(altered)
        except ValueError:
            continue
        raise AssertionError("central candidate state alteration accepted")
    candidates = entries + followups + verified + verified_followups
    if not candidates:
        return len(mutations)
    p = candidates[0]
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
                      "verifiedCentralCandidateRuns": [r["runId"] for r in data["pendingCentralAdapterRuns"].get("verifiedEntries", []) +
                                                           data["pendingCentralAdapterRuns"].get("followupVerifiedEntries", [])],
                      "awaitingRetryDispatch": [r["id"] for r in data["pendingCentralAdapterRuns"].get("awaitingDispatch", [])],
                      "formalDecision": False,
                      "productionApplied": False, "newGate": False}))


if __name__ == "__main__":
    main()
