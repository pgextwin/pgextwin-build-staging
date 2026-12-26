#!/usr/bin/env python3
"""Offline unit tests for NOTICE-83 standard PACKAGE-INFO producer wiring and sidecar CLI.

No network access, no workflow dispatch, no formal binding, no mutations to
repository files (uses temporary directories only).
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import install_producer as ip
import notice_sidecar as ns


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_zip_bytes(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in sorted(entries.items()):
            zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, content)
    return buf.getvalue()


def make_spdx_bytes(stem: str, version: str, zip_sha: str, *, creator: str = "Tool: syft-1.54.1", supplier: str = "Organization: pgextwin") -> bytes:
    doc = {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": stem,
        "documentNamespace": f"https://pgextwin.invalid/spdx/{stem}",
        "creationInfo": {"created": "2026-12-26T00:00:00Z", "creators": [creator]},
        "documentDescribes": ["SPDXRef-Package-Root"],
        "packages": [
            {
                "SPDXID": "SPDXRef-Package-Root",
                "name": stem,
                "versionInfo": version,
                "supplier": supplier,
                "checksums": [{"algorithm": "SHA256", "checksumValue": zip_sha}],
            }
        ],
    }
    return (json.dumps(doc, indent=2) + "\n").encode("utf-8")


class NoticeSidecarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = ns.load_manifest()

    def test_01_manifest_partition_and_batching(self) -> None:
        self.assertEqual(self.manifest["formalBindingCount"], 0)
        self.assertEqual(len(self.manifest["slots"]), 83)
        self.assertEqual(len(self.manifest["extensions"]), 17)
        s22 = ns.select_slots(self.manifest, cohort="existing-22")
        s61 = ns.select_slots(self.manifest, cohort="incoming-61")
        self.assertEqual(len(s22), 22)
        self.assertEqual(len(s61), 61)
        self.assertTrue({x["slot"] for x in s22}.isdisjoint({x["slot"] for x in s61}))
        grouped = ns.group_by_extension(self.manifest["slots"])
        self.assertEqual(len(grouped), 17)
        # pg_cron spans existing-22 (PG15-18) and incoming-61 (PG19)
        self.assertEqual([x["pgMajor"] for x in grouped["pg_cron"]], [15, 16, 17, 18, 19])
        # pg_hint_plan has distinct perPostgresql string versions across PG17-19
        hint_vers = {x["pgMajor"]: x["standardPackageInfo"]["upstream"]["version"] for x in grouped["pg_hint_plan"]}
        self.assertEqual(hint_vers, {17: "1.7.2", 18: "1.8.1", 19: "1.9.0"})
        # pldebugger version "1.11" must stay string, never float
        for x in grouped["pldebugger"]:
            self.assertIs(type(x["standardPackageInfo"]["upstream"]["version"]), str)
            self.assertEqual(x["standardPackageInfo"]["upstream"]["version"], "1.11")

    def test_02_standard_package_info_builder_all_83_slots(self) -> None:
        for entry in self.manifest["slots"]:
            info = ns.build_standard_diagnostic_package_info(
                entry,
                candidate_head="a" * 40,
                sdk_archive_sha256="b" * 64,
            )
            self.assertEqual(info["schema"], "pgextwin.unsigned-diagnostic-package/v1")
            self.assertEqual(info["formalBindingCount"], 0)
            self.assertIs(info["runtimeExecuted"], False)
            self.assertEqual(info["extension"], entry["extension"])
            self.assertEqual(info["package"], {"name": entry["extension"], "platform": "windows", "architecture": "x64"})
            self.assertIs(type(info["upstream"]["version"]), str)
            self.assertEqual(info["upstream"]["version"], entry["standardPackageInfo"]["upstream"]["version"])
            self.assertEqual(info["upstream"]["commit"], entry["standardPackageInfo"]["upstream"]["commit"])
            self.assertEqual(info["postgresql"]["major"], entry["pgMajor"])

    def test_03_validate_sbom_accepts_standard_and_rejects_legacy_diagnostic(self) -> None:
        validate_sbom = REPO / "scripts/validate-sbom.py"
        self.assertTrue(validate_sbom.is_file())
        entry = next(s for s in self.manifest["slots"] if s["slot"] == "pg_hint_plan|18")
        stem = entry["syft"]["sourceName"]
        ver = entry["standardPackageInfo"]["upstream"]["version"]

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # Legacy diagnostic PACKAGE-INFO.json (missing package/upstream)
            legacy_info = {
                "schema": "pgextwin.unsigned-diagnostic-package/v1",
                "extension": "pg_hint_plan",
                "upstreamCommit": entry["standardPackageInfo"]["upstream"]["commit"],
                "postgresql": {"major": 18, "version": "18.8", "distribution": "EDB binaries", "archiveSha256": "c" * 64},
                "candidateHead": "d" * 40,
                "formalBindingCount": 0,
                "runtimeExecuted": False,
            }
            legacy_zip = root / f"{stem}.zip"
            legacy_zip.write_bytes(make_zip_bytes({"PACKAGE-INFO.json": json.dumps(legacy_info).encode(), "COPYRIGHT": b"ok"}))
            legacy_spdx = root / f"{stem}.spdx.json"
            legacy_spdx.write_bytes(make_spdx_bytes(stem, ver, sha(legacy_zip.read_bytes())))
            import subprocess
            r_old = subprocess.run(
                [sys.executable, str(validate_sbom), "--sbom", str(legacy_spdx), "--zip", str(legacy_zip), "--expected-extension", "pg_hint_plan", "--expected-version", ver],
                capture_output=True, text=True,
            )
            self.assertEqual(r_old.returncode, 1)
            self.assertIn("lacks package.name or upstream.version", r_old.stderr)

            # Standard producer-wired PACKAGE-INFO.json
            std_info = ns.build_standard_diagnostic_package_info(entry, existing_info=legacy_info)
            std_zip = root / f"{stem}-std.zip"
            # Rename to exact <ext>-pg<pg>.zip in a sub-directory
            sub = root / "std"
            sub.mkdir()
            z_ok = sub / f"{stem}.zip"
            z_ok.write_bytes(make_zip_bytes({"PACKAGE-INFO.json": json.dumps(std_info).encode(), "COPYRIGHT": b"ok"}))
            s_ok = sub / f"{stem}.spdx.json"
            s_ok.write_bytes(make_spdx_bytes(stem, ver, sha(z_ok.read_bytes())))
            r_new = subprocess.run(
                [sys.executable, str(validate_sbom), "--sbom", str(s_ok), "--zip", str(z_ok), "--expected-extension", "pg_hint_plan", "--expected-version", ver],
                capture_output=True, text=True,
            )
            self.assertEqual(r_new.returncode, 0, r_new.stderr)

    def test_04_repack_preserves_other_members_verbatim_and_refuses_inplace(self) -> None:
        entry = next(s for s in self.manifest["slots"] if s["slot"] == "http|15")
        legacy_info = {
            "schema": "pgextwin.unsigned-diagnostic-package/v1",
            "extension": "http",
            "upstreamCommit": entry["standardPackageInfo"]["upstream"]["commit"],
            "postgresql": {"major": 15, "version": "15.20", "distribution": "EDB binaries", "archiveSha256": "e" * 64},
            "candidateHead": "f" * 40,
            "formalBindingCount": 0,
            "runtimeExecuted": False,
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "src" / "http-pg15.zip"
            dst = root / "dst" / "http-pg15.zip"
            src.parent.mkdir()
            src.write_bytes(make_zip_bytes({
                "PACKAGE-INFO.json": json.dumps(legacy_info).encode(),
                "LICENSE": b"EXACT-LICENSE-BYTES\n",
                "lib/http.dll": b"\x4d\x5aFAKE-DLL-BYTES",
            }))
            with self.assertRaises(ValueError):
                ns.repack_with_standard_package_info(src, src, entry)
            rep = ns.repack_with_standard_package_info(src, dst, entry)
            self.assertEqual(rep["mode"], "LOCAL_PRODUCER_WIRE_PROOF_ONLY")
            self.assertEqual(rep["formalBindingCount"], 0)
            self.assertNotEqual(rep["originalZipSha256"], rep["simulatedZipSha256"])
            with zipfile.ZipFile(dst, "r") as zf:
                self.assertEqual(zf.read("LICENSE"), b"EXACT-LICENSE-BYTES\n")
                self.assertEqual(zf.read("lib/http.dll"), b"\x4d\x5aFAKE-DLL-BYTES")
                pi = json.loads(zf.read("PACKAGE-INFO.json"))
                self.assertEqual(pi["package"], {"name": "http", "platform": "windows", "architecture": "x64"})
                self.assertEqual(pi["upstream"]["version"], "1.7.2")
                self.assertEqual(pi["formalBindingCount"], 0)

    def test_05_extract_private_artifacts_verifies_readback_digest(self) -> None:
        entry = next(s for s in self.manifest["slots"] if s["slot"] == "pgmq|15")
        inner = make_zip_bytes({"LICENSE": b"ok"})
        rb = {
            "slot": "pgmq|15",
            "mode": "BUILD_COMPARE",
            "formalBindingCount": 0,
            "run": "51873368833",
            "commit": "4" * 40,
            "stage": {"packageSha256": sha(inner), "packageBytes": len(inner)},
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            arts = root / "arts"
            out = root / "zips"
            arts.mkdir()
            (arts / "art-ok.zip").write_bytes(make_zip_bytes({
                "readback.json": json.dumps(rb).encode(),
                "unsigned-inner.zip": inner,
            }))
            found = ns.extract_private_artifacts(arts, [entry], out)
            self.assertIn("pgmq|15", found)
            self.assertEqual((out / "pgmq-pg15.zip").read_bytes(), inner)

            # Tampered inner digest must fail closed
            rb_bad = {**rb, "stage": {"packageSha256": "0" * 64, "packageBytes": len(inner)}}
            (arts / "art-ok.zip").write_bytes(make_zip_bytes({
                "readback.json": json.dumps(rb_bad).encode(),
                "unsigned-inner.zip": inner,
            }))
            with self.assertRaises(ValueError):
                ns.extract_private_artifacts(arts, [entry], out)

    def test_06_install_producer_patch_idempotence_and_drift_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "cand"
            for spec in ip.PATCHES:
                p = repo / spec["path"]
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("# header\n" + spec["old"] + "# footer\n", encoding="utf-8")
            roster_path = repo / "metadata/final-private-prep/q3c-control-roster-candidate.json"
            roster_path.parent.mkdir(parents=True, exist_ok=True)
            diag_sha = sha((repo / "build/scripts/invoke-final-private-diagnostic.ps1").read_bytes())
            roster_path.write_text(json.dumps({"buildFilesSHA256": {"scripts/invoke-final-private-diagnostic.ps1": diag_sha}}) + "\n", encoding="utf-8")
            sfs = {
                spec["path"]: {
                    "bytes": (repo / spec["path"]).stat().st_size,
                    "sha256": sha((repo / spec["path"]).read_bytes()),
                }
                for spec in ip.PATCHES
            }
            common = sha(ip.canon(sfs))
            slots = []
            for idx in range(296):
                entry = {
                    "slot_key": f"ext{idx}|15",
                    "extension": f"ext{idx}",
                    "pg_major": 15,
                    "pg_version": "15.20",
                    "common_candidate_files_sha256": common,
                    "upstream_commit": "a" * 40,
                    "upstream_ref": "v1",
                    "runtime_input_state": "HOLD_ACTUAL_INPUTS_AND_EXECUTION",
                    "actual_final_runtime_recipe_sha256": None,
                }
                entry["effective_recipe_sha256"] = sha(ip.canon({k: v for k, v in entry.items() if k not in ip.EFFECTIVE_RECIPE_OMIT}))
                slots.append(entry)
            er_path = repo / "metadata/final-private-prep/effective-recipes.json"
            er_path.write_text(json.dumps({
                "schema": "pgextwin.private-prep-candidate-effective-recipe/v1",
                "formalBindingCount": 0,
                "sourceFilesShared": sfs,
                "slots": slots,
            }, indent=2) + "\n", encoding="utf-8")

            # Strict base SHA check must reject synthetic (non-4dae85aa) files
            with self.assertRaises(ValueError):
                ip.plan_updates(repo, allow_drifted_base=False)

            # With --allow-drifted-base, plan & apply succeed and recompute 296 recipes
            plan1 = ip.plan_updates(repo, allow_drifted_base=True)
            self.assertEqual(plan1["status"], "PATCH_READY")
            self.assertEqual(plan1["effectiveRecipes"]["slotsRecomputed"], 296)
            ip.apply_plan(repo, plan1)

            # Re-checking after apply reports ALREADY_APPLIED with synced roster and recipes
            plan2 = ip.plan_updates(repo, allow_drifted_base=True)
            self.assertEqual(plan2["status"], "ALREADY_APPLIED")
            roster_after = json.loads(roster_path.read_text(encoding="utf-8"))
            self.assertEqual(
                roster_after["buildFilesSHA256"]["scripts/invoke-final-private-diagnostic.ps1"],
                sha((repo / "build/scripts/invoke-final-private-diagnostic.ps1").read_bytes()),
            )
            er_after = json.loads(er_path.read_text(encoding="utf-8"))
            new_common = sha(ip.canon(er_after["sourceFilesShared"]))
            self.assertNotEqual(new_common, common)
            self.assertEqual(er_after["slots"][0]["common_candidate_files_sha256"], new_common)
            self.assertEqual(er_after["formalBindingCount"], 0)

    def test_07_spdx_root_check_rejects_wrong_version_creator_supplier_sha(self) -> None:
        entry = next(s for s in self.manifest["slots"] if s["slot"] == "pg_tle|17")
        stem = entry["syft"]["sourceName"]
        ver = entry["standardPackageInfo"]["upstream"]["version"]
        good_sha = "1" * 64
        self.assertTrue(ns.check_spdx_root_sha(make_spdx_bytes(stem, ver, good_sha), good_sha, entry))
        self.assertFalse(ns.check_spdx_root_sha(make_spdx_bytes(stem, "9.9.9", good_sha), good_sha, entry))
        self.assertFalse(ns.check_spdx_root_sha(make_spdx_bytes(stem, ver, "2" * 64), good_sha, entry))
        self.assertFalse(ns.check_spdx_root_sha(make_spdx_bytes(stem, ver, good_sha, creator="Tool: syft-1.0.0"), good_sha, entry))
        self.assertFalse(ns.check_spdx_root_sha(make_spdx_bytes(stem, ver, good_sha, supplier="Organization: other"), good_sha, entry))

    def test_08_extension_batch_filter_and_unknown_extension_reject(self) -> None:
        batch = ns.select_slots(self.manifest, extensions=["pg_cron", "pg_hint_plan"])
        self.assertEqual(len(batch), 8)
        with self.assertRaises(ValueError):
            ns.select_slots(self.manifest, extensions=["not_a_notice_ext"])

    def test_09_spdx_transport_alias_root_accepted(self) -> None:
        entry = next(s for s in self.manifest["slots"] if s["slot"] == "h3|15")
        ver = entry["standardPackageInfo"]["upstream"]["version"]
        good_sha = "3" * 64
        # Full staging asset stem (transport alias) must pass
        alias_spdx = make_spdx_bytes("h3-v4.2.3-pg15-windows-x64", ver, good_sha)
        self.assertTrue(ns.check_spdx_root_sha(alias_spdx, good_sha, entry))
        # Wrong PG major in alias must fail
        bad_pg_spdx = make_spdx_bytes("h3-v4.2.3-pg16-windows-x64", ver, good_sha)
        self.assertFalse(ns.check_spdx_root_sha(bad_pg_spdx, good_sha, entry))

    def test_10_plan_cli_covers_all_83_in_17_extension_batches(self) -> None:
        buf = io.StringIO()
        import contextlib
        with contextlib.redirect_stdout(buf):
            rc = ns.main(["plan", "--cohort", "all-83"])
        self.assertEqual(rc, 0)
        out = json.loads(buf.getvalue())
        self.assertEqual(out["formalBindingCount"], 0)
        self.assertEqual(out["extensions"], 17)
        self.assertEqual(out["slots"], 83)
        self.assertEqual(sum(len(b["slots"]) for b in out["batches"]), 83)


if __name__ == "__main__":
    unittest.main(verbosity=2)
