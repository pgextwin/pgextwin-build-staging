import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


class TestCatalogFinalIntegrationRehearsal(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((DIR / "mechanical-reconciliation.json").read_text(encoding="utf-8"))

    def test_all_assertions_pass(self):
        assertions = self.report["assertions"]
        self.assertEqual(len(assertions), 16)
        for key, val in assertions.items():
            self.assertTrue(val, f"Assertion failed: {key}")

    def test_zero_conflicts_and_pr2109_conflict_resolved_by_pr2110(self):
        self.assertEqual(self.report["totalConflicts"], 0)
        self.assertFalse(self.report["resolutionRequired"])
        self.assertTrue(self.report["pr2109Comparison"]["resolvedByUsingPr2110"])
        seq = self.report["applicationSequence"]
        self.assertEqual([s["pr"] for s in seq[:4]], [2105, 2106, 2110, 2107])
        for step in seq[:4]:
            self.assertEqual(step["applyResult"], "CLEAN_OK")
            self.assertEqual(step["conflicts"], 0)

    def test_python_and_dotnet_results(self):
        tr = self.report["testResults"]
        self.assertTrue(all(tr["workflowYamlValidation"].values()))
        self.assertEqual(tr["pythonRegistryV1Tests"]["passed"], 41)
        self.assertEqual(tr["pythonRegistryV1Tests"]["failed"], 0)
        self.assertEqual(tr["pythonRegistryV1Tests"]["pairDeliveryPassed"], 7)
        self.assertEqual(tr["unsignedFeedCompile"]["items"], 369)
        dn = tr["dotnetCliTests"]
        self.assertEqual(dn["installPlanFalse"]["exactFixturePassed"], 36)
        self.assertEqual(dn["installPlanFalse"]["exactRosterSlots"], 369)
        self.assertEqual(dn["installPlanFalse"]["exactRosterAliasSlots"], 10)
        self.assertEqual(dn["installPlanFalse"]["contractChecksPassed"], 1127)
        self.assertEqual(dn["installPlanTrue"]["exactFixturePassed"], 36)
        self.assertEqual(dn["installPlanTrue"]["exactRosterSlots"], 369)
        self.assertEqual(dn["installPlanTrue"]["exactRosterAliasSlots"], 10)
        self.assertEqual(dn["installPlanTrue"]["contractChecksPassed"], 274)

    def test_site_369_links_and_52_switcher_and_defects(self):
        sv = self.report["testResults"]["siteVerification"]
        self.assertEqual(sv["languageSwitcher"]["totalPages"], 52)
        self.assertEqual(sv["languageSwitcher"]["mismatches"], [])
        self.assertEqual(sv["jaUnlocalizedLinks"], [])
        self.assertTrue(sv["rootIndexStyled"])
        self.assertFalse(sv["pagesDeployOverwritesRoot"])
        for lang in ("en", "ja"):
            d = sv[lang]
            self.assertEqual(d["official_first_links_present"], 369)
            self.assertEqual(d["official_first_links_missing"], 0)
            self.assertEqual(d["index_install_total"], 79)
            self.assertEqual(d["install_mismatches"], [])
            self.assertEqual(d["index_proof_dir_count"], 0)
            self.assertEqual(d["cli_proof_dir_count"], 0)
            self.assertEqual(d["external_by_pg"], {"15": 5, "16": 5, "17": 5, "18": 6, "19": 2})
            self.assertEqual(d["default_counts"], {"shown": 85, "central": 78, "external": 7})


if __name__ == "__main__":
    unittest.main()
