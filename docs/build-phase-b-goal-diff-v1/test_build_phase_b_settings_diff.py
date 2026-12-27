"""Offline tests of exact #1594 current input to existing Build Phase B goal."""
import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import build_phase_b_settings_diff as diff
HERE=Path(__file__).resolve().parent

class BuildGoalTests(unittest.TestCase):
    def setUp(self):
        self.proj=json.loads((HERE/"build-current-projection.json").read_text(encoding="utf-8"))
        self.result=diff.calculate(self.proj)
        self.by={x["field"]:x for x in self.result["comparisonRows"]}
    def test_current_vs_goal_not_legacy_parity(self):
        self.assertEqual(self.by["has_pages"]["comparison"],"match")
        self.assertEqual(self.by["actions_enabled"]["comparison"],"match")
        self.assertEqual(self.by["main_protected"]["comparison"],"different")
        self.assertEqual(self.by["required_status_checks"]["baseline"]["value"],["resolver"])
        self.assertEqual(self.by["required_status_checks"]["observed"]["status"],"not_applicable")
        self.assertEqual(self.result["fieldCounts"],{"match":2,"different":6,"unknown_baseline":4,"unknown_observation":0,"not_applicable_baseline":0})
    def test_no_guessed_actions_or_review_count(self):
        for k in ("actions_allowed","actions_sha_pinning_required","default_workflow_token_permissions","required_review_count"):
            self.assertEqual(self.by[k]["comparison"],"unknown_baseline")
        self.assertEqual(self.by["actions_sha_pinning_required"]["observed"]["status"],"unknown")
        self.assertEqual(self.by["default_workflow_token_permissions"]["observed"]["value"],"read")
    def test_legacy_approval_and_rulesets_not_new_target(self):
        self.assertTrue(all(x["phaseBTarget"] is None for x in self.result["legacyReferenceOnly"]))
        self.assertEqual(self.result["legacyReferenceOnly"][0]["legacy"],True)
        self.assertEqual(self.result["legacyReferenceOnly"][0]["current"],False)
        self.assertEqual(self.result["legacyReferenceOnly"][1]["legacy"],2)
        self.assertEqual(self.result["legacyReferenceOnly"][1]["current"],0)
    def test_invalid_identity_rejected(self):
        bad=copy.deepcopy(self.proj);bad["current"]["repositoryId"]=1405931353
        with self.assertRaises(ValueError):diff.calculate(bad)
    def test_cli_is_read_only_and_final_not_inflated(self):
        p=subprocess.run([sys.executable,"-B",str(HERE/"build_phase_b_settings_diff.py")],capture_output=True,text=True,check=True)
        result=json.loads(p.stdout)
        self.assertFalse(result["settingsChanged"])
        self.assertIsNone(result["actualFinalInspectionVerdict"])
        self.assertEqual(result["actualPointIncrement"],0)
    def test_existing_source_snapshot_if_supplied(self):
        source=os.environ.get("PGEXTWIN_TEST_1594_SNAPSHOT")
        if source is None:self.skipTest("Original #1594 JSON available on its own draft")
        self.assertTrue(diff.verify_projection(self.proj,Path(source)))

if __name__=="__main__":unittest.main()
