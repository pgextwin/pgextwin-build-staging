#!/usr/bin/env python3
"""Offline tests for bridge final integration (1/1) and combined candidate-freeze readiness.

Runs standalone on public staging (default) and optionally against a clean private
1717da22 checkout (--private-base) to verify 35 Q3C pins, 148 shared files,
296/296 recipes for both 6-file bridge-only and 8-file combined freeze projections,
and full combined-tree materialization + tamper rejection.
"""
import argparse
import importlib.util
import json
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_PATH = ROOT / "scripts/verify-bridge-final-integration.py"


def load_verifier():
    spec = importlib.util.spec_from_file_location("verify_bridge_final_integration", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expect_fail(fn, code_prefix: str):
    try:
        fn()
    except ValueError as exc:
        if str(exc).startswith(code_prefix):
            return
        raise AssertionError(f"Expected {code_prefix!r}, got {exc!r}") from exc
    raise AssertionError(f"Expected failure {code_prefix!r}, but succeeded")


def copy_staging_subset(dst: Path):
    for rel in (
        "docs/bridge-final-integration/manifest.json",
        "docs/bridge-scoped-inputs/pins.json",
        "metadata/final-private-prep/plpgsql-http-runtime-fixed-inputs.json",
        "build/scripts/invoke-final-private-diagnostic.ps1",
        ".github/workflows/single-slot-final.yml",
        ".github/workflows/build-extension.yml",
        ".github/workflows/central-extension-attested.yml",
        ".github/workflows/record16-extension-attested.yml",
        "scripts/final-private-prep/prepare-seq1-dispatch.py",
        "scripts/final-private-prep/record16-runtime.py",
        "scripts/final-private-prep/analyze-runtime.py",
        "scripts/final-private-prep/timeseries-runtime.py",
        "scripts/final-private-prep/timeseries-runtime/probe.py",
        "scripts/final-private-prep/test-bridge-first-inputs.py",
        "scripts/final-private-prep/plpgsql-http-runtime-inputs.py",
        "scripts/final-private-prep/same-run-own-package-artifact.py",
    ):
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, target)


def run_tests(private_base: Path | None = None) -> dict:
    v = load_verifier()
    passed = 0

    # 1. Positive staging verification
    res = v.verify_staging(ROOT)
    assert res["status"] == "PASS_STAGING"
    assert res["bridgeFinalIntegration"] == "1/1"
    assert res["overlayFilesVerified"] == 8
    assert res["workflowsVerified"] == 4
    assert res["scopedOperations"] == 24
    assert res["formalBindingCount"] == 0
    passed += 1

    # 2. Negative staging tamper tests
    with tempfile.TemporaryDirectory(prefix="bridge-final-neg-") as td:
        tmp = Path(td)

        # 2a. Reject private index committed inside staging
        t1 = tmp / "t1"
        copy_staging_subset(t1)
        (t1 / "metadata/final-private-prep/effective-recipes.json").write_text("{}", encoding="utf-8")
        expect_fail(lambda: v.verify_staging(t1), "NO_PRIVATE_INDEX_IN_STAGING")
        passed += 1

        # 2b. Reject tampered overlay file
        t2 = tmp / "t2"
        copy_staging_subset(t2)
        p = t2 / "scripts/final-private-prep/prepare-seq1-dispatch.py"
        p.write_bytes(p.read_bytes() + b"\n# tamper\n")
        expect_fail(lambda: v.verify_staging(t2), "OVERLAY_FILE_PIN:")
        passed += 1

        # 2c. Reject mismatched witness LOCK constant
        t3 = tmp / "t3"
        copy_staging_subset(t3)
        mpath = t3 / "docs/bridge-final-integration/manifest.json"
        wl_py = t3 / "scripts/final-private-prep/plpgsql-http-runtime-inputs.py"
        bad_py = wl_py.read_text(encoding="utf-8").replace(
            "a1fc443f5334ce9a6effdaa0032cb140dee11dd87bdf44a3dc38e67aa3d7cb9e",
            "0" * 64,
        )
        wl_py.write_text(bad_py, encoding="utf-8")
        # Update only file pin so we specifically trigger WITNESS_LOCK_CONSTANT
        mdoc = json.loads(mpath.read_text(encoding="utf-8"))
        for entry in mdoc["candidateOverlayFiles"]:
            if entry["path"] == "scripts/final-private-prep/plpgsql-http-runtime-inputs.py":
                raw = wl_py.read_bytes()
                entry["bytes"] = len(raw)
                entry["sha256"] = v.sha(raw)
        mpath.write_text(json.dumps(mdoc, indent=2) + "\n", encoding="utf-8")
        expect_fail(lambda: v.verify_staging(t3), "WITNESS_LOCK_CONSTANT")
        passed += 1

        # 2d. Reject formalBindingCount != 0
        t4 = tmp / "t4"
        copy_staging_subset(t4)
        mpath4 = t4 / "docs/bridge-final-integration/manifest.json"
        mdoc4 = json.loads(mpath4.read_text(encoding="utf-8"))
        mdoc4["outOfScopeHeldCounters"]["formalBindingCount"] = 1
        mpath4.write_text(json.dumps(mdoc4, indent=2) + "\n", encoding="utf-8")
        expect_fail(lambda: v.verify_staging(t4), "FORMAL_BINDING_MUST_BE_ZERO")
        passed += 1

        # 2e. Reject staging driver replaced with private driver
        t5 = tmp / "t5"
        copy_staging_subset(t5)
        drv = t5 / "build/scripts/invoke-final-private-diagnostic.ps1"
        drv.write_bytes(drv.read_bytes() + b"\n")
        expect_fail(lambda: v.verify_staging(t5), "STAGING_DRIVER_SEPARATION")
        passed += 1

        # 2f. Reject http|16 reintroduced into witness lock
        t6 = tmp / "t6"
        copy_staging_subset(t6)
        lj = t6 / "metadata/final-private-prep/plpgsql-http-runtime-fixed-inputs.json"
        ldoc = json.loads(lj.read_text(encoding="utf-8"))
        ldoc["slots"]["http|16"] = {"extension": "http"}
        lj.write_text(json.dumps(ldoc, indent=2) + "\n", encoding="utf-8")
        expect_fail(lambda: v.verify_staging(t6), "OVERLAY_FILE_PIN:")
        passed += 1

    # 3. Optional full private-base + combined scratch tests
    private_summary = None
    if private_base is not None:
        with tempfile.TemporaryDirectory(prefix="bridge-final-priv-") as td:
            tmp = Path(td)
            out_json = tmp / "combined-effective-recipes.json"
            scratch_tree = tmp / "combined-candidate"

            # 3a. Reject writing private output inside staging
            expect_fail(
                lambda: v.verify_private(
                    private_base, root=ROOT, private_out=ROOT / "should-not-write.json"
                ),
                "PRIVATE_OUTPUT_OUTSIDE_STAGING",
            )
            passed += 1

            # 3b. Reject materializing scratch inside staging
            expect_fail(
                lambda: v.verify_private(
                    private_base, root=ROOT, materialize_scratch=ROOT / "should-not-materialize"
                ),
                "SCRATCH_OUTSIDE_STAGING",
            )
            passed += 1

            # 3c. Positive verify-private + emit combined 296-slot index + materialize scratch
            private_summary = v.verify_private(
                private_base,
                root=ROOT,
                private_out=out_json,
                materialize_scratch=scratch_tree,
            )
            assert private_summary["status"] == "PASS_PRIVATE_AND_COMBINED_FREEZE_READY"
            assert private_summary["q3cPins"] == 35
            assert private_summary["sharedFiles"] == 148
            assert private_summary["recipes"] == 296
            assert private_summary["formalBindingCount"] == 0
            assert out_json.exists()
            passed += 1

            # 3d. Independent verify-combined-tree on materialized tree
            tree_res = v.verify_combined_tree(scratch_tree, root=ROOT)
            assert tree_res["status"] == "PASS_COMBINED_CANDIDATE_TREE"
            assert tree_res["privateIndexSha256"] == private_summary["combinedFreezeIndexSha256"]
            passed += 1

            # 3e. Tamper test on combined tree: overwriting private driver with staging driver must fail
            shutil.copyfile(
                ROOT / "build/scripts/invoke-final-private-diagnostic.ps1",
                scratch_tree / "build/scripts/invoke-final-private-diagnostic.ps1",
            )
            expect_fail(
                lambda: v.verify_combined_tree(scratch_tree, root=ROOT),
                "PRIVATE_Q3C_35_PINS",
            )
            passed += 1

    return {
        "passed": passed,
        "staging": res,
        "private": private_summary,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--private-base", type=Path, default=None)
    args = ap.parse_args()
    summary = run_tests(args.private_base)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
