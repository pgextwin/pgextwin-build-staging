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


if __name__ == "__main__":
    unittest.main(verbosity=2)
