import json
import pathlib
import subprocess
import unittest


PACK_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-f285ef1c-batch1-apply-manifest.json"
SCRIPT_PATH = PACK_DIR / "apply-and-dispatch-commands.sh"
README_PATH = PACK_DIR / "README.md"

EXPECTED_HEAD = "f285ef1c57b9bc5035a545d015216cee22e2f301"


class TestCleanF285ef1cBatch1ApplyPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_clean_head_and_workflow_binding(self):
        b = self.manifest["clean_build_binding"]
        self.assertEqual(b["repository"], "pgextwin/build-clean-candidate")
        self.assertEqual(b["repository_id"], 1512723678)
        self.assertEqual(b["bound_head_sha"], EXPECTED_HEAD)
        self.assertEqual(b["workflow_path"], ".github/workflows/build-extension.yml")
        self.assertEqual(b["workflow_git_sha"], "bd4a209aacb70da64a1d562e90611fe57220ae86")
        self.assertFalse(b["code_patch_delta_required_on_clean_head"])
        self.assertEqual(self.manifest["source_batch_pr"]["pr_number"], 1298)
        self.assertEqual(self.manifest["source_batch_pr"]["head_sha"], "5d56caca370e743952c29bc771f4ea64f3e098b3")

    def test_exact_30_slots_and_6_extensions_match_batch1(self):
        exts = self.manifest["extensions"]
        slots = self.manifest["slots"]
        self.assertEqual([e["extension"] for e in exts], ["anon", "credcheck", "duckdb_fdw", "index_advisor", "ip4r", "pg_background"])
        self.assertEqual(len(slots), 30)
        self.assertEqual(len({s["slot"] for s in slots}), 30)
        expected_ordinals = list(range(46, 61)) + list(range(71, 81)) + list(range(91, 96))
        self.assertEqual([s["ordinal_in_296_plan"] for s in slots], expected_ordinals)
        for s in slots:
            self.assertEqual(s["bound_clean_head"], EXPECTED_HEAD)

    def test_live_extension_manifest_pin_accuracy(self):
        by_ext = {e["extension"]: e for e in self.manifest["extensions"]}
        for ext in ("anon", "credcheck", "duckdb_fdw", "index_advisor"):
            self.assertTrue(by_ext[ext]["matches_frozen_095ebfc6_manifest_sha256"])
        for ext in ("ip4r", "pg_background"):
            self.assertFalse(by_ext[ext]["matches_frozen_095ebfc6_manifest_sha256"])
            self.assertEqual(len(by_ext[ext]["extension_json_sha256"]), 64)

    def test_dry_run_script_outputs_6_matrix_and_30_single_slot_commands(self):
        r6 = subprocess.run(["bash", str(SCRIPT_PATH), "--skip-live-check"], capture_output=True, text=True, check=True)
        lines6 = [l for l in r6.stdout.splitlines() if l.startswith("[DRY-RUN]")]
        self.assertEqual(len(lines6), 6)
        r30 = subprocess.run(["bash", str(SCRIPT_PATH), "--skip-live-check", "--single-slot"], capture_output=True, text=True, check=True)
        lines30 = [l for l in r30.stdout.splitlines() if l.startswith("[DRY-RUN]")]
        self.assertEqual(len(lines30), 30)

    def test_numerator_projection_and_zero_execution_governance(self):
        num = self.manifest["numerator_projection"]
        self.assertEqual(num["ordinary180_formal_adoption"]["current"], "0/180")
        self.assertEqual(num["ordinary180_formal_adoption"]["after_muse_apply_and_produce"], "30/180")
        self.assertEqual(num["formal_combined_production_296"]["current"], "5/296")
        self.assertEqual(num["formal_combined_production_296"]["after_muse_apply_and_produce"], "35/296")
        self.assertEqual(num["executed_in_this_pr"], 0)
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        for flag in (
            "formal_inclusion",
            "public_release",
            "signing",
            "merge",
            "mark_ready",
            "workflow_dispatch",
            "repo_mutation",
            "external_or_upstream_submission",
            "notice_930_restarted",
            "priority12_rerun",
            "safety_pack_mass_production",
        ):
            self.assertFalse(gov[flag], f"{flag} must be False")
        self.assertIn(EXPECTED_HEAD, self.readme)


if __name__ == "__main__":
    unittest.main()
