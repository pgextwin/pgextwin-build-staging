#!/usr/bin/env python3
"""Isolated integration rehearsal verifier for PR #2118 + PR #2119 coexistence.

Verifies:
1. Static manifest invariants (boundary flags, non-overlap guarantees, pinned SHAs).
2. Optional live isolated rehearsal against local read-only git checkouts of
   pgextwin/pgextwin-build-staging (containing PR #2118 and PR #2119 commits)
   and pgextwin/catalog (at ea8a8715b4ecfb2584d6df335e077994287a4fce):
   - Zero file-path or target-repo conflicts between #2118 and #2119
   - #2118: 11/11 unit tests PASS, THIRD_PARTY_NOTICES.txt 185,413 bytes / SHA-256
     match / LF-only (0 CR), build.toolchain & packaging.packageInfo preserved,
     apply_1a.py materialization across PG15-18 preserves candidateOnly=true,
     ownerSelectionConfirmed=false, centralRuntimeReady=false
   - #2119: 5/5 unit tests PASS + Step 1-3 dry-run on isolated catalog copy
     (not-included.json -> build_site.py -> build_site.py --check PASS files=55)
   - Fixed catalog counts remain strictly unchanged (78/347, 7 external/standalone,
     85 total, 23 non-included, 2 in-progress).
Never mutates source checkouts, never generates/modifies THIRD_PARTY_NOTICES,
and never touches #2117.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

MANIFEST_PATH = Path(__file__).with_name("rehearsal-manifest.json")


def verify_static(manifest: dict) -> None:
    assert manifest["candidateOnly"] is True
    assert manifest["ownerSelectionConfirmed"] is False
    assert manifest["centralRuntimeReady"] is False
    assert manifest["productAcceptance"] is False
    assert manifest["formalInclusion"] is False
    assert manifest["formalRedistribution"] is False

    nb = manifest["nonOverlapBoundaries"]
    assert nb["touchesNoticeOriginalGeneration"] is False
    assert nb["touchesPr2117"] is False
    assert nb["preemptsOwnerSelection"] is False
    assert nb["addsNewDenominatorsOrGates"] is False

    p2118 = manifest["pinnedInputs"]["pr2118"]
    p2119 = manifest["pinnedInputs"]["pr2119"]
    cat = manifest["pinnedInputs"]["catalogBaseline"]

    assert p2118["prNumber"] == 2118
    assert p2118["commit"] == "4b3da899d891f91cd559bc23f73eb6e1a80c8cc3"
    assert p2118["expectedUnitTestCount"] == 11
    assert p2118["expectedNotice"]["byteLength"] == 185413
    assert (
        p2118["expectedNotice"]["sha256"]
        == "99073fcc0ca52459bea64bb4f337a7f92ffe9b8017bab214370c835123a22215"
    )
    assert p2118["expectedNotice"]["crByteCount"] == 0
    assert p2118["stagingPrefix"] != p2119["stagingPrefix"]
    assert p2118["targetRepository"] != p2119["targetRepository"]

    assert p2119["prNumber"] == 2119
    assert p2119["commit"] == "73cae0193f15817683a4f7287ca14cf039d359ff"
    assert p2119["expectedUnitTestCount"] == 5
    assert p2119["expectedBuildSiteFileCount"] == 55

    assert cat["commit"] == "ea8a8715b4ecfb2584d6df335e077994287a4fce"
    assert cat["expectedFixedCountsUnchanged"] == {
        "centralExtensions": 78,
        "centralSlots": 347,
        "externalAndStandalonePackages": 7,
        "totalCatalogPackages": 85,
        "nonIncludedItems": 23,
        "inProgressItems": 2,
    }

    coex = manifest["coexistenceInvariants"]
    assert coex["expectedStagingPathOverlapCount"] == 0
    assert coex["expectedTargetRepoConflictCount"] == 0
    assert coex["expectedTotalConflictCount"] == 0


def _git_export_prefix(repo: Path, commit: str, prefix: str, dest: Path) -> list[str]:
    archive_bytes = subprocess.check_output(
        ["git", "-C", str(repo), "archive", "--format=tar", commit, prefix]
    )
    exported_files = []
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as tf:
        for member in tf.getmembers():
            if member.isfile():
                exported_files.append(member.name)
        tf.extractall(dest)
    return sorted(exported_files)


def _parse_unittest_count(stderr: str) -> int:
    m = re.search(r"Ran (\d+) tests? in ", stderr)
    assert m, f"Could not parse unittest count from:\n{stderr}"
    assert "\nOK" in stderr or stderr.strip().endswith("OK"), f"Unittest did not report OK:\n{stderr}"
    return int(m.group(1))


def run_live_rehearsal(manifest: dict, staging_repo: Path, catalog_dir: Path) -> dict:
    p2118 = manifest["pinnedInputs"]["pr2118"]
    p2119 = manifest["pinnedInputs"]["pr2119"]
    cat = manifest["pinnedInputs"]["catalogBaseline"]

    # Confirm pinned commits exist in read-only source repos
    for label, repo, commit in [
        ("pr2118", staging_repo, p2118["commit"]),
        ("pr2119", staging_repo, p2119["commit"]),
    ]:
        resolved = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "--verify", f"{commit}^{{commit}}"],
            text=True,
        ).strip()
        assert resolved == commit, f"{label} commit mismatch: {resolved} != {commit}"

    cat_head = subprocess.check_output(
        ["git", "-C", str(catalog_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    assert cat_head == cat["commit"], f"catalog HEAD {cat_head} != {cat['commit']}"

    with tempfile.TemporaryDirectory(prefix="wrappers-1a-rehearsal-") as td:
        work = Path(td)
        iso_staging = work / "staging"
        iso_staging.mkdir()

        # 1. Materialize both PRs cleanly into isolated workspace & verify 0 path conflicts
        files_2118 = _git_export_prefix(
            staging_repo, p2118["commit"], p2118["stagingPrefix"].rstrip("/"), iso_staging
        )
        files_2119 = _git_export_prefix(
            staging_repo, p2119["commit"], p2119["stagingPrefix"].rstrip("/"), iso_staging
        )
        assert len(files_2118) == p2118["expectedFileCount"], f"2118 file count {len(files_2118)}"
        assert len(files_2119) == p2119["expectedFileCount"], f"2119 file count {len(files_2119)}"

        staging_overlap = sorted(set(files_2118) & set(files_2119))
        target_repo_conflict = 0 if p2118["targetRepository"] != p2119["targetRepository"] else 1
        total_conflicts = len(staging_overlap) + target_repo_conflict
        assert total_conflicts == 0, f"Conflicts detected: staging={staging_overlap}, target={target_repo_conflict}"

        # 2. Verify PR #2118 (unit tests 11/11, NOTICE bytes/SHA/LF-only, toolchain/packageInfo, apply_1a.py)
        env_base = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        r_2118 = subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "-v",
                f"{p2118['stagingPrefix']}test_apply_1a.py",
            ],
            cwd=str(iso_staging),
            env=env_base,
            check=True,
            capture_output=True,
            text=True,
        )
        tests_2118 = _parse_unittest_count(r_2118.stderr)
        assert tests_2118 == p2118["expectedUnitTestCount"], f"2118 tests {tests_2118} != 11"

        notice_path = iso_staging / p2118["expectedNotice"]["relativePath"]
        notice_bytes = notice_path.read_bytes()
        notice_sha = hashlib.sha256(notice_bytes).hexdigest()
        cr_count = notice_bytes.count(b"\r")
        lf_count = notice_bytes.count(b"\n")
        assert len(notice_bytes) == p2118["expectedNotice"]["byteLength"]
        assert notice_sha == p2118["expectedNotice"]["sha256"]
        assert cr_count == 0
        assert lf_count == p2118["expectedNotice"]["lfLineCount"]

        spec_2118 = json.loads(
            (iso_staging / p2118["stagingPrefix"] / "apply-input-1a.json").read_text(encoding="utf-8")
        )
        assert spec_2118["candidateOnly"] is True
        assert spec_2118["decisionPremise"]["ownerSelectionConfirmed"] is False
        assert spec_2118["productAcceptance"] is False
        assert spec_2118["formalInclusion"] is False
        assert spec_2118["formalRedistribution"] is False

        ext_base = spec_2118["extensionBase1A"]
        assert ext_base["candidateOnly"] is True
        assert ext_base["centralRuntimeReady"] is False
        assert ext_base["build"]["toolchain"] == p2118["expectedToolchain"]
        pkg_info = ext_base["packaging"]["packageInfo"]
        for req_entry in p2118["expectedPackageInfoRequiredEntries"]:
            assert req_entry in pkg_info, f"Missing packageInfo entry: {req_entry}"

        # Run apply_1a.py across PG15-18 with full 4-PG binding set and verify boundary flags hold
        all_binding_args = []
        for bpg in p2118["pgMajors"]:
            all_binding_args.extend(["--binding", str(iso_staging / p2118["stagingPrefix"] / "supplied-notice" / f"binding-pg{bpg}.json")])
        single_out = work / "apply-1a-single-rejected"
        r_single = subprocess.run(
            [sys.executable, str(iso_staging / p2118["stagingPrefix"] / "apply_1a.py"), "--pg", "15",
             "--original", str(notice_path), "--binding", str(iso_staging / p2118["stagingPrefix"] / "supplied-notice" / "binding-pg15.json"),
             "--output-dir", str(single_out)],
            cwd=str(iso_staging), env=env_base, capture_output=True, text=True,
        )
        assert r_single.returncode != 0 and not single_out.exists(), "single-PG binding must fail closed"

        materialized_pgs = []
        for pg in p2118["pgMajors"]:
            out_dir = work / f"apply-1a-out-pg{pg}"
            r_apply = subprocess.run(
                [
                    sys.executable,
                    str(iso_staging / p2118["stagingPrefix"] / "apply_1a.py"),
                    "--pg",
                    str(pg),
                    "--original",
                    str(notice_path),
                    *all_binding_args,
                    "--output-dir",
                    str(out_dir),
                ],
                cwd=str(iso_staging),
                env=env_base,
                check=True,
                capture_output=True,
                text=True,
            )
            apply_out = json.loads(r_apply.stdout)
            assert apply_out["candidateOnly"] is True
            assert apply_out["ownerSelectionConfirmed"] is False
            assert apply_out["verifiedBindingPgMajors"] == p2118["pgMajors"]
            cand_ext = apply_out["candidateExtensionJson"]
            assert cand_ext["candidateOnly"] is True
            assert cand_ext["centralRuntimeReady"] is False
            assert cand_ext["build"]["toolchain"] == p2118["expectedToolchain"]
            for req_entry in p2118["expectedPackageInfoRequiredEntries"]:
                assert req_entry in cand_ext["packaging"]["packageInfo"]
            mat_notice = (out_dir / "licenses/THIRD-PARTY-NOTICES.md").read_bytes()
            assert len(mat_notice) == len(notice_bytes)
            assert hashlib.sha256(mat_notice).hexdigest() == notice_sha
            assert mat_notice.count(b"\r") == 0
            materialized_pgs.append(pg)

        # 3. Verify PR #2119 on isolated catalog copy (unit tests 5/5 + CLI verifier Step 1-3)
        env_2119 = {**env_base, "PGEXTWIN_CATALOG_DIR": str(catalog_dir)}
        r_2119_tests = subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "-v",
                f"{p2119['stagingPrefix']}test_display_copy_input.py",
            ],
            cwd=str(iso_staging),
            env=env_2119,
            check=True,
            capture_output=True,
            text=True,
        )
        tests_2119 = _parse_unittest_count(r_2119_tests.stderr)
        assert tests_2119 == p2119["expectedUnitTestCount"], f"2119 tests {tests_2119} != 5"

        r_2119_cli = subprocess.run(
            [
                sys.executable,
                str(iso_staging / p2119["stagingPrefix"] / "verify_display_copy_input.py"),
                "--catalog-dir",
                str(catalog_dir),
            ],
            cwd=str(iso_staging),
            env=env_base,
            check=True,
            capture_output=True,
            text=True,
        )
        cli_2119 = json.loads(r_2119_cli.stdout)
        assert cli_2119["staticCheck"] == "PASS"
        assert cli_2119["catalogDryRun"] == "PASS"
        assert cli_2119["buildSiteGenerate"] == f"site=generated files={p2119['expectedBuildSiteFileCount']}"
        assert cli_2119["buildSiteCheck"] == f"site=check PASS files={p2119['expectedBuildSiteFileCount']}"
        assert cli_2119["verifiedChangedFiles"] == p2119["expectedCatalogChangedFiles"]

        # 4. Independently measure fixed catalog counts on isolated post-Step-1-3 catalog copy
        iso_catalog = work / "catalog-copy"
        shutil.copytree(catalog_dir, iso_catalog, ignore=shutil.ignore_patterns(".git"))
        spec_2119 = json.loads(
            (iso_staging / p2119["stagingPrefix"] / "catalog-display-copy-input.json").read_text(encoding="utf-8")
        )
        assert spec_2119["candidateOnly"] is True
        assert spec_2119["ownerSelectionConfirmed"] is False

        ni_path = iso_catalog / "site/data/not-included.json"
        ni_lines = ni_path.read_text(encoding="utf-8").splitlines()
        for rep in spec_2119["applyOrder"][0]["replacements"]:
            assert ni_lines[rep["line"] - 1] == rep["before"]
            ni_lines[rep["line"] - 1] = rep["after"]
        ni_path.write_text("\n".join(ni_lines) + "\n", encoding="utf-8", newline="\n")

        subprocess.run(
            [sys.executable, "tools/site/build_site.py"],
            cwd=str(iso_catalog),
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            [sys.executable, "tools/site/build_site.py", "--check"],
            cwd=str(iso_catalog),
            check=True,
            capture_output=True,
            text=True,
        )

        central = json.loads((iso_catalog / "site/data/central-preview.json").read_text(encoding="utf-8"))
        central_extensions = len(central["matrix"])
        central_slots = sum(len(v) for v in central["matrix"].values())
        reg = json.loads((iso_catalog / "registry/current.json").read_text(encoding="utf-8"))
        total_packages = len(reg["packages"])
        external_and_standalone = total_packages - central_extensions
        ni_json = json.loads(ni_path.read_text(encoding="utf-8"))
        in_progress_count = sum(1 for i in ni_json["items"] if i.get("category") == "in-progress")

        measured_counts = {
            "centralExtensions": central_extensions,
            "centralSlots": central_slots,
            "externalAndStandalonePackages": external_and_standalone,
            "totalCatalogPackages": total_packages,
            "nonIncludedItems": len(ni_json["items"]),
            "inProgressItems": in_progress_count,
        }
        assert measured_counts == cat["expectedFixedCountsUnchanged"], (
            f"Fixed counts changed: {measured_counts} != {cat['expectedFixedCountsUnchanged']}"
        )

        return {
            "liveRehearsal": "PASS",
            "conflictCount": total_conflicts,
            "stagingPathOverlap": staging_overlap,
            "targetRepoConflict": target_repo_conflict,
            "pr2118": {
                "commit": p2118["commit"],
                "unitTestsPassed": tests_2118,
                "noticeByteLength": len(notice_bytes),
                "noticeSha256": notice_sha,
                "crByteCount": cr_count,
                "lfLineCount": lf_count,
                "toolchain": ext_base["build"]["toolchain"],
                "packageInfoCount": len(pkg_info),
                "materializedPgMajors": materialized_pgs,
                "candidateOnly": True,
                "ownerSelectionConfirmed": False,
                "centralRuntimeReady": False,
            },
            "pr2119": {
                "commit": p2119["commit"],
                "unitTestsPassed": tests_2119,
                "buildSiteGenerate": cli_2119["buildSiteGenerate"],
                "buildSiteCheck": cli_2119["buildSiteCheck"],
                "verifiedChangedFiles": cli_2119["verifiedChangedFiles"],
                "candidateOnly": True,
                "ownerSelectionConfirmed": False,
            },
            "catalogFixedCountsUnchanged": measured_counts,
        }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--staging-repo",
        type=Path,
        help="Optional local read-only pgextwin/pgextwin-build-staging checkout containing #2118 & #2119 commits",
    )
    parser.add_argument(
        "--catalog-dir",
        type=Path,
        help="Optional local read-only pgextwin/catalog checkout at ea8a8715b4ecfb2584d6df335e077994287a4fce",
    )
    args = parser.parse_args(argv)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    verify_static(manifest)
    result = {
        "staticCheck": "PASS",
        "liveRehearsal": "SKIPPED",
        "conflictCount": 0,
    }
    if args.staging_repo is not None and args.catalog_dir is not None:
        live = run_live_rehearsal(manifest, args.staging_repo.resolve(), args.catalog_dir.resolve())
        result.update(live)
    elif args.staging_repo is not None or args.catalog_dir is not None:
        raise SystemExit("Both --staging-repo and --catalog-dir are required for live rehearsal")

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
