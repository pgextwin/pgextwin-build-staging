#!/usr/bin/env python3
"""Offline examination of the approved same-build NOTICE receipt; no publication action."""
import argparse, hashlib, importlib.util, json, subprocess, sys, tempfile
from pathlib import Path

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def canon(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":")).encode()

def j(raw):
    def unique(p):
        a=dict(p); need(len(a)==len(p),"duplicate JSON key"); return a
    return json.loads(raw, object_pairs_hook=unique)

def git(root,*args):
    return subprocess.check_output(["git","--no-replace-objects","-C",str(root),*args])

def blob(root,head,path):
    return git(root,"cat-file","blob",head+":"+path)

def matrix_row(manifest, pgmeta, major):
    # Independently reconstruct the existing resolver's selected row.
    rows=[r for r in pgmeta["postgresql"] if r["major"]==major]
    need(len(rows)==1,"PG metadata slot")
    u=manifest["upstream"]; u=u.get("perPostgresql",{}).get(str(major),u)
    l=manifest.get("license",{})
    if "files" in l: licenses=l["files"]
    elif "perPostgresql" in l: licenses=l["perPostgresql"][str(major)]
    else: licenses=[{"repositoryPath":"LICENSE","upstreamPath":l.get("upstreamPath","LICENSE")}]
    return dict(rows[0],upstreamRef=u["ref"],upstreamVersion=u["version"],
                upstreamCommit=u["commit"],licenseFiles=licenses)

def calc_recipe(manifest_raw, adapter_raw, row, workflow_sha, source_commit, tree):
    material={"extensionJsonSha256":sha(manifest_raw),"adapterSha256":sha(adapter_raw) if adapter_raw is not None else None,
              "matrixRow":row,"workflowSha":workflow_sha,"sourceCommit":source_commit,"buildTree":tree}
    return material,sha(canon(material))

def verify_roster(manifest, row, members, ext, pg, head, clean, upstream, verifier):
    notices=verifier["zip_only_notices"](verifier["manifest_files_for_pg"](manifest,pg))
    roster={p:sha(members[p]) for p in notices}
    license_map={x["path"]: x["destination"] for x in verifier["manifest_files_for_pg"](manifest,pg)
                 if x["source"]=="license" and "zip" in x["targets"]}
    need(set(license_map)=={x["repositoryPath"] for x in row["licenseFiles"]},"license placement set")
    count=0
    for spec in row["licenseFiles"]:
        path=spec["repositoryPath"]
        raw=blob(clean,head,f"extensions/{ext}/"+path)
        need(raw==members[license_map[path]],"packaged license body mismatch")
        if "origin" not in spec:
            original=blob(upstream,row["upstreamCommit"],spec["upstreamPath"])
            if "upstreamStartMarker" in spec:
                original=original[original.index(spec["upstreamStartMarker"].encode()):]
            need(raw==original,"upstream license mismatch")
        else:
            need(sha(raw)==spec["sha256"],"pinned license mismatch")
        count+=1
    return roster,count

def verify_artifact(raw, metadata, run, name):
    need(metadata["name"]==name and metadata["size_in_bytes"]==len(raw) and
         metadata["digest"]=="sha256:"+sha(raw),"artifact metadata/digest mismatch")
    need(metadata["workflow_run"]["id"]==run["id"] and metadata["workflow_run"]["head_sha"]==run["head_sha"],
         "artifact run/head mismatch")

def verify(a):
    # The #664 source is reused unchanged. Pin the exact existing verifier file.
    raw=a.verifier664.read_bytes()
    need(sha(raw)=="9d4e83c02fcde6ab1be65fc00cb458350bedd5fe7732cc858f4d102c05166e77","wrong #664 verifier")
    v={"__name__":"notice664"}; exec(compile(raw,"notice664","exec"),v)
    # #1314 schema and emitter come from the applied checkout.
    root=a.clean.resolve(); head=git(root,"rev-parse","HEAD").decode().strip()
    run=j(a.run_meta.read_bytes()); pm=j(a.package_meta.read_bytes()); rm=j(a.receipt_meta.read_bytes())
    need(head==run["head_sha"] and run["status"]=="completed" and run["conclusion"]=="success" and run["event"]=="workflow_dispatch","independent run not successful")
    need(run["path"].split("@")[0]==".github/workflows/build-extension.yml","workflow path")
    ext,pg=a.slot.split("|");pg=int(pg)
    sys.path.insert(0,str(root/"scripts/notice-receipt"))
    from receipt import check, emit, schema
    need(a.slot in schema["properties"]["slot"]["enum"],"outside existing 83 slots")
    p_raw=a.package.read_bytes(); r_raw=a.receipt.read_bytes()
    verify_artifact(p_raw,pm,run,f"{ext}-pg{pg}-windows-x64")
    verify_artifact(r_raw,rm,run,f"notice-{ext}-pg{pg}-receipt-{run['run_attempt']}")
    package=v["read_zip_entries"](p_raw); receipt=v["read_zip_entries"](r_raw)
    need(set(receipt)=={"notice-producer-receipt.json","notice-producer-evidence.json"},"receipt artifact members")
    actual=j(receipt["notice-producer-receipt.json"]); evidence=j(receipt["notice-producer-evidence.json"])
    zip_names=[n for n in package if n.endswith(".zip")];need(len(zip_names)==1,"one final ZIP")
    name=zip_names[0]; inner=package[name]; members=v["read_zip_entries"](inner); info=j(members["PACKAGE-INFO.json"])
    side=package[name+".sha256"]; spdx=package[name.removesuffix(".zip")+".spdx.json"]
    need(info["buildMode"]=="normal" and info["buildInfrastructure"]["commit"]==head and
         info["workflowRun"]["id"]==run["id"] and info["workflowRun"]["attempt"]==run["run_attempt"],"PACKAGE-INFO run")
    manifest_raw=blob(root,head,f"extensions/{ext}/extension.json"); manifest=j(manifest_raw)
    row=matrix_row(manifest,j(blob(root,head,"metadata/postgresql.json")),pg)
    adapter=manifest.get("adapter"); adapter_raw=blob(root,head,f"extensions/{ext}/"+adapter["path"]) if adapter else None
    upstream_head=git(a.upstream,"rev-parse","HEAD").decode().strip()
    need(upstream_head==row["upstreamCommit"],"independent upstream commit")
    tree=git(root,"rev-parse",head+"^{tree}").decode().strip()
    recipe,recipe_sha=calc_recipe(manifest_raw,adapter_raw,row,head,upstream_head,tree)
    need(evidence["observedRecipeFacts"]==recipe,"observed recipe facts differ")
    roster,count=verify_roster(manifest,row,members,ext,pg,head,root,a.upstream,v)
    need(evidence["verification"]["memberSha256"]==roster,"observation member roster")
    ctx=dict(slot=a.slot,runId=run["id"],attempt=run["run_attempt"],job="build",head=head)
    run_expected=dict(ctx,version="notice-receipt-v1",repository="pgextwin/build-clean-candidate",
                      workflow=".github/workflows/build-extension.yml",workflowSha=head,mode="normal",purpose="final")
    expected=dict(run=run_expected,recipe=dict(context=ctx,recipeSha256=recipe_sha),
                  verification=dict(context=ctx,zipSha256=sha(inner),licenseSetSha256=sha(canon(roster)),upstreamResult="pass"),
                  package=dict(context=ctx,zipSha256=sha(inner),artifactId=pm["id"],artifactSha256=sha(p_raw),artifactName=pm["name"]))
    need(evidence["run"]==run_expected and evidence["recipe"]==expected["recipe"] and evidence["package"]==expected["package"],"observation context")
    need(all(evidence["verification"][k]==val for k,val in expected["verification"].items()),"observation verification")
    check(actual,expected,inner)
    status=v["verify_checksum_and_spdx"](side,spdx,sha(inner),name,ext,pg,manifest,members)
    need(all(status.values()),"#664 checksum/SPDX")
    with tempfile.TemporaryDirectory() as tmp:
        z=Path(tmp)/name;s=Path(tmp)/"package.spdx.json";z.write_bytes(inner);s.write_bytes(spdx)
        subprocess.run([sys.executable,str(root/"scripts/validate-sbom.py"),"--sbom",str(s),"--zip",str(z),
                        "--expected-extension",ext,"--expected-version",row["upstreamVersion"],"--expected-tool-version","1.54.1"],check=True)
    return dict(status="PASS_EXISTING_NOTICE_RECEIPT",slot=a.slot,run=run["id"],head=head,
                recipeSha256=recipe_sha,zipSha256=sha(inner),licenseSetSha256=sha(canon(roster)),
                verifiedLicenseCount=count,noticeCount=len(roster),spdxSha256=sha(spdx),
                formalPublicationAuthorized=False)

def main():
    p=argparse.ArgumentParser()
    for n in ("package","receipt","package-meta","receipt-meta","run-meta","clean","upstream","verifier664"):
        p.add_argument("--"+n,required=True,type=Path)
    p.add_argument("--slot",required=True)
    print(json.dumps(verify(p.parse_args()),sort_keys=True))
if __name__=="__main__":main()
