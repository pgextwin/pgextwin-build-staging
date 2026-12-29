import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "public-apply-count-reconciliation-input.json"
MD_PATH = BASE / "PUBLIC-APPLY-COUNT-RECONCILIATION-INPUT.md"


class TestPublicApplyCountReconciliation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_baseline_and_pr1921_partition_exact(self):
        base = self.data["catalog33Baseline"]
        self.assertEqual(len(base["in-progress"]), 10)
        self.assertEqual(len(base["planned"]), 7)
        self.assertEqual(len(base["ineligible-by-terms"]), 5)
        self.assertEqual(len(base["out-of-scope"]), 9)
        all_31 = [x for cat in base.values() for x in cat]
        self.assertEqual(len(all_31), 31)
        self.assertEqual(len(set(all_31)), 31)

        xref = self.data["pr1921CrossReference"]
        all_24 = [x for grp in xref.values() for x in grp]
        self.assertEqual(len(all_24), 24)
        self.assertEqual(len(set(all_24)), 24)

        # Verify exact membership in catalog#33 categories
        self.assertTrue(set(xref["in_progress_recommended_include_8"]).issubset(set(base["in-progress"])))
        self.assertTrue(set(xref["in_progress_hold_failure_0"]).issubset(set(base["in-progress"])))
        self.assertTrue(set(xref["in_progress_skip_owner_2a_1"]).issubset(set(base["in-progress"])))
        self.assertTrue(set(xref["ineligible_by_terms_deferred_1"]).issubset(set(base["ineligible-by-terms"])))
        self.assertTrue(set(xref["out_of_scope_deferred_4"]).issubset(set(base["out-of-scope"])))
        outside_10 = (
            xref["outside_catalog33_include_or_conditional_7"]
            + xref["outside_catalog33_existing_63_update_1"]
            + xref["outside_catalog33_deferred_b3_failure_2"]
        )
        self.assertEqual(len(outside_10), 10)
        self.assertTrue(set(outside_10).isdisjoint(set(all_31)))

    def test_transition_patterns_arithmetic_and_sets(self):
        base = self.data["catalog33Baseline"]
        base_in_prog = set(base["in-progress"])
        cats = ("in-progress", "planned", "ineligible-by-terms", "out-of-scope")

        self.assertEqual(len(self.data["transitionPatterns"]), 3)
        for pat in self.data["transitionPatterns"]:
            removed = set(pat["removedFromInProgress"])
            remaining = set(pat["remainingInProgress"])
            self.assertTrue(removed.isdisjoint(remaining))
            self.assertEqual(removed | remaining, base_in_prog)

            before = pat["beforeCounts"]
            after = pat["afterCounts"]
            delta = pat["delta"]
            self.assertEqual(sum(before[c] for c in cats), before["total"])
            self.assertEqual(sum(after[c] for c in cats), after["total"])
            for c in cats:
                self.assertEqual(before[c] + delta[c], after[c])
            self.assertEqual(before["total"] + delta["total"], after["total"])
            self.assertEqual(after["in-progress"], len(remaining))
            self.assertEqual(delta["in-progress"], -len(removed))

    def test_minimal_diff_plan_numerators_and_public_safety(self):
        prog = self.data["progress"]
        self.assertEqual(prog["internalCountReconciliationDirectInput"]["after"], "1/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["track6_not_included_classification"], "0/1")
        self.assertEqual(prog["parentNumeratorsUnchanged"]["track7_in_progress_website_publish"], "0/1")
        self.assertFalse(prog["newDenominatorsOrGatesAdded"])

        plan = self.data["minimalDiffPlanForCatalog33"]
        self.assertFalse(plan["catalogRepoModifiedNow"])
        paths = {f["path"] for f in plan["filesToUpdate"]}
        for req in (
            "site/data/not-included.json",
            "site/data/in-progress-candidate.json",
            "docs/website/in-progress-candidate/en/in-progress.html",
            "docs/website/in-progress-candidate/ja/in-progress.html",
            "site/en/not-included.html",
            "site/ja/not-included.html",
        ):
            self.assertIn(req, paths)
            self.assertIn(req, self.md)

        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for p in (JSON_PATH, MD_PATH):
            self.assertIsNone(forbidden.search(p.read_text(encoding="utf-8")), f"Safety hit in {p.name}")


    def test_pattern1_en_ja_copy_pack_alignment(self):
        cp_path = BASE / "public-apply-en-ja-copy-pattern1.json"
        cp = json.loads(cp_path.read_text(encoding="utf-8"))
        self.assertEqual(cp["pattern1Counts"], {
            "in-progress": 2, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9, "total": 23
        })
        ipc = cp["inProgressCandidatePatch"]
        self.assertEqual(ipc["expectedCount"], 2)
        self.assertEqual(ipc["actualCount"], 2)
        self.assertEqual(ipc["inProgressIds"], ["pgsodium", "wrappers"])
        self.assertEqual(ipc["sourceStatus"], "verified")
        for lang in ("en", "ja"):
            self.assertIn("2", ipc["pageCopy"][lang]["intro"])

        ni = cp["notIncludedPatch"]
        self.assertEqual(len(ni["categories"]), 4)
        self.assertEqual(len(ni["items"]), 23)
        by_cat = {}
        for it in ni["items"]:
            by_cat[it["category"]] = by_cat.get(it["category"], 0) + 1
            for lang in ("en", "ja"):
                self.assertTrue(it["displayName"][lang].strip(), f"Empty displayName {it['id']} {lang}")
                self.assertTrue(it["reason"][lang].strip(), f"Empty reason {it['id']} {lang}")
            self.assertTrue(it["officialUrl"].startswith("https://"))
        self.assertEqual(by_cat, {"in-progress": 2, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9})

        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        self.assertIsNone(forbidden.search(cp_path.read_text(encoding="utf-8")))


    def test_final_read_through_deferred7_and_no_premature_publish(self):
        cp = json.loads((BASE / "public-apply-en-ja-copy-pattern1.json").read_text(encoding="utf-8"))
        ft = cp["finalReadThroughCheck"]
        self.assertTrue(ft["draftOnlyNotPublished"])
        self.assertTrue(ft["noPrematurePublishedClaimVerified"])
        self.assertEqual(ft["alignedWithApproved16CopyPr"]["pr"], 1925)
        self.assertEqual(ft["alignedWithApproved16CopyPr"]["head"], "88ffe17aecc05cc26be5c993c52dca16287455ea")

        d7 = ft["deferred7DispositionCheck"]
        self.assertEqual(len(d7), 7)
        by_id = {x["id"]: x for x in cp["notIncludedPatch"]["items"]}
        for rec in d7:
            if rec["presentInNotIncluded23"]:
                self.assertIn(rec["id"], by_id)
                self.assertEqual(by_id[rec["id"]]["category"], rec["catalog23Category"])
            else:
                self.assertNotIn(rec["id"], by_id)

        premature = re.compile(r"(公開済み|is now published|already published)", re.IGNORECASE)
        self.assertIsNone(premature.search(json.dumps(cp["notIncludedPatch"], ensure_ascii=False)))
        self.assertIsNone(premature.search(json.dumps(cp["inProgressCandidatePatch"]["pageCopy"], ensure_ascii=False)))
        self.assertIsNone(premature.search(json.dumps(ft["notIncludedPageCopyHeader"], ensure_ascii=False)))


if __name__ == "__main__":
    unittest.main()
