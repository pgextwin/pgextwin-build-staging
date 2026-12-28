import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "external-verification-report-template-manifest.json"


class TestExternalVerificationReportTemplate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_templates_exist_and_sha256_match(self):
        self.assertEqual(len(self.manifest["templates"]), 2)
        for t in self.manifest["templates"]:
            p = PACK_DIR / t["file"]
            self.assertTrue(p.is_file())
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), t["sha256"])

    def test_all_15_checks_present_in_both_languages(self):
        expected_ids = [f"S{s}-{i}" for s in (1, 2, 3) for i in range(1, 6)]
        for t in self.manifest["templates"]:
            text = (PACK_DIR / t["file"]).read_text(encoding="utf-8")
            for cid in expected_ids:
                self.assertIn(f"`{cid}`", text)

    def test_no_fabricated_values_or_private_leaks(self):
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        for t in self.manifest["templates"]:
            text = (PACK_DIR / t["file"]).read_text(encoding="utf-8")
            self.assertNotIn("[x]", text.lower())
            self.assertIsNone(sha256_re.search(text))
            self.assertIsNone(ga4_re.search(text))
            for forbidden in ("clean-candidate", "pgextwin-build-staging", "private-prep", "PERMISSION-"):
                self.assertNotIn(forbidden, text)

    def test_numerator_metadata(self):
        num = self.manifest["numeratorImpact"]
        self.assertEqual(num["externalVerificationReportTemplateBefore"], "0/1")
        self.assertEqual(num["externalVerificationReportTemplateAfter"], "1/1")
        self.assertEqual(num["actualExternalVerificationMaintained"], "0/1")
        self.assertTrue(self.manifest["allRealValuesBlank"])


if __name__ == "__main__":
    unittest.main()
