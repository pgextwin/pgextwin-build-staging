import json
import re
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

PACK_DIR = Path(__file__).resolve().parent
SUMMARIES_JSON = PACK_DIR / "central-summaries-ja.json"
TERMS_MD = PACK_DIR / "INTERNAL-TERMS-PLAIN-JA-REPLACEMENT.md"
README_MD = PACK_DIR / "README.md"

CATALOG_COMMIT = "cb0f275a6e00d9f1474246989ea94dcfd1ee63b4"
LOCAL_CATALOG_CACHE = Path("/tmp/catalog_current.json")
LOCAL_NOT_INCLUDED_CACHE = Path("/tmp/catalog_not_included.json")

JA_CHAR_RE = re.compile(r"[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF]")
PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(r"(private-prep|hold48|hold\s*48)", re.IGNORECASE)


def _load_json_with_fallback(cache_path: Path, raw_url: str) -> dict:
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    req = Request(
        raw_url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (compatible; Google-Agent; "
                "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
            )
        },
    )
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


class TestJaTop63SummariesAndPlainTerms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(SUMMARIES_JSON.read_text(encoding="utf-8"))
        cls.terms_text = TERMS_MD.read_text(encoding="utf-8")
        cls.readme_text = README_MD.read_text(encoding="utf-8")

        cls.catalog = _load_json_with_fallback(
            LOCAL_CATALOG_CACHE,
            f"https://raw.githubusercontent.com/pgextwin/catalog/{CATALOG_COMMIT}/registry/current.json",
        )
        cls.not_included = _load_json_with_fallback(
            LOCAL_NOT_INCLUDED_CACHE,
            f"https://raw.githubusercontent.com/pgextwin/catalog/{CATALOG_COMMIT}/site/data/not-included.json",
        )

        providers = {p["id"]: p for p in cls.catalog["providers"]}
        cls.live_central = sorted(
            [
                p
                for p in cls.catalog["packages"]
                if "central"
                in {providers[r["providerId"]]["origin"] for r in p["routes"]}
            ],
            key=lambda p: p["name"],
        )

    def test_exact_63_central_ids_and_order(self):
        items = self.payload["items"]
        self.assertEqual(len(self.live_central), 63)
        self.assertEqual(len(items), 63)
        live_ids = [p["name"] for p in self.live_central]
        pack_ids = [it["id"] for it in items]
        self.assertEqual(pack_ids, live_ids)
        self.assertEqual(len(set(pack_ids)), 63)

    def test_all_63_summaries_japanese_nonempty_and_en_verbatim(self):
        live_map = {p["name"]: p for p in self.live_central}
        for item in self.payload["items"]:
            ext_id = item["id"]
            live_pkg = live_map[ext_id]

            # displayName structure mirrors site/data/not-included.json
            self.assertIn("ja", item["displayName"])
            self.assertIn("en", item["displayName"])
            self.assertEqual(
                item["displayName"]["en"], live_pkg.get("displayName", ext_id)
            )

            en_summary = item["summary"]["en"]
            ja_summary = item["summary"]["ja"]

            # Exact verbatim English match against live registry/current.json
            self.assertEqual(
                en_summary,
                live_pkg.get("summary", ""),
                f"English summary mismatch for {ext_id}",
            )

            # Japanese summary must be non-empty, contain Japanese characters,
            # differ from English, and have no placeholders or bilingual slash leftover
            self.assertIsInstance(ja_summary, str)
            self.assertGreater(len(ja_summary.strip()), 10, f"Too short JA for {ext_id}")
            self.assertRegex(
                ja_summary, JA_CHAR_RE, f"No Japanese characters in {ext_id}"
            )
            self.assertNotEqual(
                ja_summary.strip(),
                en_summary.strip(),
                f"JA summary identical to EN for {ext_id}",
            )
            self.assertNotRegex(
                ja_summary, PLACEHOLDER_RE, f"Placeholder found in {ext_id}"
            )
            self.assertNotIn(
                " / GiSTインデックス",
                ja_summary,
                f"Bilingual slash remnant found in {ext_id}",
            )

    def test_non_included_29_untouched(self):
        self.assertTrue(self.payload["non_included_29_untouched"])
        self.assertEqual(len(self.not_included["items"]), 29)
        central_ids = {it["id"] for it in self.payload["items"]}
        non_included_ids = {it["id"] for it in self.not_included["items"]}
        self.assertEqual(central_ids & non_included_ids, set())

    def test_internal_terms_coverage_and_no_leaks(self):
        required_terms = [
            "中央ビルド収録拡張",
            "セントラルカタログ",
            "署名付きカタログフィード",
            "296 枠",
            "出所情報",
            "外部・スタンドアロンパッケージ",
            "既定でドライラン",
            "インストール許可（grant）",
        ]
        for term in required_terms:
            self.assertIn(term, self.terms_text, f"Missing term in replacement doc: {term}")

        for path in (SUMMARIES_JSON, TERMS_MD, README_MD):
            content = path.read_text(encoding="utf-8")
            self.assertNotRegex(
                content, FORBIDDEN_LEAK_RE, f"Forbidden private/hold leak in {path.name}"
            )


if __name__ == "__main__":
    unittest.main()
