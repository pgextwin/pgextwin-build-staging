"""Offline preparation tests; no native Windows client's success is simulated as measured."""
from __future__ import annotations
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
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

    def make_bundle(self, architectures=("x64",), *, stub=False, version="1.30.320.0"):
        path = self.root / "outer.zip"
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as x64:
            x64.writestr("winget.exe", b"synthetic-not-a-real-exe")
            x64.writestr("resources/file", b"test")
        packages = []
        with zipfile.ZipFile(path, "w") as outer:
            for i, arch in enumerate(architectures):
                name = ("AppInstaller_x64.msix" if arch == "x64"
                        and "x64" not in architectures[:i] else f"{i}.msix")
                packages.append(f'<Package Type="application" Architecture="{arch}" '
                                f'FileName="{name}" Version="{version}"/>')
                outer.writestr(name, payload.getvalue())
            if stub:
                packages.append(r'<Package Type="application" Architecture="x64" '
                                r'FileName="AppxMetadata\Stub\AppInstaller_x64_stub.msix" '
                                r'Version="1.30.319.0" IsStub="true"/>')
                outer.writestr("AppxMetadata/Stub/AppInstaller_x64_stub.msix",
                               b"synthetic-not-the-application")
            xml = "<Bundle><Packages>" + "".join(packages) + "</Packages></Bundle>"
            outer.writestr("AppxMetadata/AppxBundleManifest.xml", xml)
        return path

    def test_x64_msix_selection_without_execution(self):
        exe = probe.unpack_winget(self.make_bundle(("arm64", "x64")), self.root)
        self.assertEqual(exe.read_bytes(), b"synthetic-not-a-real-exe")
        self.assertEqual((exe.parent / "resources/file").read_bytes(), b"test")

    def test_actual_bundle_x64_stub_layout(self):
        exe = probe.unpack_winget(self.make_bundle(("arm64", "x64"), stub=True), self.root)
        self.assertEqual(exe.read_bytes(), b"synthetic-not-a-real-exe")

    def test_stub_only_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle((), stub=True), self.root)

    def test_wrong_application_version_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle(version="1.30.319.0"), self.root)

    def test_no_x64_app_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle(("arm64",)), self.root)

    def test_ambiguous_x64_not_success(self):
        with self.assertRaises(probe.Hold):
            probe.unpack_winget(self.make_bundle(("x64", "x64")), self.root)

    @unittest.skipUnless(shutil.which("git"), "local git required")
    def test_raw_git_source_bytes_after_archive_eol_conversion(self):
        repo = self.root / "repo"
        repo.mkdir()
        git = shutil.which("git")
        env = probe.isolated_env(self.root / "home")

        def run_git(*args):
            return subprocess.run([git, "-C", str(repo), *args], env=env,
                                  capture_output=True, check=True).stdout

        run_git("init", "--quiet")
        (repo / ".gitattributes").write_bytes(b"* text eol=crlf\n*.dll -text\n")
        (repo / "a.ps1").write_bytes(b"first\nsecond\n")
        (repo / "b.dll").write_bytes(b"binary\0\xff")
        run_git("add", ".")
        run_git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "--quiet", "-m", "fixture")
        commit = run_git("rev-parse", "HEAD").decode("ascii").strip()
        raw = {name: run_git("cat-file", "blob", commit + ":" + name)
               for name in ("a.ps1", "b.dll")}
        pins = {name: probe.git_blob_bytes(data) for name, data in raw.items()}
        archive = self.root / "archive.zip"
        run_git("archive", "--format=zip", "--output=" + str(archive), commit)
        source = self.root / "archive"
        probe.extract_local_zip(archive, source)
        self.assertEqual((source / "a.ps1").read_bytes(), b"first\r\nsecond\r\n")
        self.assertEqual(sum(probe.git_blob(source / p) == h for p, h in pins.items()), 1)
        with patch.object(probe, "SCOOP_COMMIT", commit), \
                patch.object(probe, "SCOOP_BLOBS", {"a.ps1": "0" * 40}):
            with self.assertRaises(probe.Hold):
                probe.materialize_pinned_scoop_blobs(git, repo, source, self.root, env)
        self.assertEqual((source / "a.ps1").read_bytes(), b"first\r\nsecond\r\n")
        with patch.object(probe, "SCOOP_COMMIT", commit), patch.object(probe, "SCOOP_BLOBS", pins):
            probe.materialize_pinned_scoop_blobs(git, repo, source, self.root, env)
        self.assertEqual({p: (source / p).read_bytes() for p in pins}, raw)
        self.assertEqual(sum(probe.git_blob(source / p) == h for p, h in pins.items()), 2)

    def test_cleanup_real_owned_scratch(self):
        owned = self.root / "owned"
        owned.mkdir()
        (owned / "file").write_bytes(b"owned")
        outside = self.root / "outside"
        outside.write_bytes(b"unchanged")
        detail = {}
        self.assertTrue(probe.cleanup_owned_scratch(owned, detail))
        self.assertEqual(detail["readOnlyFileRetries"], 0)
        self.assertEqual(outside.read_bytes(), b"unchanged")

    def test_cleanup_readonly_unlink_scope(self):
        root = self.root / "owned"
        child = root / "child"
        target = child / "file"
        directory = SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0)
        regular = SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=1,
                                 st_file_attributes=stat.FILE_ATTRIBUTE_READONLY)
        error = PermissionError("synthetic diagnostic must not be exported")
        error.winerror = 5

        def eligible(path=target, operation=os.unlink, e=error, windows=True,
                     file=regular, parent=directory, base=directory):
            values = {root: base, child: parent, target: file}
            with patch.object(Path, "lstat", autospec=True, side_effect=lambda p: values[p]):
                return probe.readonly_owned_unlink(root, str(path), operation, e, windows=windows)

        self.assertTrue(eligible())
        self.assertFalse(eligible(path=self.root / "outside"))
        self.assertFalse(eligible(path=root))
        self.assertFalse(eligible(operation=os.rmdir))
        self.assertFalse(eligible(windows=False))
        self.assertFalse(eligible(e=OSError("not permission denied")))
        share = PermissionError("sharing violation")
        share.winerror = 32
        self.assertFalse(eligible(e=share))
        self.assertFalse(eligible(file=SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=1,
                                                       st_file_attributes=0)))
        self.assertFalse(eligible(file=SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=2,
                                                       st_file_attributes=stat.FILE_ATTRIBUTE_READONLY)))
        self.assertFalse(eligible(file=SimpleNamespace(st_mode=stat.S_IFLNK, st_nlink=1,
                                                       st_file_attributes=stat.FILE_ATTRIBUTE_READONLY)))
        self.assertFalse(eligible(file=SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=1,
                              st_file_attributes=stat.FILE_ATTRIBUTE_READONLY | stat.FILE_ATTRIBUTE_REPARSE_POINT)))
        self.assertFalse(eligible(parent=SimpleNamespace(st_mode=stat.S_IFDIR,
                                                        st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)))
        self.assertFalse(eligible(base=SimpleNamespace(st_mode=stat.S_IFDIR,
                                                      st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)))

    def test_cleanup_callback_exact_single_retry(self):
        root = self.root / "owned"
        root.mkdir()
        file = root / "read-only"
        file.write_bytes(b"fixture")
        error = PermissionError("synthetic")
        error.winerror = 5

        def simulate(path, *, onerror):
            onerror(os.unlink, str(file), (type(error), error, None))
            path.rmdir()

        detail = {}
        # The genuine Windows predicate is independently tested above.
        with patch.object(probe, "readonly_owned_unlink", return_value=True) as predicate, \
                patch.object(shutil, "rmtree", side_effect=simulate):
            self.assertTrue(probe.cleanup_owned_scratch(root, detail))
        self.assertEqual(predicate.call_count, 1)
        self.assertEqual(detail, {"readOnlyFileRetries": 1})
        self.assertFalse(root.exists())

    def test_cleanup_unknown_failure_is_hold(self):
        root = self.root / "owned"
        root.mkdir()
        error = PermissionError("private sentinel path")
        error.winerror = 32

        def simulate(path, *, onerror):
            onerror(os.unlink, str(path / "locked"), (type(error), error, None))

        detail = {}
        with patch.object(shutil, "rmtree", side_effect=simulate):
            self.assertFalse(probe.cleanup_owned_scratch(root, detail))
        self.assertEqual(detail, {"readOnlyFileRetries": 0, "failureOperation": "UNLINK",
                                  "failureKind": "PERMISSION_ERROR", "win32Code": 32})
        self.assertTrue(root.exists())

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
