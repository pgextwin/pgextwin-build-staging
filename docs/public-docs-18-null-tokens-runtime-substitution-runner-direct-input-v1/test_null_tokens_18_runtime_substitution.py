#!/usr/bin/env python3
"""Offline unit tests for the 18 null-tokens runtime substitution & verification runner."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import substitute_18_null_tokens as runner

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


def make_synthetic_valid_values() -> dict[str, str]:
    sha = "a" * 64
    return {
        "{{CLI_EXE_URL}}": "https://github.com/pgextwin/pgextwin-catalog/releases/download/cli-v1.0.0/pgextwin.exe",
        "{{CLI_RELEASE_DOWNLOAD_URL}}": "https://github.com/pgextwin/pgextwin-catalog/releases/tag/cli-v1.0.0",
        "{{CLI_RELEASE_TAG}}": "cli-v1.0.0",
        "{{CLI_RELEASE_VERSION}}": "1.0.0",
        "{{CLI_SHA256}}": sha,
        "{{CLI_VERSION}}": "1.0.0",
        "{{RELEASE_TAG}}": "cli-v1.0.0",
        "{{PUBLISHED_COMBINATION_COUNT}}": "296",
        "{{SIGNED_CATALOG_SHA256}}": sha,
        "{{EFFECTIVE_DATE}}": "2026-12-31",
        "{{RELEASE_DATE}}": "2026-12-31",
        "{{REVIEW_DATE}}": "2026-12-31",
        "{{DISCUSSIONS_URL}}": "https://github.com/pgextwin/pgextwin-catalog/discussions",
        "{{SECURITY_ADVISORY_URL}}": "https://github.com/pgextwin/pgextwin-catalog/security/advisories/new",
        "{{EXIT_CODE_SPEC_URL}}": "https://pgextwin.github.io/pgextwin-catalog/en/exit-status-json-output/",
        "{{JSON_SCHEMA_URL}}": "https://pgextwin.github.io/pgextwin-catalog/en/json-schema/",
        "{{SIGNED_FEED_ENDPOINT_URL}}": "https://pgextwin.github.io/pgextwin-catalog/feed/v1/catalog.json",
        "{{GA_ID}}": "G-TEST123456",
    }


class TestNullTokens18RuntimeSubstitution(unittest.TestCase):
    def test_01_manifest_passes_verification(self) -> None:
        self.assertEqual(runner.verify_manifest(BUNDLE_DIR), [])

    def test_02_exact_18_tokens_zero_duplicates_and_strictly_null(self) -> None:
        m = runner.load_manifest()
        tokens = m["tokens"]
        self.assertEqual(len(tokens), 18)
        names = [t["token"] for t in tokens]
        self.assertEqual(len(set(names)), 18)
        for t in tokens:
            self.assertIsNone(t["value"])

    def test_03_dry_run_and_apply_substitute_cleanly_on_temp_files(self) -> None:
        vals = make_synthetic_valid_values()
        with tempfile.TemporaryDirectory() as td:
            tdir = pathlib.Path(td)
            doc = tdir / "sample.md"
            doc.write_text("Tag={{CLI_RELEASE_TAG}} Date={{RELEASE_DATE}} GA={{GA_ID}}\n", encoding="utf-8")

            errs_dry, counts_dry = runner.run_substitution(tdir, vals, apply_changes=False)
            self.assertEqual(errs_dry, [])
            self.assertEqual(counts_dry, {"sample.md": 3})
            self.assertIn("{{CLI_RELEASE_TAG}}", doc.read_text(encoding="utf-8"))

            errs_apply, counts_apply = runner.run_substitution(tdir, vals, apply_changes=True)
            self.assertEqual(errs_apply, [])
            self.assertEqual(counts_apply, {"sample.md": 3})
            self.assertEqual(doc.read_text(encoding="utf-8"), "Tag=cli-v1.0.0 Date=2026-12-31 GA=G-TEST123456\n")

    def test_04_negative_null_or_malformed_sha_or_mailto_rejected(self) -> None:
        vals = make_synthetic_valid_values()
        vals["{{CLI_SHA256}}"] = "not-a-sha"
        vals["{{GA_ID}}"] = None  # type: ignore[assignment]
        vals["{{DISCUSSIONS_URL}}"] = "mailto:test@example.com"
        errs = runner.validate_runtime_values(vals)
        self.assertTrue(any("CLI_SHA256" in e for e in errs))
        self.assertTrue(any("GA_ID" in e for e in errs))
        self.assertTrue(any("forbidden pattern 'mailto:'" in e for e in errs))

    def test_05_negative_mismatched_cutover_dates_and_leftover_token_rejected(self) -> None:
        vals = make_synthetic_valid_values()
        vals["{{REVIEW_DATE}}"] = "2027-01-01"
        errs = runner.validate_runtime_values(vals)
        self.assertTrue(any("unified cutover date mismatch" in e for e in errs))

        vals_ok = make_synthetic_valid_values()
        with tempfile.TemporaryDirectory() as td:
            tdir = pathlib.Path(td)
            (tdir / "bad.md").write_text("Unknown={{UNKNOWN_TOKEN}}\n", encoding="utf-8")
            errs_left, _ = runner.run_substitution(tdir, vals_ok, apply_changes=False)
            self.assertTrue(any("unresolved tokens remain" in e for e in errs_left))

    def test_06_negative_non_null_in_manifest_and_inflated_clean_apply_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "null-tokens-18-runtime-substitution-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["tokens"][0]["value"] = "https://example.com/fake.exe"
            bad["numerator"]["cleanProductionAppliedDocs"]["actual"] = 20
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errs = runner.verify_manifest(tmp)
            self.assertTrue(any("must remain null" in e for e in errs))
            self.assertTrue(any("cleanProductionAppliedDocs must stay 0/68" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
