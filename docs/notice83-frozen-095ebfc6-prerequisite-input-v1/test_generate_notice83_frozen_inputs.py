#!/usr/bin/env python3
"""Offline generation tests. Synthetic recipe rows are never actual private evidence."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("generator", HERE / "generate_notice83_frozen_inputs.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
PACK = g.load_pack()


def synthetic_index():
    rows = []
    for s in PACK["slots"]:
        sdk = PACK["sdkByPgMajor"][str(s["pgMajor"])]
        rows.append({"slot_key": s["slot"], "extension": s["extension"], "pg_major": s["pgMajor"],
                     "pg_version": s["pgVersion"], "upstream_commit": s["expectedUpstreamCommit"],
                     "upstream_ref": s["expectedUpstreamRef"], "expected_sdk_bytes": sdk["bytes"],
                     "expected_sdk_sha256": sdk["sha256"], "common_candidate_files_sha256": g.COMMON,
                     "effective_recipe_sha256": s["knownProjectedRecipeSha256"] or hashlib.sha256(
                         ("SYNTHETIC:" + s["slot"]).encode()).hexdigest(),
                     "manifest_sha256": hashlib.sha256(("SYNTHETIC-MANIFEST:" + s["slot"]).encode()).hexdigest(),
                     "recipe_path": "extensions/" + s["extension"] + "/extension.json",
                     "actual_final_runtime_recipe_sha256": None,
                     "runtime_input_state": "HOLD_ACTUAL_INPUTS_AND_EXECUTION"})
    rows.extend({"slot_key": "SYNTHETIC-OTHER-" + str(i)} for i in range(213))
    return {"slots": rows, "formalBindingCount": 0}


class TestGeneration(unittest.TestCase):
    def test_01_actual_static_pack(self):
        self.assertEqual(len(PACK["slots"]), 83)
        self.assertEqual(sum(len(s["noticeDeclarations"]["delta"]) for s in PACK["slots"]), 163)
        self.assertEqual(sum(s["noticeDeclarations"]["unchangedCount"] for s in PACK["slots"]), 234)
        self.assertEqual(sum(s["noticeDeclarations"]["zipOnlyTotal"] for s in PACK["slots"]), 397)
        self.assertEqual(sum(s["knownProjectedRecipeSha256"] is not None for s in PACK["slots"]), 4)
        self.assertEqual(PACK["counts"]["actualPrivateResolutionPerformedByDot"], 0)

    def test_02_generate_all_83_synthetic_index_only(self):
        rows = g.resolve_rows(PACK, synthetic_index())
        self.assertEqual(len(rows), 83)
        self.assertEqual({r["slot"] for r in rows}, {r["slot"] for r in PACK["slots"]})
        self.assertTrue(all(r["expected_commit"] == g.HEAD
                            and r["recipeInput"]["actualIndexSha256"] == g.INDEX for r in rows))
        self.assertTrue(all(r["genuineApproval"] is None and r["privateInputEnvelope"] is None
                            and r["sdkPreflight"] is None and r["formalBindingCount"] == 0
                            and r["newDispatchRequested"] is False for r in rows))

    def test_03_completed_bridge_not_reissued(self):
        rows = g.resolve_rows(PACK, synthetic_index())
        reuse = [r for r in rows if r["sourceReferencePreparation"]["action"].startswith("REUSE_EXISTING_FROZEN")]
        self.assertEqual({r["slot"] for r in reuse},
                         {"pg_cron|15", "pg_cron|16", "pg_cron|17", "pg_cron|18"})
        self.assertTrue(all("argv" not in r["sourceReferencePreparation"] for r in reuse))
        self.assertEqual(sum(r["sourceReferencePreparation"]["action"] == "SUPPLY_EXISTING_PRIVATE_PG_TLE_REFERENCE_RAW"
                             for r in rows), 5)
        self.assertEqual(sum(r["sourceReferencePreparation"]["action"] == "LOCAL_PLANNED_SOURCE_REFERENCE_ONLY"
                             for r in rows), 74)

    def test_04_no_old_binding_substitution(self):
        index = synthetic_index()
        index["slots"][0]["common_candidate_files_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "LIVE_RECIPE_SOURCE_OR_SDK"):
            g.resolve_rows(PACK, index)
        index = synthetic_index()
        next(r for r in index["slots"] if r["slot_key"] == "pg_cron|16")["effective_recipe_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "EXISTING_PROJECTED_RECIPE"):
            g.resolve_rows(PACK, index)

    def test_05_orafce_branch_not_adopted(self):
        rows = g.resolve_rows(PACK, synthetic_index())
        orafce = [r for r in rows if r["slot"].startswith("orafce|")]
        self.assertEqual(len(orafce), 5)
        self.assertTrue(all(r["indexedUpstreamCommit"] == "c03eefe5fcfe59c4a5b564676be3ffb33e191e5d"
                            and r["orafceVersionDecision"] == "FROZEN_4_17_3_ONLY_NO_ADOPTION_OF_4_17_4"
                            for r in orafce))
        index = synthetic_index()
        next(r for r in index["slots"] if r["slot_key"] == "orafce|15")["upstream_commit"] = "273288a02a6996882ff1b32b325241e9c85fc861"
        with self.assertRaisesRegex(ValueError, "LIVE_RECIPE_SOURCE_OR_SDK"):
            g.resolve_rows(PACK, index)


if __name__ == "__main__":
    unittest.main(verbosity=2)
