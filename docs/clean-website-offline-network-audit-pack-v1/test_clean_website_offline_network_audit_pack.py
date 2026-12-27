import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-offline-network-audit-manifest.json"
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
HEADING_RE = re.compile(r"^(#{1,6})\s+", re.MULTILINE)
FORBIDDEN_CLI_RE = re.compile(
    r"\bpgextwin\s+(install|upgrade|uninstall|remove|init|apply|rollback|config|set)\b",
    re.IGNORECASE,
)
FORBIDDEN_FLAG_RE = re.compile(
    r"--(proxy|offline|cacert|insecure|no-verify|skip-verify)\b",
    re.IGNORECASE,
)


class TestCleanWebsiteOfflineNetworkAuditPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with MANIFEST_PATH.open("r", encoding="utf-8") as f:
            cls.manifest = json.load(f)

    def test_manifest_structure_and_theme_switch_record(self):
        self.assertEqual(
            self.manifest["pack_id"],
            "clean-website-offline-network-audit-pack-v1",
        )
        self.assertEqual(self.manifest["part"], 22)
        self.assertEqual(self.manifest["ready_count"], 6)
        self.assertFalse(self.manifest["fabricated"])
        dup = self.manifest["duplicate_check"]
        self.assertTrue(dup["overlap_found"])
        self.assertTrue(dup["theme_switched"])
        self.assertFalse(dup["switched_theme_overlap_found"])
        self.assertGreaterEqual(len(dup["overlap_evidence"]), 1)
        self.assertEqual(self.manifest["phase_b_progress"]["current"], "0/2")
        self.assertEqual(self.manifest["phase_b_progress"]["delta"], 0)
        self.assertTrue(self.manifest["governance"]["draft_pr_only"])
        for forbidden_flag in (
            "formal_inclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repo_mutation",
            "external_submission",
            "upstream_submission",
            "new_gates_or_denominators",
        ):
            self.assertFalse(self.manifest["governance"][forbidden_flag])

        baselines = self.manifest["clean_baselines"]
        self.assertEqual(
            baselines["build_clean_candidate"]["head_sha"],
            "8ce2b5d943996cf4008f69a4dd7144426b5ef084",
        )
        self.assertEqual(
            baselines["catalog_clean_candidate"]["head_sha"],
            "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7",
        )

    def test_all_six_drafts_exist_and_non_empty(self):
        docs = self.manifest["documents"]
        self.assertEqual(len(docs), 6)
        topics = {}
        for doc in docs:
            self.assertTrue(doc["ready_on_muse_apply"])
            draft_file = PACK_DIR / doc["draft_path"]
            self.assertTrue(draft_file.is_file(), f"Missing draft: {draft_file}")
            content = draft_file.read_text(encoding="utf-8")
            self.assertGreater(len(content.strip()), 200)
            topics.setdefault(doc["topic"], set()).add(doc["language"])
        self.assertEqual(
            topics,
            {
                "offline-airgapped": {"en", "ja"},
                "proxy-networking": {"en", "ja"},
                "supply-chain-audit": {"en", "ja"},
            },
        )

    def test_en_ja_heading_parity(self):
        by_topic = {}
        for doc in self.manifest["documents"]:
            content = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            levels = [len(m.group(1)) for m in HEADING_RE.finditer(content)]
            by_topic.setdefault(doc["topic"], {})[doc["language"]] = levels

        for topic, langs in by_topic.items():
            self.assertEqual(
                langs["en"],
                langs["ja"],
                f"Heading level mismatch for {topic}: EN={langs['en']} vs JA={langs['ja']}",
            )
            self.assertGreaterEqual(len(langs["en"]), 4)

    def test_no_forbidden_cli_commands_flags_or_fabricated_urls(self):
        for doc in self.manifest["documents"]:
            content = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            self.assertIsNone(
                FORBIDDEN_CLI_RE.search(content),
                f"Forbidden CLI command found in {doc['draft_path']}",
            )
            self.assertIsNone(
                FORBIDDEN_FLAG_RE.search(content),
                f"Forbidden/fabricated CLI flag found in {doc['draft_path']}",
            )
            self.assertNotIn("http://", content)
            self.assertNotIn("https://", content)
            self.assertNotIn("@", content)

    def test_placeholders_tracked_in_manifest(self):
        tracked = set(self.manifest["undetermined_placeholders"].keys())
        for key, val in self.manifest["undetermined_placeholders"].items():
            self.assertIsNone(val, f"Placeholder {key} must remain null until post-G1")

        used = set()
        for doc in self.manifest["documents"]:
            for m in PLACEHOLDER_RE.finditer(doc["target_placement_placeholder"]):
                used.add(m.group(1).lower())
            content = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            for m in PLACEHOLDER_RE.finditer(content):
                used.add(m.group(1).lower())

        missing = used - tracked
        self.assertEqual(missing, set(), f"Untracked placeholders: {missing}")


if __name__ == "__main__":
    unittest.main()
