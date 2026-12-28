import json
import pathlib
import re
import unittest

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "upstream-79-owner-approval-unified.json"
MD_PATH = PACK_DIR / "UPSTREAM-79-OWNER-APPROVAL-ONEPAGER.md"

TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ALLOWED_INTENTIONAL_PLACEHOLDERS = {
    "{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}",
    "{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}",
    "{{PGROONGA_NEXT_VERSION}}",
    "{{PRIVATE_MASTER_UPSTREAM_PROJECT}}",
    "{{PRIVATE_MASTER_SQL_EXTENSION}}",
    "{{PRIVATE_MASTER_EXISTING_THREAD_URL}}",
    "{{PG_MAJOR_RANGE}}",
    "{{UPSTREAM_TOPIC_SUMMARY}}",
}


class TestUpstream79OwnerApprovalUnified(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_raw = MD_PATH.read_text(encoding="utf-8")

    def test_01_counts_integrity_24_1_6_48_equals_79(self) -> None:
        c = self.data["counts"]
        self.assertEqual(c["ready"], 24)
        self.assertEqual(c["defer"], 1)
        self.assertEqual(c["watch"], 6)
        self.assertEqual(c["watch_public_pool"], 4)
        self.assertEqual(c["watch_non_public"], 2)
        self.assertEqual(c["watch_public_pool"] + c["watch_non_public"], c["watch"])
        self.assertEqual(c["hold_count_only"], 48)
        self.assertEqual(c["ready"] + c["defer"] + c["watch"] + c["hold_count_only"], 79)
        self.assertEqual(c["total"], 79)
        self.assertEqual(c["itemized_public_rows"], 31)

        items = self.data["items_31"]
        self.assertEqual(len(items), 31)
        groups = {}
        prs = {}
        for it in items:
            groups[it["group"]] = groups.get(it["group"], 0) + 1
            prs[it["sourcePr"]] = prs.get(it["sourcePr"], 0) + 1
            self.assertIn(it["canonicalId"], self.md_raw)
        self.assertEqual(groups, {"ready": 24, "defer": 1, "watch_public": 4, "watch_non_public": 2})
        self.assertEqual(prs, {1722: 24, 1723: 7})
        self.assertEqual(self.data["source_prs"]["ready_24"]["head_sha"], "28070c64ca8513de1f577f808271da1c3a73b641")
        self.assertEqual(self.data["source_prs"]["defer_1_watch_6"]["head_sha"], "a2dab7af21c972494ac0481ec25f2d6c2497976f")

    def test_02_hold_48_contents_not_exposed(self) -> None:
        combined = (self.json_raw + "\n" + self.md_raw).lower()
        for forbidden in ["private-prep", "hold48", "hold_48", "clean-candidate"]:
            self.assertNotIn(forbidden, combined, f"Forbidden private marker found: {forbidden}")
        # Verify hold is represented only by count (48) and masked watch items stay masked
        self.assertIn("48 件", self.md_raw)
        self.assertIn("PRIVATE_MASTER_MASKED", self.md_raw)

    def test_03_only_intentional_placeholders_exist(self) -> None:
        self.assertEqual(set(self.data["intentional_approval_placeholders"]), ALLOWED_INTENTIONAL_PLACEHOLDERS)
        found_json = set(TOKEN_RE.findall(self.json_raw))
        found_md = set(TOKEN_RE.findall(self.md_raw))
        unexpected_json = found_json - ALLOWED_INTENTIONAL_PLACEHOLDERS
        unexpected_md = found_md - ALLOWED_INTENTIONAL_PLACEHOLDERS
        self.assertEqual(unexpected_json, set(), f"Unexpected tokens in JSON: {unexpected_json}")
        self.assertEqual(unexpected_md, set(), f"Unexpected tokens in Markdown: {unexpected_md}")
        # Ready 24 items must have 0 placeholders
        for it in self.data["items_31"]:
            if it["group"] == "ready":
                self.assertEqual(it["intentionalPlaceholders"], [])

    def test_04_no_actual_send_or_approval_claimed(self) -> None:
        st = self.data["execution_state"]
        self.assertEqual(st["owner_approved_count"], "0/79")
        self.assertEqual(st["actual_sent_count"], "0/79")
        self.assertIs(st["actual_send_executed"], False)
        self.assertIn("0/79", self.md_raw)
        for bad_claim in ["実送信済み", "送信完了済み", "投稿済み", "承認済み（79/79）", "実送信 24/79", "実送信 31/79"]:
            self.assertNotIn(bad_claim, self.md_raw, f"Misleading sent/approved claim found: {bad_claim}")


if __name__ == "__main__":
    unittest.main()
