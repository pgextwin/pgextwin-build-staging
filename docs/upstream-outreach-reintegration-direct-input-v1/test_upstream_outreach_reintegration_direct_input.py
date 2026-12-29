#!/usr/bin/env python3
"""Static tests verifying upstream outreach reintegration direct input (24/79 unchanged)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "upstream-outreach-reintegration-direct-input.json"
MD_PATH = BASE_DIR / "UPSTREAM-OUTREACH-REINTEGRATION-DIRECT-INPUT.md"
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")


class TestUpstreamOutreachReintegrationDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_anchors_and_unchanged_24_of_79(self) -> None:
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["catalogRepoModified"])
        self.assertFalse(self.data["buildRepoModified"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["upstreamSent"])
        self.assertFalse(self.data["newPublicCopyDrafted"])
        self.assertFalse(self.data["privateMasterTranscribed"])
        self.assertFalse(self.data["newDenominatorsOrGatesAdded"])

        prog = self.data["progressTracking"]
        self.assertEqual(prog["internalReintegrationDirectInput"], "1/1")
        self.assertEqual(prog["parentUpstreamApproved"], "24/79")
        self.assertEqual(prog["parentUpstreamSent"], "24/79")
        b = prog["parentBucketsUnchanged"]
        self.assertEqual(b["sent_ready"] + b["remaining_defer"] + b["remaining_watch"] + b["remaining_hold"], 79)
        self.assertEqual(b["total"], 79)

        anchors = self.data["sourceAnchors"]
        self.assertEqual(anchors["base79ApprovalPack"]["pr"], 1092)
        self.assertEqual(anchors["base79ApprovalPack"]["head"], "277b1be364247637476dc243ad9f0679f4c21434")
        self.assertEqual(anchors["preReleaseDecisionPack"]["head"], "24034b6ae70f57b1dbdb30b10213b7300038d98d")

    def test_five_tracks_and_complete_lookup_matrix(self) -> None:
        tracks = self.data["releasePrepPremiseChanges"]
        self.assertEqual(
            [t["trackId"] for t in tracks],
            ["step1-pg-statsinfo", "step2-group-b", "step3-group-c1", "step4-group-a", "step5-odbc-fdw"],
        )
        for t in tracks:
            self.assertTrue(t["replacementSlotsInBase79"])

        table = self.data["decisionLookupTable"]
        keys = {(r["bucket"], r["decision"]) for r in table}
        self.assertIn(("ready_sent_24", "ANY"), keys)
        for bucket in ("defer", "watch", "hold"):
            for dec in ("include", "defer", "skip"):
                self.assertIn((bucket, dec), keys)
        # Verify ready_sent_24 is strictly blocked from resend
        ready_row = next(r for r in table if r["bucket"] == "ready_sent_24")
        self.assertFalse(ready_row["canSend"])

    def test_pre_send_checklist_covers_dedup_and_24_reconciliation(self) -> None:
        checks = self.data["preSendChecklist"]
        self.assertEqual([c["id"] for c in checks], ["PS-01", "PS-02", "PS-03", "PS-04", "PS-05"])
        joined = " ".join(c["check"] for c in checks)
        self.assertIn("24/24", joined)
        self.assertIn("79", joined)
        self.assertIn("#1092", joined)

    def test_public_safety_and_no_mojibake(self) -> None:
        for label, text in (("json", self.json_text), ("md", self.md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main()
