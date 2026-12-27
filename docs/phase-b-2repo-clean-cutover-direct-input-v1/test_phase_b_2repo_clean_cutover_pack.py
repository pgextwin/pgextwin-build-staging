import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestPhaseB2RepoCleanCutoverPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "phase-b-2repo-cutover-manifest.json").read_text(encoding="utf-8")
        )
        cls.script = (PACK_DIR / "phase-b-cutover-commands.sh").read_text(encoding="utf-8")

    def test_four_repo_live_pins_and_collision_absence(self):
        repos = self.manifest["measured_live_repositories"]
        self.assertEqual(repos["old_build"]["id"], 1405931353)
        self.assertEqual(repos["old_catalog"]["id"], 1405939279)
        self.assertEqual(repos["clean_build_candidate"]["id"], 1512723678)
        self.assertEqual(repos["clean_catalog_candidate"]["id"], 1512723737)
        self.assertEqual(repos["clean_build_candidate"]["head_sha"], "f285ef1c57b9bc5035a545d015216cee22e2f301")
        self.assertEqual(repos["clean_catalog_candidate"]["head_sha"], "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7")
        self.assertFalse(repos["name_collision_check"]["pgextwin/build-dev_exists"])
        self.assertFalse(repos["name_collision_check"]["pgextwin/catalog-dev_exists"])

    def test_switch_reason_and_g1_precondition(self):
        sw = self.manifest["switch_reason"]
        self.assertGreaterEqual(len(sw["duplicate_prs_found"]), 1)
        self.assertEqual(sw["duplicate_phase_b_prs_found"], 0)
        g1 = self.manifest["g1_precondition"]
        self.assertTrue(g1["required"])
        self.assertFalse(g1["g1_confirmed_in_this_pr"])

    def test_two_cutover_units_and_safe_ordering(self):
        units = self.manifest["cutover_units"]
        self.assertEqual(len(units), 2)
        u1 = units[0]["steps"]
        self.assertEqual(u1[0]["from_name"], "pgextwin/build")
        self.assertEqual(u1[0]["to_name"], "pgextwin/build-dev")
        self.assertEqual(u1[0]["target_visibility"], "private")
        self.assertEqual(u1[1]["from_name"], "pgextwin/build-clean-candidate")
        self.assertEqual(u1[1]["to_name"], "pgextwin/build")
        self.assertEqual(u1[1]["target_visibility"], "public")
        u2 = units[1]["steps"]
        self.assertEqual(u2[0]["from_name"], "pgextwin/catalog")
        self.assertEqual(u2[0]["to_name"], "pgextwin/catalog-dev")
        self.assertEqual(u2[0]["target_visibility"], "private")
        self.assertEqual(u2[1]["from_name"], "pgextwin/catalog-clean-candidate")
        self.assertEqual(u2[1]["to_name"], "pgextwin/catalog")
        self.assertEqual(u2[1]["target_visibility"], "public")

    def test_script_requires_g1_and_orders_renames_safely(self):
        self.assertIn("EXECUTE=0", self.script)
        self.assertIn("G1_CONFIRMED=0", self.script)
        self.assertIn("--g1-confirmed", self.script)
        idx_old_build = self.script.index("gh repo rename build-dev --repo pgextwin/build")
        idx_new_build = self.script.index("gh repo rename build --repo pgextwin/build-clean-candidate")
        self.assertLess(idx_old_build, idx_new_build)
        idx_old_cat = self.script.index("gh repo rename catalog-dev --repo pgextwin/catalog")
        idx_new_cat = self.script.index("gh repo rename catalog --repo pgextwin/catalog-clean-candidate")
        self.assertLess(idx_old_cat, idx_new_cat)

    def test_numerator_and_zero_execution_governance(self):
        proj = self.manifest["numerator_projection"]
        self.assertEqual(proj["current"], "0/2")
        self.assertEqual(proj["after_g1_and_muse_execution"], "2/2")
        self.assertEqual(proj["this_pr_numerator_delta"], 0)
        self.assertFalse(proj["executed_in_this_pr"])
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        self.assertFalse(gov["repo_create_rename_publicize_delete_executed"])
        self.assertEqual(gov["new_gates_added"], 0)
        self.assertEqual(gov["new_denominators_added"], 0)


if __name__ == "__main__":
    unittest.main()
