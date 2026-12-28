#!/usr/bin/env python3
"""Repeat the read-only candidate checks and validate the applied central input.
This is not a formal acceptance step or a new workflow/gate.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def verify_candidate_artifact(path, row, input_data):
    raw = path.read_bytes()
    assert len(raw) == row["outerBytes"] and sha(raw) == row["outerSha256"]
    pg = row["pgMajor"]
    fn = f"pg_stat_kcache-2.3.2-pg{pg}-windows-x64.zip"
    with zipfile.ZipFile(io.BytesIO(raw)) as outer:
        assert outer.testzip() is None
        assert len(outer.namelist()) == 3 and set(outer.namelist()) == {fn, "SHA256SUMS.txt", f"child-pg{pg}.log"}
        inner_raw = outer.read(fn)
        assert len(inner_raw) == row["innerBytes"] and sha(inner_raw) == row["innerSha256"]
        assert outer.read("SHA256SUMS.txt").decode().strip() == row["innerSha256"] + "  " + fn
        log = outer.read(f"child-pg{pg}.log").decode("utf-8-sig")
        observations = re.findall(
            r"^.*NOTICE:\s+KCACHE_WIN32_IO_PASS write_exec_writes=(\d+) read_exec_reads=(\d+) write_plan_reads=(\d+) read_plan_reads=(\d+)\s*$",
            log, re.M)
        assert len(observations) == 1
        assert dict(zip(("writeExecWrites", "readExecReads", "writePlanReads", "readPlanReads"),
                        map(int, observations[0]))) == row["observations"]
        assert row["observations"]["writeExecWrites"] > 0 and row["observations"]["readExecReads"] > 0
        assert "PSQL_DONE label=phase1 exit=0" in log and "PSQL_DONE label=probe exit=0" in log
        assert "nt authority\\local service" in log.lower()
    with zipfile.ZipFile(io.BytesIO(inner_raw)) as inner:
        assert inner.testzip() is None
        assert len(inner.namelist()) == len(set(inner.namelist())) == row["members"]
        assert set(inner.namelist()) == set(input_data["candidateMembers"])
        assert sha(inner.read("lib/pg_stat_kcache.dll")) == row["dllSha256"]
        info = inner.read("PACKAGE-INFO.txt").decode("utf-8-sig")
        assert input_data["source"]["upstreamCommit"] in info
        assert re.search(r"PostgreSQL major:\s+" + str(pg) + r"\b", info)
        assert "Candidate package only: not a formal pgextwin release." in info
        pins = input_data["candidateMemberGitBlobs"]
        assert len(pins) == row["pinnedMemberMatch"]
        assert all(blob(inner.read(name)) == pin for name, pin in pins.items())
    return len(pins)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build-tree", type=Path, required=True)
    p.add_argument("--upstream-tree", type=Path, required=True)
    p.add_argument("--artifact-dir", type=Path, required=True, help="original Actions ZIPs <artifactId>.zip")
    a = p.parse_args()
    build = a.build_tree.resolve()
    upstream = a.upstream_tree.resolve()
    ext = build / "extensions" / "pg_stat_kcache"
    data = json.loads((HERE / "execution-input.json").read_text(encoding="utf-8"))
    assert sha((HERE / "candidate.patch").read_bytes()) == data["patchSha256"]
    for name, expected in data["postSha256"].items():
        assert sha((build / name).read_bytes()) == expected, name
    subprocess.run(["git", "-C", str(build), "apply", "--reverse", "--check",
                    str(HERE / "candidate.patch")], check=True)
    commit = subprocess.check_output(["git", "--no-replace-objects", "-C", str(upstream), "rev-parse", "HEAD"], text=True).strip()
    assert commit == data["source"]["upstreamCommit"]
    for name, pin in data["source"]["upstreamGitBlobs"].items():
        original = subprocess.check_output(["git", "--no-replace-objects", "-C", str(upstream), "cat-file", "blob", f"{commit}:{name}"])
        assert blob(original) == pin
    subprocess.run(["git", "-C", str(upstream), "apply", "--check",
                    str(ext / "patches" / "pg_stat_kcache-win32-io.patch")], check=True)
    subprocess.run([sys.executable, "-B", str(build / "scripts" / "validate-test-contract.py"),
                    "--schema", str(build / "schema" / "test-contract.schema.json"),
                    "--contract", str(ext / "tests" / "test-contract.json"),
                    "--extension-config", str(ext / "extension.json"),
                    "--repository-root", str(ext)], check=True)
    foundation = module(build / "scripts" / "central-package.py", "pgextwin_central")
    declaration = json.loads((ext / "extension.json").read_text(encoding="utf-8"))
    original = subprocess.check_output(["git", "--no-replace-objects", "-C", str(upstream), "cat-file", "blob", f"{commit}:LICENSE"])
    lic = {entry["repositoryPath"]: (ext / entry["repositoryPath"]).read_bytes()
           for entry in declaration["license"]["files"]}
    for pg in declaration["postgresql"]["majors"]:
        assert len(foundation.verify_declaration_licenses(declaration["license"], pg, {"LICENSE": original}, lic)) == 2
    notice_row = next(row for row in declaration["packaging"]["files"] if row["destination"] == "NOTICE")
    assert notice_row == {"source": "license", "path": "NOTICE", "destination": "NOTICE", "targets": ["zip"]}
    artifacts = data["source"]["artifacts"]
    matched = sum(verify_candidate_artifact(a.artifact_dir / f"{r['artifactId']}.zip", r, data) for r in artifacts)
    print(f"Original candidate artifacts: {len(artifacts)}/{len(artifacts)}, exact member blobs {matched}, positive LocalService I/O probe and CRC/SHA checks")
    if shutil.which("pwsh"):
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, GITHUB_OUTPUT=str(Path(td) / "matrix-output"))
            subprocess.run(["pwsh", "-NoProfile", "-File", str(build / "scripts" / "resolve-matrix.ps1"),
                            "-ExtensionConfigPath", str(ext / "extension.json"),
                            "-PostgreSqlConfigPath", str(build / "metadata" / "postgresql.json")],
                           env=env, check=True)
        print("Existing central resolver: PASS")
    else:
        print("Existing PowerShell resolver not run (pwsh unavailable)")
    print("Central input validation completed; no central Windows compilation, Release or signature.")


if __name__ == "__main__":
    main()
