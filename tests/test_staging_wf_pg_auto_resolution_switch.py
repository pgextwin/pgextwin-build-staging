#!/usr/bin/env python3
"""Static verification tests for staging workflow PostgreSQL auto-resolution switch."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FLEET_WF = REPO_ROOT / ".github" / "workflows" / "fleet-rehearsal.yml"
TOKENIZER_WF = REPO_ROOT / ".github" / "workflows" / "pg_tokenizer-candidate.yml"
INSTALL_PS1 = REPO_ROOT / "scripts" / "install-postgresql.ps1"
RESOLVER_PY = REPO_ROOT / "scripts" / "resolve_postgresql.py"
RESOLVER_PS1 = REPO_ROOT / "scripts" / "resolve-postgresql.ps1"
APPLY_DOC = REPO_ROOT / "docs" / "postgresql-auto-resolution-wf-switch-apply-v1" / "POSTGRESQL-AUTO-RESOLUTION-WF-SWITCH-APPLY.md"

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)


class TestStagingWfPgAutoResolutionSwitch(unittest.TestCase):
    def test_resolver_scripts_exist(self) -> None:
        self.assertTrue(RESOLVER_PY.is_file())
        self.assertTrue(RESOLVER_PS1.is_file())

    def test_install_postgresql_ps1_uses_auto_resolution_not_choco(self) -> None:
        txt = INSTALL_PS1.read_text(encoding="utf-8")
        self.assertIn("resolve-postgresql.ps1", txt)
        self.assertIn("download --major $Major --dest-dir $dest --receipt $receiptPath", txt)
        self.assertIn("Get-Content -LiteralPath $receiptPath", txt)
        self.assertIn("postgres.exe", txt)
        self.assertIn("pg_config.exe", txt)
        self.assertIn("PGROOT=$pgRoot", txt)
        self.assertIn("PGPORT=$TestPort", txt)
        self.assertNotIn("choco install", txt)
        self.assertNotIn("postgresql-14.24-1-windows-x64.exe", txt)
        self.assertNotIn("postgresql-18.6-5-windows-x64.exe", txt)

    def test_fleet_rehearsal_yml_delegates_without_choco_pins(self) -> None:
        txt = FLEET_WF.read_text(encoding="utf-8")
        self.assertIn("versions.json + EDB ZIP auto-resolution", txt)
        self.assertIn("./scripts/install-postgresql.ps1 -Major $m.major -TestPort $m.testPort", txt)
        self.assertNotIn("-ChocolateyPackage", txt)
        self.assertNotIn("-ChocolateyVersion", txt)
        self.assertNotIn("choco install", txt)

    def test_pg_tokenizer_candidate_yml_uses_auto_resolution_not_choco(self) -> None:
        txt = TOKENIZER_WF.read_text(encoding="utf-8")
        self.assertIn("versions.json + EDB ZIP auto-resolution", txt)
        self.assertIn("./scripts/resolve-postgresql.ps1 download --major ${{ matrix.pg }}", txt)
        self.assertIn("Get-Content -LiteralPath $receipt", txt)
        self.assertIn("postgres.exe", txt)
        self.assertIn("pg_config.exe", txt)
        self.assertIn("PG_ROOT=$pgRoot", txt)
        self.assertNotIn("choco_version", txt)
        self.assertNotIn("choco install", txt)
        self.assertNotIn("18.7.1", txt)

    def test_apply_doc_bilingual_and_public_safety(self) -> None:
        doc = APPLY_DOC.read_text(encoding="utf-8")
        self.assertIn("## 日本語説明（JA）", doc)
        self.assertIn("## English Explanation (EN)", doc)
        self.assertIsNotNone(JA_CHAR_RE.search(doc))
        for path in (FLEET_WF, TOKENIZER_WF, INSTALL_PS1, APPLY_DOC):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\ufffd", text, f"{path.name} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{path.name} contains {token}")


    def test_pin_diff_warning_helper_behavior_and_wiring(self) -> None:
        import io
        import json
        import tempfile
        from contextlib import redirect_stdout
        import importlib.util

        warn_script = REPO_ROOT / "scripts" / "warn_postgresql_pin_diff.py"
        metadata_file = REPO_ROOT / "metadata" / "postgresql.json"
        self.assertTrue(warn_script.is_file())
        self.assertTrue(metadata_file.is_file())

        spec = importlib.util.spec_from_file_location("warn_postgresql_pin_diff", warn_script)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        # Verify both target workflows wire the non-blocking warning helper
        self.assertIn("warn_postgresql_pin_diff.py", INSTALL_PS1.read_text(encoding="utf-8"))
        self.assertIn("warn_postgresql_pin_diff.py", TOKENIZER_WF.read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)

            # Case 1: Diff detected (18.8 vs pinned 18.7) -> ::warning + GITHUB_STEP_SUMMARY, exit 0
            rec_diff = td_path / "receipt_diff.json"
            rec_diff.write_text(json.dumps({
                "resolved": [{"major": "18", "minor": 8, "version": "18.8-1", "source": "versions.json", "sha256": "a" * 64}]
            }), encoding="utf-8")
            sum_diff = td_path / "summary_diff.md"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mod.run_check("18", metadata_file, rec_diff, str(sum_diff))
            self.assertEqual(rc, 0)
            self.assertIn("::warning title=PostgreSQL minor diff (PG18)::", buf.getvalue())
            self.assertTrue(sum_diff.is_file())
            self.assertIn("18.7", sum_diff.read_text(encoding="utf-8"))
            self.assertIn("18.8", sum_diff.read_text(encoding="utf-8"))

            # Case 2: Up-to-date (18.7 == pinned 18.7) -> no ::warning, exit 0
            rec_same = td_path / "receipt_same.json"
            rec_same.write_text(json.dumps({
                "resolved": [{"major": "18", "minor": 7, "version": "18.7-4", "source": "versions.json", "sha256": "b" * 64}]
            }), encoding="utf-8")
            sum_same = td_path / "summary_same.md"
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = mod.run_check("18", metadata_file, rec_same, str(sum_same))
            self.assertEqual(rc2, 0)
            self.assertNotIn("::warning", buf2.getvalue())
            self.assertFalse(sum_same.exists())

            # Case 3: Missing receipt / error -> ::warning only, still exit 0 (never fails build)
            sum_err = td_path / "summary_err.md"
            buf3 = io.StringIO()
            with redirect_stdout(buf3):
                rc3 = mod.run_check("18", metadata_file, td_path / "missing.json", str(sum_err))
            self.assertEqual(rc3, 0)
            self.assertIn("::warning", buf3.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
