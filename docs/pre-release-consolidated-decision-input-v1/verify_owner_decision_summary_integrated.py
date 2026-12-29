#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for final integrated OWNER-DECISION-SUMMARY."""
import copy
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "owner-decision-summary-integrated.json"
MD_PATH = HERE / "OWNER-DECISION-SUMMARY.md"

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


def readback(data, md_text):
    need(data["candidateOnly"] is True, "must be candidateOnly")
    need(data["progress"]["integratedSummaryUpdateBefore"] == "0/1", "before drift")
    need(data["progress"]["integratedSummaryUpdateAfter"] == "1/1", "after drift")
    need(data["progress"]["consolidatedDecisionInputReadyBefore"] == "0/1", "ready before drift")
    need(data["progress"]["consolidatedDecisionInputReadyAfter"] == "1/1", "ready after drift")

    for key in ("pgStatsinfo", "c1", "b3", "b4"):
        need(key in data["sourceDeltas"], f"missing sourceDelta {key}")

    parent = data["parentNumeratorsUnchanged"]
    expected_parent = {
        "pgStatsinfo": "0/1",
        "groupC1": "0/3",
        "groupB": "14/26",
        "groupB4": "0/5",
        "groupA": "0/3",
        "odbcFdw": "0/1",
        "upstreamApproved": "24/79",
        "upstreamSent": "24/79",
        "newDenominatorsOrGatesAdded": False,
    }
    need(parent == expected_parent, "parent numerators changed")

    sec = data["reconciledSections"]
    b3 = sec["b3"]
    need(b3["targetMembers"] == ["pg_parquet", "parquet_fdw", "parquet_s3_fdw"], "B3 members drift")
    need(b3["pgGraphqlExcludedAsB4"] is True, "pg_graphql must be excluded from B3")
    need(b3["probeSuccess"] == "1/3", "B3 probe drift")
    need(b3["functionalGuaranteeMeasured"] == "1/3", "B3 functional drift")
    need(b3["centralContractReady"] == "2/3", "B3 central ready drift")
    need(b3["pgMooncakeDeferralDecision"] == "0/1", "pg_mooncake drift")

    st = sec["pgStatsinfo"]
    need(st["summaryTwoSnapshotPassed"] is True, "pg_statsinfo summary drift")
    need(st["pg18PrimaryRunId"] == 52392486265, "pg18 primary run drift")
    need(st["pg19ExperimentalRunId"] == 52352963762, "pg19 exp run drift")
    need(st["pg19ExperimentalSeparated"] is True, "pg19 not separated")
    stats_delta = json.loads((HERE / "pg-statsinfo-decision-evidence-delta.json").read_text(encoding="utf-8"))
    need(st["catalogCliMeasured"] == stats_delta["statusReconciliation"]["dimensions"]["catalogCliMeasured"]["numerator"] == "1/1" and
         st["catalogCliFixtureOnly"] is True and st["catalogCliRunId"] == 52399060195 and st["catalogCliInstallChecks"] == 369 and
         st["catalogCliAdditionalMonitoringChecks"] == 67 and st["remainingTechnicalMeasurementOnly"] is None and
         st["currentMainAndRedispatch"] == stats_delta["statusReconciliation"]["currentMainAndRedispatch"] and
         st["currentMainAndRedispatch"]["additionalImplementation"] == {"build":0,"catalog":0} and
         st["currentMainAndRedispatch"]["redispatchRequired"] is False and
         st["currentMainAndRedispatch"]["pg17CandidateImplemented"] is False, "catalog/cli native fixture/current main drift")

    c1 = sec["c1"]
    need(c1["probeSuccess"] == "3/3", "C1 probe drift")
    need(c1["functionalGuaranteeMeasured"] == "3/3", "C1 functional drift")
    need(c1["centralContractReady"] == "3/3", "C1 central ready drift")
    need(c1["formalInclusionDecision"] == "0/3", "C1 decision drift")
    cav = c1["pgTokenizerCaveatsExplicit"]
    need(cav["centralCandidatePackageMeasured"] is None, "pg_tokenizer central package overstated")
    need(cav["fullTransitiveNoticeClosure"] is False, "pg_tokenizer closure overstated")
    need(cav["pg19IncompatiblePgrx0161"] is True, "pg_tokenizer PG19 constraint missing")
    need(c1["zeroTechnicalIncompleteClaimRemoved"] is True, "zero technical incomplete not removed")

    b4 = sec["b4"]
    need(b4["finalized"] is False, "B4 must not be finalized")
    need(b4["centralContractRuntimeMeasuredAccepted"] == "2/4", "B4 central runtime count drift")
    obs = b4["observedSnapshotOnly"]
    need(obs["pg_jsonschema"]["runId"] == 52429655004 and obs["pg_jsonschema"]["countedAsSuccess"] is True, "pg_jsonschema drift")
    for fail_name, fail_run in (("wrappers", 52429660963), ("vectorscale", 52429666400)):
        need(obs[fail_name]["runId"] == fail_run, f"{fail_name} run drift")
        need(obs[fail_name]["status"] == "failure", f"{fail_name} status drift")
        need(obs[fail_name]["failureCauseStatus"] == "unconfirmed", f"{fail_name} failure cause drift")
        need(obs[fail_name]["countedAsSuccess"] is False, f"{fail_name} must not be counted as success")

    # Historical accepted evidence remains valid; the current run pointers supersede its status.
    delta = json.loads((HERE / "b4-decision-evidence-delta.json").read_text(encoding="utf-8"))
    need(b4["latestDotB4Runs"] == delta["latestDotB4Runs"], "integrated current B4 readback drift")
    need(b4["latestDotB4RunsObservedAtJst"] == delta["latestDotB4RunsObservedAtJst"], "integrated current B4 timestamp drift")
    need(b4["status"] == "central-candidate-connections-prepared-4of4-runtime-package-3of4-wrappers-diagnostic-only" and
         b4["currentCandidateScope"] == delta["latestEvidenceConsistencyCheck"]["currentCandidateScope"] and
         b4["currentCandidateScope"]["candidateConnectionsPrepared"] == "4/4" and
         b4["currentCandidateScope"]["persistentAggregateNoticeInputsMissing"] == 4 and
         b4["currentCandidateScope"]["formalPackageReady"] is False, "current B4 candidate/formal distinction drift")
    now = b4["latestDotB4Runs"]
    need(now["pg_graphql"]["runId"] == 52436396402 and now["pg_graphql"]["conclusion"] == "success" and now["pg_graphql"]["creditAssessment"]["formalPackageReady"] is False, "pg_graphql latest success/scope drift")
    nv = now["vectorscale"]
    need(nv["runId"] == 52439587391 and nv["status"] == "completed" and nv["conclusion"] == "success" and
         nv["receiptAccepted"] is True and nv["countedAsSuccess"] is True and nv["counted_in_parent_numerator"] is False and
         nv["priorFailedCentralRun"]["runId"] == 52433379047 and nv["priorFailedCentralRun"]["countedAsSuccess"] is False and
         nv["formalPackageReady"] is False and nv["persistentAggregateNoticeSupplied"] is False and
         nv["candidateNative"]["historicalAggregateNoticeMatch"] is False, "vectorscale current/prior receipt distinction drift")
    need(data["progress"]["vectorscaleFailureTriageInputBefore"] == "0/1" and data["progress"]["vectorscaleFailureTriageInputAfter"] == "1/1", "vectorscale triage progress drift")
    need(data["progress"]["latestEvidenceConsistencyCheckBefore"] == "0/1" and data["progress"]["latestEvidenceConsistencyCheckAfter"] == "1/1", "latest evidence consistency check progress drift")
    need(data["progress"]["finalEvidenceAlignmentBefore"] == "0/1" and data["progress"]["finalEvidenceAlignmentAfter"] == "1/1", "final evidence alignment progress drift")
    companion = delta["latestEvidenceConsistencyCheck"]
    need(data["sourceDeltas"]["companionPr1895LatestObservedHead"] == companion["companionPr1895Head"] == "21ae4e0576073b174900e5a8982be7d93603e0de" and
         data["sourceDeltas"]["companionPr1895LatestObservedBlob"] == companion["companionPr1895InputBlob"] and
         data["sourceDeltas"]["companionPr1895PgJsonschema52438320423Reflected"] is True and
         companion["companionPr1895PgJsonschema52438320423Accepted"] is True and
         data["sourceDeltas"]["companionPr1895AcceptedEvidenceCount"] == companion["companionPr1895AcceptedEvidenceCount"] == 19 and
         data["sourceDeltas"]["companionPr1895Vectorscale52439587391Reflected"] is True and
         companion["companionPr1895Vectorscale52439587391Accepted"] is True,
         "PR #1895 accepted current evidence drift")
    need(now["pg_jsonschema"]["runId"] == 52438320423 and now["pg_jsonschema"]["counted_in_parent_numerator"] is False and
         now["pg_jsonschema"]["creditAssessment"]["isolatedCentralEntryMeasured"] == "2/2" and
         now["pg_jsonschema"]["creditAssessment"]["functionalPassed"] == "30/30", "pg_jsonschema 52438320423 drift")
    need(now["wrappers"]["counted_in_parent_numerator"] is False, "wrappers counted_in_parent_numerator drift")
    need(nv["priorFailedCentralRun"]["latestInFlightRun"]["runId"] == 52439587391 and nv["priorFailedCentralRun"]["latestInFlightRun"]["countedAsSuccess"] is False, "vectorscale historical in-flight drift")
    need(now["wrappers"]["runId"] == 52436587459 and now["wrappers"]["completeCentralPackageVerified"] is False and now["wrappers"]["centralRuntimeReady"] is False and now["wrappers"]["countedAsSuccess"] is False, "wrappers unachieved run overstated")
    need(now["pg_jsonschema"]["formalPackageReady"] is False and now["pg_jsonschema"]["persistentAggregateNoticeSupplied"] is False, "pg_jsonschema formal ready overstated")

    need(sec["deferredFive"]["newPrepAdded"] is False, "deferredFive prep added")
    need(sec["groupA"]["newPrepAdded"] is False and sec["groupA"]["numerator"] == "0/3", "groupA drift")
    need(sec["odbcFdw"]["newPrepAdded"] is False and sec["odbcFdw"]["numerator"] == "0/1", "odbcFdw drift")

    lim = data["limitations"]
    need(lim["formalDecisionsMade"] is False, "decision invented")
    need(lim["noNewDenominatorsOrGates"] is True, "new gate added")
    need(lim["noDuplicateDotLaneWork"] is True, "duplicate dot work")
    need(lim["noDispatchExecuted"] is True, "dispatch executed")

    # Markdown guardrails
    need("技術未完は 0 件" not in md_text and "技術未完 0 件" not in md_text, "forbidden C1 overstatement in MD")
    need("Run 0 件" not in md_text, "stale pg_statsinfo Run 0 claim still in MD")
    need("52429666400` `queued" not in md_text, "stale vectorscale queued claim still in MD")
    need("一括判断入力整理 `0/1 → 1/1`" in md_text, "missing progress line in MD")
    need("最終サマリー統合 `0/1 → 1/1`" in md_text, "missing final integration progress line in MD")

    # Verify newly integrated Step 6, B4 unachieved, Step 5 outreach, and presentation order
    need(data["progress"]["finalSummaryIntegrationBefore"] == "0/1" and data["progress"]["finalSummaryIntegrationAfter"] == "1/1", "final summary integration progress drift")
    expected_order = [
        "pg_statsinfo",
        "group_c1",
        "group_b",
        "group_a",
        "odbc_fdw",
        "non_included_classification",
        "in_progress_list",
        "upstream_outreach_approval",
        "upstream_outreach_send",
    ]
    need(data["presentationOrder"] == expected_order, "presentationOrder drift")

    unach = b4["unachievedDecisionInput"]
    need(unach["targets"] == ["wrappers", "vectorscale"] and unach["countedAsAchieved"] == 0 and
         unach["currentUnachievedFullCentralCandidateTargets"] == ["wrappers"], "B4 historical/current unachieved targets overstated")
    in_flight = {r["extension"]: r for r in unach["dotInFlightReferenceOnly"]}
    for ext, rid in (("pg_graphql", 52436396402), ("wrappers", 52436587459), ("vectorscale", 52433379047)):
        need(in_flight[ext]["runId"] == rid and in_flight[ext]["status"] == "in_progress" and in_flight[ext]["countedAsSuccess"] is False, f"{ext} in-flight reference drift")

    s6 = sec["step6ImmediateApply"]
    need(s6["mergeConflicts"] == 0 and s6["applyOrder"] == ["#32", "#33"], "step6 merge order/conflict drift")
    need(s6["nonIncludedClassificationNumerator"] == "0/1" and s6["inProgressListNumerator"] == "0/1", "step6 parent numerator drift")
    need(s6["pgagentApplyTimeCheckRetained"] is True and s6["appliedAfterFormalDecision"] is True, "step6 pgagent/timing guard drift")

    s5 = sec["step5UpstreamOutreachReintegration"]
    s5_src = json.loads((HERE / "step5-upstream-outreach-reintegration-input.json").read_text(encoding="utf-8"))
    need(s5["approvedNumerator"] == "24/79" and s5["sentNumerator"] == "24/79" and s5["noSendExecuted"] is True, "step5 parent numerator/send guard drift")
    need(s5["remainingTotal"] == s5_src["counts"]["remainingTotal"] == 55, "step5 remaining total drift")
    need(s5["remainingBreakdown"] == {"defer": "0/1", "watch": "0/6", "hold": "0/48"}, "step5 breakdown drift")
    need(s5["ready24ExcludedFromResend"] is True and s5["upstreamReplySeparateChannel"] is True and s5["existingFinalDrafts79ReferenceOnly"] is True, "step5 boundary drift")

    for tok in ("STEP6-IMMEDIATE-APPLY-FINAL-VERIFICATION.md", "B4-UNACHIEVED-CENTRAL-DECISION-INPUT.md", "STEP5-UPSTREAM-OUTREACH-REINTEGRATION-INPUT.md", "pgagent", "defer 0/1", "watch 0/6", "hold 0/48", "52436396402", "52436587459", "52433379047"):
        need(tok in md_text, f"MD missing integrated token {tok}")
    return True


class TestOwnerDecisionSummaryIntegrated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")

    def test_readback_passes(self):
        self.assertTrue(readback(self.data, self.md_text))

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a, m: (a["reconciledSections"]["b3"].update(functionalGuaranteeMeasured="2/3"), m),
            lambda a, m: (a["reconciledSections"]["b4"]["observedSnapshotOnly"]["wrappers"].update(countedAsSuccess=True), m),
            lambda a, m: (a["reconciledSections"]["b4"]["observedSnapshotOnly"]["vectorscale"].update(countedAsSuccess=True), m),
            lambda a, m: (a["reconciledSections"]["pgStatsinfo"].update(catalogCliFixtureOnly=False), m),
            lambda a, m: (a["sourceDeltas"].update(companionPr1895AcceptedEvidenceCount=18), m),
            lambda a, m: (a["reconciledSections"]["b4"]["currentCandidateScope"].update(formalPackageReady=True), m),
            lambda a, m: (a["limitations"].update(formalDecisionsMade=True), m),
            lambda a, m: (a, m + "\n技術未完は 0 件"),
            lambda a, m: (a["reconciledSections"]["b4"]["unachievedDecisionInput"].update(countedAsAchieved=1), m),
            lambda a, m: (a["reconciledSections"]["step5UpstreamOutreachReintegration"].update(noSendExecuted=False), m),
            lambda a, m: (a["reconciledSections"]["step6ImmediateApply"].update(nonIncludedClassificationNumerator="1/1"), m),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            _, altered_md = mutate(altered, self.md_text)
            with self.assertRaises(ValueError):
                readback(altered, altered_md)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
