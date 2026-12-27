"""Generate unsigned pre-sign feed/CLI assets in an owned new output directory.
No signing, release, deployment, asset fetch, or PostgreSQL operation."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FEED_NAME = "catalog-latest.json"
CLI_NAME = "pgextwin.exe"
RECEIPT_NAME = "presign-build-receipt.json"

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

class InputError(ValueError):
    """Known non-secret input validation message."""


def value(condition, message):
    if not condition:
        raise InputError(message)

def run(argv, cwd):
    subprocess.run([str(x) for x in argv], cwd=cwd, check=True)

def head(root):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()

def verify_inputs(a, root):
    value(re.fullmatch(r"[0-9a-f]{40}", a.source_commit) and head(root) == a.source_commit,
          "source commit differs from reviewed checkout")
    value(0 < a.catalog_repository_id <= 2**63 - 1 and
          0 < a.build_repository_id <= 2**63 - 1 and a.catalog_repository_id != a.build_repository_id,
          "distinct positive repository IDs required")
    if a.mode in ("feed", "both"):
        value(a.registry is not None and a.registry.is_file() and
              re.fullmatch(r"[0-9a-f]{40}", a.catalog_commit or ""),
              "provide reviewed registry and exact catalog commit")
    if a.mode in ("cli", "both"):
        value(a.offline_root is not None and a.offline_root.is_file() and
              re.fullmatch(r"[0-9a-f]{64}", a.offline_root_sha256 or ""),
              "provide independently pinned offline trust root and SHA-256")
        value(digest(a.offline_root) == a.offline_root_sha256, "offline trust root digest mismatch")
        policy = (a.install_approval_workflow, a.install_build_workflow, a.install_sequence_floor)
        value(all(v is None for v in policy) or
              (all(v is not None for v in policy) and 0 < a.install_sequence_floor <= 2**63 - 1),
              "provide all existing install policy pins or none")
        for item in policy[:2]:
            if item is not None:
                value(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\.ya?ml", item), "workflow filename required")
    value(not a.output.exists() and not a.output.is_symlink(), "output exists; never overwrite")

def commands(a, root, out):
    cmds = []
    if a.mode in ("feed", "both"):
        cmds.append([sys.executable, root / "tools/registry-v1/compile_feed.py",
                     "--registry", a.registry.resolve(), "--catalog-commit", a.catalog_commit,
                     "--catalog-repository-id", a.catalog_repository_id,
                     "--build-repository-id", a.build_repository_id,
                     "--output", out / FEED_NAME])
    if a.mode in ("cli", "both"):
        cmd = ["dotnet", "publish", root / "dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj",
               "-c", "Release", "-r", "win-x64", "--self-contained", "true",
               "-p:PublishSingleFile=true", "-p:IncludeNativeLibrariesForSelfExtract=true",
               "-p:DebugType=None", "-p:DebugSymbols=false",
               "-p:EnablePgExtWinInstallPlan=true",
               f"-p:CatalogRepositoryId={a.catalog_repository_id}",
               f"-p:BuildRepositoryId={a.build_repository_id}",
               f"-p:OfflineTrustRootPath={a.offline_root.resolve()}",
               f"-p:OfflineTrustRootSha256={a.offline_root_sha256}",
               "--output", out / "publish"]
        if a.install_approval_workflow is not None:
            cmd += [f"-p:InstallApprovalWorkflow={a.install_approval_workflow}",
                    f"-p:InstallBuildWorkflow={a.install_build_workflow}",
                    f"-p:InstallSequenceFloor={a.install_sequence_floor}"]
        cmds.append(cmd)
        cmds.append([sys.executable, root / "tools/registry-v1/smoke_cli.py", out / "cli" / CLI_NAME])
    return cmds

def prepare(a, root=ROOT):
    verify_inputs(a, root)
    out = a.output.absolute()
    cmds = commands(a, root, out)
    if a.dry_run:
        # No output or command invocation; avoid displaying private input paths.
        return {"status": "dry-run", "mode": a.mode, "steps": len(cmds),
                "unsigned": True, "realSignature": False, "release": False}
    out.mkdir(exist_ok=False)
    for cmd in cmds:
        if a.mode != "feed" and cmd is cmds[-1]:
            # Smoke the exact standalone file offered as the pre-sign asset, with no publish companions.
            built = out / "publish" / CLI_NAME
            value(built.is_file() and built.stat().st_size > 2, "missing published executable")
            (out / "cli").mkdir(exist_ok=False)
            with built.open("rb") as source, (out / "cli" / CLI_NAME).open("xb") as target:
                shutil.copyfileobj(source, target)
            run(cmd, out / "cli")
        else:
            run(cmd, root)
    assets = []
    if a.mode in ("feed", "both"):
        path = out / FEED_NAME
        doc = json.loads(path.read_bytes())
        value(doc.get("catalogCommit") == a.catalog_commit and
              doc.get("catalogRepositoryId") == a.catalog_repository_id and
              doc.get("buildRepositoryId") == a.build_repository_id and
              doc.get("publicationAuthorized") is False and
              doc.get("installAuthorized") is False and
              doc.get("extensionSignatureVerified") is False,
              "compiled feed identity or unsigned authority boundary mismatch")
        assets.append(path)
    if a.mode in ("cli", "both"):
        path = out / "cli" / CLI_NAME
        value(path.is_file() and path.stat().st_size > 2, "missing published Windows executable")
        with path.open("rb") as f:
            value(f.read(2) == b"MZ", "not a Windows executable")
        assets.append(path)
    receipt = {"schema": "pgextwin.cli-presign-build/v1", "status": "generated-unsigned",
               "sourceCommit": a.source_commit, "mode": a.mode,
               "catalogCommit": a.catalog_commit if a.mode != "cli" else None,
               "catalogRepositoryId": a.catalog_repository_id, "buildRepositoryId": a.build_repository_id,
               "offlineTrustRootSha256": a.offline_root_sha256 if a.mode != "feed" else None,
               "installPolicyPinsSupplied": a.install_approval_workflow is not None,
               "assets": [{"name": p.relative_to(out).as_posix(), "bytes": p.stat().st_size,
                           "sha256": digest(p)} for p in assets],
               "cliSmoke": "pass" if a.mode != "feed" else None,
               "unsigned": True, "realSignature": False, "release": False,
               "publicationAuthorized": False, "realPgApply": False, "formalBindingCount": 0}
    with (out / RECEIPT_NAME).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(receipt, f, indent=2, sort_keys=True)
        f.write("\n")
    return receipt

def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=("feed", "cli", "both"), required=True)
    p.add_argument("--source-commit", required=True)
    p.add_argument("--catalog-commit")
    p.add_argument("--catalog-repository-id", type=int, required=True)
    p.add_argument("--build-repository-id", type=int, required=True)
    p.add_argument("--registry", type=Path)
    p.add_argument("--offline-root", type=Path)
    p.add_argument("--offline-root-sha256")
    p.add_argument("--install-approval-workflow")
    p.add_argument("--install-build-workflow")
    p.add_argument("--install-sequence-floor", type=int)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    return p

if __name__ == "__main__":
    try:
        result = prepare(parser().parse_args())
        # Public workflow logs only status; receipt and generated bytes stay in owned output.
        print(result["status"])
    except InputError as exc:
        print("presign generation denied: " + str(exc), file=sys.stderr)
        sys.exit(1)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print("presign generation failed: " + type(exc).__name__, file=sys.stderr)
        sys.exit(1)
