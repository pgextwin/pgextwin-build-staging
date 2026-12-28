import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "odbc-fdw-fork-windows-ci-input.json"
DOC_MD = PACK_DIR / "ODBC-FDW-FORK-WINDOWS-CI-INPUT.md"
WORKFLOW_YML = PACK_DIR / "ci-workflow-proposal-windows-x64.yml"

FORBIDDEN_OTHER_HOLD_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|PERMISSION-20|PERMISSION-24|pg_stat_kcache|pg_uuidv7|pg_similarity|periods|pg_statsinfo|pldotnet)",
    re.IGNORECASE,
)


class TestOdbcFdwForkWindowsCiInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")
        cls.yml = WORKFLOW_YML.read_text(encoding="utf-8")

    def test_flags_and_repo_facts(self):
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["approved"])
        self.assertTrue(self.data["upstream_archived_repo"]["archived"])
        self.assertFalse(self.data["fork_repo"]["archived"])
        self.assertEqual(self.data["fork_repo"]["full_name"], "ShutenOishi/odbc_fdw")
        self.assertEqual(self.data["fork_repo"]["status"], "identical")
        self.assertEqual(self.data["license"]["verified_text"], "PostgreSQL License")
        self.assertEqual(self.data["odbc_dependency"]["link_library_windows"], "odbc32.lib")
        self.assertEqual(self.data["catalog_current_status"]["pg_majors"], [15, 16, 17, 18, 19])

    def test_hold48_group_counts_and_no_other_hold_leaks(self):
        gc = self.data["hold48_group_counts"]
        self.assertEqual(
            gc["A_technical_product"]
            + gc["B_component_conditions"]
            + gc["C_license_permission"]
            + gc["D_out_of_scope"],
            48,
        )
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md), (WORKFLOW_YML, self.yml)):
            self.assertIsNone(FORBIDDEN_OTHER_HOLD_RE.search(content), f"Leak in {path.name}")

    def test_workflow_proposal_covers_pg15_to_19_and_odbc32(self):
        for token in ("[15, 16, 17, 18, 19]", "windows-latest", "odbc32.lib", "postgres.lib", "workflow_dispatch"):
            self.assertIn(token, self.yml)
        for token in ("sent: false", "approved: false", "v140", "odbc32.lib"):
            self.assertIn(token, self.md)


if __name__ == "__main__":
    unittest.main()
