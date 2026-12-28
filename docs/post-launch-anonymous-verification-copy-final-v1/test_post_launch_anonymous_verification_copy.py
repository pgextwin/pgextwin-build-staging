import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "anonymous-verification-copy-manifest.json"


class TestPostLaunchAnonymousVerificationCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_six_bilingual_guides_and_sha256(self):
        guides = self.manifest["guides"]
        self.assertEqual(len(guides), 6)
        self.assertEqual(
            {g["file"] for g in guides},
            {
                "STAGE1-SITE-README-VERIFY-EN.md",
                "STAGE1-SITE-README-VERIFY-JA.md",
                "STAGE2-RELEASE-FEED-VERIFY-EN.md",
                "STAGE2-RELEASE-FEED-VERIFY-JA.md",
                "STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-EN.md",
                "STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-JA.md",
            },
        )
        for g in guides:
            p = PACK_DIR / g["file"]
            self.assertTrue(p.is_file())
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), g["sha256"])

    def test_no_fabricated_ids_or_hashes_or_private_leaks(self):
        ga4_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        for g in self.manifest["guides"]:
            text = (PACK_DIR / g["file"]).read_text(encoding="utf-8")
            self.assertIsNone(ga4_re.search(text))
            self.assertIsNone(sha256_re.search(text))
            for forbidden in ("clean-candidate", "pgextwin-build-staging", "private-prep", "PERMISSION-"):
                self.assertNotIn(forbidden, text)

    def test_stage_specific_requirements_and_cli_contract(self):
        s1_en = (PACK_DIR / "STAGE1-SITE-README-VERIFY-EN.md").read_text(encoding="utf-8")
        s1_ja = (PACK_DIR / "STAGE1-SITE-README-VERIFY-JA.md").read_text(encoding="utf-8")
        self.assertIn("{{GA_ID}}", s1_en)
        self.assertIn("{{GA_ID}}", s1_ja)
        self.assertIn("29/29", s1_en)
        self.assertIn("29/29", s1_ja)

        s2_en = (PACK_DIR / "STAGE2-RELEASE-FEED-VERIFY-EN.md").read_text(encoding="utf-8")
        s2_ja = (PACK_DIR / "STAGE2-RELEASE-FEED-VERIFY-JA.md").read_text(encoding="utf-8")
        for txt in (s2_en, s2_ja):
            self.assertIn("{{CLI_SHA256}}", txt)
            self.assertIn("{{SIGNED_FEED_URL}}", txt)
            self.assertIn("pgextwin.catalog.feed/v1", txt)

        s3_en = (PACK_DIR / "STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-EN.md").read_text(encoding="utf-8")
        s3_ja = (PACK_DIR / "STAGE3-WINDOWS-FRESH-INSTALL-GUIDE-JA.md").read_text(encoding="utf-8")
        for txt in (s3_en, s3_ja):
            self.assertIn("pgextwin list", txt)
            self.assertIn("pgextwin download", txt)
            self.assertIn("pgextwin verify", txt)
            self.assertIn("CREATE EXTENSION", txt)
            self.assertIn("DROP EXTENSION", txt)

    def test_pivot_metadata_references_1663_and_1665(self):
        self.assertIn(1663, self.manifest["alignedWithPrs"])
        self.assertIn(1665, self.manifest["alignedWithPrs"])
        self.assertEqual(self.manifest["actualExternalSeoMaintained"], "0/6")
        self.assertEqual(self.manifest["actualExternalVerificationMaintained"], "0/1")


if __name__ == "__main__":
    unittest.main()
