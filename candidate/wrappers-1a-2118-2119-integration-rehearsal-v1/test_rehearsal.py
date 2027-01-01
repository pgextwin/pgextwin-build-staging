#!/usr/bin/env python3
"""Unit tests for wrappers 1A #2118 + #2119 integration rehearsal candidate."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "rehearsal-manifest.json"
RUNNER_PATH = HERE / "run_rehearsal.py"


class Wrappers2118And2119IntegrationRehearsalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_non_preemption(self):
        m = self.manifest
        self.assertTrue(m["candidateOnly"])
        self.assertFalse(m["ownerSelectionConfirmed"])
        self.assertFalse(m["centralRuntimeReady"])
        self.assertFalse(m["productAcceptance"])
        self.assertFalse(m["formalInclusion"])
        self.assertFalse(m["formalRedistribution"])
        nb = m["nonOverlapBoundaries"]
        self.assertFalse(nb["touchesNoticeOriginalGeneration"])
        self.assertFalse(nb["touchesPr2117"])
        self.assertFalse(nb["preemptsOwnerSelection"])
        self.assertFalse(nb["addsNewDenominatorsOrGates"])

    def test_pinned_commits_and_disjoint_scopes(self):
        p2118 = self.manifest["pinnedInputs"]["pr2118"]
        p2119 = self.manifest["pinnedInputs"]["pr2119"]
        cat = self.manifest["pinnedInputs"]["catalogBaseline"]

        self.assertEqual(p2118["commit"], "4b3da899d891f91cd559bc23f73eb6e1a80c8cc3")
        self.assertEqual(p2119["commit"], "73cae0193f15817683a4f7287ca14cf039d359ff")
        self.assertEqual(cat["commit"], "ea8a8715b4ecfb2584d6df335e077994287a4fce")
        self.assertNotEqual(p2118["stagingPrefix"], p2119["stagingPrefix"])
        self.assertNotEqual(p2118["targetRepository"], p2119["targetRepository"])
        self.assertEqual(self.manifest["coexistenceInvariants"]["expectedTotalConflictCount"], 0)

    def test_notice_and_toolchain_invariants_pinned(self):
        p2118 = self.manifest["pinnedInputs"]["pr2118"]
        self.assertEqual(p2118["expectedUnitTestCount"], 11)
        self.assertEqual(p2118["expectedNotice"]["byteLength"], 185413)
        self.assertEqual(
            p2118["expectedNotice"]["sha256"],
            "99073fcc0ca52459bea64bb4f337a7f92ffe9b8017bab214370c835123a22215",
        )
        self.assertEqual(p2118["expectedNotice"]["crByteCount"], 0)
        self.assertEqual(p2118["expectedToolchain"]["rustToolchain"], "1.97.1")
        self.assertEqual(p2118["expectedToolchain"]["pgrxVersion"], "0.19.2")
        self.assertIn("candidateOnly=true", p2118["expectedPackageInfoRequiredEntries"])
        self.assertIn("centralRuntimeReady=false", p2118["expectedPackageInfoRequiredEntries"])

    def test_fixed_catalog_counts_remain_unchanged(self):
        counts = self.manifest["pinnedInputs"]["catalogBaseline"]["expectedFixedCountsUnchanged"]
        self.assertEqual(
            counts,
            {
                "centralExtensions": 78,
                "centralSlots": 347,
                "externalAndStandalonePackages": 7,
                "totalCatalogPackages": 85,
                "nonIncludedItems": 23,
                "inProgressItems": 2,
            },
        )

    def test_runner_cli_static_and_optional_live_rehearsal(self):
        r1 = subprocess.run(
            [sys.executable, str(RUNNER_PATH)],
            check=True,
            capture_output=True,
            text=True,
        )
        d1 = json.loads(r1.stdout)
        self.assertEqual(d1["staticCheck"], "PASS")
        self.assertEqual(d1["liveRehearsal"], "SKIPPED")
        self.assertEqual(d1["conflictCount"], 0)

        staging_repo = os.environ.get("PGEXTWIN_STAGING_REPO")
        catalog_dir = os.environ.get("PGEXTWIN_CATALOG_DIR")
        if staging_repo and catalog_dir:
            r2 = subprocess.run(
                [
                    sys.executable,
                    str(RUNNER_PATH),
                    "--staging-repo",
                    staging_repo,
                    "--catalog-dir",
                    catalog_dir,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            d2 = json.loads(r2.stdout)
            self.assertEqual(d2["staticCheck"], "PASS")
            self.assertEqual(d2["liveRehearsal"], "PASS")
            self.assertEqual(d2["conflictCount"], 0)
            self.assertEqual(d2["pr2118"]["unitTestsPassed"], 11)
            self.assertEqual(d2["pr2118"]["noticeByteLength"], 185413)
            self.assertEqual(d2["pr2118"]["crByteCount"], 0)
            self.assertTrue(d2["pr2118"]["candidateOnly"])
            self.assertFalse(d2["pr2118"]["ownerSelectionConfirmed"])
            self.assertFalse(d2["pr2118"]["centralRuntimeReady"])
            self.assertEqual(d2["pr2119"]["unitTestsPassed"], 5)
            self.assertEqual(d2["pr2119"]["buildSiteCheck"], "site=check PASS files=55")
            self.assertEqual(
                d2["catalogFixedCountsUnchanged"],
                {
                    "centralExtensions": 78,
                    "centralSlots": 347,
                    "externalAndStandalonePackages": 7,
                    "totalCatalogPackages": 85,
                    "nonIncludedItems": 23,
                    "inProgressItems": 2,
                },
            )


if __name__ == "__main__":
    unittest.main()
