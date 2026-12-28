#!/usr/bin/env python3
"""Unit tests for remaining-8 public docs direct-apply input and fail-closed applier."""

from __future__ import annotations

import hashlib
import os
import pathlib
import re
from urllib.parse import urljoin
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import apply_remaining8_direct_input as mod  # noqa: E402


class Remaining8DirectApplyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = mod.load_direct_input()


    def prepare_existing_test_templates(self, tpl_dir: pathlib.Path) -> None:
        # Original unit test uses a local test-only spec copy. Adapt its
        # existing placeholders to the new per-placement template contract.
        for doc in self.spec["documents"]:
            body = f"# {doc['docId']}\n" + "\n".join(doc["requiredTokens"]) + "\n"
            for placement in doc["placements"]:
                relative = placement.get("templateRelativePath")
                if relative is not None:
                    data = (body + placement["targetRepo"] + "\n").encode("utf-8")
                    dest = tpl_dir / relative
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
                    placement["templateSha256"] = hashlib.sha256(data).hexdigest()
                else:
                    (tpl_dir / f"{doc['docId']}.md").write_text(body, encoding="utf-8")

    def test_committed_spec_has_zero_fabricated_values_and_matches_live_counts(self) -> None:
        mod.check_spec(self.spec)
        snap = self.spec["candidateStateSnapshot"]
        self.assertEqual(snap["buildCleanCandidate"]["prNumber"], 1)
        self.assertEqual(snap["catalogCleanCandidateDocs"]["prNumber"], 2)
        self.assertEqual(snap["buildCleanCandidate"]["releasesCount"], 0)
        self.assertEqual(snap["catalogCleanCandidateDocs"]["releasesCount"], 0)
        self.assertEqual(snap["cleanProductionAppliedDocuments"], 0)

    def test_rejects_placeholder_and_malformed_values(self) -> None:
        for bad in [
            {"{{RELEASE_DATE}}": "TBD"},
            {"{{RELEASE_DATE}}": "2026/12/28"},
            {"{{GA_ID}}": "G-XXXX"},
            {"{{CLI_RELEASE_TAG}}": "v1.0.0"},
            {"{{CLI_VERSION}}": "{{CLI_VERSION}}"},
        ]:
            with self.assertRaises(ValueError):
                mod.validate_token_values(self.spec, bad)

    def test_wave_a_unlocks_6_docs_8_placements_while_keeping_privacy_blocked(self) -> None:
        wave_a_values = {
            "{{CLI_VERSION}}": "1.0.0",
            "{{CLI_RELEASE_TAG}}": "cli-v1.0.0",
            "{{RELEASE_TAG}}": "v1.0.0",
            "{{RELEASE_DATE}}": "2027-01-15",
            "{{REVIEW_DATE}}": "2027-01-15",
            "{{EFFECTIVE_DATE}}": "2027-01-15",
            "{{GA_ID}}": None,
        }
        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = pathlib.Path(tmp) / "tpl"
            out_dir = pathlib.Path(tmp) / "out"
            tpl_dir.mkdir()
            self.prepare_existing_test_templates(tpl_dir)

            res = mod.apply_ready_documents(self.spec, wave_a_values, tpl_dir, out_dir)
            self.assertEqual(res["appliedDocuments"], 6)
            self.assertEqual(res["appliedPlacements"], 8)
            self.assertEqual(res["blockedDocuments"], 2)
            blocked_ids = {b["docId"] for b in res["blockedDetails"]}
            self.assertEqual(blocked_ids, {"privacy-en", "privacy-ja"})

    def test_wave_a_plus_b_unlocks_all_8_docs_10_placements_with_zero_leaks(self) -> None:
        full_values = {
            "{{CLI_VERSION}}": "1.0.0",
            "{{CLI_RELEASE_TAG}}": "cli-v1.0.0",
            "{{RELEASE_TAG}}": "v1.0.0",
            "{{RELEASE_DATE}}": "2027-01-15",
            "{{REVIEW_DATE}}": "2027-01-15",
            "{{EFFECTIVE_DATE}}": "2027-01-15",
            "{{GA_ID}}": "G-99999999",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = pathlib.Path(tmp) / "tpl"
            out_dir = pathlib.Path(tmp) / "out"
            tpl_dir.mkdir()
            self.prepare_existing_test_templates(tpl_dir)

            res = mod.apply_ready_documents(self.spec, full_values, tpl_dir, out_dir)
            self.assertEqual(res["appliedDocuments"], 8)
            self.assertEqual(res["appliedPlacements"], 10)
            self.assertEqual(res["blockedDocuments"], 0)
            for p in out_dir.rglob("*.md"):
                txt = p.read_text(encoding="utf-8")
                self.assertNotIn("{{", txt)
                self.assertNotIn("}}", txt)


@unittest.skipUnless(os.environ.get("PGEXTWIN_WAVE_A_SOURCE_PATCHES"),
                     "Supply the three existing #1489/#1491 fixed patches for real preimage regression")
class ActualWaveAPlacementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = mod.load_direct_input()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.templates = pathlib.Path(self.tmp.name) / "templates"
        self.source_patches = pathlib.Path(os.environ["PGEXTWIN_WAVE_A_SOURCE_PATCHES"])

    def test_actual_8_unchanged_source_templates_and_cross_repo_links(self) -> None:
        self.assertEqual(mod.prepare_wave_a_templates(self.spec, self.source_patches, self.templates), 8)
        rows = {}
        for doc in self.spec["documents"]:
            if doc["wave"] != "wave_a_formal_cutover":
                continue
            for p in doc["placements"]:
                raw = mod.read_placement_template(doc, p, self.templates).encode("utf-8")
                self.assertEqual(hashlib.sha256(raw).hexdigest(), p["templateSha256"])
                self.assertEqual(set(mod.TOKEN_PATTERN.findall(raw.decode("utf-8"))), set(doc["requiredTokens"]))
                rows[(doc["docId"], p["targetRepo"])] = raw
        self.assertEqual(len(rows), 8)
        actual = {r["priorCandidateRepository"]: r for r in self.spec["phaseBRepositoryReadback"]["rows"]}
        self.assertEqual({r["repositoryId"]:r["currentRepository"] for r in actual.values()},
                         {1512723678:"pgextwin/build",1512723737:"pgextwin/catalog"})
        for doc_id, names in (
            ("changelog-en", ["docs/releases/release-notes-en.md","CONTRIBUTING.md","SECURITY.md","SUPPORT.md"]),
            ("changelog-ja", ["docs/releases/release-notes-ja.md","CONTRIBUTING_ja.md","SECURITY_ja.md","SUPPORT_ja.md"]),
        ):
            build_repo = "pgextwin/build-clean-candidate"
            catalog_repo = "pgextwin/catalog-clean-candidate"
            b = rows[(doc_id, build_repo)].decode("utf-8")
            c = rows[(doc_id, catalog_repo)].decode("utf-8")
            self.assertNotEqual(b, c)
            self.assertEqual(sum(x != y for x,y in zip(b.splitlines(),c.splitlines())),1)
            for name in names:
                want = "https://github.com/pgextwin/build/blob/main/" + name
                self.assertIn(f"]({name})", b)
                self.assertIn(f"]({want})", c)
                self.assertNotIn(f"]({name})", c)
                build_base = "https://github.com/" + actual[build_repo]["currentRepository"] + "/blob/main/CHANGELOG.md"
                catalog_base = "https://github.com/" + actual[catalog_repo]["currentRepository"] + "/blob/main/CHANGELOG.md"
                self.assertEqual(urljoin(build_base, name), want)
                self.assertEqual(urljoin(catalog_base, want), want)
                self.assertNotEqual(urljoin(catalog_base, name), want)

    def test_actual_wrong_repository_template_rejected(self) -> None:
        mod.prepare_wave_a_templates(self.spec, self.source_patches, self.templates)
        doc = next(d for d in self.spec["documents"] if d["docId"] == "changelog-en")
        build = next(p for p in doc["placements"] if "/build-" in p["targetRepo"])
        catalog = next(p for p in doc["placements"] if "/catalog-" in p["targetRepo"])
        raw = (self.templates / build["templateRelativePath"]).read_bytes()
        (self.templates / catalog["templateRelativePath"]).write_bytes(raw)
        with self.assertRaises(ValueError):
            mod.read_placement_template(doc, catalog, self.templates)

    def test_actual_pending_values_remain_null_and_zero_placements(self) -> None:
        mod.prepare_wave_a_templates(self.spec, self.source_patches, self.templates)
        nulls = {k:v["value"] for k,v in self.spec["pendingTokens"].items()}
        self.assertTrue(all(v is None for v in nulls.values()))
        result = mod.apply_ready_documents(self.spec, nulls, self.templates, pathlib.Path(self.tmp.name) / "out")
        self.assertEqual((result["appliedDocuments"], result["appliedPlacements"], result["blockedDocuments"]),(0,0,8))
        self.assertEqual(result["writtenFiles"],[])


if __name__ == "__main__":
    unittest.main()
