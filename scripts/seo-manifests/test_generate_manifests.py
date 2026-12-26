#!/usr/bin/env python3
"""Offline fixture test suite for winget/Scoop manifest generator and SEO 6-channel pack."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import generate_manifests as gm  # noqa: E402

FIXTURE_VERSION = "1.0.0"
FIXTURE_URL = "https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe"
FIXTURE_SHA = "a1b2c3d4e5f60718293a4b5c6d7e8f90123456789abcdef0123456789abcdef0"
FIXTURE_DATE = "2026-12-31"
FIXTURE_LICENSE = "MIT"


class TestManifestGenerator(unittest.TestCase):
    def test_generate_winget_and_scoop_portable_happy_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            result = gm.generate(
                version=FIXTURE_VERSION,
                asset_url=FIXTURE_URL,
                sha256=FIXTURE_SHA,
                release_date=FIXTURE_DATE,
                license_id=FIXTURE_LICENSE,
                output_dir=out_dir,
            )
            self.assertEqual(result["status"], "OK")
            self.assertEqual(len(result["generatedFiles"]), 4)

            winget_dir = out_dir / "winget" / "p" / "pgextwin" / "pgextwin" / FIXTURE_VERSION
            ver_text = (winget_dir / "pgextwin.pgextwin.yaml").read_text(encoding="utf-8")
            inst_text = (winget_dir / "pgextwin.pgextwin.installer.yaml").read_text(encoding="utf-8")
            loc_text = (winget_dir / "pgextwin.pgextwin.locale.en-US.yaml").read_text(encoding="utf-8")

            self.assertIn("ManifestVersion: 1.6.0", ver_text)
            self.assertIn("PackageIdentifier: pgextwin.pgextwin", ver_text)
            self.assertIn(f"PackageVersion: {FIXTURE_VERSION}", ver_text)
            self.assertIn("DefaultLocale: en-US", ver_text)

            self.assertIn("InstallerType: portable", inst_text)
            self.assertIn("  - pgextwin", inst_text)
            self.assertIn(f"ReleaseDate: {FIXTURE_DATE}", inst_text)
            self.assertIn(f"InstallerUrl: {FIXTURE_URL}", inst_text)
            self.assertIn(f"InstallerSha256: {FIXTURE_SHA.upper()}", inst_text)

            self.assertIn("PackageLocale: en-US", loc_text)
            self.assertIn(f"License: {FIXTURE_LICENSE}", loc_text)
            self.assertIn("PackageUrl: https://pgextwin.github.io/catalog/", loc_text)
            self.assertIn("Moniker: pgextwin", loc_text)

            scoop_path = out_dir / "scoop" / "pgextwin.json"
            scoop_data = json.loads(scoop_path.read_text(encoding="utf-8"))
            self.assertEqual(scoop_data["version"], FIXTURE_VERSION)
            self.assertEqual(scoop_data["homepage"], "https://pgextwin.github.io/catalog/")
            self.assertEqual(scoop_data["license"], FIXTURE_LICENSE)
            self.assertEqual(scoop_data["architecture"]["64bit"]["url"], FIXTURE_URL)
            self.assertEqual(scoop_data["architecture"]["64bit"]["hash"], FIXTURE_SHA.lower())
            self.assertEqual(scoop_data["bin"], "pgextwin.exe")
            self.assertIn("$version", scoop_data["autoupdate"]["architecture"]["64bit"]["url"])

    def test_generate_zip_installer_type(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            zip_url = "https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin-1.0.0-win-x64.zip"
            gm.generate(
                version=FIXTURE_VERSION,
                asset_url=zip_url,
                sha256=FIXTURE_SHA,
                release_date=FIXTURE_DATE,
                license_id=FIXTURE_LICENSE,
                output_dir=out_dir,
                target="winget",
                installer_type="zip",
            )
            inst_path = (
                out_dir / "winget" / "p" / "pgextwin" / "pgextwin" / FIXTURE_VERSION / "pgextwin.pgextwin.installer.yaml"
            )
            inst_text = inst_path.read_text(encoding="utf-8")
            self.assertIn("InstallerType: zip", inst_text)
            self.assertIn("NestedInstallerType: portable", inst_text)
            self.assertIn("RelativeFilePath: pgextwin.exe", inst_text)

    def test_deterministic_output_across_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            r1 = gm.generate(
                version=FIXTURE_VERSION,
                asset_url=FIXTURE_URL,
                sha256=FIXTURE_SHA,
                release_date=FIXTURE_DATE,
                license_id=FIXTURE_LICENSE,
                output_dir=Path(tmp1),
            )
            r2 = gm.generate(
                version=FIXTURE_VERSION,
                asset_url=FIXTURE_URL,
                sha256=FIXTURE_SHA,
                release_date=FIXTURE_DATE,
                license_id=FIXTURE_LICENSE,
                output_dir=Path(tmp2),
            )
            hashes1 = [item["sha256"] for item in r1["generatedFiles"]]
            hashes2 = [item["sha256"] for item in r2["generatedFiles"]]
            self.assertEqual(hashes1, hashes2)

    def test_rejects_staging_url_without_test_fixture_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(gm.ValidationError):
                gm.generate(
                    version=FIXTURE_VERSION,
                    asset_url="https://github.com/pgextwin/pgextwin-build-staging/releases/download/v1.0.0/pgextwin.exe",
                    sha256=FIXTURE_SHA,
                    release_date=FIXTURE_DATE,
                    license_id=FIXTURE_LICENSE,
                    output_dir=Path(tmp),
                )

    def test_rejects_example_url_without_flag_but_allows_with_flag(self) -> None:
        example_url = "https://example.com/releases/v1.0.0/pgextwin.exe"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(gm.ValidationError):
                gm.generate(
                    version=FIXTURE_VERSION,
                    asset_url=example_url,
                    sha256="0" * 64,
                    release_date=FIXTURE_DATE,
                    license_id=FIXTURE_LICENSE,
                    output_dir=Path(tmp),
                )
            res = gm.generate(
                version=FIXTURE_VERSION,
                asset_url=example_url,
                sha256="0" * 64,
                release_date=FIXTURE_DATE,
                license_id=FIXTURE_LICENSE,
                output_dir=Path(tmp),
                allow_test_fixture=True,
            )
            self.assertEqual(res["status"], "OK")

    def test_rejects_invalid_semver(self) -> None:
        for bad_ver in ("v1.0.0", "1.0", "TBD", "01.0.0"):
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(gm.ValidationError):
                    gm.generate(
                        version=bad_ver,
                        asset_url=FIXTURE_URL,
                        sha256=FIXTURE_SHA,
                        release_date=FIXTURE_DATE,
                        license_id=FIXTURE_LICENSE,
                        output_dir=Path(tmp),
                    )

    def test_rejects_non_https_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(gm.ValidationError):
                gm.generate(
                    version=FIXTURE_VERSION,
                    asset_url="http://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe",
                    sha256=FIXTURE_SHA,
                    release_date=FIXTURE_DATE,
                    license_id=FIXTURE_LICENSE,
                    output_dir=Path(tmp),
                )

    def test_rejects_bad_sha256(self) -> None:
        for bad_sha in ("deadbeef", "g" * 64, "0" * 64):
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(gm.ValidationError):
                    gm.generate(
                        version=FIXTURE_VERSION,
                        asset_url=FIXTURE_URL,
                        sha256=bad_sha,
                        release_date=FIXTURE_DATE,
                        license_id=FIXTURE_LICENSE,
                        output_dir=Path(tmp),
                    )

    def test_rejects_invalid_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(gm.ValidationError):
                gm.generate(
                    version=FIXTURE_VERSION,
                    asset_url=FIXTURE_URL,
                    sha256=FIXTURE_SHA,
                    release_date="2026-02-30",
                    license_id=FIXTURE_LICENSE,
                    output_dir=Path(tmp),
                )

    def test_rejects_invalid_package_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(gm.ValidationError):
                gm.generate(
                    version=FIXTURE_VERSION,
                    asset_url=FIXTURE_URL,
                    sha256=FIXTURE_SHA,
                    release_date=FIXTURE_DATE,
                    license_id=FIXTURE_LICENSE,
                    package_id="invalid_id_no_dot",
                    output_dir=Path(tmp),
                )

    def test_cli_invocation_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_DIR / "generate_manifests.py"),
                    "--version",
                    FIXTURE_VERSION,
                    "--asset-url",
                    FIXTURE_URL,
                    "--sha256",
                    FIXTURE_SHA,
                    "--release-date",
                    FIXTURE_DATE,
                    "--license",
                    FIXTURE_LICENSE,
                    "--output-dir",
                    tmp,
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "OK")
            self.assertEqual(len(payload["generatedFiles"]), 4)


class TestSeoPackIntegrity(unittest.TestCase):
    def test_seo_manifest_covers_all_6_channels_and_existing_artifacts(self) -> None:
        manifest_path = (
            REPO_ROOT / "docs" / "seo-external-6-submission-ready-inputs-v1" / "seo-6-submission-ready-manifest.json"
        )
        data = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(data["baselineDuplicateCheck"]["checkedPrNumber"], 610)
        self.assertEqual(data["baselineDuplicateCheck"]["overlapCount"], 0)
        self.assertEqual(data["progress"]["readyBefore"], 0)
        self.assertEqual(data["progress"]["readyAfter"], 6)
        self.assertEqual(data["progress"]["increment"], 6)
        self.assertEqual(data["progress"]["totalChannels"], 6)

        gov = data["governance"]
        self.assertFalse(gov["externalSubmissionPerformed"])
        self.assertEqual(gov["accountOperations"], 0)
        self.assertEqual(gov["externalCommunications"], 0)
        self.assertEqual(gov["formalBindingCount"], 0)
        self.assertFalse(gov["privateMasterDataCopied"])

        expected_ids = [
            "SEARCH_CONSOLE",
            "BING_WEBMASTER",
            "WINGET",
            "SCOOP",
            "AWESOME_POSTGRES",
            "ANALYTICS",
        ]
        actual_ids = [c["id"] for c in data["channels"]]
        self.assertEqual(actual_ids, expected_ids)

        for channel in data["channels"]:
            self.assertEqual(channel["readyStatus"], "SUBMISSION_READY_INPUT")
            self.assertTrue(channel["requiredRuntimeInputs"])
            self.assertTrue(channel["objectiveCompletionCriteria"])
            self.assertTrue(channel["remainingExternalPrerequisites"])
            artifact_file = REPO_ROOT / channel["artifactPath"]
            self.assertTrue(artifact_file.is_file(), f"Missing artifact: {channel['artifactPath']}")
            if "testSuitePath" in channel:
                test_file = REPO_ROOT / channel["testSuitePath"]
                self.assertTrue(test_file.is_file(), f"Missing test suite: {channel['testSuitePath']}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
