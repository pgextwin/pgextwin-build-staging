"""Actual pinned-source execution tests for the offline G1 settings join."""
import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import g1_settings_action_join as j

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ["PGEXTWIN_1608_INPUT_DIR"])
MEASUREMENT=Path(os.environ["PGEXTWIN_1594_MEASUREMENT"])

class ConvergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=j.compose(BASE,MEASUREMENT)
        cls.targets={r["repositoryId"]:r for l in cls.result["lines"] for r in l["targets"]}
        cls.actions=[a for l in cls.result["lines"] for a in l["actionInputs"]]
    def test_existing_scope_and_order(self):
        self.assertEqual([x["line"] for x in self.result["lines"]],["BUILD_LINE","CATALOG_LINE"])
        self.assertEqual(set(self.targets),{1405931353,1512723678,1405939279,1512723737})
        self.assertEqual(len(self.actions),23)
        self.assertEqual(len({(a["step"],a["kind"],a["repositoryId"]) for a in self.actions}),23)
        self.assertFalse(any(a["executed"] for a in self.actions))
    def test_archive_unchanged_and_excluded(self):
        archive=self.result["archive27"]
        self.assertEqual(archive["count"],27)
        self.assertEqual(len({r["repositoryId"] for r in archive["rows"]}),27)
        self.assertFalse({r["repositoryId"] for r in archive["rows"]}&{a["repositoryId"] for a in self.actions})
        self.assertTrue(all(r["visibility"]=="public" and r["archived"] and not r["actualOperation"] for r in archive["rows"]))
        self.assertIsNone(archive["laterDecision"])
    def test_clean_specific_goals_from_existing_comparators(self):
        b={r["field"]:r for r in self.targets[1512723678]["goalComparisons"]}
        c={r["field"]:r for r in self.targets[1512723737]["goalComparisons"]}
        self.assertEqual(len(b),14)
        self.assertEqual(len(c),19)
        self.assertEqual(b["required_status_checks"]["baseline"]["value"],["resolver"])
        self.assertEqual(c["required_status_checks"]["baseline"]["value"],["validate"])
        self.assertEqual(b["private_vulnerability_reporting"]["comparison"],"different")
        self.assertEqual(b["has_discussions"]["comparison"],"unknown_baseline")
        self.assertEqual(c["pages_url"]["baseline"]["value"],"https://pgextwin.github.io/catalog/")
        self.assertEqual(c["has_discussions"]["comparison"],"different")
        self.assertEqual(c["private_vulnerability_reporting"]["comparison"],"different")
    def test_actual_observations_and_exact_plan_target_links(self):
        act=next(a for a in self.actions if a["kind"]=="pages_create")
        self.assertEqual(act["repositoryId"],1512723737)
        self.assertEqual(act["step"],"C-4")
        self.assertFalse(act["observedFrom1594"]["enabled"])
        self.assertIsNone(act["existingPlannerConditionalPayload"])
        self.assertIn("pages_build_type",act["goalComparisonFieldRefs"])
        self.assertEqual(self.result["legacyCatalogPagesStop"]["observedEnabled"],True)
        self.assertEqual(self.result["legacyCatalogPagesStop"]["actualStopObserved"],False)
        self.assertTrue(self.targets[1405939279]["measuredBranchProtectionMain"]["protected"])
    def test_pending_owner_inputs_remain_pending(self):
        self.assertFalse(self.result["existingPlannerSettingsReady"])
        self.assertIn("existing_admin_readback",self.result["existingPlannerUnsupplied"])
        self.assertIn("clean_catalog.pages",self.result["existingPlannerUnsupplied"])
        self.assertIn("namespace.pgextwin/catalog-dev",self.result["existingPlannerUnsupplied"])
        for x in self.targets.values():
            for k in ("secretNames","variableNames"):
                self.assertEqual(x[k],{"status":"not_supplied","value":None})
        self.assertFalse(self.result["secretValuesRead"])
    def test_latest_owner_supply_not_double_counted_or_formal_release(self):
        d=self.result["existingCentralEvidenceDelta"]
        self.assertEqual((d["beforeCovered"],d["afterCovered"],d["total"]),(250,296,296))
        self.assertEqual((d["afterUncovered"],d["afterHistoricShaMismatch"]),(0,0))
        self.assertTrue(d["noDoubleCountOf18"])
        self.assertEqual(d["runObservation"],"Muse_supplied")
        self.assertEqual(d["cliCandidateCompletion"],"0/1")
        self.assertFalse(d["historicVersionDriftRechecked"])
        self.assertEqual(self.result["existingPhaseBInputConvergence"],"1/1")
        self.assertEqual(self.result["g1ActualOwnerConfirmation"],"0/1")
        self.assertEqual(self.result["phaseBActualCutover"],"0/2")
        self.assertIsNone(self.result["ownerSelection"])
        self.assertFalse(self.result["settingsChanged"])
    def test_cli_deterministic_and_candidate_matches(self):
        p=subprocess.run([sys.executable,"-B",str(HERE/"g1_settings_action_join.py"),
                          "--readiness-dir",str(BASE),"--measurement",str(MEASUREMENT)],
                         capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),self.result)
        candidate=HERE/"g1-settings-action-input.json"
        if candidate.exists():self.assertEqual(candidate.read_text(encoding="utf-8"),p.stdout)
    def test_wrong_measured_source_rejected(self):
        with self.assertRaises(ValueError):j.compose(BASE,BASE/"phase-b-cutover-readiness.json")

if __name__=="__main__":unittest.main()
