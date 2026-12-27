#!/usr/bin/env python3
"""Automated tests for pre_cutover_settings_audit (3 remaining pre-cutover pillars)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pre_cutover_settings_audit import audit_snapshot_and_runbook

BASE_DIR = Path(__file__).resolve().parent
LIVE_SNAPSHOT = BASE_DIR / "live-settings-snapshot.json"
LIVE_RUNBOOK = BASE_DIR / "phase-b-cutover-rollback-runbook.md"


class TestPreCutoverSettingsAudit(unittest.TestCase):
    def test_live_snapshot_and_runbook_measure_all_three_pillars(self) -> None:
        result = audit_snapshot_and_runbook(LIVE_SNAPSHOT, LIVE_RUNBOOK)
        self.assertTrue(result["readOnlyObservation"])
        self.assertFalse(result["settingsModified"])
        self.assertEqual(result["measuredPillarCount"], 3)
        self.assertTrue(all(result["pillarsMeasured"].values()))
        self.assertTrue(result["rollbackRunbook"]["ok"])
        self.assertEqual(result["rollbackRunbook"]["missingTokens"], [])
        self.assertTrue(result["rollbackRunbook"]["sequenceOrdered"])

    def test_settings_handover_gaps_captured_accurately(self) -> None:
        result = audit_snapshot_and_runbook(LIVE_SNAPSHOT, LIVE_RUNBOOK)
        gap_keys = {(g["pair"], g["field"]) for g in result["settingsHandoverGaps"]}
        # Both build and catalog candidates currently differ in description, homepage, topics, hasWiki.
        for pair in ("build", "catalog"):
            self.assertIn((pair, "description"), gap_keys)
            self.assertIn((pair, "homepage"), gap_keys)
            self.assertIn((pair, "topics"), gap_keys)
            self.assertIn((pair, "hasWiki"), gap_keys)
            # Discussions and Private Vulnerability Reporting are currently false on both sides.
            self.assertNotIn((pair, "hasDiscussions"), gap_keys)
            self.assertNotIn((pair, "privateVulnerabilityReporting"), gap_keys)

    def test_pages_actions_branch_protection_gaps_captured_accurately(self) -> None:
        result = audit_snapshot_and_runbook(LIVE_SNAPSHOT, LIVE_RUNBOOK)
        infra_keys = {(g["pair"], g["field"]) for g in result["infraHandoverGaps"]}
        # catalog candidate lacks Pages workflow & main branch protection.
        self.assertIn(("catalog", "pages"), infra_keys)
        self.assertIn(("catalog", "branchProtectionMain"), infra_keys)
        # build candidate lacks main branch protection, 2 active rulesets, and differs in Actions PR approval.
        self.assertIn(("build", "branchProtectionMain"), infra_keys)
        self.assertIn(("build", "rulesets"), infra_keys)
        self.assertIn(("build", "actions"), infra_keys)

    def test_rejects_snapshot_claiming_settings_modified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = json.loads(LIVE_SNAPSHOT.read_text(encoding="utf-8"))
            bad["settingsModified"] = True
            bad_path = Path(tmp) / "bad.json"
            bad_path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_snapshot_and_runbook(bad_path, LIVE_RUNBOOK)

    def test_detects_missing_steps_or_wrong_order_in_runbook(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            broken_runbook = Path(tmp) / "broken.md"
            broken_runbook.write_text("Step 3 before Step 1\n", encoding="utf-8")
            result = audit_snapshot_and_runbook(LIVE_SNAPSHOT, broken_runbook)
            self.assertFalse(result["rollbackRunbook"]["ok"])
            self.assertFalse(result["rollbackRunbook"]["sequenceOrdered"])
            self.assertEqual(result["measuredPillarCount"], 2)


if __name__ == "__main__":
    unittest.main()
