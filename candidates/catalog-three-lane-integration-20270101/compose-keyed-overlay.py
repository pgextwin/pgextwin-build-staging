"""Compose one already-reviewed lane's canonical JSON fields; no approvals, signatures, or remote writes."""
import argparse
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

SCOPES={"semver":[16,17,18,19],"pgsodium":[17],"wrappers":[15,16,17,18]}
REG="registry/current.json"
NON="site/data/not-included.json"
PREVIEW="site/data/central-preview.json"
KEYED={"site/data/package-meta.json":"packages","site/data/package-categories.json":"packages",
       "site/data/package-summaries-ja.json":"summaries","site/data/package-limitations.json":"packages"}
SUMMARY="site/data/catalog-summaries.json"

def read(root,path):return json.loads((root/path).read_text(encoding="utf-8"))
def one(rows, key, value):
    found=[row for row in rows if row[key]==value]
    if len(found)!=1: raise ValueError(f"Expected one {key}={value}")
    return copy.deepcopy(found[0])

def compose(current, lane, name, manifest_row):
    # Consume one lane's record only; never copy its older whole-file snapshot.
    docs={}
    reg=read(current,REG); row=one(read(lane,REG)["packages"],"name",name)
    if any(p["name"]==name for p in reg["packages"]):
        raise ValueError("Entry already exists; do not duplicate")
    route=one(row["routes"],"providerId","pgextwin-build")
    if route["pgMajors"]!=SCOPES[name]:raise ValueError("Existing chosen PG scope differs")
    reg["packages"].append(row);reg["packages"].sort(key=lambda p:p["name"]);docs[REG]=reg
    non=read(current,NON);one(non["items"],"id",name)
    non["items"]=[r for r in non["items"] if r["id"]!=name];docs[NON]=non
    preview=read(current,PREVIEW)
    preview["matrix"][name]=SCOPES[name]
    preview["matrix"]=dict(sorted(preview["matrix"].items()))
    approved=preview.setdefault("approvedInclusions",[])
    if any(r["name"]==name for r in approved):raise ValueError("Duplicate approved inclusion")
    approved.append(copy.deepcopy(manifest_row));docs[PREVIEW]=preview
    for path,key in KEYED.items():
        source=read(lane,path)[key];target=read(current,path)
        if name in source: target[key][name]=copy.deepcopy(source[name])
        elif path!="site/data/package-limitations.json":
            raise ValueError(f"Supplied lane lacks {name}: {path}")
        docs[path]=target
    if name=="wrappers":
        # Reuse the already-reviewed 1A scope text; do not draft new wording.
        target=read(current,SUMMARY);one(target["items"],"id",name)
        row=one(read(lane,SUMMARY)["items"],"id",name)
        target["items"]=[row if r["id"]==name else r for r in target["items"]]
        docs[SUMMARY]=target
    return docs

def manifest_identity(build,name,commit):
    if not re.fullmatch(r"[0-9a-f]{40}",commit):raise ValueError("Actual production Build commit required")
    path=f"extensions/{name}/extension.json"
    def git(*args): return subprocess.check_output(["git","-C",str(build),*args])
    doc=json.loads(git("show",commit+":"+path))
    sha=git("rev-parse",commit+":"+path).decode().strip()
    if doc.get("candidateOnly") or doc["name"]!=name or doc["postgresql"]["majors"]!=SCOPES[name]:
        raise ValueError("Existing production manifest identity differs")
    return {"name":name,"manifestName":name,"pgMajors":SCOPES[name],"blob":sha,"buildCommit":commit}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--catalog",type=Path,required=True);p.add_argument("--lane-overlay",type=Path,required=True)
    p.add_argument("--extension",choices=SCOPES,required=True);p.add_argument("--build",type=Path,required=True)
    p.add_argument("--build-commit",required=True);p.add_argument("--catalog-commit",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();root=a.catalog.resolve();out=a.output.resolve()
    if out.exists() or root in out.parents or a.build.resolve() in out.parents or a.lane_overlay.resolve() in out.parents:
        p.error("Use a new output directory outside input checkouts")
    manifest=manifest_identity(a.build,a.extension,a.build_commit)
    docs=compose(root,a.lane_overlay,a.extension,manifest)
    # Preserve the existing compiler contract and only accept an already-approved real package.
    sys.path.insert(0,str(root/"tools/registry-v1"))
    from compile_feed import compile_feed
    feed=compile_feed(docs[REG],catalog_commit=a.catalog_commit,catalog_repository_id=1512723737,build_repository_id=1512723678)
    out.mkdir()
    for path,doc in docs.items():
        target=out/path;target.parent.mkdir(parents=True,exist_ok=True)
        text=(json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":")) if path==REG else json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
        target.write_text(text,encoding="utf-8")
    print(json.dumps({"candidateOnly":True,"extension":a.extension,"unsignedCompiledItems":len(feed["items"]),"files":sorted(docs),"productionApplied":False}))
if __name__=="__main__":
    main()
