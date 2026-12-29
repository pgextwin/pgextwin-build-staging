#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for B4 decision evidence delta."""
import copy
import json
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "b4-decision-evidence-delta.json"
MD_PATH = HERE / "B4-DECISION-EVIDENCE-DELTA.md"

B4_NAMES = {"pg_graphql", "pg_jsonschema", "vectorscale", "wrappers", "zombodb"}
FORBIDDEN_TOKENS = [
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working" + "_dir/",
    "T" + "BD",
    "[In" + "sert",
    "\ufffd",
]


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def readback(data):
    need(data["candidateOnly"] is True, "must be candidateOnly")
    need(data["baseDecisionInput"]["outsideDeltaUnchanged"] is True, "outside delta changed")
    need(set(data["baseDecisionInput"]["appliesOnlyTo"]) == B4_NAMES, "B4 scope drift")

    prog = data["progress"]
    need(prog["b4EvidenceDeltaBefore"] == "0/1", "delta before drift")
    need(prog["b4EvidenceDeltaAfter"] == "1/1", "delta after drift")
    need(prog["parentGroupBNumeratorUnchanged"] == "14/26", "group B numerator drift")
    need(prog["parentGroupB4NumeratorUnchanged"] == "0/5", "group B4 numerator drift")
    need(prog["zombodbDeferralDecisionUnchanged"] == "0/1", "zombodb numerator drift")

    sc = data["summaryCounts"]
    need(sc["functionalGuaranteeProbeAccepted"] == "4/4", "functional probe count drift")
    need(sc["centralContractStaticDraftReady"] == "4/4", "central static ready count drift")
    need(sc["centralContractRuntimeMeasuredAccepted"] == "2/4", "central runtime count drift")
    need(sc["centralContractRuntimeMeasuredMembers"] == ["pg_graphql", "pg_jsonschema"], "runtime pass members drift")
    need(sc["centralContractRuntimeFailedUnconfirmedMembers"] == ["wrappers", "vectorscale"], "runtime fail members drift")
    need(sc["zombodbDeferralDecision"] == "0/1", "zombodb count drift")
    need(sc["formalInclusionDecision"] == "0/5", "formal decision count drift")

    prior = data["priorObservedDotB4Runs"]
    need(prior["pg_jsonschema"]["runId"] == 52429655004, "pg_jsonschema run drift")
    need(prior["pg_jsonschema"]["conclusion"] == "success" and prior["pg_jsonschema"]["countedAsSuccess"] is True, "pg_jsonschema status drift")
    for fail_name, fail_run in (("wrappers", 52429660963), ("vectorscale", 52429666400)):
        item = prior[fail_name]
        need(item["runId"] == fail_run, f"{fail_name} run drift")
        need(item["conclusion"] == "failure", f"{fail_name} conclusion drift")
        need(item["failureCauseStatus"] == "unconfirmed", f"{fail_name} failure cause must be unconfirmed")
        need(item["countedAsSuccess"] is False, f"{fail_name} must not be counted as success")


    latest = data["latestDotB4Runs"]
    need(set(latest) == {"pg_jsonschema", "wrappers", "vectorscale", "pg_graphql"}, "current B4 run roster drift")
    need(data["latestDotB4RunsObservedAtJst"] == "2026-12-29 12:37 JST", "current run observation timestamp drift")
    chk = data["latestEvidenceConsistencyCheck"]
    need(chk["internalProgress"] == {"before": "0/1", "after": "1/1"} and
         chk["finalAlignmentInternalProgress"] == {"before": "0/1", "after": "1/1"} and
         chk["companionPr1895Head"] == "21ae4e0576073b174900e5a8982be7d93603e0de" and
         chk["companionPr1895InputBlob"] == "136f4737e4d070244274fbcb59b2468f7a0deab8" and
         chk["companionPr1895PgJsonschema52438320423Accepted"] is True and
         chk["companionPr1895AcceptedEvidenceCount"] == 19 and
         chk["companionPr1895PriorAcceptedEvidenceCount"] == 18 and chk["companionPr1895Vectorscale52439587391Accepted"] is True, "latest evidence consistency check drift")
    scope = chk["currentCandidateScope"]
    need(scope["candidateConnectionsPrepared"] == sc["centralContractStaticDraftReady"] == "4/4" and
         scope["fullyMeasuredCentralPackageCandidateMembers"] == ["pg_graphql", "pg_jsonschema", "vectorscale"] and
         scope["diagnosticOnlyNativeAccepted"] == ["wrappers"] and scope["centralRetryInProgress"] == [] and
         scope["persistentAggregateNoticeInputsMissing"] == 4 and scope["formalPackageReady"] is False,
         "candidate, package, diagnostic and formal scopes conflated")
    js = latest["pg_jsonschema"]
    need(js["pr"] == 1896 and js["runId"] == 52438320423 and js["head"] == "3b0c7b3e585f637abfc561b9437bac19aa2fce50" and
         js["artifactId"] == 18111151832 and js["status"] == "completed" and js["conclusion"] == "success" and
         js["countedAsSuccess"] is True and js["formalPackageReady"] is False and
         js["persistentAggregateNoticeSupplied"] is False and js["counted_in_parent_numerator"] is False,
         "pg_jsonschema current success scope drift")
    obs = data["evidence"]["52438320423"]["observed"]
    ar = js["companionAcceptedArtifact"]
    ev = data["evidence"]["52438320423"]
    need(ar == {"id":ev["artifactId"],"bytes":ev["artifactBytes"],"sha256":ev["artifactSha256"],"inner":ev["inner"]}, "companion receipt binding drift")
    need(obs["isolatedCentralAdapter"] and obs["isolatedCentralSmoke"] and obs["functional.usedExistingProbeServer"] is False and
         obs["functional.passed"] == obs["functional.count"] == 30 and len(set(obs["functional.caseIds"])) == 30 and
         obs["functional.serverStopped"] and obs["functional.txRolledBack"] and
         js["creditAssessment"]["isolatedCentralEntryMeasured"] == "2/2" and js["creditAssessment"]["functionalPassed"] == "30/30" and
         obs["centralContract.formalPackageReady"] is False and obs["centralContract.persistentAggregateSupplied"] is False,
         "isolated entry/functional receipt projection drift")
    g = latest["pg_graphql"]
    need((g["runId"], g["pr"], g["head"], g["status"], g["conclusion"], g["artifactId"]) ==
         (52436396402, 1888, "ee4a424872d8625ebfd20a40782be5dc676cad16", "completed", "success", 18110121322),
         "pg_graphql latest run identity/success drift")
    ca = g["creditAssessment"]
    need(ca["probeSuccess"] is True and ca["functionalGuaranteeCandidateScope"] is True and
         ca["centralContractAdapterBoundaryReady"] is True and ca["formalPackageReady"] is False and
         ca["persistentAggregateNoticeSupplied"] is False and ca["formalInclusionDecisionMade"] is False,
         "pg_graphql credit assessment boundary drift")
    v = latest["vectorscale"]
    need((v["runId"],v["pr"],v["head"],v["status"],v["conclusion"],v["artifactId"]) ==
         (52439587391,1898,"4c9ec1ecc00baa52e461fb0871833e390fe07158","completed","success",18109704988) and
         v["receiptAccepted"] and v["countedAsSuccess"] and v["counted_in_parent_numerator"] is False and
         v["formalPackageReady"] is False and v["persistentAggregateNoticeSupplied"] is False,
         "vectorscale current technical receipt/formal scope drift")
    need(v["companionPr1895Accepted"] is True and v["creditAssessment"]["companionPr1895Reflected"] is True and
         v["priorFailedRunId"] == 52433379047 and v["priorFailedArtifactId"] == 18110595492, "vectorscale companion/history binding drift")
    prior_v = v["priorFailedCentralRun"]
    need((prior_v["runId"],prior_v["pr"],prior_v["head"],prior_v["status"],prior_v["conclusion"],prior_v["artifactId"]) ==
         (52433379047,1898,"a8af302aef0c4e24c78f1a5112a0d0d2583b0311","completed","failure",18110595492) and
         prior_v["receiptAccepted"] is False and prior_v["countedAsSuccess"] is False and
         prior_v["counted_in_parent_numerator"] is False, "vectorscale prior failed run drift")
    tr = v["failureTriage"]
    need(tr["internalProgress"] == {"before": "0/1", "after": "1/1"}, "vectorscale triage progress drift")
    need(tr["counted_in_parent_numerator"] is False, "vectorscale triage must keep counted_in_parent_numerator=False")
    pe = tr["primaryEvidence"]
    need(pe["failedScriptLine"] == "candidate/vectorscale-central-win32/adapter.ps1:85", "vectorscale failed line drift")
    need(pe["expectedLockPackages"] == 306 and pe["expectedGeneratedLockBytes"] == 72935 and
         pe["expectedGeneratedLockSha256"] == "d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e" and
         pe["packageCountCheckLine84Passed"] is True and pe["buildStageReached"] is False,
         "vectorscale triage primaryEvidence drift")
    w = latest["wrappers"]
    need((w["runId"], w["pr"], w["head"], w["artifactId"]) ==
         (52436587459, 1897, "0b2930e007e4d82bd720716aad4f597cdbcde524", 18110825533),
         "wrappers latest run identity drift")
    need(w["completeCentralPackageVerified"] is False and w["centralRuntimeReady"] is False and
         w["aggregateNoticeOriginalSupplied"] is False and w["receiptAccepted"] is True and
         w["candidateDiagnosticReceiptAccepted"] is True and w["fullCentralPackageAccepted"] is False and
         w["countedAsSuccess"] is False and w["counted_in_parent_numerator"] is False,
         "wrappers incomplete central package cannot be counted as achieved")
    wc = w["latestCandidateZipVerification"]
    need(wc["head"] == "277054c391c7b43d349dd630ceb0df82c449f4a5" and wc["inputs"]["expected_commit"] == wc["head"] and
         wc["inputs"]["probe_feature"] == "auth0_fdw" and wc["staticCandidateReady"] is True and
         wc["dispatchRunObserved"] is None and wc["windowsNativeZipMeasured"] is False and wc["partialCandidateZipOnly"] is True and
         wc["fullCentralPackageVerified"] is False and wc["formalPackageReady"] is False, "wrappers candidate ZIP readiness overstated")
    v_inf = prior_v["latestInFlightRun"]
    need(prior_v["latestPr1898Head"] == v["head"] and v_inf["runId"] == v["runId"] and v_inf["status"] == "in_progress" and
         v_inf["conclusion"] is None and v_inf["countedAsSuccess"] is False and v_inf["counted_in_parent_numerator"] is False,
         "vectorscale historical in-flight observation drift")
    native = v["candidateNative"]
    need(native["historicalLockEntries"] == 306 and native["historicalLockBytes"] == 72935 and
         native["historicalLockSha256"] == pe["expectedGeneratedLockSha256"] and
         native["installMembers"] == native["exactInstallPlacements"] == 72 and
         native["centralZipMembers"] == native["exactZipPlacements"] == 95 and native["centralZipCrcPassed"] and
         native["k4RootReferences"] == 2 and native["sameRunnerLicenseReferences"] == 22 and
         native["functionalAssertions"] == 19 and native["serverStopped"] and native["txRolledBack"] and native["cleanup"] and
         native["historicalAggregateNoticeMatch"] is False and native["candidateAggregateSha256"] != native["historicalAggregateSha256"] and
         native["persistentAggregateNoticeSupplied"] is False and native["formalPackageReady"] is False,
         "vectorscale exact current native/NOTICE distinction drift")
    ve = data["evidence"]["52439587391"]
    vo = ve["observed"]
    need(v["artifactReadback"]["artifactSha256"] == ve["artifactSha256"] and
         v["artifactReadback"]["inner"] == ve["inner"] and
         v["staticValidation"]["commonCredentialFreeBoundaryMeasured"] is False and
         v["creditAssessment"]["directAdapterNativeReady"] and v["creditAssessment"]["directSmokeNativeReady"] and
         v["creditAssessment"]["commonCredentialFreeBoundaryMeasured"] is False and
         vo["centralContract.exactInstallPlacements"] == native["exactInstallPlacements"] and
         vo["centralContract.exactZipPlacements"] == native["exactZipPlacements"] and
         vo["centralContract.aggregateSameRunnerSha256"] == native["candidateAggregateSha256"] and
         vo["centralContract.historicalAggregateNoticeMatch"] is False and
         vo["centralContract.persistentAggregateSupplied"] is False, "vectorscale verified companion/readback scope drift")
    need(data["evidence"]["52429655004"]["pr"] == 1896, "pg_jsonschema evidence PR binding drift")

    rows = {row["id"]: row for row in data["targets"]}
    need(set(rows) == B4_NAMES and len(rows) == 5, "target set drift")
    for fail_name in ("wrappers", "vectorscale"):
        need(rows[fail_name]["status"]["centralContractRuntimeMeasuredAccepted"] is False, f"{fail_name} overstated")
        need(rows[fail_name]["status"]["latestCentralProbeFailureCause"] == "unconfirmed", f"{fail_name} cause drift")

    evidence = data["evidence"]
    expected_runs = {"52412980044", "52422276696", "52409062714", "52429655004", "52412324972", "52418443528", "52438320423", "52439587391"}
    need(set(evidence) == expected_runs, "evidence keys drift")
    for rid, b in evidence.items():
        need(b["conclusion"] == "success", f"run {rid} not success")
        need(re.fullmatch("[a-f0-9]{40}", b["head"]), f"run {rid} head format")
        for h in (b["artifactSha256"], b["inner"]["sha256"]):
            need(re.fullmatch("[a-f0-9]{64}", h), f"run {rid} sha256 format")
        need(re.fullmatch("[a-f0-9]{8}", b["inner"]["crc32"]), f"run {rid} crc32 format")
        need(b["artifactBytes"] > 0 and b["inner"]["bytes"] > 0, f"run {rid} byte count")
        obs = b["observed"]
        need(obs["candidateOnly"] is True, f"run {rid} noncandidate")
        for false_key in ("signature", "formalInclusion", "zip.uploaded"):
            if false_key in obs:
                need(obs[false_key] is False, f"run {rid} {false_key} drift")

    need(all(row["technical"]["productionApplied"] is False for row in rows.values()), "production applied")
    lim = data["limitations"]
    need(lim["formalDecisionsMade"] is False, "decision invented")
    need(lim["noNewDenominatorsOrGates"] is True, "new gate added")
    need(lim["noDispatchExecuted"] is True, "dispatch executed")

    unchanged = {
        "groupBCandidates": "14/26",
        "groupB4": "0/5",
        "groupC1": "0/3",
        "pgStatsinfo": "0/1",
        "upstreamApproved": "24/79",
        "upstreamSent": "24/79",
        "newDenominatorsOrGatesAdded": False,
    }
    need(data["existingFormalNumeratorsUnchanged"] == unchanged, "formal numerators changed")
    return len(evidence)


class TestB4DecisionEvidenceDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")

    def test_readback_passes(self):
        self.assertEqual(readback(self.data), 8)

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["latestDotB4Runs"]["wrappers"].update(countedAsSuccess=True),
            lambda a: a["priorObservedDotB4Runs"]["vectorscale"].update(failureCauseStatus="fixed"),
            lambda a: a["summaryCounts"].update(centralContractRuntimeMeasuredAccepted="4/4"),
            lambda a: a["limitations"].update(formalDecisionsMade=True),
            lambda a: a["existingFormalNumeratorsUnchanged"].update(groupB4="2/5"),
            lambda a: a["latestDotB4Runs"]["vectorscale"].update(counted_in_parent_numerator=True),
            lambda a: a["latestDotB4Runs"]["vectorscale"]["candidateNative"].update(historicalAggregateNoticeMatch=True),
            lambda a: a["evidence"]["52438320423"]["observed"].update(isolatedCentralSmoke=False),
            lambda a: a["latestEvidenceConsistencyCheck"].update(companionPr1895AcceptedEvidenceCount=18),
            lambda a: a["latestEvidenceConsistencyCheck"]["currentCandidateScope"].update(formalPackageReady=True),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered)

    def test_markdown_contains_key_evidence_ids(self):
        for marker in (
            "52429655004",
            "18106247960",
            "52429660963",
            "52429666400",
            "原因未確定",
            "成功扱いしない",
            "B4 evidence delta `0/1 → 1/1`",
            "zombodb",
        ):
            self.assertIn(marker, self.md_text)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
