#!/usr/bin/env python3
"""Offline verification tests for the 14 finalized clean-apply bundle (16 write-slots)."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import apply_14_finalized_docs as applicator

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-14-apply-manifest.json"
README_PATH = PACK_DIR / "README.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


class TestCleanDocs14ApplyBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_counts_destinations_and_54_excluded_blocked_docs(self) -> None:
        slots = self.manifest["write_slots"]
        excluded = self.manifest["excluded_blocked_documents"]
        self.assertEqual(len(slots), 16)
        self.assertEqual(len({s["doc_id"] for s in slots}), 14)
        self.assertEqual(len(excluded), 54)
        self.assertEqual(len({s["doc_id"] for s in slots}) + len(excluded), 68)
        self.assertTrue({s["doc_id"] for s in slots}.isdisjoint({e["doc_id"] for e in excluded}))

        for e in excluded:
            self.assertGreaterEqual(len(e["blocking_tokens"]), 1)

        bd = self.manifest["destination_breakdown"]
        self.assertEqual(bd["build"]["write_slots"], 6)
        self.assertEqual(bd["build"]["overwrite"], 2)
        self.assertEqual(bd["build"]["create"], 4)
        self.assertEqual(bd["catalog_repo"]["write_slots"], 2)
        self.assertEqual(bd["catalog_repo"]["overwrite"], 0)
        self.assertEqual(bd["catalog_repo"]["create"], 2)
        self.assertEqual(bd["catalog_website"]["write_slots"], 8)
        self.assertEqual(bd["catalog_website"]["overwrite"], 0)
        self.assertEqual(bd["catalog_website"]["create"], 8)

    def test_02_en_ja_parity_and_line_symmetry(self) -> None:
        by_repo_theme = {}
        for s in self.manifest["write_slots"]:
            by_repo_theme.setdefault((s["destination_repo"], s["theme_index"]), {})[s["lang"]] = s

        self.assertEqual(len(by_repo_theme), 8)  # 3 themes in build + 5 themes in catalog
        for key, pair in by_repo_theme.items():
            self.assertEqual(set(pair.keys()), {"en", "ja"}, f"Missing EN/JA pair for {key}")
            en_s, ja_s = pair["en"], pair["ja"]
            self.assertEqual(en_s["apply_action"], ja_s["apply_action"])
            self.assertEqual(en_s["destination_bucket"], ja_s["destination_bucket"])
            en_lines = len((PACK_DIR / en_s["bundle_rel_path"]).read_text(encoding="utf-8").splitlines())
            ja_lines = len((PACK_DIR / ja_s["bundle_rel_path"]).read_text(encoding="utf-8").splitlines())
            self.assertEqual(en_lines, ja_lines, f"Line count drift for {key}")

    def test_03_zero_placeholders_zero_leaks_and_exact_sha256_on_disk(self) -> None:
        bundle_files_on_disk = sorted(
            str(p.relative_to(PACK_DIR)) for p in (PACK_DIR / "bundles").rglob("*.md")
        )
        manifest_bundle_paths = sorted(s["bundle_rel_path"] for s in self.manifest["write_slots"])
        self.assertEqual(bundle_files_on_disk, manifest_bundle_paths)

        for s in self.manifest["write_slots"]:
            raw = (PACK_DIR / s["bundle_rel_path"]).read_bytes()
            actual_sha = hashlib.sha256(raw).hexdigest()
            self.assertEqual(actual_sha, s["sha256"])
            self.assertEqual(actual_sha, s["source_in_1414"]["finalized_sha256"])
            txt = raw.decode("utf-8")
            self.assertEqual(PLACEHOLDER_RE.findall(txt), [], f"Placeholder in {s['slot_id']}")
            self.assertEqual(INTERNAL_LEAK_RE.findall(txt), [], f"Internal leak in {s['slot_id']}")

    def test_04_path_uniqueness_and_overwrite_create_validity(self) -> None:
        slot_ids = [s["slot_id"] for s in self.manifest["write_slots"]]
        self.assertEqual(len(set(slot_ids)), 16)
        for s in self.manifest["write_slots"]:
            self.assertIn(s["apply_action"], ("overwrite", "create"))
            self.assertIn(s["destination_repo"], ("pgextwin/build-clean-candidate", "pgextwin/catalog-clean-candidate"))

    def test_05_dry_run_and_temp_apply_match_manifest(self) -> None:
        slots = applicator.verify_bundle(self.manifest, PACK_DIR, destination="all")
        self.assertEqual(len(slots), 16)
        self.assertEqual(len(applicator.verify_bundle(self.manifest, PACK_DIR, destination="build")), 6)
        self.assertEqual(len(applicator.verify_bundle(self.manifest, PACK_DIR, destination="catalog")), 10)

        with tempfile.TemporaryDirectory() as tmp:
            b_out = Path(tmp) / "build"
            c_out = Path(tmp) / "catalog"
            counts = applicator.apply_verified_slots(slots, PACK_DIR, b_out, c_out)
            self.assertEqual(counts["pgextwin/build-clean-candidate"], 6)
            self.assertEqual(counts["pgextwin/catalog-clean-candidate"], 10)
            for s in slots:
                root = b_out if s["destination_repo"] == "pgextwin/build-clean-candidate" else c_out
                out_file = root / s["destination_path"]
                self.assertTrue(out_file.is_file())
                self.assertEqual(hashlib.sha256(out_file.read_bytes()).hexdigest(), s["sha256"])

    def test_06_failsafe_rejects_placeholder_hash_mismatch_and_collision(self) -> None:
        # 1. Path collision
        dup_manifest = copy.deepcopy(self.manifest)
        dup_manifest["write_slots"].append(copy.deepcopy(dup_manifest["write_slots"][0]))
        with self.assertRaises(ValueError):
            applicator.verify_bundle(dup_manifest, PACK_DIR)

        # 2. Hash mismatch
        bad_hash_manifest = copy.deepcopy(self.manifest)
        bad_hash_manifest["write_slots"][0]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            applicator.verify_bundle(bad_hash_manifest, PACK_DIR)

        # 3. Placeholder injection in a temp copy of bundle
        with tempfile.TemporaryDirectory() as tmp:
            tmp_pack = Path(tmp) / "pack"
            shutil.copytree(PACK_DIR / "bundles", tmp_pack / "bundles")
            target = tmp_pack / self.manifest["write_slots"][0]["bundle_rel_path"]
            injected = target.read_text(encoding="utf-8") + "\n{{FAKE_TOKEN}}\n"
            target.write_text(injected, encoding="utf-8")
            inj_manifest = copy.deepcopy(self.manifest)
            inj_manifest["write_slots"][0]["sha256"] = hashlib.sha256(injected.encode("utf-8")).hexdigest()
            with self.assertRaises(ValueError):
                applicator.verify_bundle(inj_manifest, tmp_pack)

    def test_07_readme_lists_all_16_slots(self) -> None:
        for s in self.manifest["write_slots"]:
            self.assertIn(f"`{s['destination_path']}`", self.readme)
            self.assertIn(f"`{s['doc_id']}`", self.readme)

    def test_08_governance_guardrails(self) -> None:
        ni = self.manifest["numerator_impact"]
        self.assertEqual(ni["ready_to_apply_documents"], "14/68")
        self.assertEqual(ni["excluded_blocked_documents"], "54/68")
        self.assertEqual(ni["ready_to_apply_write_slots"], 16)
        self.assertEqual(ni["clean_repo_applied_actual"], "0/68")
        self.assertFalse(ni["live_public_pages_modified"])
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"Governance guardrail {k} must remain False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
