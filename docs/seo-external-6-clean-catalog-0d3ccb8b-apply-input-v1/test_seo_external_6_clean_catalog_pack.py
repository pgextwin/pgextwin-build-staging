import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestSeoExternal6CleanCatalogPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "seo-external-6-clean-catalog-apply-manifest.json").read_text(encoding="utf-8")
        )

    def test_clean_catalog_pin_and_dedup_refs(self):
        target = self.manifest["targetCleanCatalog"]
        self.assertEqual(target["repository"], "pgextwin/catalog-clean-candidate")
        self.assertEqual(target["repositoryId"], 1512723737)
        self.assertEqual(target["headSha"], "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7")
        self.assertFalse(target["measuredSiteBaseline"]["hasRobotsTxt"])
        self.assertFalse(target["measuredSiteBaseline"]["hasSitemapXml"])

        dedup = self.manifest["deduplicationReferences"]
        self.assertEqual(dedup["pr1093"]["prNumber"], 1093)
        self.assertEqual(dedup["pr1093"]["headSha"], "f01e0a9bb603aee3a433fff3849df1dbf6087558")
        self.assertEqual(dedup["pr1292"]["prNumber"], 1292)
        self.assertEqual(dedup["pr1292"]["headSha"], "6f44459edcc1a0474254fa57486c5130f4a91944")

    def test_six_channels_present_and_zero_external_execution(self):
        num = self.manifest["numeratorState"]
        self.assertEqual(num["currentSubmitted"], "0/6")
        self.assertEqual(num["postApplyAndExternalExecutionExpected"], "6/6")
        self.assertFalse(num["thisPrAdvancesNumerator"])
        self.assertFalse(num["externalSubmitted"])
        self.assertEqual(num["newGatesAdded"], 0)
        self.assertEqual(num["newDenominatorsAdded"], 0)

        channels = self.manifest["channels"]
        self.assertEqual(len(channels), 6)
        ids = [c["id"] for c in channels]
        self.assertEqual(
            ids,
            ["search_console", "bing_webmaster", "winget", "scoop", "awesome_postgres", "analytics"],
        )
        for ch in channels:
            self.assertFalse(ch["externalSubmitted"])
            self.assertFalse(ch["fabricatedId"])
            for k, v in ch["undeterminedFields"].items():
                self.assertIsNone(v, f"Undetermined field {k} in {ch['id']} must be None (no fabrication)")

    def test_site_apply_files_valid_and_noindex_safe(self):
        robots = (PACK_DIR / "site-apply/robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: {{SITE}}sitemap.xml", robots)

        sitemap_text = (PACK_DIR / "site-apply/sitemap.xml").read_text(encoding="utf-8")
        root = ET.fromstring(sitemap_text)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [el.text for el in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(locs, ["{{SITE}}en/", "{{SITE}}ja/"])

        for lang in ("en", "ja"):
            html = (PACK_DIR / f"site-apply/head-seo-snippet-{lang}.html").read_text(encoding="utf-8")
            self.assertIn('<meta name="robots" content="noindex">', html)
            self.assertIn(f'<link rel="canonical" href="{{{{SITE}}}}{lang}/">', html)
            self.assertIn("application/ld+json", html)
            self.assertIn("{{GOOGLE_SITE_VERIFICATION}}", html)
            self.assertIn("{{BING_MSVALIDATE_01}}", html)
            self.assertIn("{{GA_ID}}", html)
            # Ensure no real GA4 measurement ID (G-XXXXXXXXXX) is fabricated
            self.assertIsNone(re.search(r"G-[A-Z0-9]{8,}", html))

    def test_external_drafts_valid_and_unfabricated(self):
        scoop = json.loads((PACK_DIR / "external-drafts/scoop/pgextwin.json").read_text(encoding="utf-8"))
        self.assertEqual(scoop["version"], "{{VERSION}}")
        self.assertEqual(scoop["architecture"]["64bit"]["hash"], "{{SHA256}}")
        self.assertEqual(scoop["bin"], "pgextwin.exe")

        for fname in (
            "pgextwin.pgextwin.yaml",
            "pgextwin.pgextwin.installer.yaml",
            "pgextwin.pgextwin.locale.en-US.yaml",
        ):
            text = (PACK_DIR / "external-drafts/winget" / fname).read_text(encoding="utf-8")
            self.assertIn("PackageIdentifier: pgextwin.pgextwin", text)
            self.assertIn("ManifestVersion: 1.6.0", text)
            # Ensure no 64-hex SHA-256 is fabricated in winget manifests
            self.assertIsNone(re.search(r"InstallerSha256:\s*[0-9a-fA-F]{64}", text))

        awesome = (PACK_DIR / "external-drafts/awesome-postgres/pr-draft.md").read_text(encoding="utf-8")
        self.assertIn("dhamaniasad/awesome-postgres", awesome)
        self.assertIn("{{CATALOG_URL}}", awesome)

    def test_all_referenced_files_exist(self):
        for ch in self.manifest["channels"]:
            for rel in ch.get("draftFiles", []):
                self.assertTrue((PACK_DIR / rel).is_file(), f"Missing draft file: {rel}")


if __name__ == "__main__":
    unittest.main()
