"""Prepare isolated catalog input using completed production evidence; never publishes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(root, path, doc):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--catalog-commit", required=True)
    a=p.parse_args()
    src=a.catalog.resolve()
    out=a.output.resolve()
    if out == src or src in out.parents:
        raise ValueError("Use a separate output directory, not the source checkout")
    input_doc=read(a.input)
    reg=read(src/"registry/current.json")
    meta=read(src/"site/data/package-meta.json")
    categories=read(src/"site/data/package-categories.json")
    ja=read(src/"site/data/package-summaries-ja.json")
    omitted=read(src/"site/data/not-included.json")
    limitations=read(src/"site/data/package-limitations.json")
    names={q["name"] for q in reg["packages"]}
    approved=[]
    for entry in input_doc["packages"]:
        pkg=entry["package"]
        name=pkg["name"]
        # Actual approved route, not a staging receipt or inferred package.
        if input_doc["authorization"].get(name) is not True:
            continue
        if name in names: raise ValueError("Existing registry entry; inspect overlap: " + name)
        if pkg["routes"][0]["release"]["approval"]["status"] != "approved":
            raise ValueError("Existing registry approval must be supplied: " + name)
        reg["packages"].append(pkg)
        approved.append(name)
        data=entry["site"]
        meta["packages"][name]=data["meta"]
        categories["packages"][name]=data["legacyCategories"]
        ja["summaries"][name]=data["summaryJa"]
        if data["limitations"] is not None:
            limitations["packages"][name]=data["limitations"]
        names.add(name)
    if not approved: raise ValueError("No owner-authorized production input")
    reg["packages"].sort(key=lambda q:q["name"])
    omitted["items"]=[v for v in omitted["items"] if v["id"] not in approved]
    # Use original existing compiler; no approval digest is minted here.
    compiler_path=src/"tools/registry-v1/compile_feed.py"
    sys.path.insert(0,str(compiler_path.parent))
    from compile_feed import compile_feed
    feed=compile_feed(reg,catalog_commit=a.catalog_commit,catalog_repository_id=1512723737,build_repository_id=1512723678)
    for path,doc in {
      "registry/current.json":reg,
      "site/data/package-meta.json":meta,
      "site/data/package-categories.json":categories,
      "site/data/package-summaries-ja.json":ja,
      "site/data/not-included.json":omitted,
      "site/data/package-limitations.json":limitations
    }.items(): write(out,path,doc)
    print(json.dumps({"candidateOnly":True,"ownerApprovedInput":approved,"unsignedCompiledFeedItems":len(feed["items"])}))
if __name__ == "__main__":
    main()
