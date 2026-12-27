import hashlib
import json
import pathlib
import unittest


PACK_DIR = pathlib.Path(__file__).resolve().parent
TICKETS_PATH = PACK_DIR / "ordinary180-batch1-30-tickets.jsonl"
AUDIT_PATH = PACK_DIR / "ordinary180-batch1-30-audit.json"
README_PATH = PACK_DIR / "README.md"

EXCLUDED_SLOTS = {
    # Priority 12 (#1194)
    "pgfr_analyze|15", "pgfr_analyze|16", "pgfr_analyze|17", "pgfr_analyze|18",
    "pgfr_record|15", "pgfr_record|16", "pgfr_record|17", "pgfr_record|18",
    "timeseries|15", "timeseries|16", "timeseries|17", "timeseries|18",
    # Supply 3 (#1293/#1296)
    "http|15", "http|16", "http|17", "http|18", "http|19",
    "pg_hint_plan|15", "pg_hint_plan|16", "pg_hint_plan|17", "pg_hint_plan|18", "pg_hint_plan|19",
    "pg_tle|15", "pg_tle|16", "pg_tle|17", "pg_tle|18", "pg_tle|19",
    # Bridge (#1294/#1295) powa
    "powa|15", "powa|16", "powa|17", "powa|18", "powa|19",
}
EXCLUDED_EXTENSIONS = {"plpgsql_check", "q3c", "pg_partman", "pgfr_record", "pgfr_analyze", "powa"}


class TestOrdinary180Batch1DirectInputPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_jsonl = TICKETS_PATH.read_text(encoding="utf-8")
        cls.tickets = [json.loads(line) for line in cls.raw_jsonl.splitlines() if line.strip()]
        cls.audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_exact_30_slots_and_6_extensions_x_5_pg_majors(self):
        self.assertEqual(len(self.tickets), 30)
        expected_exts = ["anon", "credcheck", "duckdb_fdw", "index_advisor", "ip4r", "pg_background"]
        expected_ordinals = list(range(46, 61)) + list(range(71, 81)) + list(range(91, 96))
        actual_ordinals = [t["ordinal_in_296_plan"] for t in self.tickets]
        self.assertEqual(actual_ordinals, expected_ordinals)
        self.assertEqual(len({t["slot"] for t in self.tickets}), 30)
        for idx, ext in enumerate(expected_exts):
            chunk = self.tickets[idx * 5 : (idx + 1) * 5]
            self.assertEqual([t["extension"] for t in chunk], [ext] * 5)
            self.assertEqual([t["pg_major"] for t in chunk], [15, 16, 17, 18, 19])
            for t in chunk:
                self.assertEqual(t["group"], "standard")

    def test_zero_overlap_with_excluded_sets_and_existing_prs(self):
        for t in self.tickets:
            self.assertNotIn(t["slot"], EXCLUDED_SLOTS)
            self.assertNotIn(t["extension"], EXCLUDED_EXTENSIONS)
        self.assertEqual(self.audit["overlap_exclusion_audit"]["overlaps_in_selected_batch1_30"], [])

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
            self.assertIn("pr_1076_head", t["source_ledger_provenance"])
            self.assertIn("pr_1191_head", t["source_ledger_provenance"])

    def test_numerator_projection_and_zero_execution_governance(self):
        num = self.audit["numerator_projection"]
        self.assertEqual(num["ordinary180_formal_adoption"]["current"], "0/180")
        self.assertEqual(num["ordinary180_formal_adoption"]["expected_after_muse_apply_and_produce"], "30/180")
        self.assertEqual(num["formal_combined_production_296"]["current"], "5/296")
        self.assertEqual(num["formal_combined_production_296"]["expected_after_muse_apply_and_produce"], "35/296")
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
        self.assertIn("0/180", self.readme)
        self.assertIn("30/180", self.readme)


if __name__ == "__main__":
    unittest.main()
