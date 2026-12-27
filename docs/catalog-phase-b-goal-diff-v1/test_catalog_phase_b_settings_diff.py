"""Offline tests for the Catalog-only dry-run target projection."""
import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import catalog_phase_b_settings_diff as d

HERE=Path(__file__).resolve().parent

class CatalogGoalTests(unittest.TestCase):
    def setUp(self):
        self.p=d.projection()
        self.result=d.calculate(self.p)
        self.rows={r["field"]:r for r in self.result["comparisonRows"]}
    def test_catalog_specific_goals(self):
        want={"has_pages":True,"pages_build_type":"workflow","pages_url":"https://pgextwin.github.io/catalog/",
              "has_discussions":True,"private_vulnerability_reporting":True}
        for k,v in want.items():
            self.assertEqual(self.rows[k]["comparison"],"different")
            self.assertEqual(self.rows[k]["baseline"]["value"],v)
        self.assertEqual(self.rows["has_pages"]["observed"]["value"],False)
        self.assertEqual(self.rows["pages_url"]["observed"]["status"],"not_applicable")
        self.assertEqual(self.rows["has_discussions"]["observed"]["value"],False)
        self.assertEqual(self.rows["private_vulnerability_reporting"]["observed"]["value"],False)
        self.assertEqual(self.rows["pages_url"]["existingPhaseBStepRef"],"C-4")
        self.assertEqual(self.rows["has_discussions"]["existingPhaseBStepRef"],"C-6")
    def test_actions_and_validate_not_resolver(self):
        self.assertEqual(self.rows["actions_enabled"]["comparison"],"match")
        self.assertEqual(self.rows["main_protected"]["comparison"],"different")
        self.assertEqual(self.rows["required_status_checks"]["baseline"]["value"],["validate"])
        self.assertEqual(self.rows["required_status_checks"]["observed"]["status"],"not_applicable")
        self.assertEqual(self.rows["required_status_checks"]["existingPhaseBStepRef"],"C-5")
    def test_unsupplied_does_not_inherit_legacy_settings(self):
        for k in ("pages_source_branch","pages_source_path","pages_https_enforced","actions_allowed",
                  "actions_sha_pinning_required","default_workflow_token_permissions","required_review_count"):
            self.assertEqual(self.rows[k]["comparison"],"unknown_baseline")
            self.assertIsNone(self.rows[k]["baseline"]["value"])
        self.assertEqual(self.rows["actions_sha_pinning_required"]["observed"]["status"],"unknown")
        self.assertEqual(self.rows["default_workflow_token_permissions"]["observed"]["value"],"read")
        self.assertTrue(all(x["phaseBTarget"] is None for x in self.result["legacyReferenceOnly"]))
        self.assertEqual(self.result["legacyReferenceOnly"][0]["legacy"],{"branch":"main","path":"/"})
    def test_diagnostic_counts_not_actual_inspection(self):
        self.assertEqual(self.result["fieldCounts"],{"match":1,"different":11,"unknown_baseline":7,
                         "unknown_observation":0,"not_applicable_baseline":0})
        self.assertEqual(self.result["repositoryId"],1512723737)
        self.assertEqual(self.result["actualPointIncrement"],0)
        self.assertIsNone(self.result["actualFinalInspectionVerdict"])
        self.assertFalse(self.result["settingsChanged"])
        self.assertFalse(self.result["freshSettingsMeasurementPerformed"])
    def test_out_of_scope_id_and_changed_observation_rejected(self):
        for key,value in (("repositoryId",1512723678),("fullName","pgextwin/catalog"),
                          ("pages",{"enabled":True}),("branchProtectionMain",{"protected":True})):
            bad=copy.deepcopy(self.p);bad["current"][key]=value
            with self.assertRaises(ValueError):d.calculate(bad)
    def test_cli_default_projection(self):
        run=subprocess.run([sys.executable,"-B",str(HERE/"catalog_phase_b_settings_diff.py")],
                           capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(run.stdout),self.result)
    def test_exact_existing_measurement_if_available(self):
        original=os.environ.get("PGEXTWIN_TEST_1594_SNAPSHOT")
        if not original:self.skipTest("#1594 exact JSON is on separate draft")
        self.assertTrue(d.verify_source(self.p,Path(original)))
    def test_exact_existing_runbook_if_available(self):
        original=os.environ.get("PGEXTWIN_TEST_1499_RUNBOOK")
        if not original:self.skipTest("#1499 fixed manifest may be on separate draft")
        self.assertTrue(d.verify_goal_reference(self.p,Path(original)))

if __name__=="__main__":unittest.main()
