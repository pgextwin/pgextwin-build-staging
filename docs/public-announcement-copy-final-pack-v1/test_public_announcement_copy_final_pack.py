import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "announcement-copy-final-manifest.json"


class TestPublicAnnouncementCopyFinalPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_four_announcements_and_sha256(self):
        anns = self.manifest["announcements"]
        self.assertEqual(len(anns), 4)
        self.assertEqual(
            {a["file"] for a in anns},
            {"DISCUSSION-EN.md", "DISCUSSION-JA.md", "SHORT-EN.md", "SHORT-JA.md"},
        )
        for a in anns:
            p = PACK_DIR / a["file"]
            self.assertTrue(p.is_file())
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), a["sha256"])

    def test_verified_facts_present_in_all_four(self):
        for a in self.manifest["announcements"]:
            text = (PACK_DIR / a["file"]).read_text(encoding="utf-8")
            self.assertIn("63", text)
            self.assertIn("296", text)
            self.assertIn("15", text)
            self.assertIn("19", text)
            self.assertIn("list", text)
            self.assertIn("download", text)
            self.assertIn("verify", text)
            self.assertIn("pgextwin.catalog.feed/v1", text)
            self.assertIn("29", text)
            self.assertIn("https://pgextwin.github.io/catalog", text)

    def test_unconfirmed_placeholders_preserved_and_no_fabrication(self):
        ga4_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        for a in self.manifest["announcements"]:
            text = (PACK_DIR / a["file"]).read_text(encoding="utf-8")
            self.assertIn("{{CUTOVER_DATE}}", text)
            self.assertIn("{{OFFICIAL_RELEASE_URL}}", text)
            self.assertNotIn("2026-12-28", text)
            self.assertIsNone(ga4_re.search(text))
            self.assertNotIn("clean-candidate", text)
            self.assertNotIn("pgextwin-build-staging", text)

        self.assertIn("{{GA_MEASUREMENT_ID}}", self.manifest["unconfirmedPlaceholdersPreserved"])

    def test_short_announcements_concise_and_numerator(self):
        short_en = (PACK_DIR / "SHORT-EN.md").read_text(encoding="utf-8").strip()
        short_ja = (PACK_DIR / "SHORT-JA.md").read_text(encoding="utf-8").strip()
        self.assertLessEqual(len(short_en), 360)
        self.assertLessEqual(len(short_ja), 260)

        num = self.manifest["numeratorImpact"]
        self.assertEqual(num["announcementCopyReadyBefore"], "0/4")
        self.assertEqual(num["announcementCopyReadyAfter"], "4/4")
        self.assertFalse(num["officialPublicationExecuted"])


if __name__ == "__main__":
    unittest.main()
