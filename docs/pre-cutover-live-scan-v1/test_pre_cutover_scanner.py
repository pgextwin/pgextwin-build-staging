#!/usr/bin/env python3
"""Automated tests for pre_cutover_scanner."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from pre_cutover_scanner import SCHEMA_VERSION, scan_repositories, scan_repository

LIVE_REPORT_PATH = Path(__file__).resolve().parent / "live-scan-report.json"


def _init_git_repo(root: Path, *, message: str = "Initial clean commit") -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "Test User"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(root), "add", "."], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", message], check=True)


def _write_clean_repo_files(root: Path) -> None:
    (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (root / "THIRD-PARTY-NOTICES.md").write_text("# Third-Party Notices\n", encoding="utf-8")
    ext_dir = root / "extensions" / "demo_ext"
    (ext_dir / "licenses").mkdir(parents=True)
    (ext_dir / "licenses" / "LICENSE").write_text("PostgreSQL License\n", encoding="utf-8")
    (ext_dir / "licenses" / "NOTICE").write_text("Demo Notice\n", encoding="utf-8")
    (ext_dir / "extension.json").write_text(
        json.dumps(
            {
                "name": "demo_ext",
                "license": {
                    "files": [
                        {"repositoryPath": "licenses/LICENSE"},
                        {"repositoryPath": "licenses/NOTICE"},
                    ]
                },
            }
        ),
        encoding="utf-8",
    )


class TestPreCutoverScanner(unittest.TestCase):
    def test_clean_repository_passes_all_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "clean-repo"
            repo.mkdir()
            _write_clean_repo_files(repo)
            _init_git_repo(repo)

            report = scan_repositories([("pgextwin/clean-repo", repo)])
            self.assertEqual(report["schemaVersion"], SCHEMA_VERSION)
            self.assertTrue(report["secretValueRedacted"])
            self.assertTrue(report["cleanForCutover"])
            self.assertEqual(report["totalSecretFindings"], 0)
            self.assertEqual(report["totalInternalMemoFindings"], 0)
            self.assertEqual(report["totalHistoryFindings"], 0)
            self.assertTrue(report["allLicenseNoticeOk"])
            lic = report["repositories"][0]["licenseNotice"]
            self.assertEqual(lic["extensionCount"], 1)
            self.assertEqual(lic["extensionsWithLicenseFiles"], 1)
            self.assertEqual(lic["extensionsWithNoticeFiles"], 1)
            self.assertEqual(lic["verifiedDeclaredLicenseFileRefs"], 2)

    def test_secret_findings_report_location_only_and_redact_values(self) -> None:
        fake_aws = "AKIA" + "0123456789ABCDEF"
        fake_gh = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1L2"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "secret-repo"
            repo.mkdir()
            _write_clean_repo_files(repo)
            (repo / "config.txt").write_text(f"key1={fake_aws}\nkey2={fake_gh}\n", encoding="utf-8")
            _init_git_repo(repo)

            res = scan_repository(repo, repo_name="pgextwin/secret-repo")
            self.assertEqual(res["secretFindingsCount"], 2)
            rules = {f["ruleId"] for f in res["secretFindings"]}
            self.assertEqual(rules, {"AWS_ACCESS_KEY_ID", "GITHUB_CLASSIC_TOKEN"})
            serialized = json.dumps(res)
            self.assertNotIn(fake_aws, serialized)
            self.assertNotIn(fake_gh, serialized)

    def test_internal_memo_and_staging_leakage_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "memo-repo"
            repo.mkdir()
            _write_clean_repo_files(repo)
            (repo / "README.md").write_text(
                "See pgextwin-build-staging and private-prep (HOLD-LIVE).\n",
                encoding="utf-8",
            )
            _init_git_repo(repo)

            res = scan_repository(repo, repo_name="pgextwin/memo-repo")
            rules = {f["ruleId"] for f in res["internalMemoFindings"]}
            self.assertIn("STAGING_REPO_REF", rules)
            self.assertIn("PRIVATE_PREP_REF", rules)
            self.assertIn("HOLD_LIVE_MARKER", rules)

    def test_dirty_git_history_and_forbidden_filenames_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "history-repo"
            repo.mkdir()
            _write_clean_repo_files(repo)
            (repo / ".env.local").write_text("FOO=bar\n", encoding="utf-8")
            _init_git_repo(repo, message="Import from private-prep rehearsal/test-1")

            res = scan_repository(repo, repo_name="pgextwin/history-repo")
            rules = {f["ruleId"] for f in res["historyFindings"]}
            self.assertIn("HISTORY_PRIVATE_PREP_REF", rules)
            self.assertIn("HISTORY_REHEARSAL_REF", rules)
            self.assertIn("HISTORY_FORBIDDEN_SECRET_FILENAME", rules)

    def test_missing_license_or_declared_file_fails_license_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "bad-lic-repo"
            repo.mkdir()
            _write_clean_repo_files(repo)
            (repo / "LICENSE").unlink()
            (repo / "extensions" / "demo_ext" / "licenses" / "NOTICE").unlink()
            _init_git_repo(repo)

            res = scan_repository(repo, repo_name="pgextwin/bad-lic-repo")
            self.assertFalse(res["licenseNoticeOk"])
            issue_rules = {i["ruleId"] for i in res["licenseNotice"]["issues"]}
            self.assertIn("MISSING_ROOT_LICENSE", issue_rules)
            self.assertIn("MISSING_DECLARED_LICENSE_FILE", issue_rules)

    def test_live_scan_report_artifact_exists_and_is_valid_redacted_json(self) -> None:
        self.assertTrue(LIVE_REPORT_PATH.is_file(), "live-scan-report.json must be generated")
        data = json.loads(LIVE_REPORT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["schemaVersion"], SCHEMA_VERSION)
        self.assertTrue(data["secretValueRedacted"])
        self.assertEqual(data["repositoryCount"], 2)
        names = {r["repository"] for r in data["repositories"]}
        self.assertEqual(names, {"pgextwin/build-clean-candidate", "pgextwin/catalog-clean-candidate"})
        for r in data["repositories"]:
            self.assertEqual(len(r["headSha"]), 40)
            self.assertGreater(r["trackedFileCount"], 0)
            self.assertGreater(r["commitCount"], 0)


if __name__ == "__main__":
    unittest.main()
