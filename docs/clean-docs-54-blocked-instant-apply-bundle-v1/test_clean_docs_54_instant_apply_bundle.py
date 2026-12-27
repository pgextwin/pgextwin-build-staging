#!/usr/bin/env python3
"""Offline verification tests for 54-blocked instant-apply bundle (68 write-slots)."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path

import resolve_and_apply_54_blocked_docs as resolver

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-54-instant-apply-manifest.json"
BUNDLE_PATH = PACK_DIR / "blocked-54-templates-bundle.json"
README_PATH = PACK_DIR / "README.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


def make_synthetic_values_for_tokens(tokens: list[str]) -> dict[str, str]:
    """Generate ephemeral synthetic values for offline simulation tests (never committed)."""
    vals: dict[str, str] = {}
    for tok in tokens:
        if tok in ("{{CLI_RELEASE_VERSION}}", "{{CLI_VERSION}}"):
            vals[tok] = "1.0.0-sim"
        elif tok in ("{{CLI_RELEASE_TAG}}", "{{RELEASE_TAG}}"):
            vals[tok] = "v1.0.0-sim"
        elif tok in ("{{CLI_EXE_URL}}", "{{CLI_RELEASE_DOWNLOAD_URL}}"):
            vals[tok] = "https://example.invalid/releases/pgextwin.exe"
        else:
            vals[tok] = f"sim-{tok.strip('{}').lower()}"
    return vals


class TestCleanDocs54InstantApplyBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest, cls.bundle = resolver.load_pack(MANIFEST_PATH, BUNDLE_PATH)
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_honest_reaudit_counts_and_disjoint_from_1415(self) -> None:
        na = self.manifest["numerator_audit"]
        self.assertEqual(na["ready_before"], "14/68")
        self.assertEqual(na["newly_ready_added"], 0)
        self.assertEqual(na["ready_after"], "14/68")
        self.assertEqual(na["blocked_remaining"], "54/68")
        self.assertEqual(na["write_slots_in_this_bundle"], 68)
        self.assertEqual(na["write_slots_in_1415"], 16)
        self.assertEqual(na["combined_unique_write_slots"], 84)
        self.assertEqual(na["clean_repo_applied_actual"], "0/68")

        slots = self.manifest["write_slots"]
        self.assertEqual(len(slots), 68)
        self.assertEqual(len({s["doc_id"] for s in slots}), 54)
        self.assertEqual(len(self.bundle["files"]), 56)

        disjoint_1415 = set(self.manifest["conflict_avoidance"]["disjoint_from_1415_slot_ids"])
        self.assertEqual(len(disjoint_1415), 16)
        this_slot_ids = {s["slot_id"] for s in slots}
        self.assertEqual(len(this_slot_ids), 68)
        self.assertTrue(this_slot_ids.isdisjoint(disjoint_1415))

        bd = self.manifest["destination_breakdown"]
        self.assertEqual(bd["build"]["write_slots"], 18)
        self.assertEqual(bd["catalog_repo"]["write_slots"], 14)
        self.assertEqual(bd["catalog_website"]["write_slots"], 36)

    def test_02_24_tokens_partitioned_across_6_condition_groups_and_all_null(self) -> None:
        und = self.manifest["undetermined_placeholders"]
        self.assertEqual(len(und), 24)
        for tok, val in und.items():
            self.assertIsNone(val, f"{tok} must stay null")

        groups = self.manifest["condition_groups"]
        self.assertEqual(
            set(groups.keys()),
            {
                "phase_b_endpoints",
                "cli_1_0_release",
                "signed_feed_v1",
                "dates_and_policy",
                "contact_emails_and_ga",
                "github_features",
            },
        )
        all_group_tokens = [t for g in groups.values() for t in g["tokens"]]
        self.assertEqual(len(all_group_tokens), 24)
        self.assertEqual(set(all_group_tokens), set(und.keys()))

        # Confirm every token found in the 56 templates belongs to the 24 undetermined tokens (0 of #1414's 6 left)
        found_in_templates = set()
        for fentry in self.bundle["files"].values():
            found = set(PLACEHOLDER_RE.findall(fentry["content"]))
            self.assertEqual(sorted(found), fentry["file_remaining_tokens"])
            found_in_templates |= found
        self.assertEqual(found_in_templates, set(und.keys()))

    def test_03_en_ja_parity_and_deterministic_order(self) -> None:
        resolver.verify_templates_and_manifest(self.manifest, self.bundle)

        by_repo_theme = {}
        for s in self.manifest["write_slots"]:
            by_repo_theme.setdefault((s["destination_repo"], s["theme_index"]), []).append(s)

        for key, group_slots in by_repo_theme.items():
            en_slots = [s for s in group_slots if s["lang"] == "en"]
            ja_slots = [s for s in group_slots if s["lang"] == "ja"]
            self.assertEqual(len(en_slots), len(ja_slots), f"EN/JA count mismatch for {key}")
            for en_s, ja_s in zip(en_slots, ja_slots):
                self.assertEqual(en_s["lines"], ja_s["lines"])
                self.assertEqual(en_s["apply_action"], ja_s["apply_action"])
                self.assertEqual(en_s["doc_remaining_blocking_tokens"], ja_s["doc_remaining_blocking_tokens"])
                self.assertEqual(en_s["blocking_condition_groups"], ja_s["blocking_condition_groups"])

    def test_04_failsafe_on_null_co_resolution_mismatch_and_1415_collision(self) -> None:
        # 1. All-null fails safe in strict mode
        with self.assertRaises(ValueError):
            resolver.validate_supplied_values(
                self.manifest, self.manifest["undetermined_placeholders"], allow_partial=False
            )

        # 2. Partial resolution leaves all 54 docs blocked when all values are null
        resolved_empty = resolver.validate_supplied_values(
            self.manifest, self.manifest["undetermined_placeholders"], allow_partial=True
        )
        rendered, still_blocked = resolver.resolve_slots(
            self.manifest, self.bundle, resolved_empty, allow_partial=True
        )
        self.assertEqual(rendered, [])
        self.assertEqual(len(still_blocked), 54)

        # 3. Conflicting co-resolution group fails safe
        bad_co = make_synthetic_values_for_tokens(list(self.manifest["undetermined_placeholders"].keys()))
        bad_co["{{CLI_VERSION}}"] = "9.9.9-conflict"
        with self.assertRaises(ValueError):
            resolver.validate_supplied_values(self.manifest, bad_co, allow_partial=False)

        # 4. Simulated collision with #1415 fails safe
        bad_manifest = copy.deepcopy(self.manifest)
        bad_manifest["write_slots"][0]["slot_id"] = self.manifest["conflict_avoidance"]["disjoint_from_1415_slot_ids"][0]
        with self.assertRaises(ValueError):
            resolver.verify_templates_and_manifest(bad_manifest, self.bundle)

    def test_05_simulated_individual_resolution_of_each_of_6_condition_groups(self) -> None:
        expected_solely_unlocked = {
            "phase_b_endpoints": 0,
            "cli_1_0_release": 28,
            "signed_feed_v1": 0,
            "dates_and_policy": 4,
            "contact_emails_and_ga": 4,
            "github_features": 2,
        }
        for gname, ginfo in self.manifest["condition_groups"].items():
            partial_map = {t: None for t in self.manifest["undetermined_placeholders"]}
            partial_map.update(make_synthetic_values_for_tokens(ginfo["tokens"]))
            resolved = resolver.validate_supplied_values(self.manifest, partial_map, allow_partial=True)
            rendered, still_blocked = resolver.resolve_slots(
                self.manifest, self.bundle, resolved, allow_partial=True
            )
            unlocked_docs = sorted({r["doc_id"] for r in rendered})
            self.assertEqual(len(unlocked_docs), expected_solely_unlocked[gname], f"Unexpected unlock count for {gname}")
            self.assertEqual(unlocked_docs, sorted(ginfo["solely_blocked_doc_ids"]))
            self.assertEqual(len(unlocked_docs) + len(still_blocked), 54)
            for r in rendered:
                self.assertEqual(PLACEHOLDER_RE.findall(r["content"]), [])
                self.assertEqual(INTERNAL_LEAK_RE.findall(r["content"]), [])

    def test_06_simulated_full_resolution_writes_68_files_matching_hashes_cleanly(self) -> None:
        all_tokens = sorted(self.manifest["undetermined_placeholders"].keys())
        sim_values = make_synthetic_values_for_tokens(all_tokens)
        resolved = resolver.validate_supplied_values(self.manifest, sim_values, allow_partial=False)
        rendered, still_blocked = resolver.resolve_slots(
            self.manifest, self.bundle, resolved, destination="all", allow_partial=False
        )
        self.assertEqual(still_blocked, [])
        self.assertEqual(len(rendered), 68)
        self.assertEqual(len({r["doc_id"] for r in rendered}), 54)
        self.assertEqual(len({r["slot_id"] for r in rendered}), 68)

        with tempfile.TemporaryDirectory() as tmp:
            b_out = Path(tmp) / "build"
            c_out = Path(tmp) / "catalog"
            counts = resolver.write_rendered_slots(rendered, b_out, c_out)
            self.assertEqual(counts["pgextwin/build-clean-candidate"], 18)
            self.assertEqual(counts["pgextwin/catalog-clean-candidate"], 50)
            for r in rendered:
                root = b_out if r["destination_repo"] == "pgextwin/build-clean-candidate" else c_out
                wf = root / r["destination_path"]
                self.assertTrue(wf.is_file())
                raw = wf.read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), r["output_sha256"])
                txt = raw.decode("utf-8")
                self.assertEqual(PLACEHOLDER_RE.findall(txt), [])
                self.assertEqual(INTERNAL_LEAK_RE.findall(txt), [])

    def test_07_readme_covers_all_groups_and_24_tokens(self) -> None:
        for gname in self.manifest["condition_groups"]:
            self.assertIn(f"`{gname}`", self.readme)
        for tok in self.manifest["undetermined_placeholders"]:
            self.assertIn(f"`{tok}`", self.readme)

    def test_08_governance_guardrails(self) -> None:
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"Governance guardrail {k} must remain False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
