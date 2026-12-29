#!/usr/bin/env python3
"""Offline consistency/readback and unittest suite for pg_statsinfo decision evidence delta."""
import copy
import json
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
JSON_PATH = HERE / "pg-statsinfo-decision-evidence-delta.json"
MD_PATH = HERE / "PG-STATSINFO-DECISION-EVIDENCE-DELTA.md"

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
    need(data["baseDecisionInput"]["appliesOnlyTo"] == ["pg_statsinfo"], "scope drift")

    prog = data["progress"]
    need(prog["pgStatsinfoEvidenceDeltaBefore"] == "0/1", "delta before drift")
    need(prog["pgStatsinfoEvidenceDeltaAfter"] == "1/1", "delta after drift")
    need(prog["parentPortingNumeratorUnchanged"] == "0/1", "parent numerator drift")
    need(prog["catalogCliMeasuredUnchangedHistorical"] == "0/1" and prog["catalogCliMeasuredCurrent"] == "1/1", "catalog/cli fixture history/current drift")
    need(prog["formalDecisionUnchanged"] == "0/1", "formal decision numerator drift")

    dims = data["statusReconciliation"]["dimensions"]
    need(dims["probeSuccess"]["measured"] is True, "probeSuccess drift")
    need(dims["functionalGuaranteeMeasured"]["measured"] is True, "functional drift")
    need(dims["functionalGuaranteeMeasured"]["summaryTwoSnapshotPassed"] is True, "summary drift")
    need(dims["functionalGuaranteeMeasured"]["redispatchRequired"] is False, "redispatch drift")
    need(dims["centralContractReady"]["ready"] is True, "centralContractReady drift")
    need(dims["centralContractReady"]["runtimeBacked"] is True, "runtimeBacked drift")
    cli = dims["catalogCliMeasured"]
    need(cli["measured"] is True and cli["numerator"] == "1/1" and cli["fixtureOnly"] is True and
         cli["realPgApply"] is False and cli["realSignature"] is False and cli["formalBindingCount"] == 0 and
         cli["previousObservation"]["numerator"] == "0/1", "catalog CLI fixture/current versus formal drift")
    current = data["statusReconciliation"]["currentMainAndRedispatch"]
    need(current["buildPr"] == 1858 and current["catalogCandidatePr"] == 1857 and
         current["buildRunId"] == 52392486265 and current["catalogRunId"] == 52399060195 and
         current["additionalImplementation"] == {"build":0,"catalog":0} and current["redispatchRequired"] is False and
         current["pg17CandidateImplemented"] is False and current["pg17ScopeDecisionPending"] is True and
         current["formalPortingDecisionUnchanged"] == "0/1", "existing main/redispatch/scope drift")
    need(current["buildCurrentMainPreimagesMatched"] == "16/16" and current["catalogCurrentMainPreimagesMatched"] ==
         current["catalogCandidatePostimagesMatched"] == "11/11" and current["catalogSourcePinsMatched"] == "33/33" and
         current["catalogFixtureReferencesMatched"] == "18/18" and current["catalogFeedRunnerMatched"] == "1/1" and
         current["catalogApplyCheck"] and current["catalogReverseCheck"], "current fixed input readback drift")
    need(dims["formalInclusionDecision"]["decided"] is False, "formal decision invented")
    need(dims["formalInclusionDecision"]["numerator"] == "0/1", "formal decision numerator drift")

    target = data["target"]
    need(target["id"] == "pg_statsinfo", "target id drift")
    need(target["runs"] == [52392486265, 52352963762, 52399060195], "target runs drift")
    need(target["technical"]["pg18TwoSnapshotSummaryPassed"] is True, "pg18 summary drift")
    need(target["technical"]["catalogCliNativeMeasured"] is True and target["technical"]["catalogCliFixtureOnly"] is True and
         target["technical"]["catalogCliRealPgApply"] is False, "catalogCli native fixture scope drift")
    need(target["technical"]["productionApplied"] is False, "production applied")

    evidence = data["evidence"]
    need(set(evidence) == {"52392486265", "52352963762", "52399060195"}, "evidence keys drift")
    for run_id, b in evidence.items():
        need(b["conclusion"] == "success", f"run {run_id} not success")
        need(re.fullmatch("[a-f0-9]{40}", b["head"]), f"run {run_id} head format")
        for h in (b["artifactSha256"], b["inner"]["sha256"]):
            need(re.fullmatch("[a-f0-9]{64}", h), f"run {run_id} sha256 format")
        need(re.fullmatch("[a-f0-9]{8}", b["inner"]["crc32"]), f"run {run_id} crc32 format")
        need(b["artifactBytes"] > 0 and b["inner"]["bytes"] > 0, f"run {run_id} byte count")
        obs = b["observed"]
        if run_id == "52399060195":
            need(obs["fixtureOnly"] is True and obs["realPgApply"] is False and obs["realSignature"] is False and
                 obs["realProductionFeedVerified"] is False and obs["realProductionRegistryOrAssetFetched"] is False and
                 obs["formalBindingCount"] == 0, "catalog CLI fixture/formal scope drift")
        else:
            need(obs["candidateOnly"] is True, f"run {run_id} noncandidate")
        for false_key in ("officialInclusion", "publication", "signature", "rawPackageUploaded"):
            if false_key in obs:
                need(obs[false_key] is False, f"run {run_id} {false_key} drift")

    pg18 = evidence["52392486265"]["observed"]
    need(pg18["nativeSummary.status"] == "PASS", "pg18 nativeSummary status drift")
    need(pg18["nativeSummary.snapshotIds"] == [1, 2], "pg18 snapshotIds drift")
    need(pg18["nativeSummary.summaryFieldsMatched"] == 10, "pg18 summaryFieldsMatched drift")
    need(pg18["nativeSummary.reporterExit"] == 0, "pg18 reporterExit drift")

    cli_ev = evidence["52399060195"]
    o = cli_ev["observed"]
    need(cli_ev["head"] == current["catalogCandidateAppliedCommit"] == cli["appliedCandidateCommit"] == o["commit"] and
         cli_ev["artifactId"] == current["catalogArtifactId"] and cli_ev["stagingCandidateHead"] == current["catalogCandidateHead"] and
         o["status"] == "pass" and o["phase"] == "complete" and o["scratchCleanup"] and
         o["sourceCheck"]["expected"] == o["sourceCheck"]["matched"] == 33 and o["sourceCheck"]["passed"] and
         all(m["status"] == "pass" and m["buildExitCode"] == m["fixtureExitCode"] == 0 for m in o["modes"]) and
         o["modes"][1]["installPlan"] is True and o["modes"][1]["fixtureChecks"] == target["technical"]["catalogCliInstallChecks"] == 369 and
         cli_ev["additionalMonitoringChecks"] == target["technical"]["catalogCliAdditionalMonitoringChecks"] == 67 and
         not any(x["id"] == "catalog_cli_windows_native_measurement" for x in target["unprovided"]), "catalog evidence projection drift")

    lim = data["limitations"]
    need(lim["formalDecisionsMade"] is False, "decision invented")
    need(lim["noNewDenominatorsOrGates"] is True, "new gate added")
    need(lim["noDuplicateCatalogCliWork"] is True, "duplicate work violation")
    need(lim["noDispatchExecuted"] is True, "dispatch violation")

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


class TestPgStatsinfoDecisionEvidenceDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_readback_passes(self):
        self.assertEqual(readback(self.data), 3)

    def test_negative_mutations_rejected(self):
        mutations = [
            lambda a: a["statusReconciliation"]["dimensions"]["catalogCliMeasured"].update(realPgApply=True),
            lambda a: a["target"]["technical"].update(catalogCliNativeMeasured=False),
            lambda a: a["statusReconciliation"]["currentMainAndRedispatch"].update(pg17CandidateImplemented=True),
            lambda a: a["statusReconciliation"]["currentMainAndRedispatch"].update(redispatchRequired=True),
            lambda a: a["limitations"].update(formalDecisionsMade=True),
            lambda a: a["existingFormalNumeratorsUnchanged"].update(pgStatsinfo="1/1"),
        ]
        for mutate in mutations:
            altered = copy.deepcopy(self.data)
            mutate(altered)
            with self.assertRaises(ValueError):
                readback(altered)

    def test_markdown_contains_key_evidence_ids(self):
        for marker in (
            "52392486265",
            "18090283787",
            "52352963762",
            "18073578763",
            "db353003fd45e8a15b736cf6a04c9e7aa1cc768a",
            "ad9393f7fca788703c1bf386ebfa32071e708ab9",
            "5bdcb426ade9f920ac276d709fb6594115174be8",
            "`pg_statsinfo` evidence delta `0/1 → 1/1`",
        ):
            self.assertIn(marker, self.md_text)

    def test_public_safety_and_no_mojibake(self):
        for path in (JSON_PATH, MD_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} in {path}")


if __name__ == "__main__":
    unittest.main()
