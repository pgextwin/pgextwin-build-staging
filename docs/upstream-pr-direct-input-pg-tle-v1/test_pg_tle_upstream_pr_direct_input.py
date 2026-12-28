import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PACK_DIR = Path(__file__).resolve().parent
README_PATH = PACK_DIR / "README.md"
PATCH_PATH = PACK_DIR / "pg-tle-main-win32-msvc-compat.patch"
MANIFEST_PATH = PACK_DIR / "manifest.json"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)


class TestPgTleUpstreamPrDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.patch = PATCH_PATH.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_required_sections_and_unsubmitted_state(self) -> None:
        required_tokens = [
            "## 1. 候補選定根拠と既存PR照合",
            "## 2. 上流提出用 PR タイトル（英文）",
            "## 3. 上流提出用 PR 本文（英文・`aws/pg_tle` `.github/PULL_REQUEST_TEMPLATE.md` 準拠）",
            "Issue #, if available:",
            "Description of changes:",
            "## Purpose",
            "## Changes",
            "## Compatibility",
            "## How to Test",
            "## Test Results",
            "By submitting this pull request, I confirm that my contribution is made under the terms of the Apache 2.0 license.",
            "## 4. 変更ファイル一覧と Hunk 1対1 置換対応",
            "## 5. 提出手順チェックリスト（人間実行用・未送信）",
            "## 6. 提出前の人間確認項目（日本語）",
            "Fix Windows x64 MSVC build compatibility (compatibility.h, tleextension.c, uni_api.c)",
            "48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09",
            "- [ ] Upstream Linux CI",
            "- [ ] Local Windows x64 MSVC build",
        ]
        for token in required_tokens:
            self.assertIn(token, self.readme, f"Missing required token: {token}")

        self.assertEqual(self.manifest["status"], "READY_FOR_HUMAN_PR_SUBMISSION_NOT_SENT")
        self.assertEqual(self.manifest["numerators"]["upstream_approved"], "0/79")
        self.assertEqual(self.manifest["numerators"]["upstream_sent"], "0/79")
        self.assertEqual(self.manifest["completeness_audit"]["before_count"], 2)
        self.assertEqual(self.manifest["completeness_audit"]["after_count"], 7)

    def test_no_private_prep_or_hold48_leak(self) -> None:
        combined = self.readme + "\n" + self.patch + "\n" + json.dumps(self.manifest)
        for forbidden in ("PERMISSION-01", "PERMISSION-02", "HOLD-01", "private-prep/"):
            self.assertNotIn(forbidden, combined)

    def test_referenced_urls_return_http_200(self) -> None:
        if os.environ.get("SKIP_LIVE_HTTP") == "1":
            self.skipTest("SKIP_LIVE_HTTP=1")
        urls = self.manifest["referenced_urls"]
        self.assertGreaterEqual(len(urls), 7)
        for url in urls:
            self.assertIn(url, self.readme, f"Manifest URL missing from README: {url}")
            proc = subprocess.run(
                [
                    "curl",
                    "-sS",
                    "-L",
                    "-I",
                    "-A",
                    USER_AGENT,
                    "-o",
                    "/dev/null",
                    "-w",
                    "%{http_code}",
                    url,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.stdout.strip(), "200", f"URL did not return 200: {url}")

    def test_patch_applies_cleanly_to_upstream_main_three_files(self) -> None:
        if os.environ.get("SKIP_LIVE_HTTP") == "1":
            self.skipTest("SKIP_LIVE_HTTP=1")
        sha = self.manifest["candidate"]["upstream_verified_head_sha"]
        target_files = [c["path"] for c in self.manifest["changed_files"]]
        self.assertEqual(len(target_files), 3)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for rel in target_files:
                dst = tmp_path / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                raw_url = f"https://raw.githubusercontent.com/aws/pg_tle/{sha}/{rel}"
                proc = subprocess.run(
                    ["curl", "-sS", "-L", "-f", "-A", USER_AGENT, raw_url, "-o", str(dst)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0)
            subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
            subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
            subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "-m", "base"],
                cwd=tmp_path,
                check=True,
            )
            apply_check = subprocess.run(
                ["git", "apply", "--check", "--verbose", str(PATCH_PATH)],
                cwd=tmp_path,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                apply_check.returncode,
                0,
                f"git apply --check failed:\n{apply_check.stderr}",
            )


if __name__ == "__main__":
    unittest.main()
