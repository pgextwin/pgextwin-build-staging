import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "group-a-odbc-fdw-formal-inclusion-decision-input.json"
MD_PATH = BASE / "GROUP-A-ODBC-FDW-FORMAL-INCLUSION-DECISION-INPUT.md"


class TestGroupAOdbcFdwDecisionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_scope_counts_and_numerators_unchanged(self):
        self.assertEqual(self.data["status"], "draft-decision-input-only")
        prog = self.data["progress"]
        self.assertEqual(prog["internalDecisionInput"]["before"], "0/1")
        self.assertEqual(prog["internalDecisionInput"]["after"], "1/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["group_a_formal_inclusion"], "0/3")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["odbc_fdw_formal_update"], "0/1")
        self.assertFalse(prog["newTechnicalPrepPerformed"])
        self.assertFalse(prog["newDenominatorsOrGatesAdded"])

        ids = [item["id"] for item in self.data["items"]]
        self.assertEqual(ids, ["pg_stat_kcache", "pg_uuidv7", "pg_similarity", "odbc_fdw"])
        for item in self.data["items"]:
            self.assertEqual(item["pgMajors"], [15, 16, 17, 18, 19])
            self.assertEqual(set(item["decisionOptions"].keys()), {"include", "defer", "skip"})
            self.assertIn(item["recommendation"], {"include", "defer", "skip"})
            self.assertGreaterEqual(len(item["postApprovalApplySteps"]), 3)

    def test_evidence_and_upstream_draft_refs_consistent(self):
        refs = self.data["referencedUpstreamDraftPrs"]
        self.assertEqual(refs["buildPr8"]["pr"], 8)
        self.assertEqual(refs["buildPr8"]["headSha"], "aa66f61f317ef48188881d60a72516d572be0f1d")
        self.assertEqual(refs["catalogPr29"]["pr"], 29)
        self.assertEqual(refs["catalogPr29"]["headSha"], "c6035a437fe7316b12c7d37e86566eb76a8513f1")

        expected_tokens = [
            "pg_stat_kcache", "pg_uuidv7", "pg_similarity", "odbc_fdw",
            "52308630295", "52316684777", "52312086517", "52308418807",
            "#1848", "#1843", "#1845", "#1841", "#1824",
            "pgextwin/build#8", "pgextwin/catalog#29", "MPL-2.0", "current-slsa",
            "0/3", "0/1", "1/1",
        ]
        for token in expected_tokens:
            self.assertIn(token, self.md, f"Missing token in Markdown: {token}")

        by_id = {item["id"]: item for item in self.data["items"]}
        self.assertEqual(len(by_id["odbc_fdw"]["evidence"]["packageArtifacts"]), 5)
        self.assertEqual(len(by_id["odbc_fdw"]["evidence"]["noticeReceiptArtifacts"]), 5)
        for ext in ("pg_stat_kcache", "pg_uuidv7", "pg_similarity"):
            self.assertEqual(len(by_id[ext]["evidence"]["originalArtifacts"]), 5)

    def test_public_safety_zero_hits(self):
        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for path in (JSON_PATH, MD_PATH):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(forbidden.search(text), f"Public safety hit in {path.name}")


if __name__ == "__main__":
    unittest.main()
