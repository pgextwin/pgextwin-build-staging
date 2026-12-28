import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "pldotnet-owner-decision-input.json"
DOC_MD = PACK_DIR / "PLDOTNET-OWNER-DECISION-INPUT.md"

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_OTHER_HOLD_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|PERMISSION-20|PERMISSION-24|pg_stat_kcache|pg_uuidv7|pg_similarity|periods|pg_statsinfo)",
    re.IGNORECASE,
)


class TestPldotnetOwnerDecisionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

    def test_options_a_b_c_and_public_facts(self):
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["approved"])
        self.assertFalse(self.data["published"])
        opts = self.data["options"]
        self.assertEqual([o["id"] for o in opts], ["a", "b", "c"])
        self.assertTrue(opts[0]["recommended"])
        self.assertEqual(self.data["upstream_public_facts"]["repo"], "Brick-Abode/pldotnet")
        self.assertEqual(self.data["upstream_public_facts"]["latest_release_tag"], "tag-v0.99-rc1")
        for token in (
            "tag-v0.99-rc1",
            "Discussion `#18`",
            ".NET host",
            "NuGet",
            "オフライン配布",
            "切替",
            "(a)",
            "(b)",
            "(c)",
        ):
            self.assertIn(token, self.md)

    def test_hold48_group_counts_and_zero_leaks(self):
        gc = self.data["hold48_group_counts"]
        self.assertEqual(
            gc["A_technical_product"]
            + gc["B_component_conditions"]
            + gc["C_license_permission"]
            + gc["D_out_of_scope"],
            48,
        )
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(PLACEHOLDER_RE.search(content), f"Placeholder in {path.name}")
            self.assertIsNone(FORBIDDEN_OTHER_HOLD_RE.search(content), f"Leak in {path.name}")


if __name__ == "__main__":
    unittest.main()
