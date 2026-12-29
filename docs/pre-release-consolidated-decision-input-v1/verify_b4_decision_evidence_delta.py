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
    need(data["latestDotB4RunsObservedAtJst"] == "2026-12-29 12:33 JST", "current run observation timestamp drift")
    chk = data["latestEvidenceConsistencyCheck"]
    need(chk["internalProgress"] == {"before": "0/1", "after": "1/1"} and
         chk["finalAlignmentInternalProgress"] == {"before": "0/1", "after": "1/1"} and
         chk["companionPr1895Head"] == "0dac7ad302b380c0708f50b5a9fbec351980c79c" and
         chk["companionPr1895PgJsonschema52438320423Accepted"] is True and
         chk["companionPr1895Vectorscale52439587391Accepted"] is False, "latest evidence consistency check drift")
    js = latest["pg_jsonschema"]
    need(js["pr"] == 1896 and js["runId"] == 52438320423 and js["head"] == "3b0c7b3e585f637abfc561b9437bac19aa2fce50" and
         js["artifactId"] == 18111151832 and js["status"] == "completed" and js["conclusion"] == "success" and
         js["countedAsSuccess"] is True and js["formalPackageReady"] is False and
         js["persistentAggregateNoticeSupplied"] is False and js["counted_in_parent_numerator"] is False,
         "pg_jsonschema current success scope drift")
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
    need((v["runId"], v["pr"], v["head"], v["status"], v["conclusion"], v["artifactId"]) ==
         (52439587391, 1898, "4c9ec1ecc00baa52e461fb0871833e390fe07158", "completed", "success", 18109704988),
         "vectorscale latest run identity/success drift")
    need(v["receiptAccepted"] is True and v["companionPr1895Accepted"] is False and
         v["countedAsSuccess"] is True and v["counted_in_parent_numerator"] is False,
         "vectorscale candidate run must not increment parent numerator")
    vca = v["creditAssessment"]
    need(vca["probeSuccess"] is True and vca["functionalGuaranteeCandidateScope"] is True and
         vca["functionalPassed"] == "19/19" and vca["centralContractResolverBoundaryReady"] is True and
         vca["lockHistoricalMatch"] is True and vca["exactInstallPlacements"] == 72 and
         vca["exactZipPlacements"] == 95 and vca["formalPackageReady"] is False and
         vca["persistentAggregateNoticeSupplied"] is False and vca["historicalAggregateNoticeMatch"] is False and
         vca["distributedClosureApproved"] is False and vca["formalInclusionDecisionMade"] is False and
         vca["companionPr1895Reflected"] is False,
         "vectorscale credit assessment boundary drift")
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
         w["aggregateNoticeOriginalSupplied"] is False and w["receiptAccepted"] is False and
         w["countedAsSuccess"] is False and w["counted_in_parent_numerator"] is False,
         "wrappers incomplete central package cannot be counted as achieved")
    need(v["priorFailedRunId"] == 52433379047 and v["priorFailedArtifactId"] == 18110595492,
         "vectorscale prior failed run pointer drift")
    need(data["evidence"]["52429655004"]["pr"] == 1896, "pg_jsonschema evidence PR binding drift")

    rows = {row["id"]: row for row in data["targets"]}
    need(set(rows) == B4_NAMES and len(rows) == 5, "target set drift")
    for fail_name in ("wrappers", "vectorscale"):
        need(rows[fail_name]["status"]["centralContractRuntimeMeasuredAccepted"] is False, f"{fail_name} overstated")
        need(rows[fail_name]["status"]["latestCentralProbeFailureCause"] == "unconfirmed", f"{fail_name} cause drift")

    evidence = data["evidence"]
    expected_runs = {"52412980044", "52422276696", "52409062714", "52429655004", "52412324972", "52418443528"}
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
        self.assertEqual(readback(self.data), 6)

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["latestDotB4Runs"]["wrappers"].update(countedAsSuccess=True),
            lambda a: a["priorObservedDotB4Runs"]["vectorscale"].update(failureCauseStatus="fixed"),
            lambda a: a["summaryCounts"].update(centralContractRuntimeMeasuredAccepted="4/4"),
            lambda a: a["limitations"].update(formalDecisionsMade=True),
            lambda a: a["existingFormalNumeratorsUnchanged"].update(groupB4="2/5"),
            lambda a: a["latestDotB4Runs"]["vectorscale"].update(counted_in_parent_numerator=True),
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
