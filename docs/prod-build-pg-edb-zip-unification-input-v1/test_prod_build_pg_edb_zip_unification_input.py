#!/usr/bin/env python3
"""Static verification suite for prod-build-pg-edb-zip-unification-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "prod-build-pg-edb-zip-unification-input.json"
MD_PATH = BASE_DIR / "PROD-BUILD-PG-EDB-ZIP-UNIFICATION-INPUT.md"

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)


class TestProdBuildPgEdbZipUnificationInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_progress(self) -> None:
        self.assertEqual(self.data["bundleId"], "prod-build-pg-edb-zip-unification-input-v1")
        self.assertTrue(self.data["draftOnly"])
        for flag in ("appliedToProduction", "formallyIncluded", "published", "signed", "merged", "sendUpstream", "dispatched"):
            self.assertFalse(self.data[flag], f"{flag} must be False")

        progress = self.data["progressTracking"]
        self.assertEqual(progress["internalDirectInput"], "1/1")
        self.assertEqual(progress["parentPostgreSqlAcquisition"], "3/5")
        self.assertEqual(progress["parentExpectedAfterStagingDispatch"], "4/5")
        self.assertEqual(progress["parentExpectedAfterProdPostBatch"], "5/5")

    def test_overlap_audit_and_prod_anchor(self) -> None:
        ov = self.data["stagingOverlapAudit"]
        self.assertEqual(ov["pr1905"]["head"], "01332c021f2d13310cda96aa32d45104995f415d")
        self.assertEqual(ov["pr1906"]["head"], "86cb9eb84374ac1ce425bf1e7ead0f4d60fb2939")
        self.assertEqual(ov["pr1906"]["dispatchedVerificationRun"], 52455052526)
        self.assertIn(".github/workflows/fleet-rehearsal.yml", ov["overlappingFiles"])
        self.assertIn(".github/workflows/pg_tokenizer-candidate.yml", ov["overlappingFiles"])
        self.assertIn("check_postgresql_update.py", ov["productionConsolidationRule"])

        anchor = self.data["productionRepoAnchor"]
        self.assertEqual(anchor["repository"], "pgextwin/build")
        self.assertEqual(anchor["observedHead"], "0ebbc9fe457fad6b37597a4c4fe38538906c2db8")
        self.assertEqual([m["major"] for m in anchor["currentPinnedMajors"]], [15, 16, 17, 18, 19])

    def test_target_files_procedures_and_bilingual_copy(self) -> None:
        paths = {f["path"] for f in self.data["targetFilesAndDiffPlan"]}
        for required in (
            "metadata/postgresql.json",
            "scripts/resolve-matrix.ps1",
            "scripts/install-postgresql.ps1",
            "scripts/check_postgresql_update.py",
            ".github/workflows/build-extension.yml",
            ".github/workflows/validate.yml",
        ):
            self.assertIn(required, paths)
            self.assertIn(f"`{required}`", self.md_text)

        self.assertGreaterEqual(len(self.data["applyProcedure"]), 5)
        self.assertGreaterEqual(len(self.data["verificationProcedure"]), 4)
        self.assertGreaterEqual(len(self.data["unconfirmedItems"]), 3)
        self.assertTrue(all(u.startswith("未確認:") for u in self.data["unconfirmedItems"]))

        ja = self.data["humanFacingCopy"]["ja"]
        en = self.data["humanFacingCopy"]["en"]
        for key in ("title", "summary", "securityPolicy"):
            self.assertTrue(ja[key].strip())
            self.assertIsNotNone(JA_CHAR_RE.search(ja[key]))
            self.assertTrue(en[key].strip())
            self.assertIsNone(JA_CHAR_RE.search(en[key]))

    def test_public_safety(self) -> None:
        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")



    def test_patch_blueprint_present_and_no_fabricated_sha256(self) -> None:
        bp_path = BASE_DIR / "PROD-BUILD-PATCH-BLUEPRINT.md"
        self.assertTrue(bp_path.is_file())
        bp = bp_path.read_text(encoding="utf-8")
        self.assertIn("scripts/check_postgresql_update.py", bp)
        self.assertIn("Get-FileHash -LiteralPath $zipPath -Algorithm SHA256", bp)
        self.assertIn("--prior $env:PGROOT", bp)
        self.assertNotIn("\ufffd", bp)
        self.assertIsNone(re.search(r"\b[0-9a-fA-F]{64}\b", bp), "Blueprint must not fabricate 64-hex SHA256")
        self.assertIsNone(re.search(r"\b[0-9a-fA-F]{64}\b", self.json_text), "JSON must not fabricate 64-hex SHA256")


if __name__ == "__main__":
    unittest.main(verbosity=2)
