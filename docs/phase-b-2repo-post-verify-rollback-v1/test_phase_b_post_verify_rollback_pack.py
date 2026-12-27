import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestPhaseBPostVerifyRollbackPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "phase-b-post-verify-and-rollback.json").read_text(encoding="utf-8")
        )
        cls.verifier_src = (PACK_DIR / "verify_phase_b_readonly.py").read_text(encoding="utf-8")

    def test_pr1308_reference_and_four_repo_ids(self):
        pre = self.manifest["prerequisite_pr"]
        self.assertEqual(pre["pr_number"], 1308)
        self.assertEqual(pre["head_sha"], "c329c6a31049e1f79bdb1279d6179aba3e90262e")
        repos = self.manifest["repositories"]
        self.assertEqual(repos["old_build"]["id"], 1405931353)
        self.assertEqual(repos["old_catalog"]["id"], 1405939279)
        self.assertEqual(repos["clean_build_candidate"]["id"], 1512723678)
        self.assertEqual(repos["clean_catalog_candidate"]["id"], 1512723737)
        self.assertTrue(repos["old_catalog"]["pre_has_pages"])

    def test_post_cutover_checklist_and_archive_policy(self):
        chk_ids = [c["id"] for c in self.manifest["post_cutover_checklist"]]
        self.assertEqual(chk_ids, ["CHK-01", "CHK-02", "CHK-03", "CHK-04", "CHK-05", "CHK-06"])
        pol = self.manifest["archive_and_delete_policy"]
        self.assertTrue(pol["auto_delete_prohibited"])
        self.assertTrue(pol["requires_post_verify_pass"])
        self.assertTrue(pol["requires_explicit_owner_approval"])

    def test_rollback_branches_release_occupied_names_first(self):
        branches = {b["branch_id"]: b for b in self.manifest["rollback_branches"]}
        self.assertEqual(set(branches.keys()), {"BP-1", "BP-2", "BP-3", "BP-4"})
        # BP-2: clean build (1512723678) releases pgextwin/build BEFORE old build (1405931353) renames back
        bp2 = branches["BP-2"]["reverse_steps"]
        self.assertEqual(bp2[0]["target_id"], 1512723678)
        self.assertEqual(bp2[0]["action"], "release_name_first")
        self.assertEqual(bp2[-1]["target_id"], 1405931353)
        self.assertEqual(bp2[-1]["to_name"], "pgextwin/build")
        # BP-4: clean catalog (1512723737) privatizes & releases pgextwin/catalog BEFORE old catalog (1405939279) renames back
        bp4 = branches["BP-4"]["reverse_steps"]
        self.assertEqual(bp4[0]["target_id"], 1512723737)
        self.assertEqual(bp4[0]["action"], "restore_visibility_private")
        self.assertEqual(bp4[1]["target_id"], 1512723737)
        self.assertEqual(bp4[1]["action"], "release_name_first")
        self.assertEqual(bp4[3]["target_id"], 1405939279)
        self.assertEqual(bp4[3]["to_name"], "pgextwin/catalog")

    def test_verifier_script_strictly_read_only(self):
        for forbidden in ("repo rename", "repo edit", "repo delete", "repo create", "-X PATCH", "-X POST", "-X DELETE"):
            self.assertNotIn(forbidden, self.verifier_src)
        self.assertIn("gh", self.verifier_src)
        self.assertIn("pre-cutover", self.verifier_src)
        self.assertIn("post-cutover", self.verifier_src)

    def test_numerator_and_governance(self):
        proj = self.manifest["numerator_projection"]
        self.assertEqual(proj["current"], "0/2")
        self.assertEqual(proj["after_g1_pr1308_and_post_verify_pass"], "2/2")
        self.assertEqual(proj["this_pr_numerator_delta"], 0)
        self.assertFalse(proj["executed_in_this_pr"])
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        self.assertTrue(gov["read_only_verification_only"])
        self.assertFalse(gov["repo_mutation_executed"])
        self.assertFalse(gov["auto_delete_executed"])
        self.assertEqual(gov["new_gates_added"], 0)
        self.assertEqual(gov["new_denominators_added"], 0)


if __name__ == "__main__":
    unittest.main()
