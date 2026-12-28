import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "wave-b-direct-apply-manifest.json"


class TestWaveBFinalPolishPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_exact_2_docs_2_placements_and_sha256(self):
        self.assertEqual(self.manifest["documentCount"], 2)
        self.assertEqual(self.manifest["placementCount"], 2)
        placements = self.manifest["placements"]
        self.assertEqual(len(placements), 2)
        self.assertEqual({p["documentId"] for p in placements}, {"privacy-en", "privacy-ja"})
        for p in placements:
            self.assertEqual(p["targetRepository"], "pgextwin/catalog")
            src = PACK_DIR / p["polishedSourceFile"]
            self.assertTrue(src.is_file())
            self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(), p["sha256"])

    def test_required_placeholders_preserved_and_no_fabrication(self):
        token_re = re.compile(r"\{\{[A-Z0-9_]+\}\}")
        ga4_id_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        for p in self.manifest["placements"]:
            text = (PACK_DIR / p["polishedSourceFile"]).read_text(encoding="utf-8")
            found = sorted(set(token_re.findall(text)))
            self.assertEqual(found, ["{{EFFECTIVE_DATE}}", "{{GA_ID}}"])
            self.assertIsNone(ga4_id_re.search(text))
            for forbidden in (
                "{{PRIVACY_CONTACT_EMAIL}}",
                "{{SITE_BASE_URL}}",
                "clean-candidate",
                "pgextwin-build-staging",
                "private-prep",
                "PERMISSION-",
            ):
                self.assertNotIn(forbidden, text)

    def test_policy_alignment_en_and_ja(self):
        en = (PACK_DIR / "files/catalog/site/en/docs/privacy.md").read_text(encoding="utf-8")
        ja = (PACK_DIR / "files/catalog/site/ja/docs/privacy.md").read_text(encoding="utf-8")
        self.assertIn("https://pgextwin.github.io/catalog", en)
        self.assertIn("https://pgextwin.github.io/catalog", ja)
        self.assertIn("GitHub Discussions", en)
        self.assertIn("GitHub Discussions", ja)
        self.assertIn("GitHub Private Vulnerability Reporting", en)
        self.assertIn("GitHub Private Vulnerability Reporting", ja)
        self.assertIn("No personal email address is published", en)
        self.assertIn("個人メールアドレスは非公開", ja)

    def test_numerator_metadata(self):
        num = self.manifest["numeratorImpact"]
        self.assertEqual(num["currentCandidateAppliedDocuments"], "60/68")
        self.assertEqual(num["currentCandidateAppliedPlacements"], "74/84")
        self.assertEqual(num["afterWaveADocuments"], "66/68")
        self.assertEqual(num["afterWaveAPlacements"], "82/84")
        self.assertEqual(num["afterWaveBDocuments"], "68/68")
        self.assertEqual(num["afterWaveBPlacements"], "84/84")
        self.assertEqual(num["cleanProductionAppliedDocumentsMaintained"], "0/68")


if __name__ == "__main__":
    unittest.main()
