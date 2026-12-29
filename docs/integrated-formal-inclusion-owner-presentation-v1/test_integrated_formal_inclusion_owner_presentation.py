import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "integrated-formal-inclusion-owner-presentation.json"
MD_PATH = BASE / "INTEGRATED-FORMAL-INCLUSION-OWNER-PRESENTATION.md"


class TestIntegratedOwnerPresentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_source_prs_counts_and_numerators(self):
        self.assertEqual(self.data["status"], "draft-owner-presentation-only")
        src_prs = {s["pr"]: s["head"] for s in self.data["sourceDecisionInputPrs"]}
        self.assertEqual(src_prs, {
            1917: "3c470c3d29c5a1c9c00746694757c2f92d278f9b",
            1919: "9ac8ee744f88411a3c0291f657f71aae39f1fe11",
            1920: "feb9baf01f9949d337d56d21a205dca777604e35",
        })

        prog = self.data["progress"]
        self.assertEqual(prog["internalIntegratedOwnerPresentation"]["after"], "1/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["pg_statsinfo"], "0/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["group_b_candidates"], "14/26")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["group_b4"], "0/5")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["group_c1"], "0/3")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["group_a"], "0/3")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["odbc_fdw_update"], "0/1")
        self.assertFalse(prog["newTechnicalPrepPerformed"])
        self.assertFalse(prog["newDenominatorsOrGatesAdded"])

        items = self.data["items"]
        self.assertEqual(len(items), 24)
        self.assertEqual(len({i["id"] for i in items}), 24)

    def test_markdown_cross_consistency(self):
        for item in self.data["items"]:
            self.assertIn(item["id"], self.md, f"Missing item in Markdown: {item['id']}")
            self.assertGreaterEqual(len(item["postApprovalApplySteps"]), 1)

        required_tokens = [
            "staging#1917", "staging#1919", "staging#1920",
            "52399060195", "52392486265", "52461206009", "18120126981", "d7cbe98fa0", "52452008897", "in_progress",
            "52308418807", "pgextwin/build#8", "pgextwin/catalog#29",
            "MPL-2.0", "current-slsa", "オーナー決定 2A",
            "14/26", "0/5", "0/3", "0/1",
        ]
        for tok in required_tokens:
            self.assertIn(tok, self.md, f"Missing token in Markdown: {tok}")

    def test_public_safety_zero_hits(self):
        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for path in (JSON_PATH, MD_PATH):
            self.assertIsNone(forbidden.search(path.read_text(encoding="utf-8")), f"Safety hit in {path.name}")


if __name__ == "__main__":
    unittest.main()
