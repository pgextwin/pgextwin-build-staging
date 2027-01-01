import importlib
import os
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
boundary=importlib.import_module("central-package")
phase, owned, pg, upstream, build, pg_major=sys.argv[1:]
if pg_major not in {"15", "16", "17", "18", "19"}:
    raise ValueError(f"Unsupported PostgreSQL major: {pg_major}")
owned=Path(owned).resolve(strict=True)
if not owned.is_relative_to(Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)):
    raise ValueError("Not runner scratch")
def path(x):
    p=Path(x).resolve(strict=True)
    if p==owned or not p.is_relative_to(owned):
        raise ValueError("Candidate path escaped runner scratch")
    return str(p)
pg,upstream,build=map(path,(pg,upstream,build))
if phase=="adapter":
    entry=HERE/"adapter.ps1"
    args=["-PgRoot",pg,"-UpstreamDir",upstream,"-BuildOutputDir",build,"-PostgreSqlMajor",pg_major]
    marker="PGSODIUM_CENTRAL_ADAPTER_PASS"
elif phase=="smoke":
    entry=HERE/"tests/smoke-test.ps1"
    args=["-PgRoot",pg,"-PgPort","55440","-PostgreSqlMajor",pg_major]
    marker="PGSODIUM_CENTRAL_SMOKE_PASS"
else:
    raise ValueError("Unknown phase")
result=boundary.run_adapter_script(entry,args,extension_root=HERE,timeout=2400)
sys.stdout.write(result.stdout)
sys.stderr.write(result.stderr)
if result.returncode or marker not in result.stdout.splitlines():
    raise SystemExit(result.returncode or 1)
