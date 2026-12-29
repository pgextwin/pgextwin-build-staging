import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "structured-data-jsonld-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "STRUCTURED-DATA-JSONLD-41-EN-JA-V1.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
    r"private-prep",
    r"私的マスタ",
]


class TestStructuredDataJsonLd41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_counts_41_82(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        entries = d["entries"]
        self.assertEqual(len(entries), 41)
        uids = [e["unitId"] for e in entries]
        self.assertEqual(len(uids), len(set(uids)))
        groups = Counter(e["group"] for e in entries)
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["readyUnitsEn"], 41)
        self.assertEqual(c["readyUnitsJa"], 41)

    def test_jsonld_schema_and_placeholders(self):
        ph_entries = Counter()
        ph_units = Counter()
        seen_ids = set()
        for e in self.data["entries"]:
            seen_ids.add(e["entityId"])
            e_phs = set()
            for lang in ("en", "ja"):
                obj = e[lang]
                self.assertEqual(obj["@context"], "https://schema.org")
                self.assertEqual(obj["inLanguage"], lang)
                self.assertTrue(obj["@id"].startswith("https://pgextwin.github.io/catalog/"))
                if e["group"] == "approved_16":
                    self.assertEqual(obj["@type"], "SoftwareApplication")
                    self.assertTrue(obj["codeRepository"].startswith("https://"))
                else:
                    self.assertEqual(obj["@type"], "WebPageElement")
                    self.assertTrue(obj["about"]["url"].startswith("https://"))
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(obj, ensure_ascii=False)))
                for p in found:
                    ph_units[p] += 1
                    e_phs.add(p)
            for p in e_phs:
                ph_entries[p] += 1
        self.assertNotIn("parquet_fdw", seen_ids)
        self.assertNotIn("parquet_s3_fdw", seen_ids)
        self.assertEqual(
            dict(ph_entries),
            {
                "{{CONFIRMED_PACKAGE_VERSION}}": 16,
                "{{CONFIRMED_PG_MAJORS}}": 9,
                "{{RELEASE_DATE_UTC}}": 16,
            },
        )
        self.assertEqual(
            dict(ph_units),
            {
                "{{CONFIRMED_PACKAGE_VERSION}}": 32,
                "{{CONFIRMED_PG_MAJORS}}": 18,
                "{{RELEASE_DATE_UTC}}": 32,
            },
        )

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
