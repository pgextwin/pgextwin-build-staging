import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "wave-a-direct-apply-manifest.json"


class TestWaveAFinalPolishPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_counts_and_wave_b_exclusion(self):
        self.assertEqual(self.manifest["documentCount"], 6)
        self.assertEqual(self.manifest["placementCount"], 8)
        self.assertEqual(len(self.manifest["placements"]), 8)

        unique_docs = {p["documentId"] for p in self.manifest["placements"]}
        self.assertEqual(
            unique_docs,
            {"changelog-en", "changelog-ja", "docs-hub-en", "docs-hub-ja", "terms-en", "terms-ja"},
        )

        repos = [p["targetRepository"] for p in self.manifest["placements"]]
        self.assertEqual(repos.count("pgextwin/build"), 2)
        self.assertEqual(repos.count("pgextwin/catalog"), 6)

        for p in self.manifest["placements"]:
            self.assertNotIn("privacy", p["targetPath"])
            self.assertNotIn("privacy", p["documentId"])

    def test_sha256_and_genuine_date_applied(self):
        for p in self.manifest["placements"]:
            src = PACK_DIR / p["polishedSourceFile"]
            self.assertTrue(src.is_file(), f"Missing {src}")
            raw = src.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), p["sha256"])

            text = raw.decode("utf-8")
            self.assertIn("2026-12-28", text)
            for resolved_tok in ("{{RELEASE_DATE}}", "{{REVIEW_DATE}}", "{{EFFECTIVE_DATE}}"):
                self.assertNotIn(resolved_tok, text)

    def test_unissued_tokens_and_no_ga4_fabrication(self):
        token_re = re.compile(r"\{\{[A-Z0-9_]+\}\}")
        ga4_id_re = re.compile(r"\bG-[A-Z0-9]{6,}\b")
        for p in self.manifest["placements"]:
            text = (PACK_DIR / p["polishedSourceFile"]).read_text(encoding="utf-8")
            found = sorted(set(token_re.findall(text)))
            self.assertEqual(found, sorted(p["remainingUnissuedTokens"]))
            self.assertNotIn("{{GA_ID}}", text)
            self.assertIsNone(ga4_id_re.search(text))
            self.assertNotIn("clean-candidate", text)
            self.assertNotIn("pgextwin-build-staging", text)

        terms_entries = [p for p in self.manifest["placements"] if p["documentId"].startswith("terms-")]
        self.assertEqual(len(terms_entries), 2)
        for p in terms_entries:
            self.assertTrue(p["zeroRemainingTokens"])
            self.assertEqual(p["remainingUnissuedTokens"], [])

    def test_build_vs_catalog_changelog_links_preserved(self):
        build_en = (PACK_DIR / "files/build/CHANGELOG.md").read_text(encoding="utf-8")
        catalog_en = (PACK_DIR / "files/catalog/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("[CONTRIBUTING.md](CONTRIBUTING.md)", build_en)
        self.assertIn("[CONTRIBUTING.md](https://github.com/pgextwin/build/blob/main/CONTRIBUTING.md)", catalog_en)

        build_ja = (PACK_DIR / "files/build/CHANGELOG_ja.md").read_text(encoding="utf-8")
        catalog_ja = (PACK_DIR / "files/catalog/CHANGELOG_ja.md").read_text(encoding="utf-8")
        self.assertIn("[CONTRIBUTING_ja.md](CONTRIBUTING_ja.md)", build_ja)
        self.assertIn("[CONTRIBUTING_ja.md](https://github.com/pgextwin/build/blob/main/CONTRIBUTING_ja.md)", catalog_ja)


if __name__ == "__main__":
    unittest.main()
