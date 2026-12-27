"""Run from a catalog checkout with Python 3 and the .NET SDK on PATH.

Pass a default pgextwin.dll as the sole argument. Exercise the existing
verify case in both build profiles. Never distribute the fixture build.
"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    if len(sys.argv) != 2 or not __debug__:
        sys.exit("Usage: python3 run-cli-contract-fixture.py DEFAULT_DLL")
    tests = Path("tools/registry-v1")
    python = [sys.executable, "-E"]
    subprocess.run([*python, tests / "test_contract.py"], check=True)
    with TemporaryDirectory() as work:
        folder = Path(work)
        (folder / "CATALOG-ENVELOPE.json").write_text("{}", encoding="utf-8")
        result = subprocess.run(
            ["dotnet", sys.argv[1], "verify", folder, "--json"],
            capture_output=True, timeout=15)
        if result.returncode != 5 or result.stdout:
            sys.exit("Unexpected default verify exit or stdout")
        report = json.loads(result.stderr)
        if (report.get("command") != "verify" or report.get("status") != "error"
                or report["error"]["code"] != "release_identity_not_configured"):
            sys.exit("Expected missing repository identities in default build")
        print("Default verify refused missing repository identities", flush=True)
        output = folder / "out"
        subprocess.run([
            "dotnet", "build", "dotnet/src/PgExtWin.Cli", "-c", "Debug",
            "--artifacts-path", folder / "artifacts", "-o", output,
            "-p:CatalogRepositoryId=101", "-p:BuildRepositoryId=102",
        ], check=True)
        subprocess.run([*python, tests / "smoke_cli.py", "dotnet",
                        output / "pgextwin.dll"], check=True)


if __name__ == "__main__":
    main()
