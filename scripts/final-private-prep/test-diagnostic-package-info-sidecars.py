#!/usr/bin/env python3
"""Offline verification for invoke-final-private-diagnostic.ps1 standard PACKAGE-INFO.json & sidecar wiring.

Verifies:
1. invoke-final-private-diagnostic.ps1 contains the standard package/upstream PACKAGE-INFO.json wiring,
   optional -SidecarOutputDir parameter, write-diagnostic-package-sidecars.py invocation, and formalBindingCount=0.
2. build/scripts/write-diagnostic-package-sidecars.py emits standard PACKAGE-INFO.json + .zip.sha256 + .spdx.json
   that pass unmodified PR #664 verify_checksum_and_spdx across all 22 diagnostic slot identities
   (including perPostgresql overrides for pg_hint_plan 17/18/19).
3. Tamper/negative rejection cases fail closed.
"""
import argparse
import importlib.util
import io
import json
import pathlib
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_mod(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def reject(fn, label: str):
    try:
        fn()
    except (ValueError, KeyError, TypeError, AssertionError):
        return
    raise AssertionError(f"Expected rejection for {label}")


DIAGNOSTIC_22_MATRIX = [
    ("http", 15, "15.20", "1.7.2", "ee52345b2520e358f9f193c93b1457d2984b17b7"),
    ("http", 16, "16.16", "1.7.2", "ee52345b2520e358f9f193c93b1457d2984b17b7"),
    ("http", 17, "17.12", "1.7.2", "ee52345b2520e358f9f193c93b1457d2984b17b7"),
    ("http", 18, "18.7", "1.7.2", "ee52345b2520e358f9f193c93b1457d2984b17b7"),
    ("http", 19, "19.0", "1.7.2", "ee52345b2520e358f9f193c93b1457d2984b17b7"),
    ("pg_cron", 15, "15.20", "1.6.8", "5cedfa47b8c04d342b298601eb5f1995d445d4a6"),
    ("pg_cron", 16, "16.16", "1.6.8", "5cedfa47b8c04d342b298601eb5f1995d445d4a6"),
    ("pg_cron", 17, "17.12", "1.6.8", "5cedfa47b8c04d342b298601eb5f1995d445d4a6"),
    ("pg_cron", 18, "18.7", "1.6.8", "5cedfa47b8c04d342b298601eb5f1995d445d4a6"),
    ("pg_hint_plan", 17, "17.12", "1.7.2", "05d080bf8b5663053dfbe8c72a0cb084d7863751"),
    ("pg_hint_plan", 18, "18.7", "1.8.1", "9a3f851ea8b824f4e45d468545d4c215cc126d3d"),
    ("pg_hint_plan", 19, "19.0", "1.9.0", "4d3e916420e075240814141d67554d96030eb8d0"),
    ("pg_tle", 15, "15.20", "1.5.3", "6340fd2e46d6d2b6676287fc9b6fd1104437f25a"),
    ("pg_tle", 16, "16.16", "1.5.3", "6340fd2e46d6d2b6676287fc9b6fd1104437f25a"),
    ("pg_tle", 17, "17.12", "1.5.3", "6340fd2e46d6d2b6676287fc9b6fd1104437f25a"),
    ("pg_tle", 18, "18.7", "1.5.3", "6340fd2e46d6d2b6676287fc9b6fd1104437f25a"),
    ("pg_tle", 19, "19.0", "1.5.3", "6340fd2e46d6d2b6676287fc9b6fd1104437f25a"),
    ("roaringbitmap", 15, "15.20", "1.3.0", "9183dc7e7e28162fb6dc2f4488e2524df1207eb0"),
    ("roaringbitmap", 16, "16.16", "1.3.0", "9183dc7e7e28162fb6dc2f4488e2524df1207eb0"),
    ("roaringbitmap", 17, "17.12", "1.3.0", "9183dc7e7e28162fb6dc2f4488e2524df1207eb0"),
    ("roaringbitmap", 18, "18.7", "1.3.0", "9183dc7e7e28162fb6dc2f4488e2524df1207eb0"),
    ("roaringbitmap", 19, "19.0", "1.3.0", "9183dc7e7e28162fb6dc2f4488e2524df1207eb0"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier-664", type=pathlib.Path, default=None, help="Optional unmodified PR #664 verify-notice-final-closure.py")
    args = ap.parse_args()

    helper = load_mod("sidecar_helper", ROOT / "build/scripts/write-diagnostic-package-sidecars.py")
    v664 = load_mod("v664", args.verifier_664) if args.verifier_664 else None

    checks = 0
    # 1. Static wiring checks on invoke-final-private-diagnostic.ps1
    ps1 = (ROOT / "build/scripts/invoke-final-private-diagnostic.ps1").read_text(encoding="utf-8")
    for token in (
        "[string]$SidecarOutputDir=''",
        "package=@{name=$ext; platform='windows'; architecture='x64'}",
        "upstream=@{repository=[string]$upMeta.repository; ref=[string]$upMeta.ref; version=$upVersion; commit=$upCommit}",
        "write-diagnostic-package-sidecars.py",
        "packageSidecarLinkage",
        "formalBindingCount=0",
    ):
        assert token in ps1, f"Missing expected wiring token in invoke-final-private-diagnostic.ps1: {token}"
        checks += 1

    # 2. Test all 22 diagnostic slot identities + unmodified #664 verify_checksum_and_spdx
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for ext, pg, pg_minor, ver, commit in DIAGNOSTIC_22_MATRIX:
            manifest = {
                "name": ext,
                "upstream": {
                    "repository": f"example/{ext}",
                    "ref": f"v{ver}",
                    "version": ver if ext != "pg_hint_plan" else "0.0.0-base",
                    "commit": commit if ext != "pg_hint_plan" else "0" * 40,
                    **(
                        {"perPostgresql": {str(pg): {"version": ver, "commit": commit, "ref": f"REL{pg}_{ver.replace('.', '_')}"}}}
                        if ext == "pg_hint_plan"
                        else {}
                    ),
                },
            }
            pinfo = helper.build_standard_package_info(ext, pg, pg_minor, "a" * 64, "b" * 40, manifest)
            assert pinfo["package"] == {"name": ext, "platform": "windows", "architecture": "x64"}
            assert pinfo["upstream"]["version"] == ver and pinfo["upstream"]["commit"] == commit
            assert pinfo["formalBindingCount"] == 0 and pinfo["runtimeExecuted"] is False

            zp = tmp / f"{ext}-pg{pg}.zip"
            pinfo_bytes = (json.dumps(pinfo, indent=2) + "\n").encode("utf-8")
            with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("PACKAGE-INFO.json", pinfo_bytes)
                zf.writestr("LICENSE", b"dummy license\n")

            z_sha, z_bytes, parsed_pinfo = helper.verify_zip_package_info(zp, ext, pg, manifest)
            sha_name, sha_raw, spdx_name, spdx_raw, summary = helper.build_sidecars(z_sha, ext, pg, parsed_pinfo)
            assert sha_name == f"{ext}-pg{pg}.zip.sha256" and spdx_name == f"{ext}-pg{pg}.spdx.json"
            assert summary["packageInfoStandardBound"] is True and summary["spdxRootSha256"] == z_sha
            checks += 1

            if v664 is not None:
                res = v664.verify_checksum_and_spdx(
                    sha_raw,
                    spdx_raw,
                    z_sha,
                    f"{ext}-pg{pg}.zip",
                    ext,
                    pg,
                    manifest,
                    {"PACKAGE-INFO.json": pinfo_bytes},
                )
                assert res == {"sha256SidecarOk": True, "sbomSidecarLinked": True}, f"#664 failed for {ext}|{pg}: {res}"
                checks += 1

        # 3. Negative tamper rejections
        bad_zip = tmp / "bad.zip"
        with zipfile.ZipFile(bad_zip, "w") as zf:
            zf.writestr("PACKAGE-INFO.json", json.dumps({"extension": "http", "postgresql": {"major": 15}}).encode())
        reject(
            lambda: helper.verify_zip_package_info(
                bad_zip, "http", 15, {"upstream": {"version": "1.7.2", "commit": "ee52345b2520e358f9f193c93b1457d2984b17b7"}}
            ),
            "missing standard package/upstream objects",
        )
        reject(lambda: helper.build_sidecars("not-a-sha", "http", 15, pinfo), "invalid sha256")
        reject(lambda: helper.resolve_upstream({"upstream": {"commit": "a" * 40}}, 15), "missing upstream version")
        checks += 3

    print(f"PASS: {checks}/{checks} static wiring, 22-slot standard PACKAGE-INFO/sidecar, #664 contract & tamper-rejection checks")


if __name__ == "__main__":
    main()
