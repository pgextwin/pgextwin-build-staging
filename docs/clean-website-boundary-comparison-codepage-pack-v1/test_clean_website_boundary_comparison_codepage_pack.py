import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-boundary-comparison-codepage-manifest.json"
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
FORBIDDEN_CLI_RE = re.compile(
    r"\bpgextwin\s+(install|upgrade|uninstall|update|remove|config|activate|enable)\b"
)
RAW_URL_RE = re.compile(r"https?://[^\s)>\"']+")


class TestCleanWebsiteBoundaryComparisonCodepagePack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_all_six_drafts_exist_and_non_empty(self):
        docs = self.manifest["documents"]
        self.assertEqual(len(docs), 6)
        langs = [d["lang"] for d in docs]
        self.assertEqual(langs.count("en"), 3)
        self.assertEqual(langs.count("ja"), 3)
        for doc in docs:
            path = PACK_DIR / doc["path"]
            self.assertTrue(path.is_file(), f"Missing draft: {path}")
            content = path.read_text(encoding="utf-8").strip()
            self.assertGreater(len(content), 200, f"Draft too short: {path}")

    def test_en_ja_heading_parity(self):
        by_topic = {}
        for doc in self.manifest["documents"]:
            by_topic.setdefault(doc["topic"], {})[doc["lang"]] = (
                PACK_DIR / doc["path"]
            ).read_text(encoding="utf-8")
        self.assertEqual(len(by_topic), 3)
        for topic, pair in by_topic.items():
            en_h2 = [
                line for line in pair["en"].splitlines() if line.startswith("## ")
            ]
            ja_h2 = [
                line for line in pair["ja"].splitlines() if line.startswith("## ")
            ]
            self.assertEqual(
                len(en_h2),
                len(ja_h2),
                f"H2 heading count mismatch for topic '{topic}': EN={len(en_h2)}, JA={len(ja_h2)}",
            )

    def test_manifest_structure_and_theme_switch_record(self):
        self.assertEqual(self.manifest["series_part"], 38)
        self.assertEqual(self.manifest["author"], "Muse")
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        self.assertEqual(self.manifest["newly_ready_docs_count"], 6)
        ts = self.manifest["theme_switch"]
        self.assertTrue(ts["switched"])
        self.assertEqual(ts["switch_scope"], "full_3_of_3")
        overlap_prs = {item["existing_pr"] for item in ts["overlap_evidence"]}
        self.assertTrue({1352, 1322, 1340, 1358, 1361}.issubset(overlap_prs))
        self.assertEqual(len(ts["selected_topics"]), 3)

    def test_no_forbidden_cli_commands_or_fabricated_urls(self):
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["path"]).read_text(encoding="utf-8")
            self.assertIsNone(
                FORBIDDEN_CLI_RE.search(text),
                f"Forbidden CLI subcommand found in {doc['path']}",
            )
            self.assertIsNone(
                RAW_URL_RE.search(text),
                f"Raw URL found in {doc['path']} (must use placeholder)",
            )

    def test_placeholders_tracked_in_manifest(self):
        declared = set(self.manifest["placeholders"].keys())
        used = set()
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["path"]).read_text(encoding="utf-8")
            found = set(PLACEHOLDER_RE.findall(text))
            undeclared = found - declared
            self.assertEqual(
                undeclared,
                set(),
                f"Undeclared placeholders in {doc['path']}: {undeclared}",
            )
            used.update(found)
        self.assertEqual(used, declared, "Unused placeholders in manifest")
        for key, val in self.manifest["placeholders"].items():
            self.assertIsNone(val, f"Placeholder {key} should be null before apply")


if __name__ == "__main__":
    unittest.main()
