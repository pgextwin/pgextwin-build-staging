import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "upstream-outreach-55-reintegration-direct-input.json"
MD_PATH = BASE / "UPSTREAM-OUTREACH-55-REINTEGRATION-DIRECT-INPUT.md"


class TestUpstreamOutreach55Reintegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_complete_55_item_partition_and_79_total(self):
        part = self.data["remaining55Partition"]
        self.assertEqual(part["alreadySentReady"], 24)
        self.assertEqual(part["totalRemaining"], 55)
        self.assertEqual(part["alreadySentReady"] + part["totalRemaining"], 79)
        self.assertEqual(part["grandTotal"], 79)

        defer_items = self.data["defer1Items"]
        watch_items = self.data["watch6Items"]
        hold_summary = self.data["hold48Summary"]

        self.assertEqual(len(defer_items), 1)
        self.assertEqual(len(watch_items), 6)
        self.assertEqual(hold_summary["count"], 48)
        self.assertEqual(len(defer_items) + len(watch_items) + hold_summary["count"], 55)

        changed = (
            sum(1 for x in defer_items if x["impactClassification"] == "changed")
            + sum(1 for x in watch_items if x["impactClassification"] == "changed")
            + hold_summary["changedCount"]
        )
        unchanged = (
            sum(1 for x in defer_items if x["impactClassification"] == "unchanged")
            + sum(1 for x in watch_items if x["impactClassification"] == "unchanged")
            + hold_summary["unchangedCount"]
        )
        self.assertEqual(changed, 1)
        self.assertEqual(unchanged, 54)
        self.assertEqual(changed + unchanged, 55)
        self.assertEqual(part["byImpactUnderPattern1AndExclusions"]["changedCount"], changed)
        self.assertEqual(part["byImpactUnderPattern1AndExclusions"]["unchangedCount"], unchanged)

    def test_sources_exclusions_and_numerators_unchanged(self):
        prog = self.data["progress"]
        self.assertEqual(prog["internalUpstreamReintegrationDirectInput"]["after"], "1/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["track9_upstream_approval"], "24/79")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["track10_upstream_send"], "24/79")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["remaining_defer"], "0/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["remaining_watch"], "0/6")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["remaining_hold"], "0/48")
        self.assertFalse(prog["newDenominatorsOrGatesAdded"])
        self.assertFalse(prog["englishCopyRedrafted"])

        excl = self.data["remaining55Partition"]["pgHashidsAndPlv8ExclusionEffect"]
        self.assertFalse(excl["pg_hashids_in_remaining_55"])
        self.assertFalse(excl["plv8_in_remaining_55"])
        self.assertEqual(excl["individualPremiseDelta"], 0)

        for tok in ("staging#1092", "staging#1675", "staging#1921", "staging#1922", "CONTRIBUTION-04", "odbc_fdw", "COUNT_AND_CATEGORY_ONLY_NO_DESTINATIONS_OR_BODIES"):
            self.assertIn(tok, self.md)

    def test_public_safety_zero_hits(self):
        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for p in (JSON_PATH, MD_PATH):
            self.assertIsNone(forbidden.search(p.read_text(encoding="utf-8")), f"Safety hit in {p.name}")


    def test_approved_16_final_en_ja_copy_pack(self):
        cp_path = BASE / "upstream-outreach-approved-16-final-en-ja-copy.json"
        cp = json.loads(cp_path.read_text(encoding="utf-8"))
        self.assertTrue(cp["draftOnly"])
        self.assertFalse(cp["actualUpstreamSendPerformed"])
        self.assertEqual(cp["counts"]["totalApprovedTemplates"], 16)
        self.assertEqual(cp["counts"]["standardAfterPublish"], 13)
        self.assertEqual(cp["counts"]["conditionalAfterPrerequisite"], 3)
        self.assertEqual(cp["counts"]["noNewCopyCreated"], 8)

        templates = cp["templates"]
        self.assertEqual(len(templates), 16)
        ids = {x["id"] for x in templates}
        excluded = set(cp["noNewCopyCreatedIds"])
        self.assertTrue(ids.isdisjoint(excluded))

        cond_ids = [x["id"] for x in templates if x["sendCondition"].startswith("conditional_")]
        self.assertEqual(set(cond_ids), {"vectorscale", "pg_parquet", "pg_uuidv7"})

        no_staging_leak = re.compile(r"(staging|#19\d\d|#18\d\d|#17\d\d|HOLD-LIVE|/working_dir/|TBD|FIXME)", re.IGNORECASE)
        for item in templates:
            for fld in ("destination", "subjectEn", "bodyEn", "translationJa"):
                self.assertTrue(item[fld].strip(), f"Empty {fld} for {item['id']}")
            self.assertIsNone(no_staging_leak.search(item["subjectEn"]), f"Leak in subjectEn {item['id']}")
            self.assertIsNone(no_staging_leak.search(item["bodyEn"]), f"Leak in bodyEn {item['id']}")
            if item["sendCondition"].startswith("conditional_"):
                self.assertTrue(item.get("conditionNoteJa", "").strip())


if __name__ == "__main__":
    unittest.main()
