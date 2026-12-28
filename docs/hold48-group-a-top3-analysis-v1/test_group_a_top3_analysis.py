import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "group-a-top3-analysis.json"
DOC_MD = PACK_DIR / "GROUP-A-TOP3-ANALYSIS-AND-DRAFTS.md"

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_OTHER_HOLD_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|PERMISSION-20|PERMISSION-24|periods|pg_statsinfo|pldotnet)",
    re.IGNORECASE,
)


class TestHold48GroupATop3Analysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

    def test_hold48_group_counts_sum_to_48(self):
        gc = self.data["hold48_group_counts"]
        self.assertEqual(gc["A_technical_product"], 8)
        self.assertEqual(gc["B_component_conditions"], 26)
        self.assertEqual(gc["C_license_permission"], 12)
        self.assertEqual(gc["D_out_of_scope"], 2)
        self.assertEqual(
            gc["A_technical_product"]
            + gc["B_component_conditions"]
            + gc["C_license_permission"]
            + gc["D_out_of_scope"],
            48,
        )

    def test_exact_3_top_items_and_non_sent_flags(self):
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["approved"])
        items = self.data["top3_items"]
        self.assertEqual([it["extension"] for it in items], ["pg_stat_kcache", "pg_uuidv7", "pg_similarity"])
        for it in items:
            self.assertFalse(it["archived"])
            self.assertIn(it["destination_url"], self.md)
            self.assertIn(it["extension"], self.md)

    def test_zero_placeholders_and_no_other_hold_disclosures(self):
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(PLACEHOLDER_RE.search(content), f"Placeholder in {path.name}")
            self.assertIsNone(FORBIDDEN_OTHER_HOLD_RE.search(content), f"Disclosed other hold item in {path.name}")


if __name__ == "__main__":
    unittest.main()
