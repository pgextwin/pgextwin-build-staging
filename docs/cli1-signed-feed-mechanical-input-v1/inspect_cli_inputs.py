#!/usr/bin/env python3
"""Read-only candidate-source inventory; findings are evidence, not a release gate."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def plan_checks(plan):
    docs = plan["releaseDocMapping"]["documents"]
    slots = [s["slotId"] for d in docs for s in d["writeSlots"]]
    inv = plan["catalogPreimageInventory"]
    return {
        "docs28_unique": len(docs)==28 and len({d["docId"] for d in docs})==28,
        "slots36_unique": len(slots)==36 and len(set(slots))==36,
        "tokens7_null": len(plan["releaseDocMapping"]["neededTokens"])==7 and all(v is None for v in plan["releaseDocMapping"]["neededTokens"].values()),
        "paths38_unique": len(inv)==38 and len({x["path"] for x in inv})==38,
        "all_coverage_paths_in_inventory": all(p in {x["path"] for x in inv} for c in plan["coverage"] for p in c["targetPaths"]),
        "no_actual_claim": not plan["actual"]["actualCliRelease"] and not plan["actual"]["actualSignedFeed"] and plan["actual"]["g1OwnerConfirmed"]=="0/1",
    }

def inspect(root, plan):
    root = root.resolve()
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    head = result.stdout.strip() if result.returncode == 0 else None
    records = []
    for row in plan["catalogPreimageInventory"]:
        path = (root / row["path"]).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            raise ValueError("path outside supplied checkout")
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        records.append({"path": row["path"], "expectedSha256": row["expectedSha256"], "actualSha256": actual,
                        "status": "MATCH" if actual==row["expectedSha256"] else ("DIFF" if actual else "ABSENT")})
    def source(path):
        p=root/path
        return p.read_text(encoding="utf-8",errors="replace") if p.is_file() else None
    program=source("dotnet/src/PgExtWin.Cli/Program.cs")
    v1=source("dotnet/src/PgExtWin.Cli/V1Feed.cs")
    csproj=source("dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj")
    return {
        "head":head,
        "recordedHead":plan["targetRepos"]["catalog"]["recordedHead"],
        "headMatchesRecorded":head==plan["targetRepos"]["catalog"]["recordedHead"],
        "inventory":records,
        "lexicalObservationsOnly":{
            "list":None if program is None else '"list"' in program,
            "download":None if program is None else '"download"' in program,
            "verify":None if program is None else '"verify"' in program,
            "install":None if program is None else '"install"' in program,
            "parityFlag":None if program is None else "--parity" in program,
            "fixedV1Endpoint":None if v1 is None else "https://pgextwin.github.io/catalog/feed/v1/current.json" in v1,
            "installPlanFeatureProperty":None if csproj is None else "EnablePgExtWinInstallPlan" in csproj,
        },
        "runtimeTestsExecuted":False,
        "signedFeedVerified":False,
        "actualWindowsApplyVerified":False,
        "note":"Inventory only; lexical observations neither establish executable behavior nor authorize changes.",
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--catalog-root", type=Path)
    a=p.parse_args()
    plan=json.loads(a.input.read_text(encoding="utf-8"))
    result={"planChecks":plan_checks(plan),"sourceReadback":inspect(a.catalog_root,plan) if a.catalog_root else None}
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
