"""Tests of unsigned generation; real existing compiler, simulated dotnet only."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import prepare_cli_presign as p
from test_contract import fixture, COMMIT, CATALOG_ID, BUILD_ID

class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.registry = self.d / "registry.json"
        self.registry.write_text(json.dumps(fixture()), encoding="utf-8")
        self.rootfile = self.d / "offline-root.json"
        self.rootfile.write_text("test-only root placeholder", encoding="utf-8")
        self.out = self.d / "new-output"
        self.mock_head = patch.object(p, "head", return_value=COMMIT)
        self.mock_head.start()
        self.addCleanup(self.mock_head.stop)
        self.addCleanup(self.tmp.cleanup)

    def args(self, mode="feed", extra=()):
        return p.parser().parse_args(["--mode", mode, "--source-commit", COMMIT,
            "--catalog-commit", COMMIT, "--catalog-repository-id", str(CATALOG_ID),
            "--build-repository-id", str(BUILD_ID), "--registry", str(self.registry),
            "--offline-root", str(self.rootfile), "--offline-root-sha256", p.digest(self.rootfile),
            "--output", str(self.out), *extra])

    def test_real_compiler_and_receipt(self):
        r = p.prepare(self.args())
        feed = self.out / p.FEED_NAME
        self.assertTrue(feed.is_file())
        self.assertEqual(r["assets"], [{"name": p.FEED_NAME,
            "bytes": feed.stat().st_size, "sha256": p.digest(feed)}])
        self.assertEqual(json.loads((self.out / p.RECEIPT_NAME).read_text()), r)
        self.assertFalse(r["realSignature"])
        self.assertFalse(r["publicationAuthorized"])

    def test_no_clobber(self):
        p.prepare(self.args())
        original = (self.out / p.FEED_NAME).read_bytes()
        with self.assertRaises(ValueError):
            p.prepare(self.args())
        self.assertEqual((self.out / p.FEED_NAME).read_bytes(), original)

    def test_dry_run_no_output_or_subprocess(self):
        with patch.object(p, "run") as invoke:
            r = p.prepare(self.args("both", ["--dry-run"]))
        self.assertEqual(r["status"], "dry-run")
        self.assertEqual(r["steps"], 3)
        invoke.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_wrong_commit_denied(self):
        with patch.object(p, "head", return_value="9"*40), self.assertRaises(ValueError):
            p.prepare(self.args())
        self.assertFalse(self.out.exists())

    def test_wrong_trust_digest_denied(self):
        a = self.args("cli")
        a.offline_root_sha256 = "0"*64
        with self.assertRaises(ValueError):
            p.prepare(a)
        self.assertFalse(self.out.exists())

    def test_invalid_registry_no_success_receipt(self):
        bad = fixture()
        bad["packages"][0]["routes"][0]["release"]["assets"][0]["sha256"] = "9"*64
        self.registry.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(p.subprocess.CalledProcessError):
            p.prepare(self.args())
        self.assertFalse((self.out / p.RECEIPT_NAME).exists())

    def test_partial_policy_denied(self):
        with self.assertRaises(ValueError):
            p.prepare(self.args("cli", ["--install-approval-workflow", "review.yml"]))
        self.assertFalse(self.out.exists())

    def test_cli_command_and_receipt_simulated_not_native(self):
        a = self.args("cli", ["--install-approval-workflow", "review.yml",
            "--install-build-workflow", "build.yml", "--install-sequence-floor", "7"])
        calls = []
        def fake_run(cmd, root):
            calls.append([str(x) for x in cmd])
            if cmd[0] == "dotnet":
                (self.out / "publish").mkdir()
                (self.out / "publish" / p.CLI_NAME).write_bytes(b"MZtest-only")
                (self.out / "publish" / "companion.dll").write_bytes(b"not included")
            else:
                self.assertEqual(root, self.out / "cli")
                self.assertEqual([q.name for q in root.iterdir()], [p.CLI_NAME])
        with patch.object(p, "run", side_effect=fake_run):
            r = p.prepare(a)
        self.assertEqual(calls[0][:2], ["dotnet", "publish"])
        self.assertIn("win-x64", calls[0])
        self.assertIn("-p:EnablePgExtWinInstallPlan=true", calls[0])
        self.assertIn("-p:InstallSequenceFloor=7", calls[0])
        self.assertIn("-p:OfflineTrustRootSha256="+p.digest(self.rootfile), calls[0])
        self.assertTrue(calls[1][-2].endswith("smoke_cli.py"))
        self.assertEqual(r["assets"][0]["sha256"], p.digest(self.out / "cli" / p.CLI_NAME))
        self.assertFalse(r["realPgApply"])

if __name__ == "__main__":
    unittest.main()
