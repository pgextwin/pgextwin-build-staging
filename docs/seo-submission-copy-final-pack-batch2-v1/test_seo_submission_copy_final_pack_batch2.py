import json
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


PACK_DIR = Path(__file__).resolve().parent
README_PATH = PACK_DIR / "README.md"
GSC_PATH = PACK_DIR / "SEO-1-GOOGLE-SEARCH-CONSOLE-SUBMISSION-FINAL.md"
BING_PATH = PACK_DIR / "SEO-2-BING-WEBMASTER-TOOLS-SUBMISSION-FINAL.md"
GA4_PATH = PACK_DIR / "SEO-3-GOOGLE-ANALYTICS-GA4-SUBMISSION-FINAL.md"
MANIFEST_PATH = PACK_DIR / "seo-submission-copy-final-batch2-manifest.json"


def extract_fenced_blocks(markdown: str, lang: str) -> list[str]:
    pattern = re.compile(rf"```{re.escape(lang)}\n(.*?)\n```", re.DOTALL)
    return pattern.findall(markdown)


class TestSeoSubmissionCopyFinalPackBatch2(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.gsc = GSC_PATH.read_text(encoding="utf-8")
        cls.bing = BING_PATH.read_text(encoding="utf-8")
        cls.ga4 = GA4_PATH.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_gsc_verification_snippets_and_placeholders(self) -> None:
        for token in (
            "{{SITE_BASE_URL}}",
            "{{SITEMAP_URL}}",
            "{{GSC_VERIFY_TOKEN}}",
            "google-site-verification: google{{GSC_VERIFY_TOKEN}}.html",
            '<meta name="google-site-verification" content="{{GSC_VERIFY_TOKEN}}" />',
            "日本語オーナー確認ガイド",
        ):
            self.assertIn(token, self.gsc)

    def test_bing_xml_valid_and_gsc_import_primary(self) -> None:
        xml_blocks = extract_fenced_blocks(self.bing, "xml")
        self.assertEqual(len(xml_blocks), 1, "Bing pack must include 1 BingSiteAuth.xml block")
        root = ET.fromstring(xml_blocks[0])
        self.assertEqual(root.tag, "users")
        user_elem = root.find("user")
        self.assertIsNotNone(user_elem)
        self.assertEqual(user_elem.text, "{{BING_VERIFY_TOKEN}}")
        self.assertIn("Import your sites from GSC", self.bing)
        self.assertIn('<meta name="msvalidate.01" content="{{BING_VERIFY_TOKEN}}" />', self.bing)
        self.assertIn("日本語オーナー確認ガイド", self.bing)

    def test_ga4_gtag_disclosure_and_no_fabricated_measurement_id(self) -> None:
        for token in (
            "{{GA_MEASUREMENT_ID}}",
            "{{SITE_BASE_URL}}",
            "{{PRIVACY_POLICY_URL}}",
            "https://www.googletagmanager.com/gtag/js?id={{GA_MEASUREMENT_ID}}",
            "gtag('config', '{{GA_MEASUREMENT_ID}}');",
            "### Website Analytics",
            "### アクセス解析について",
            "#1614",
        ):
            self.assertIn(token, self.ga4)

        # Ensure no real GA4 Measurement ID (G- followed by 10 real alphanumeric chars, excluding XXXXXXXXXX example) was fabricated.
        matches = re.findall(r"\bG-[A-Z0-9]{10}\b", self.ga4)
        for m in matches:
            self.assertEqual(m, "G-XXXXXXXXXX", f"Unexpected real-looking GA4 ID: {m}")

    def test_manifest_cumulative_6_of_6_and_real_numerators_unchanged(self) -> None:
        self.assertFalse(self.manifest["external_submitted"])
        self.assertEqual(len(self.manifest["prepared_channels"]), 3)
        for ch in self.manifest["prepared_channels"]:
            self.assertTrue(ch["ready"])
            self.assertFalse(ch["submitted"])

        mv = self.manifest["numerator_movement"]
        self.assertEqual(mv["seo_submission_copy_ready_before"], "3/6")
        self.assertEqual(mv["seo_submission_copy_ready_after"], "6/6")
        self.assertEqual(len(mv["batch1_channels"]), 3)
        self.assertEqual(len(mv["batch2_channels"]), 3)

        unchanged = self.manifest["real_process_numerators_unchanged"]
        self.assertEqual(unchanged["seo_external_measures_executed"], "0/6")
        self.assertEqual(unchanged["g1_exact_target_final_confirmation"], "0/1")
        self.assertEqual(unchanged["phase_b_repos"], "0/2")
        self.assertEqual(unchanged["upstream_approval"], "0/79")
        self.assertEqual(unchanged["upstream_sent"], "0/79")


if __name__ == "__main__":
    unittest.main()
