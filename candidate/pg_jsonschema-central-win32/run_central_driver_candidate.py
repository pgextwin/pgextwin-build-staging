#!/usr/bin/env python3
"""Candidate-only adapter and independent smoke entry using the existing central execution boundary."""
import argparse
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CFG = json.loads((HERE/"central-driver-input.json").read_bytes())
TOOLS = {"CARGO_HOME", "RUSTUP_HOME", "LIBCLANG_PATH", "RUSTUP_TOOLCHAIN"}


def check_blob(relative, expected):
    path = ROOT/relative
    def git(*args):
        return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    if (git("rev-parse", "HEAD:"+relative) != expected or
            git("hash-object", "--path="+relative, "--", str(path)) != expected):
        raise ValueError(f"fixed candidate checkout blob mismatch: {relative}")


def validate_layout():
    if not CFG["candidateOnly"] or CFG["formalPackageReady"] or CFG["persistentAggregateSupplied"]:
        raise ValueError("candidate-only driver input required")
    check_blob("candidate/pg_jsonschema-central-win32/extension.template.json", CFG["templateBlob"])
    for name, source in CFG["fixtureSourcePins"].items():
        check_blob(source["sourcePath"], source["gitBlob"])
        check_blob("candidate/pg_jsonschema-central-win32/tests/"+name, source["gitBlob"])
    common = CFG["existingCentralInputs"]
    for path, expected in (
        ("scripts/central-package.py", common["boundaryBlob"]),
        ("scripts/invoke-central-build.ps1", common["invocationBlob"]),
        ("scripts/pgrx-build.ps1", common["pgrxToolchainBlob"]),
        ("scripts/msvc-direct-build.ps1", common["msvcBlob"]),
    ):
        check_blob(path, expected)
    sys.path.insert(0, str(ROOT/"scripts"))
    boundary = importlib.import_module("central-package")
    adapter = HERE/CFG["adapter"]["path"]
    smoke = HERE/CFG["tests"]["smokeTest"]
    contract = HERE/CFG["tests"]["contract"]
    if not contract.is_file():
        raise ValueError("candidate central Test Contract absent")
    if boundary.adapter_script_kind(adapter,HERE)[0] != "adapter" or boundary.adapter_script_kind(smoke,HERE)[0] != "test":
        raise ValueError("existing central execution boundary rejected candidate paths")
    boundary.assert_adapter_script_encoding(adapter)
    boundary.assert_adapter_script_encoding(smoke)
    return boundary, adapter, smoke


def owned_path(path, owned_root, *, must_exist=True):
    resolved = path.resolve(strict=must_exist)
    if resolved == owned_root or not resolved.is_relative_to(owned_root):
        raise ValueError("candidate path must be inside the owned runner scratch directory")
    return resolved


def adapter_args(pg_root, upstream, build, owned_root):
    pg_root = owned_path(pg_root, owned_root)
    upstream = owned_path(upstream, owned_root)
    build = owned_path(build, owned_root, must_exist=False)
    # Match the actual central driver: the build directory exists before the adapter is invoked.
    build.mkdir(parents=True, exist_ok=True)
    return ["-PgRoot",str(pg_root),"-UpstreamDir",str(upstream),"-BuildOutputDir",str(build),"-PostgreSqlMajor","18"]


def smoke_args(pg_root, pg_port, owned_root):
    pg_root = owned_path(pg_root, owned_root)
    if not 1024 <= pg_port <= 65535:
        raise ValueError("invalid loopback candidate port")
    # No ExistingProbeServer switch, source checkout, or toolchain extras enter the common smoke boundary.
    return ["-PgRoot",str(pg_root),"-PgPort",str(pg_port),"-PostgreSqlMajor","18"]


def toolchain_extras(path):
    values = json.loads(path.read_bytes())
    if set(values)!=TOOLS or values["RUSTUP_TOOLCHAIN"]!=CFG["build"]["toolchain"]["rustToolchain"]:
        raise ValueError("expected the existing Initialize-PgrxToolchain exact four non-secret values")
    for key in ("CARGO_HOME","RUSTUP_HOME","LIBCLANG_PATH"):
        if not isinstance(values[key],str) or not Path(values[key]).is_absolute() or not Path(values[key]).is_dir():
            raise ValueError(f"missing trusted candidate toolchain directory: {key}")
    return values


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase",choices=("adapter","smoke"))
    p.add_argument("--check",action="store_true")
    p.add_argument("--owned-root",type=Path)
    p.add_argument("--pg-root",type=Path)
    p.add_argument("--upstream",type=Path)
    p.add_argument("--build-output",type=Path)
    p.add_argument("--pg-port",type=int)
    p.add_argument("--toolchain-env-json",type=Path,help="existing trusted Initialize-PgrxToolchain output")
    a=p.parse_args()
    boundary,adapter,smoke=validate_layout()
    if a.check:
        if a.phase:
            p.error("--check does not execute a phase")
        print("Exact existing central boundary accepts the candidate adapter and independent smoke paths.")
        return
    if not a.phase or not a.owned_root or not a.pg_root:
        p.error("phase, owned runner scratch and PG root required")
    runner_temp=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    owned=owned_path(a.owned_root,runner_temp)
    if a.phase=="adapter":
        if not a.upstream or not a.build_output or not a.toolchain_env_json:
            p.error("adapter requires upstream, build-output, and trusted toolchain env")
        args=adapter_args(a.pg_root,a.upstream,a.build_output,owned)
        extras=toolchain_extras(a.toolchain_env_json)
        entry=adapter
    else:
        if a.pg_port is None or a.toolchain_env_json or a.upstream or a.build_output:
            p.error("smoke accepts only the installed candidate PG root and port")
        args=smoke_args(a.pg_root,a.pg_port,owned)
        extras=None
        entry=smoke
    result=boundary.run_adapter_script(entry,args,extension_root=HERE,extra_values=extras,timeout=1800)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    raise SystemExit(result.returncode)


if __name__=="__main__":
    main()
