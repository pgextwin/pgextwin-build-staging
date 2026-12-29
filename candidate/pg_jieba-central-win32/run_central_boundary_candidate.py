#!/usr/bin/env python3
"""Execute the fixed candidate adapter and smoke through the existing common host."""
import argparse
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CFG = json.loads((HERE / "static-central-input.json").read_bytes())
PINS = CFG["commonBoundary"]
PREFIX = "PGEXTWIN_CENTRAL_RESULT="


def check_blob(relative, expected):
    path = ROOT / relative
    def git(*args):
        return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    if git("rev-parse", "HEAD:" + relative) != expected or git("hash-object", "--path=" + relative, "--", str(path)) != expected:
        raise ValueError("fixed candidate checkout blob mismatch: " + relative)


def validate_layout():
    if not CFG["candidateOnly"] or CFG["formalInclusion"] or CFG["formalRedistribution"] or CFG["formalLicenseSelection"]:
        raise ValueError("candidate-only input required")
    for path, expected in (
            ("scripts/central-package.py", PINS["commonBoundaryBlob"]),
            ("scripts/windows-package.ps1", PINS["candidateResolverBlob"]),
            ("scripts/verify-license-bytes.py", PINS["existingK4Blob"]),
            ("extensions/pg_jieba/build-candidate.ps1", PINS["builderBlob"]),
            ("candidate/pg_jieba-central-win32/extension.template.json", PINS["templateBlob"])):
        check_blob(path, expected)
    for name, expected in PINS["fixtureBlobs"].items():
        check_blob("candidate/pg_jieba-central-win32/" + name, expected)
    sys.path.insert(0, str(ROOT / "scripts"))
    boundary = importlib.import_module("central-package")
    adapter = HERE / PINS["adapter"]
    smoke = HERE / PINS["smokeEntry"]
    for path, kind in ((adapter, "adapter"), (smoke, "test"), (HERE / "tests/smoke-test.ps1", "test")):
        if boundary.adapter_script_kind(path, HERE)[0] != kind:
            raise ValueError("existing common host rejected candidate entry")
        boundary.assert_adapter_script_encoding(path)
    return boundary, adapter, smoke


def owned_path(path, root, *, must_exist=True):
    resolved = path.resolve(strict=must_exist)
    if resolved == root or not resolved.is_relative_to(root):
        raise ValueError("candidate path must be inside owned runner scratch")
    return resolved


def pg_path(pg_root, owned):
    pg = owned_path(pg_root, owned)
    if pg != (owned / "edb" / "pgsql").resolve():
        raise ValueError("expected the extracted owned PG SDK")
    return pg


def adapter_args(pg_root, upstream, build_output, owned):
    pg = pg_path(pg_root, owned)
    src = owned_path(upstream, owned)
    build = owned_path(build_output, owned)
    if not build.is_dir() or any(build.iterdir()):
        raise ValueError("central build output must be new and empty")
    return ["-PgRoot", str(pg), "-UpstreamDir", str(src), "-BuildOutputDir", str(build), "-PostgreSqlMajor", "18"]


def smoke_args(pg_root, port, owned):
    pg = pg_path(pg_root, owned)
    if port != 15558:
        raise ValueError("expected existing PG18 loopback port")
    return ["-PgRoot", str(pg), "-PgPort", str(port), "-PostgreSqlMajor", "18"]


def smoke_result(stdout):
    records = [line[len(PREFIX):] for line in stdout.splitlines() if line.startswith(PREFIX)]
    if len(records) != 1:
        raise ValueError("expected exactly one isolated smoke result")
    observation=json.loads(records[0])
    if observation != {"checks":9,"scenarios":3,"serverStopped":True,"usedBuilderOwnedCluster":True,
                       "freshDatabase":True,"loopbackOnly":True,"candidateOnly":True}:
        raise ValueError("isolated smoke observation differs from existing assertion fixture")
    return observation


def main():
    if not sys.flags.utf8_mode:
        raise RuntimeError("common host requires Python UTF-8 mode (-X utf8)")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    p.add_argument("--phase",choices=("adapter","smoke"))
    p.add_argument("--owned-root",type=Path)
    p.add_argument("--pg-root",type=Path)
    p.add_argument("--upstream",type=Path)
    p.add_argument("--build-output",type=Path)
    p.add_argument("--pg-port",type=int)
    p.add_argument("--result-json",type=Path)
    a=p.parse_args()
    boundary,adapter,smoke=validate_layout()
    if a.check:
        if a.phase:
            p.error("--check does not execute a phase")
        return
    if not a.phase or not a.owned_root or not a.pg_root:
        p.error("phase and owned candidate input paths required")
    owned=owned_path(a.owned_root,Path(os.environ["RUNNER_TEMP"]).resolve(strict=True))
    # The fixed builder/smoke use this explicit disposable work root. Nothing
    # else from the runner's GitHub/Actions environment is forwarded.
    extras={"RUNNER_TEMP":str(owned)}
    if a.phase=="adapter":
        if not a.upstream or not a.build_output or a.pg_port is not None or a.result_json:
            p.error("adapter requires only existing four-argument build inputs")
        args=adapter_args(a.pg_root,a.upstream,a.build_output,owned)
        entry=adapter
        timeout=1800
        output=None
    else:
        if a.pg_port is None or not a.result_json or a.upstream or a.build_output:
            p.error("smoke requires installed PG root, port and new observation file")
        args=smoke_args(a.pg_root,a.pg_port,owned)
        entry=smoke
        timeout=360
        output=owned_path(a.result_json,owned,must_exist=False)
        if output.exists():
            raise ValueError("isolated result file must be new")
    result=boundary.run_adapter_script(entry,args,extension_root=HERE,extra_values=extras,timeout=timeout)
    if result.stdout is None or result.stderr is None:
        raise RuntimeError("central boundary subprocess capture incomplete")
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise SystemExit(result.returncode)
    if output is not None:
        with output.open("x",encoding="utf-8",newline="\n") as handle:
            json.dump(smoke_result(result.stdout),handle,indent=2)
            handle.write("\n")


if __name__=="__main__":
    main()
