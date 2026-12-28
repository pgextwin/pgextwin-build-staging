import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "cli-v1.0-release-notes-direct-apply-manifest.json"


class TestCliV10ReleaseNotesPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_files_exist_and_sha256_match(self):
        self.assertEqual(len(self.manifest["files"]), 3)
        for entry in self.manifest["files"]:
            p = PACK_DIR / entry["path"]
            self.assertTrue(p.is_file())
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), entry["sha256"])

    def test_required_facts_and_1_1_install_separation(self):
        combined = (PACK_DIR / "files/catalog/docs/releases/cli-v1.0.0.md").read_text(encoding="utf-8")
        for marker in (
            "63 extensions across 296 slots",
            "63 拡張・296 枠",
            "PostgreSQL 15–19",
            "PostgreSQL 15〜19",
            "pgextwin.catalog.feed/v1",
            "https://pgextwin.github.io/catalog/feed/v1/current.json",
            "CLI 1.1",
            "pgextwin list",
            "pgextwin download",
            "pgextwin verify",
        ):
            self.assertIn(marker, combined)

    def test_unconfirmed_placeholders_preserved_and_no_fabrication(self):
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        for entry in self.manifest["files"]:
            text = (PACK_DIR / entry["path"]).read_text(encoding="utf-8")
            for tok in ("{{RELEASE_DATE}}", "{{CLI_SHA256}}", "{{SIGNED_CATALOG_SHA256}}"):
                self.assertIn(tok, text)
            self.assertIsNone(sha256_re.search(text))
            self.assertIsNone(ga4_re.search(text))
            for forbidden in ("clean-candidate", "pgextwin-build-staging", "private-prep", "PERMISSION-"):
                self.assertNotIn(forbidden, text)

    def test_numerator_metadata(self):
        num = self.manifest["numeratorImpact"]
        self.assertEqual(num["cliV1ReleaseNotesDirectApplyBefore"], "0/1")
        self.assertEqual(num["cliV1ReleaseNotesDirectApplyAfter"], "1/1")
        self.assertFalse(num["actualGitHubReleaseCreated"])


if __name__ == "__main__":
    unittest.main()
