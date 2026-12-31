"""Render local wrappers candidate inputs. No network, file writes, approvals or dispatch."""
import argparse
import hashlib
import json
import re
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pg", type=int)
    p.add_argument("--fdw", action="append", default=[])
    p.add_argument("--original", type=Path)
    p.add_argument("--binding", type=Path)
    args = p.parse_args()
    doc = json.loads(Path(__file__).with_name("handoff.json").read_text(encoding="utf-8"))
    manifest = doc["cargoManifest"]
    single = set(manifest["declaredIndividualFdws"])
    groups = manifest["declaredAliases"]

    def expand(name):
        if name in single:
            return {name}
        if name in groups:
            return set().union(*(expand(member) for member in groups[name]))
        p.error(f"unknown pinned upstream FDW: {name}")

    out = {"candidateOnly": True, "productAcceptance": False, "ownerSelectionConfirmed": False,
           "formalRedistribution": False, "cargoFeatureArgs": None, "scope": None,
           "originalIdentityCompared": False, "candidateLicenseFile": None, "candidateZipRow": None}
    if (args.pg is None) != (not args.fdw):
        p.error("--pg and --fdw must be supplied together for a local preview")
    if bool(args.original) != bool(args.binding):
        p.error("--original and --binding must be supplied together")
    if args.pg is not None:
        if str(args.pg) not in doc["diagnosticOnly"]["featuresByPg"]:
            p.error("outside the historical non-experimental PG15-18 candidate; no input rendered")
        selected = sorted(set().union(*(expand(name) for name in args.fdw)))
        scope = {"sourceCommit": doc["source"]["commit"], "lockSha256": doc["source"]["lockSha256"],
                 "target": doc["target"], "pgMajor": args.pg, "enabledFdws": selected}
        out.update(scope=scope, excludedFdws=sorted(single.difference(selected)),
                   cargoFeatureArgs=["--no-default-features", "--features",
                              ",".join([f"pg{args.pg}", *selected])])
    if args.original:
        if not out["scope"]:
            p.error("explicit preview scope required to compare an original")
        if args.original.is_symlink() or not args.original.is_file():
            p.error("supply an ordinary local notice file")
        binding = json.loads(args.binding.read_text(encoding="utf-8"))
        if not isinstance(binding, dict) or any(binding.get(k) != v for k, v in out["scope"].items()):
            p.error("supplied binding describes a different source/lock/target/PG/FDW set")
        data = args.original.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if not data or not re.fullmatch(r"[0-9a-f]{64}", str(binding.get("sha256", ""))) or digest != binding["sha256"]:
            p.error("empty original or supplied digest mismatch")
        ins = doc["originalSupply"]
        out.update(originalIdentityCompared=True, noticeBytes=len(data), noticeSha256=digest,
                   matchingHistoricalRuns=[r["run"] for r in ins["observationRuns"]
                       if r["pgMajor"] == args.pg and sorted(r["fdws"]) == out["scope"]["enabledFdws"]
                       and r["noticeSha256"] == digest],
                   candidateLicenseFile={"origin": "build", "repositoryPath": ins["repositoryPath"],
                       "generatedSource": "buildOutput", "generatedPath": ins["generatedPath"], "sha256": digest},
                   candidateZipRow={"source": "license", "path": ins["repositoryPath"],
                       "destination": ins["zipDestination"], "targets": ["zip"]})
    print(json.dumps(out, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
