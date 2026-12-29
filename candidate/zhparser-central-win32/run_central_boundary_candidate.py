#!/usr/bin/env python3
"""Run the existing zhparser candidate through the common adapter/test host."""
import argparse
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_BLOB = "6c85c00d5ae879c0b7b33841d3126a5dd0839c31"
PINS = {
    "scripts/central-package.py": COMMON_BLOB,
    "candidate/zhparser-central-win32/adapter.ps1": "2f763c1f99b202bb7b96f4578d09a965dca8b092",
    "candidate/zhparser-central-win32/tests/smoke-test.ps1": "c4e2239238346503e5c5850635a9f021749a90d0",
    "candidate/zhparser-central-win32/tests/smoke.sql": "797f9536a9918107b6b90e816f9ae90090d7f382",
    "candidate/zhparser-central-win32/tests/test-contract.json": "24962fbe93ece5e4d444737f350fa244fccece02",
    "extensions/zhparser/build-candidate.ps1": "b763df7ab765974c5bf56cef138746dd9709fd15",
}
UPSTREAM = "dd292fd591edbcb7ebee79d3c3cdc969e9cddced"
SCWS = "a04ef5e655213eb6b07fb57761d0eac72c281ad4"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def check_blob(path, expected):
    if git(ROOT, "rev-parse", "HEAD:" + path).decode().strip() != expected:
        raise ValueError("Fixed source blob mismatch: " + path)
    original = git(ROOT, "cat-file", "blob", expected)
    actual = (ROOT / path).read_bytes()
    # Window checkout text EOL conversion is not a change to the fixed script.
    if actual != original and actual.replace(b"\r\n", b"\n") != original:
        raise ValueError("Fixed source worktree mismatch: " + path)


def validate_layout():
    for path, expected in PINS.items():
        check_blob(path, expected)
    sys.path.insert(0, str(ROOT / "scripts"))
    common = importlib.import_module("central-package")
    adapter = HERE / "adapter.ps1"
    contract = json.loads((HERE / "tests/test-contract.json").read_bytes())
    smoke = HERE / contract["smokeTest"]["script"]
    if smoke != HERE / "tests/smoke-test.ps1":
        raise ValueError("Unexpected existing test-contract entry")
    for path, kind in ((adapter, "adapter"), (smoke, "test")):
        if common.adapter_script_kind(path, HERE)[0] != kind:
            raise ValueError("Common host entry classification mismatch")
        common.assert_adapter_script_encoding(path)
    return common, adapter, smoke


def owned_inputs(owned, pg):
    root = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    owned = owned.resolve(strict=True)
    if owned != (root / "zhparser-pg18-functional").resolve(strict=True):
        raise ValueError("Unexpected candidate scratch root")
    pg = pg.resolve(strict=True)
    if pg != (owned / "edb" / "pgsql").resolve(strict=True):
        raise ValueError("Expected existing owned PG SDK")
    return owned, pg


def adapter_args(pg, upstream, output, owned):
    upstream = upstream.resolve(strict=True)
    output = output.resolve(strict=True)
    if upstream != (ROOT / "upstream").resolve(strict=True):
        raise ValueError("Unexpected fixed checkout location")
    if git(upstream, "rev-parse", "HEAD").decode().strip() != UPSTREAM:
        raise ValueError("Unexpected pinned upstream identity")
    scws = (upstream.parent / "upstream-scws").resolve(strict=True)
    if git(scws, "rev-parse", "HEAD").decode().strip() != SCWS:
        raise ValueError("Unexpected pinned sibling SCWS identity")
    if output != (owned / "output").resolve(strict=True) or any(output.iterdir()):
        raise ValueError("Expected new owned adapter output")
    return ["-PgRoot", str(pg), "-UpstreamDir", str(upstream),
            "-BuildOutputDir", str(output), "-PostgreSqlMajor", "18"]


def smoke_args(pg, port):
    if port != 15589:
        raise ValueError("Expected existing isolated PG18 port")
    return ["-PgRoot", str(pg), "-PgPort", str(port), "-PostgreSqlMajor", "18"]


def main():
    if not sys.flags.utf8_mode:
        raise RuntimeError("Common host requires Python UTF-8 mode (-X utf8)")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("adapter", "smoke"), required=True)
    parser.add_argument("--owned-root", type=Path, required=True)
    parser.add_argument("--pg-root", type=Path, required=True)
    parser.add_argument("--upstream", type=Path)
    parser.add_argument("--build-output", type=Path)
    parser.add_argument("--pg-port", type=int)
    args = parser.parse_args()
    common, adapter, smoke = validate_layout()
    owned, pg = owned_inputs(args.owned_root, args.pg_root)
    # Explicit disposable paths only; the existing common host strips all
    # credential/file-command and other nonallowlisted parent environment.
    extras = {"RUNNER_TEMP": str(owned)}
    if args.phase == "adapter":
        if args.upstream is None or args.build_output is None or args.pg_port is not None:
            parser.error("Adapter uses exactly the existing four arguments")
        argv = adapter_args(pg, args.upstream, args.build_output, owned)
        entry, timeout = adapter, 1800
    else:
        if args.pg_port is None or args.upstream is not None or args.build_output is not None:
            parser.error("Smoke uses exactly the existing three arguments")
        argv = smoke_args(pg, args.pg_port)
        extras["PGCLIENTENCODING"] = "UTF8"
        entry, timeout = smoke, 360
    result = common.run_adapter_script(entry, argv, extension_root=HERE,
                                       extra_values=extras, timeout=timeout)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise SystemExit(result.returncode)
    if args.phase == "smoke" and "[zhparser] All 8 functional guarantee assertions passed." not in result.stdout:
        raise ValueError("Existing functional assertion output missing")


if __name__ == "__main__":
    main()
