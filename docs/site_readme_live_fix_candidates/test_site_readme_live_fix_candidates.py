import json
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestSiteReadmeLiveFixCandidates(unittest.TestCase):
    def test_replacement_json_structure_and_counts(self):
        data = json.loads(
            (BASE_DIR / "site-docs-relative-link-replacements.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(data["target_repo"], "pgextwin/catalog")
        self.assertEqual(data["total_occurrences"], 56)
        self.assertEqual(len(data["replacements"]), 10)
        self.assertEqual(data["affected_file_count"], len(data["affected_files"]))
        self.assertEqual(len(data["affected_files"]), 26)
        for item in data["replacements"]:
            self.assertTrue(item["from"].startswith("(../../../"))
            self.assertTrue(
                item["to"].startswith("(https://github.com/pgextwin/catalog/blob/main/")
            )
            self.assertEqual(item["target_http_status"], 200)

    def test_build_readme_en_ja_clickable_links(self):
        en = (BASE_DIR / "build-readme-en.md").read_text(encoding="utf-8")
        ja = (BASE_DIR / "build-readme-ja.md").read_text(encoding="utf-8")
        for token in (
            "[SECURITY.md](SECURITY.md)",
            "[SUPPORT.md](SUPPORT.md)",
            "[Documentation Hub](https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md)",
            "[Catalog Site](https://pgextwin.github.io/catalog/en/)",
        ):
            self.assertIn(token, en)
        for token in (
            "[SECURITY_ja.md](SECURITY_ja.md)",
            "[SUPPORT_ja.md](SUPPORT_ja.md)",
            "[ドキュメントハブ](https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md)",
            "[カタログサイト](https://pgextwin.github.io/catalog/ja/)",
        ):
            self.assertIn(token, ja)

    def test_catalog_readme_sections_symmetry(self):
        text = (BASE_DIR / "catalog-readme-sections-en-ja.md").read_text(
            encoding="utf-8"
        )
        for token in (
            "## Local checks",
            "## License",
            "## ローカル確認",
            "## ライセンス",
            "(tools/registry-v1/README.md)",
            "(THIRD-PARTY-NOTICES.md)",
        ):
            self.assertIn(token, text)

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = (
            "private-prep",
            "hold48",
            "noindex",
            "private preview",
            "G-XXXXXXXX",
        )
        for path in BASE_DIR.iterdir():
            if path.suffix in (".md", ".json"):
                content = path.read_text(encoding="utf-8")
                if path.name == "README.md":
                    # README.md explicitly documents the stale-pattern check list
                    continue
                for word in forbidden:
                    self.assertNotIn(word, content, f"Unexpected {word!r} in {path.name}")


if __name__ == "__main__":
    unittest.main()
