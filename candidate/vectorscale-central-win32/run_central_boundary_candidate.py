#!/usr/bin/env python3
"""Run the existing PG18 adapter and pinned smoke fixture in the real common host."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / "vectorscale-win32"
CFG = json.loads((HERE / "candidate-input.json").read_bytes())
PINS = json.loads((HERE / "adapter-input.json").read_bytes())
SHARED = CFG["commonBoundary"]
PREFIX = "PGEXTWIN_CENTRAL_RESULT="


def check_blob(relative, expected):
    path = ROOT / relative
    def git(*args):
        return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    if git("rev-parse", "HEAD:" + relative) != expected or git("hash-object", "--path=" + relative, "--", str(path)) != expected:
        raise ValueError("fixed candidate checkout blob mismatch: " + relative)


def validate_layout():
    if not CFG["candidateOnly"] or CFG["formalPackageReady"] or not CFG["persistentAggregateSupplied"] or CFG["selectedMajor"] != 18:
        raise ValueError("candidate-only fixed PG18 input required")
    for path, expected in SHARED["commonInputBlobs"].items():
        check_blob(path, expected)
    check_blob("candidate/vectorscale-central-win32/extension.template.json", SHARED["templateBlob"])
    notice = CFG["persistentAggregateReference"]
    check_blob("candidate/vectorscale-central-win32/" + notice["repositoryPath"], notice["gitBlob"])
    for name, expected in CFG["fixture"]["files"].items():
        check_blob("candidate/vectorscale-win32/tests/" + name, expected)
        check_blob("candidate/vectorscale-central-win32/tests/" + name, expected)
    sys.path.insert(0, str(ROOT / "scripts"))
    boundary = importlib.import_module("central-package")
    adapter = HERE / SHARED["adapterPath"]
    smoke = HERE / SHARED["smokeEntry"]
    fixture = HERE / SHARED["originalSmoke"]
    for path, kind in ((adapter, "adapter"), (smoke, "test"), (fixture, "test")):
        if boundary.adapter_script_kind(path, HERE)[0] != kind:
            raise ValueError("existing central entry rejected candidate path")
        boundary.assert_adapter_script_encoding(path)
    return boundary, adapter, smoke


def owned_path(path, root, *, must_exist=True):
    resolved = path.resolve(strict=must_exist)
    if resolved == root or not resolved.is_relative_to(root):
        raise ValueError("candidate path must be inside owned runner scratch")
    return resolved


def adapter_args(pg_root, upstream, build_output, owned):
    pg_root = owned_path(pg_root, owned)
    upstream = owned_path(upstream, owned)
    build = owned_path(build_output, owned)
    if not build.is_dir() or any(build.iterdir()):
        raise ValueError("central build output must be a new empty directory")
    return ["-PgRoot", str(pg_root), "-UpstreamDir", str(upstream),
            "-BuildOutputDir", str(build), "-PostgreSqlMajor", "18"]


def smoke_args(pg_root, port, owned):
    pg_root = owned_path(pg_root, owned)
    if port != 55439:
        raise ValueError("expected the existing candidate loopback port")
    return ["-PgRoot", str(pg_root), "-PgPort", str(port), "-PostgreSqlMajor", "18"]


def toolchain_extras(rustup_home):
    # The adapter retains its own scratch CARGO_HOME/PGRX_HOME and exact tool
    # versions. Only the runner's existing Rust toolchain directory is passed.
    if not rustup_home.is_absolute() or not rustup_home.is_dir():
        raise ValueError("existing runner Rust toolchain directory unavailable")
    return {"RUSTUP_HOME": str(rustup_home.resolve(strict=True)),
            "PGEXTWIN_VECTORSCALE_RESULT_PROTOCOL": SHARED["resultProtocol"]}


def observed_result(stdout, phase):
    records = [line[len(PREFIX):] for line in stdout.splitlines() if line.startswith(PREFIX)]
    if len(records) != 1:
        raise ValueError("expected exactly one isolated central result")
    value = json.loads(records[0])
    if not isinstance(value, dict):
        raise ValueError("invalid isolated central result")
    if phase == "adapter":
        lock = value["lock"]
        if (lock["sha256"], lock["bytes"], lock["packages"], lock["inventoryPr"], lock["historicalMatch"]) != (
                PINS["expectedGeneratedLockSha256"], PINS["expectedGeneratedLockBytes"], PINS["expectedLockPackages"], 1859, True):
            raise ValueError("isolated adapter historical lock differs")
        if value["dllName"] != "vectorscale-0.9.1.dll" or value["windowsReloptionPatch"]["arguments"] != 6:
            raise ValueError("isolated adapter native payload observation differs")
        alias = value["upgradeAliases"]
        fixed_alias = CFG["fixedUpstreamUpgradeAliases"]
        if (alias["aliasesMaterialized"] != fixed_alias["count"] or
                alias["pathByteDigest"] != fixed_alias["pathByteDigest"] or
                value["upgrade"]["actualOldBinaryUpgrade"] is not False):
            raise ValueError("isolated adapter upstream SQL alias scope differs")
        if value["localCrateLicenseBinding"]["copies"] != 2 or value["notices"]["candidatePolicyOnly"] is not True:
            raise ValueError("isolated adapter license observation differs")
    else:
        cases = json.loads((HERE / "tests/functional-cases.json").read_bytes())
        sql_sha = hashlib.sha256((HERE / "tests/smoke.sql").read_bytes()).hexdigest()
        if (value["count"] != len(cases) or value["passed"] != len(cases) or value["caseIds"] != cases or
                value["sqlSha256"] != sql_sha or value["loopbackOnly"] is not True or
                value["usedExistingProbeServer"] is not False or value["serverStopped"] is not True or
                value["txRolledBack"] is not True or
                value["supportedHost"] != {"processArchitecture": "X64", "avx2": True, "fma": True}):
            raise ValueError("isolated smoke observation differs from existing fixture")
    return value


def main():
    if not sys.flags.utf8_mode:
        raise RuntimeError("central boundary requires Python UTF-8 mode (-X utf8)")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--phase", choices=("adapter", "smoke"))
    p.add_argument("--owned-root", type=Path)
    p.add_argument("--pg-root", type=Path)
    p.add_argument("--upstream", type=Path)
    p.add_argument("--build-output", type=Path)
    p.add_argument("--rustup-home", type=Path)
    p.add_argument("--pg-port", type=int)
    p.add_argument("--result-json", type=Path)
    a = p.parse_args()
    boundary, adapter, smoke = validate_layout()
    if a.check:
        if a.phase:
            p.error("--check does not execute a phase")
        return
    if not a.phase or not a.owned_root or not a.pg_root or not a.result_json:
        p.error("phase, owned runner scratch, PG root and result required")
    runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    owned = owned_path(a.owned_root, runner_temp)
    destination = owned_path(a.result_json, owned, must_exist=False)
    if destination.exists():
        raise ValueError("isolated result file must be new")
    if a.phase == "adapter":
        if not a.upstream or not a.build_output or not a.rustup_home or a.pg_port is not None:
            p.error("adapter requires only its existing build paths and trusted Rust toolchain")
        args = adapter_args(a.pg_root, a.upstream, a.build_output, owned)
        extras = toolchain_extras(a.rustup_home)
        entry = adapter
    else:
        if a.pg_port is None or a.upstream or a.build_output or a.rustup_home:
            p.error("smoke accepts only the installed candidate PG root and port")
        args = smoke_args(a.pg_root, a.pg_port, owned)
        extras = None
        entry = smoke
    result = boundary.run_adapter_script(entry, args, extension_root=HERE, extra_values=extras, timeout=1800)
    if result.stdout is None or result.stderr is None:
        raise RuntimeError("central boundary subprocess capture incomplete")
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise SystemExit(result.returncode)
    observation = observed_result(result.stdout, a.phase)
    with destination.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(observation, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
