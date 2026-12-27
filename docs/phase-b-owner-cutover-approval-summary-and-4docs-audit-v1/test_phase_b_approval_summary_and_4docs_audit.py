#!/usr/bin/env python3
"""Unit tests for Phase B Owner Cutover Approval Summary and 4-Doc Consistency Audit."""

import json
import unittest
from pathlib import Path

import verify_phase_b_approval_summary_and_4docs_audit as verifier

BASE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "manifest.json"


class TestPhaseBApprovalSummaryAnd4DocsAudit(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.summary_text = (BASE_DIR / self.manifest["files"]["approvalSummaryJa"]).read_text(encoding="utf-8")
        self.audit_text = (BASE_DIR / self.manifest["files"]["fourDocsAudit"]).read_text(encoding="utf-8")

    def test_verify_passes(self) -> None:
        res = verifier.verify_pack()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["approvalSummaryReady"], "1/1")
        self.assertEqual(res["fourDocsVerified"], "4/4")
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_measured_runs_and_candidate_sha_distinction(self) -> None:
        ev = self.manifest["measuredCandidateEvidence"]
        self.assertEqual(ev["runs"]["cliV1CandidateBuild"]["runId"], "52164260529")
        self.assertEqual(ev["runs"]["cliContractFixtures"]["runId"], "52164295745")
        self.assertEqual(ev["runs"]["signedFeedDryRun"]["runId"], "52164260518")
        self.assertEqual(ev["candidateCliExeSha256"], verifier.CANDIDATE_SHA)
        self.assertFalse(ev["isOfficialReleaseSha256"])
        self.assertIn("正式 Release の確定値ではありません", self.summary_text)

    def test_four_docs_inventory_and_symmetry(self) -> None:
        docs = self.manifest["fourDocsAudit"]["documents"]
        self.assertEqual(len(docs), 4)
        self.assertEqual(docs[0]["lines"], docs[1]["lines"])
        self.assertEqual(docs[2]["lines"], docs[3]["lines"])
        for doc in docs:
            self.assertEqual(doc["remainingTokens"], ["{{CLI_EXE_URL}}", "{{CLI_RELEASE_TAG}}", "{{CLI_SHA256}}"])
            self.assertEqual(doc["status"], "PASS")

    def test_official_release_tokens_strictly_null(self) -> None:
        vals = self.manifest["nullMaintainedOfficialReleaseValues"]
        self.assertEqual(len(vals), 3)
        for v in vals:
            self.assertIsNone(v["value"])
            self.assertTrue(v["resolutionCondition"].strip())

    def test_counters_and_no_email(self) -> None:
        c = self.manifest["counters"]
        self.assertEqual(c["cutoverApprovalSummaryBefore"], "0/1")
        self.assertEqual(c["cutoverApprovalSummaryAfter"], "1/1")
        self.assertEqual(c["fourDocsConsistencyVerified"], "4/4")
        self.assertEqual(c["phaseBActualCutover"], "0/2")
        self.assertEqual(c["upstreamSentActual"], "0/79")
        self.assertEqual(verifier.EMAIL_RE.findall(self.summary_text), [])
        self.assertEqual(verifier.EMAIL_RE.findall(self.audit_text), [])

    def test_governance_flags_strict(self) -> None:
        gov = self.manifest["governance"]
        self.assertTrue(gov["stagingDraftPrOnly"])
        for k, v in gov.items():
            if k != "stagingDraftPrOnly":
                self.assertFalse(v, f"{k} must remain False")


if __name__ == "__main__":
    unittest.main()
