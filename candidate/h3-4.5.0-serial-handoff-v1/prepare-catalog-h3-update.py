"""Compose h3's already-approved formal release into a fresh isolated catalog."""
import argparse
import copy
from datetime import date
import json
from pathlib import Path
import re
import sys

REG = "registry/current.json"
META = "site/data/package-meta.json"
SCOPE = [15, 16, 17, 18, 19]

def read(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))

def one(rows, key, value):
    found = [r for r in rows if r[key] == value]
    if len(found) != 1:
        raise ValueError("Expected unique existing record: " + value)
    return found[0]

def compose(registry, meta, completed):
    reg, md = copy.deepcopy(registry), copy.deepcopy(meta)
    row = one(reg["packages"], "name", "h3")
    route = one(row["routes"], "providerId", "pgextwin-build")
    if route["pgMajors"] != SCOPE or route["release"]["version"] != "4.2.3":
        raise ValueError("h3 current slot/version changed; refresh direct input")
    release = completed["approvedRegistryRelease"]
    if not isinstance(release, dict):
        raise ValueError("Actual approved formal release has not been supplied")
    if release["version"] != "4.5.0" or release["approval"]["status"] != "approved":
        raise ValueError("Expected the actual approved h3 4.5.0 release")
    prior_asset_ids = {x["assetId"] for x in route["release"]["assets"]}
    prior_asset_urls = {x["downloadUrl"] for x in route["release"]["assets"]}
    assets = release["assets"]
    if not all(re.fullmatch(r"h3/v4\.5\.0-windows\.[1-9][0-9]*", x["releaseTag"]) and x["assetId"] not in prior_asset_ids and x["downloadUrl"] not in prior_asset_urls for x in assets):
        raise ValueError("Use actual new-version formal assets, not old or candidate identities")
    if sorted(x["pgMajor"] for x in assets) != SCOPE or not all(x["architecture"] == "x64" for x in assets):
        raise ValueError("Existing h3 PG/arch scope changed")
    publication = completed["packagePublishedOn"]
    if not isinstance(publication, str) or date.fromisoformat(publication).isoformat() != publication:
        raise ValueError("Actual formal package publication date required")
    # Only replace h3's existing release. Never copy an older whole registry.
    route["release"] = copy.deepcopy(release)
    item = md["packages"]["h3"]
    item["officialUrl"] = "https://github.com/postgis/h3-pg"
    item["upstreamDateKind"] = "upstream-commit"
    item["upstreamUpdatedOn"] = "2026-06-08"
    item["packagePublishedOn"] = publication
    return {REG: reg, META: md}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--catalog-commit", required=True)
    p.add_argument("--completed-input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    root, out = a.catalog.resolve(), a.output.resolve()
    if out.exists() or root == out or root in out.parents:
        p.error("Use a new isolated output directory outside catalog")
    if re.fullmatch("[0-9a-f]{40}", a.catalog_commit) is None:
        p.error("Actual catalog commit required")
    before = read(root, REG)
    updates = compose(before, read(root, META), json.loads(a.completed_input.read_text(encoding="utf-8")))
    # The existing public compiler remains authoritative. No new formal gate.
    sys.path.insert(0, str(root / "tools/registry-v1"))
    from compile_feed import compile_feed
    def compile_registry(doc):
        return compile_feed(doc, catalog_commit=a.catalog_commit, catalog_repository_id=1512723737, build_repository_id=1512723678)
    prior, compiled = compile_registry(before), compile_registry(updates[REG])
    if len(prior["items"]) != len(compiled["items"]):
        raise ValueError("A same-scope version update must not change selected assets")
    out.mkdir()
    for path, doc in updates.items():
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        s = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) if path == REG else json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        target.write_text(s, encoding="utf-8")
    print(json.dumps(dict(candidateOnly=True, selectedAssets=len(compiled["items"]), files=sorted(updates), productionApplied=False)))

if __name__ == "__main__":
    main()
