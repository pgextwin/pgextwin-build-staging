"""Offline preparation tests; no native Windows client's success is simulated as measured."""
from __future__ import annotations
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.request
import zipfile

import run as probe


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_safe_member(self):
        self.assertEqual(probe.safe_parts("AppxMetadata/AppxBundleManifest.xml"),
                         ("AppxMetadata", "AppxBundleManifest.xml"))

    def test_unsafe_members(self):
        for name in ["../outside", "/outside", "C:/outside", "a\\b", "a//b",
                     "a/../b", "a/./b", "a/b.", "a/b ", "a/b?"]:
            with self.subTest(name=name), self.assertRaises(probe.Hold):
                probe.safe_parts(name)

    def make_bundle(self, architectures=("x64",)):
        path = self.root / "outer.zip"
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as x64:
            x64.writestr("winget.exe", b"synthetic-not-a-real-exe")
            x64.writestr("resources/file", b"test")
        xml = "<Bundle><Packages>" + "".join(
            f'<Package Type="application" Architecture="{a}" FileName="{i}.msix"/>'
            for i, a in enumerate(architectures)) + "</Packages></Bundle>"
        with zipfile.ZipFile(path, "w") as outer:
            outer.writestr("AppxMetadata/AppxBundleManifest.xml", xml)
            for i, _ in enumerate(architectures):
                outer.writestr(f"{i}.msix", payload.getvalue())
        return path

    def test_x64_msix_selection_without_execution(self):
        exe = probe.unpack_winget(self.make_bundle(("arm64", "x64")), self.root)
        self.assertEqual(exe.read_bytes(), b"synthetic-not-a-real-exe")
        self.assertEqual((exe.parent / "resources/file").read_bytes(), b"test")

    def test_no_x64_app_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle(("arm64",)), self.root)

    def test_ambiguous_x64_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle(("x64", "x64")), self.root)

    def test_zip_path_escape_refused(self):
        archive = self.root / "bad.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("../outside", b"test")
        with self.assertRaises(probe.Hold):
            probe.extract_local_zip(archive, self.root / "out")
        self.assertFalse((self.root / "outside").exists())

    def test_zip_symlink_refused(self):
        archive = self.root / "bad.zip"
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr(info, "../outside")
        with self.assertRaises(probe.Hold):
            probe.extract_local_zip(archive, self.root / "out")

    def test_case_collision_refused(self):
        archive = self.root / "bad.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("file", "one")
            z.writestr("FILE", "two")
        with self.assertRaises(probe.Hold):
            probe.extract_local_zip(archive, self.root / "out")

    def test_anonymous_environment(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "sentinel", "GH_TOKEN": "sentinel",
                                     "SCOOP_GH_TOKEN": "sentinel", "AWS_SECRET_ACCESS_KEY": "sentinel",
                                     "SCOOP": "not-a-scratch-path"}):
            env = probe.isolated_env(self.root / "home")
        for variable in ("GITHUB_TOKEN", "GH_TOKEN", "SCOOP_GH_TOKEN", "AWS_SECRET_ACCESS_KEY"):
            self.assertNotIn(variable, env)
        self.assertTrue(Path(env["SCOOP"]).is_relative_to(self.root))
        self.assertTrue(Path(env["XDG_CONFIG_HOME"]).is_relative_to(self.root))

    def test_checkver_success(self):
        r = subprocess.CompletedProcess([], 0, "pgextwin: \x1b[32m1.0.0\x1b[0m\r\n", "")
        self.assertTrue(probe.checkver_matches(r))

    def test_checkver_failure(self):
        for code, stdout in [(1, "pgextwin: 1.0.0"), (0, "pgextwin: 1.0.1"),
                             (0, "pgextwin: 1.0.0 (scoop version is 0.9.0)"),
                             (0, "pgextwin: 1.0.0\npgextwin: 1.0.0")]:
            with self.subTest(code=code, stdout=stdout):
                self.assertFalse(probe.checkver_matches(subprocess.CompletedProcess([], code, stdout, "")))

    def test_pinned_get_and_rehash_without_network(self):
        body = b"public-asset-fixture"

        class Response(io.BytesIO):
            status = 200

        class Opener:
            def open(self, req, timeout):
                self.request = req
                return Response(body)

        opener = Opener()
        expected = hashlib.sha256(body).hexdigest()
        with patch.object(urllib.request, "build_opener", return_value=opener):
            receipt = probe.download_pinned("https://github.com/example/release", self.root / "data",
                                            len(body), expected)
        self.assertEqual(receipt, {"httpStatus": 200, "bytes": len(body), "sha256": expected})
        self.assertIsNone(opener.request.get_header("Authorization"))
        self.assertEqual((self.root / "data").read_bytes(), body)

    def test_bad_public_bytes_refused_without_network(self):
        class Response(io.BytesIO):
            status = 200

        class Opener:
            def open(self, req, timeout):
                return Response(b"bad")

        with patch.object(urllib.request, "build_opener", return_value=Opener()):
            with self.assertRaises(probe.Hold):
                probe.download_pinned("https://github.com/example/release", self.root / "data",
                                      3, "0" * 64)

    def test_fixed_manifest_readback(self):
        expected = hashlib.sha256(b"original").hexdigest()
        source = self.root / "exact"
        source.write_bytes(b"original")
        with patch.object(probe, "MANIFESTS", {"exact": expected}):
            self.assertEqual(probe.count_exact(self.root), 1)
            source.write_bytes(b"changed")
            self.assertEqual(probe.count_exact(self.root), 0)

    @unittest.skipIf(os.name == "nt", "non-Windows scope refusal test")
    def test_non_windows_dispatch_refusal(self):
        with patch.dict(os.environ, {"RUNNER_TEMP": str(self.root)}, clear=True):
            self.assertEqual(probe.main(), 1)
        got = json.loads((self.root / "pgextwin-cli-distribution-windows-receipt.json").read_text())
        self.assertEqual(got["reason"], "INVALID_DISPATCH_SCOPE")
        self.assertFalse(got["targetExecutableExecuted"])
        self.assertEqual(got["winget"]["status"], "NOT_RUN")
        self.assertEqual(got["scoop"]["status"], "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
