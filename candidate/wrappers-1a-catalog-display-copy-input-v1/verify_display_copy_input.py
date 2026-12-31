#!/usr/bin/env python3
"""Offline machine verifier for wrappers catalog display-copy direct apply-input candidate.

Validates boundary flags, before/after replacements, and optionally dry-runs the exact
site/data/not-included.json edit + tools/site/build_site.py regeneration against a read-only
pgextwin/catalog checkout in a temporary copy (never mutates the source checkout).
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

INPUT_PATH = Path(__file__).with_name("catalog-display-copy-input.json")


def verify_static(spec):
    assert spec["candidateOnly"] is True
    assert spec["ownerSelectionConfirmed"] is False
    assert spec["productAcceptance"] is False
    assert spec["formalInclusion"] is False
    assert spec["formalRedistribution"] is False
    assert spec["decisionPremise"]["ownerApprovalRequired"] is True
    assert spec["decisionPremise"]["touchesNoticeOriginalGeneration"] is False

    # Fixed counts must all remain unchanged while wrappers stays in-progress
    for entry in spec["fixedCountAudit"]:
        assert entry["changeRequiredWhileInProgress"] is False, entry["metric"]
        assert entry["locations"], entry["metric"]

    steps = spec["applyOrder"]
    assert [s["step"] for s in steps] == [1, 2, 3]
    step1 = steps[0]
    assert step1["file"] == "site/data/not-included.json"
    for rep in step1["replacements"]:
        assert rep["before"] != rep["after"]
        assert rep["line"] > 0
        # Must not claim formal inclusion or drop pending-decision qualifier
        if rep["field"].endswith(".en"):
            assert "pending owner decision" in rep["after"]
            assert "auth0_fdw" in rep["after"]
        if rep["field"].endswith(".ja"):
            assert "オーナー判断待ち" in rep["after"]
            assert "未収録" in rep["after"]
            assert "auth0_fdw" in rep["after"]

    step2 = steps[1]
    assert step2["command"] == "python3 tools/site/build_site.py"
    assert len(step2["expectedDerivedChanges"]) == 4


def verify_against_catalog(spec, catalog_dir: Path):
    commit = subprocess.check_output(
        ["git", "-C", str(catalog_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    expected_commit = spec["catalogBaseline"]["commit"]
    assert commit == expected_commit, f"catalog HEAD {commit} != {expected_commit}"

    step1 = spec["applyOrder"][0]
    ni_lines = (catalog_dir / step1["file"]).read_text(encoding="utf-8").splitlines()
    for rep in step1["replacements"]:
        actual = ni_lines[rep["line"] - 1]
        assert actual == rep["before"], f"{step1['file']}:L{rep['line']} mismatch:\nACTUAL: {actual}\nEXPECT: {rep['before']}"

    step2 = spec["applyOrder"][1]
    for chg in step2["expectedDerivedChanges"]:
        lines = (catalog_dir / chg["file"]).read_text(encoding="utf-8").splitlines()
        for ln, exp in zip(chg["lines"], chg["before"]):
            actual = lines[ln - 1]
            assert actual == exp, f"{chg['file']}:L{ln} before mismatch"

    # Dry-run apply in a temporary copy (never touch catalog_dir)
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "catalog"
        shutil.copytree(catalog_dir, work, ignore=shutil.ignore_patterns(".git"))
        ni_path = work / step1["file"]
        ni_lines = ni_path.read_text(encoding="utf-8").splitlines()
        for rep in step1["replacements"]:
            ni_lines[rep["line"] - 1] = rep["after"]
        ni_path.write_text("\n".join(ni_lines) + "\n", encoding="utf-8", newline="\n")

        # Validate JSON stays valid & counts unchanged
        ni_json = json.loads(ni_path.read_text(encoding="utf-8"))
        assert len(ni_json["items"]) == spec["catalogBaseline"]["measuredCounts"]["nonIncludedItems"]
        assert sum(1 for i in ni_json["items"] if i.get("category") == "in-progress") == spec["catalogBaseline"]["measuredCounts"]["inProgressItems"]

        # Regenerate HTML via build_site.py and verify --check passes
        gen = subprocess.run(
            [sys.executable, "tools/site/build_site.py"],
            cwd=str(work),
            check=True,
            capture_output=True,
            text=True,
        )
        chk = subprocess.run(
            [sys.executable, "tools/site/build_site.py", "--check"],
            cwd=str(work),
            check=True,
            capture_output=True,
            text=True,
        )

        # Verify exact regenerated lines match expectedDerivedChanges.after
        expected_changed_files = {step1["file"]} | {chg["file"] for chg in step2["expectedDerivedChanges"]}
        for chg in step2["expectedDerivedChanges"]:
            lines = (work / chg["file"]).read_text(encoding="utf-8").splitlines()
            for ln, exp in zip(chg["lines"], chg["after"]):
                actual = lines[ln - 1]
                assert actual == exp, f"{chg['file']}:L{ln} after mismatch:\nACTUAL: {actual}\nEXPECT: {exp}"

        # Verify no unexpected files changed anywhere in site/ or repo
        changed_files = set()
        for rel in work.rglob("*"):
            if not rel.is_file():
                continue
            rel_str = rel.relative_to(work).as_posix()
            orig = catalog_dir / rel_str
            if not orig.exists() or rel.read_bytes() != orig.read_bytes():
                changed_files.add(rel_str)
        assert changed_files == expected_changed_files, f"Unexpected changed files: {sorted(changed_files)} != {sorted(expected_changed_files)}"
        return {
            "buildSiteGenerate": gen.stdout.strip(),
            "buildSiteCheck": chk.stdout.strip(),
            "verifiedChangedFiles": sorted(changed_files),
        }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog-dir", type=Path, help="Optional local pgextwin/catalog checkout at pinned baseline commit")
    args = p.parse_args(argv)
    spec = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    verify_static(spec)
    result = {"staticCheck": "PASS", "catalogDryRun": "SKIPPED"}
    if args.catalog_dir is not None:
        dry = verify_against_catalog(spec, args.catalog_dir.resolve())
        result["catalogDryRun"] = "PASS"
        result.update(dry)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
