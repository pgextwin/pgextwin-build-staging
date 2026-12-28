"""Refresh public release-asset input rows; never download package bytes or publish.

Use --refresh for public metadata only. Historical direct HTTPS pins remain
distinct from currently published GitHub API digests. A reviewed route template
is required to turn observed pins into the existing builder's input inventories.
No approval, license evidence, routing priority or upstream version is invented.
"""
import argparse
import json
import re
import urllib.request
import urllib.error
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor

BUILD_ID=1512723678
CATALOG_ID=1512723737
HEX=re.compile(r"[0-9a-f]{64}")
ASSET_FIELDS=("releaseTag","assetName","downloadUrl","bytes","sha256","repositoryId","releaseId","assetId")
API="https://api.github.com/repos/"
def require(ok,message):
    if not ok: raise ValueError(message)

def rowkey(origin,name,pg,arch):
    return f"{origin}|{name}|{pg if pg is not None else 'standalone'}|{arch}"

def positive(x):
    return type(x) is int and x>0

def sha(x):
    return isinstance(x,str) and HEX.fullmatch(x) is not None

def strict_json(path):
    def pairs(xs):
        d={}
        for k,v in xs:
            require(k not in d,"duplicate JSON key")
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=pairs)

def canonical(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n").encode()

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def get_api(url):
    require(url.startswith(API),"not a public repository metadata endpoint")
    request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"pgextwin-public-release-input"})
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=35) as r:
        raw=r.read(16*1024*1024+1)
        require(len(raw)<16*1024*1024,"metadata response too large")
        return json.loads(raw),r.headers.get("Link","")

def listed_releases():
    repo,_=get_api(API+"pgextwin/build")
    require(repo["id"]==BUILD_ID and repo["private"] is False,"Build public identity differs")
    records=[];page=1
    while True:
        rows,link=get_api(API+f"pgextwin/build/releases?per_page=100&page={page}")
        require(isinstance(rows,list) and all(r.get("draft") is False for r in rows),"published-only response required")
        records.extend(rows)
        if 'rel="next"' not in link: break
        page+=1
        require(page<=20,"public release pagination exceeded")
    return records

def asset_pin(repo_id,rel,a):
    dig=a.get("digest")
    return {"releaseTag":rel["tag_name"],"assetName":a["name"],"downloadUrl":a["browser_download_url"],
        "bytes":a["size"],"sha256":dig[7:] if isinstance(dig,str) and dig.startswith("sha256:") and sha(dig[7:]) else None,
        "repositoryId":repo_id,"releaseId":rel["id"],"assetId":a["id"]}

def central_map(pins,releases):
    expected=set(pins["centralSlots"])
    require(len(expected)==296 and len(pins["centralSlots"])==296,"fixed central roster differs")
    by=defaultdict(list)
    for rel in releases:
        if rel.get("draft") is not False or rel.get("prerelease") or not rel.get("published_at"): continue
        tag=rel.get("tag_name","")
        m=re.fullmatch(r"([a-z][a-z0-9_-]*)/v([0-9]+(?:\.[0-9]+){1,3}(?:-[0-9]{8})?)-windows\.([1-9][0-9]*)",tag)
        if not m: continue
        name=m.group(1)
        for a in rel.get("assets",[]):
            n=a.get("name","")
            z=re.fullmatch(re.escape(name)+r"-.+-pg([0-9]+)-windows-x64\.zip",n)
            if not z: continue
            slot=f"{name}|{int(z.group(1))}"
            if slot not in expected: continue
            p=asset_pin(BUILD_ID,rel,a)
            # Exact public Release URL shape from the existing compiler.
            if p["downloadUrl"]!=f"https://github.com/pgextwin/build/releases/download/{tag}/{n}":
                continue
            require(all(positive(p[k]) for k in ("bytes","repositoryId","releaseId","assetId")),"invalid public asset metadata")
            by[slot].append((p,rel["published_at"]))
    rows=[]
    for slot in sorted(expected):
        name,pg=slot.split("|")
        found=by[slot]
        if len(found)==1:
            p,published=found[0]
            status="CURRENT_API_SHA_MATCHABLE" if sha(p["sha256"]) else "CURRENT_API_DIGEST_UNSUPPLIED"
        else:
            p=None;published=None;status="MISSING_PUBLIC_ASSET" if not found else "AMBIGUOUS_PUBLIC_ASSET"
        rows.append({"key":rowkey("central",name,int(pg),"x64"),"origin":"central","name":name,"pgMajor":int(pg),
                     "architecture":"x64","assetKind":"zip","asset":p,"publishedAt":published,
                     "status":status,"independentlyDownloaded":False})
    return rows

def external_gh(pins):
    keys=sorted({(p["repository"],p["releaseId"]) for p in pins if p["repository"] is not None})
    def observe(k):
        repository,release_id=k
        try:
            repo,_=get_api(API+repository)
            rel,_=get_api(API+repository+"/releases/"+str(release_id))
            if repo.get("private") is False and rel.get("draft") is False and rel.get("published_at"):
                return k,(repo,rel)
        except (OSError,ValueError,KeyError,TypeError):
            pass
        # An unavailable or nonpublic result is not a current asset observation.
        return k,(None,None)
    with ThreadPoolExecutor(max_workers=5) as pool:
        return dict(pool.map(observe,keys))

def head_size(p):
    u=urlsplit(p["downloadUrl"])
    require(u.scheme=="https" and u.hostname in ("repository.cybertec.at","download-cache.osgeo.org"),"unexpected direct provider")
    request=urllib.request.Request(p["downloadUrl"],method="HEAD",headers={"Accept-Encoding":"identity","User-Agent":"pgextwin-public-release-input"})
    try:
        with urllib.request.build_opener(NoRedirect()).open(request,timeout=15) as r:
            length=r.headers.get("Content-Length")
            return {"status":r.status,"bytes":int(length) if length and length.isdecimal() else None,
                    "digestHeader":r.headers.get("Digest")}
    except urllib.error.HTTPError as e:
        return {"status":e.code,"bytes":None,"digestHeader":None}
    except OSError:
        return {"status":None,"bytes":None,"digestHeader":None}

def external_map(pins,gh,heads):
    out=[]
    for p in pins:
        key=rowkey(p["origin"],p["name"],p["pgMajor"],p["architecture"])
        historical={k:p[k] for k in ASSET_FIELDS}
        if p["repository"] is not None:
            repo,rel=gh[(p["repository"],p["releaseId"])]
            a=next((a for a in rel["assets"] if a["id"]==p["assetId"]),None) if rel is not None else None
            current=asset_pin(repo["id"],rel,a) if a else None
            matched=current==historical and current is not None and sha(current["sha256"])
            status="CURRENT_API_SHA_MATCHES_INTAKE" if matched else "PUBLIC_METADATA_DIFFERS_OR_MISSING"
            observed=current
            asset=historical if matched else None
        else:
            observed=heads[key]
            matched=observed["status"]==200 and observed["bytes"]==p["bytes"]
            # Content-Length is not a byte hash. Preserve the distinct intake pin,
            # never manufacture a current SHA from a historical value/header.
            status="HISTORICAL_SHA_LIVE_SIZE_MATCH" if matched else "DIRECT_PROVIDER_METADATA_UNSUPPLIED_OR_DIFFERS"
            asset=historical if matched else None
        out.append({"key":key,"origin":p["origin"],"name":p["name"],"pgMajor":p["pgMajor"],
            "architecture":p["architecture"],"assetKind":p["assetKind"],"asset":asset,
            "historicalPin":historical,"currentMetadata":observed,"status":status,
            "independentlyDownloaded":False})
    return sorted(out,key=lambda x:x["key"])

def refresh(pins):
    rels=listed_releases()
    ext=pins["externalPins"]
    gh=external_gh(ext)
    nongh=[x for x in ext if x["repository"] is None]
    with ThreadPoolExecutor(max_workers=5) as pool:
        heads=dict(zip((rowkey(x["origin"],x["name"],x["pgMajor"],x["architecture"]) for x in nongh),pool.map(head_size,nongh)))
    rows=central_map(pins,rels)+external_map(ext,gh,heads)
    return {"schema":"pgextwin.public-release-input-table/v1","source":{"buildRepositoryId":BUILD_ID,
        "catalogRepositoryId":CATALOG_ID,"publishedReleaseCount":len(rels),
        "publishedAssetCount":sum(len(r.get("assets",[])) for r in rels)},
        "rows":rows,"summary":summarize(rows)}

def summarize(rows):
    require(len(rows)==322 and len({r["key"] for r in rows})==322,"fixed supply rows 322 distinct required")
    counts={k:sum(r["origin"]==k for r in rows) for k in ("central","external","standalone")}
    require(counts=={"central":296,"external":23,"standalone":3},"fixed origin counts differ")
    connected=sum(r["asset"] is not None and sha(r["asset"]["sha256"]) for r in rows)
    current=sum(r["status"] in ("CURRENT_API_SHA_MATCHABLE","CURRENT_API_SHA_MATCHES_INTAKE") for r in rows)
    historical=sum(r["status"]=="HISTORICAL_SHA_LIVE_SIZE_MATCH" for r in rows)
    selected=len({(r["name"],r["pgMajor"],r["architecture"]) for r in rows})
    return {"supplyRows":len(rows),"counts":counts,"pinConnected":connected,"unresolved":len(rows)-connected,
        "currentApiSha":current,"historicalShaLiveSizeOnly":historical,"distinctSlotKeys":selected,
        "actualBytesDownloaded":0,"registryCreated":False,"reviewedRouteInputsSupplied":False}

def verify_table(pins,table):
    rows=table["rows"]
    require(table["schema"]=="pgextwin.public-release-input-table/v1" and table["summary"]==summarize(rows),"table summary differs")
    expected={rowkey("central",s.split("|")[0],int(s.split("|")[1]),"x64") for s in pins["centralSlots"]}|{
        rowkey(x["origin"],x["name"],x["pgMajor"],x["architecture"]) for x in pins["externalPins"]}
    require({r["key"] for r in rows}==expected,"table slots differ from pinned inputs")
    require(all(r["key"]==rowkey(r["origin"],r["name"],r["pgMajor"],r["architecture"]) for r in rows),"row identity differs")
    old={rowkey(p["origin"],p["name"],p["pgMajor"],p["architecture"]):{k:p[k] for k in ASSET_FIELDS} for p in pins["externalPins"]}
    for r in rows:
        a=r["asset"]
        if r["origin"]=="central":
            if a is None:
                require(r["status"] in ("MISSING_PUBLIC_ASSET","AMBIGUOUS_PUBLIC_ASSET"),"missing central row status disagrees")
            else:
                require(set(a)==set(ASSET_FIELDS) and a["repositoryId"]==BUILD_ID and
                    all(positive(a[k]) for k in ("bytes","releaseId","assetId")) and
                    a["assetName"].startswith(r["name"]+"-") and a["assetName"].endswith(f'-pg{r["pgMajor"]}-windows-x64.zip') and
                    re.fullmatch(re.escape(r["name"])+r"/v[0-9]+(?:\.[0-9]+){1,3}(?:-[0-9]{8})?-windows\.[1-9][0-9]*",a["releaseTag"]) is not None and
                    a["downloadUrl"]==f'https://github.com/pgextwin/build/releases/download/{a["releaseTag"]}/{a["assetName"]}' and
                    r.get("publishedAt"),"invalid public central asset binding")
                require((r["status"]=="CURRENT_API_SHA_MATCHABLE" and sha(a["sha256"])) or
                    (r["status"]=="CURRENT_API_DIGEST_UNSUPPLIED" and a["sha256"] is None),"central digest status differs")
        else:
            require(r["historicalPin"]==old[r["key"]],"historical intake pin differs")
            if a is not None:
                require(a==old[r["key"]],"external current claim differs from intake pin")
                if a["repositoryId"] is not None:
                    require(r["status"]=="CURRENT_API_SHA_MATCHES_INTAKE" and r["currentMetadata"]==a,"current GitHub metadata differs")
                else:
                    require(r["status"]=="HISTORICAL_SHA_LIVE_SIZE_MATCH" and r["currentMetadata"]["status"]==200 and
                        r["currentMetadata"]["bytes"]==a["bytes"],"direct provider HEAD differs")
    require(len({r["asset"]["assetId"] for r in rows if r["asset"] is not None and r["origin"]=="central"})==
        sum(r["asset"] is not None for r in rows if r["origin"]=="central"),"duplicate central asset ID")
    return rows

def bind_reviewed_templates(pins,table,templates):
    """Fill existing builder input assets from exact supplied reviewed route templates.
    The review itself is an input, never generated. Templates specify provider,
    version, priority, license, evidenceRefs, slot, expected assetName/tag and
    the existing parity/zip/alias fields. No registry or signature is produced.
    """
    rows=verify_table(pins,table)
    require(table["summary"]["unresolved"]==0,"unresolved asset pins, do not create complete inventories")
    require(set(templates)=={"centralInventory","externalInventory"},"provide explicit existing reviewed inventories")
    lookup={r["key"]:r for r in rows}
    covered=set()
    outputs={}
    for typ in ("centralInventory","externalInventory"):
        candidate=json.loads(json.dumps(templates[typ]))
        provider_origins={"pgextwin-build":"central"}
        if typ=="externalInventory":
            provider_origins={p["id"]:p["origin"] for p in candidate["providers"]}
        for package in candidate["packages"]:
            for route in package["routes"]:
                origin=provider_origins[route["providerId"]]
                require(origin in (("central",) if typ=="centralInventory" else ("external","standalone")),"wrong reviewed provider scope")
                release=route["release"]
                require(release.get("evidenceRefs") and release.get("license") and release.get("version"),"reviewed metadata/evidence missing")
                for asset in release["assets"]:
                    key=rowkey(origin,package["name"],asset["pgMajor"],asset["architecture"])
                    require(key in lookup and key not in covered,"wrong or duplicate reviewed slot")
                    row=lookup[key]; observed=row["asset"]
                    require(asset["assetKind"]==row["assetKind"],"reviewed asset kind differs")
                    for field in ASSET_FIELDS:
                        if field in asset and asset[field] is not None:
                            require(asset[field]==observed[field],"reviewed asset identity disagrees with observed pin")
                    require(asset.get("assetName")==observed["assetName"] and asset.get("releaseTag")==observed["releaseTag"],"reviewed asset selector required")
                    if row["status"]=="HISTORICAL_SHA_LIVE_SIZE_MATCH":
                        require(asset.get("sha256")==observed["sha256"],"historical hash requires explicit reviewed pin")
                    asset.update(observed);covered.add(key)
        outputs[typ]=candidate
    require(covered==set(lookup),"reviewed templates omit existing supply rows")
    return outputs

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pins",type=Path,required=True);p.add_argument("--output",type=Path)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--refresh",action="store_true");group.add_argument("--table",type=Path)
    p.add_argument("--reviewed-templates",type=Path)
    p.add_argument("--central-output",type=Path)
    p.add_argument("--external-output",type=Path)
    args=p.parse_args();pins=strict_json(args.pins)
    table=refresh(pins) if args.refresh else strict_json(args.table)
    verify_table(pins,table)
    if args.reviewed_templates:
        require(args.central_output and args.external_output and args.output is None,
                "explicit central and external builder input outputs required")
        paths=[args.central_output,args.external_output]
        require(paths[0].resolve()!=paths[1].resolve() and all(
            not x.exists() and x.name not in ("current.json","current.pending.json") for x in paths),
                "distinct unused input paths required, not registry output")
        result=bind_reviewed_templates(pins,table,strict_json(args.reviewed_templates))
        for path,key in zip(paths,("centralInventory","externalInventory")):
            with path.open("xb") as f: f.write(canonical(result[key]))
    else:
        require(args.central_output is None and args.external_output is None,"reviewed templates required")
        if args.output:
            require(args.output.name not in ("current.json","current.pending.json"),"only input candidate output, not registry")
            with args.output.open("xb") as f: f.write(canonical(table))
        else: print(json.dumps(table["summary"],sort_keys=True))
if __name__=="__main__":main()
