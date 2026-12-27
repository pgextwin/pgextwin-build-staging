import hashlib
import json
import pathlib
import unittest


PACK_DIR = pathlib.Path(__file__).resolve().parent
TICKETS_PATH = PACK_DIR / "ordinary180-batch6-30-tickets.jsonl"
AUDIT_PATH = PACK_DIR / "ordinary180-batch6-30-audit.json"
README_PATH = PACK_DIR / "README.md"

PRIOR_BATCH_INDICES = set(range(1, 45)) | set(range(47, 147)) | set(range(153, 159))


class TestOrdinary180Batch6FinalDirectInputPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_jsonl = TICKETS_PATH.read_text(encoding="utf-8")
        cls.tickets = [json.loads(line) for line in cls.raw_jsonl.splitlines() if line.strip()]
        cls.audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_exact_30_remaining_slots_complete_180_partition(self):
        self.assertEqual(len(self.tickets), 30)
        self.assertEqual(len({t["slot"] for t in self.tickets}), 30)
        actual_indices = [t["ledger_index_in_180"] for t in self.tickets]
        expected_indices = [45, 46] + list(range(147, 153)) + list(range(159, 181))
        self.assertEqual(actual_indices, expected_indices)
        self.assertEqual(set(actual_indices) & PRIOR_BATCH_INDICES, set())
        self.assertEqual(set(actual_indices) | PRIOR_BATCH_INDICES, set(range(1, 181)))

    def test_group_breakdown_and_cross_pr_notes(self):
        groups = {"standard": 0, "core": 0, "lua": 0}
        for t in self.tickets:
            groups[t["group"]] += 1
        self.assertEqual(groups, {"standard": 27, "core": 2, "lua": 1})
        self.assertEqual(self.audit["overlap_exclusion_audit"]["overlaps_with_batch1_to_5"], [])

    def test_frozen_095ebfc6_and_clean_aadcc623_pins_and_non_fabrication(self):
        actual_sha = hashlib.sha256(self.raw_jsonl.encode("utf-8")).hexdigest()
        self.assertEqual(actual_sha, self.audit["selection_summary"]["tickets_jsonl_sha256"])
        for t in self.tickets:
            f = t["frozen_head_095ebfc6"]
            c = t["clean_build_candidate_verification"]
            self.assertEqual(f["expected_commit"], "095ebfc6f48b97d6163b190e1e4e95f8feb2608f")
            self.assertEqual(c["repository"], "pgextwin/build-clean-candidate")
            self.assertEqual(c["repository_id"], 1512723678)
            self.assertEqual(c["root_commit"], "aadcc6230ae7fe091911a60e540c5bc1b0620034")
            self.assertTrue(c["matches_frozen_manifest_sha256"])
            self.assertEqual(c["extension_json_sha256"], f["manifest_sha256"])
            op = t["operator_supplied_at_dispatch"]
            self.assertFalse(op["fabricated"])
            for k in ("approval_json", "live_preflight_json", "sdk_receipt_json", "isolation_receipt_json", "private_input_envelope"):
                self.assertIsNone(op[k])

    def test_apply_procedure_and_verification_criteria_present(self):
        for t in self.tickets:
            self.assertGreaterEqual(len(t["apply_procedure"]), 4)
            self.assertGreaterEqual(len(t["verification_criteria"]), 5)
            self.assertEqual(t["status"], "READY_DIRECT_INPUT_ONLY_UNEXECUTED")

    def test_numerator_projection_and_zero_execution_governance(self):
        num = self.audit["numerator_projection"]
        self.assertEqual(num["ordinary180_formal_adoption"]["after_batch5"], "150/180")
        self.assertEqual(num["ordinary180_formal_adoption"]["expected_after_batch6_apply_and_produce"], "180/180")
        self.assertEqual(num["formal_combined_production_296"]["after_batch5"], "155/296")
        self.assertEqual(num["formal_combined_production_296"]["expected_after_batch6_apply_and_produce"], "185/296")
        self.assertEqual(num["executed_in_this_pr"], 0)
        gov = self.audit["governance"]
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
        self.assertIn("150/180", self.readme)
        self.assertIn("180/180", self.readme)


if __name__ == "__main__":
    unittest.main()
