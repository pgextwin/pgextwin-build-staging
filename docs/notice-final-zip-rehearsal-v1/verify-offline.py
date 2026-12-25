#!/usr/bin/env python3
"""Read-only NOTICE source/retained package projection. No build or release, no network or files written.
Public inputs lock is separate from private originals/material paths. Only bounded metadata stdout.
"""
import argparse,base64,hashlib,io,json,re,sys,warnings,zipfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def git_blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def desc(b):return {"bytes":len(b),"sha256":sha(b)}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def parse(b):return json.loads(b.decode("utf-8-sig") if isinstance(b,bytes) else b)
def roster(data):return {n:desc(v) for n,v in sorted(data.items())}
def ensure_names(names):
    require(len(names)==len(set(names))==len({n.upper() for n in names}),"duplicate/case-colliding ZIP member")
    for name in names:
        require(not name.startswith("/") and "\\" not in name and all(s not in ("",".","..") for s in name.split("/")),"unsafe member path")
def zentries(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        names=z.namelist()
        require(len(names)==len(set(names))==len({n.upper() for n in names}),"duplicate/case-colliding ZIP members")
        require(z.testzip() is None,"ZIP CRC check")
        # Existing original ZIPs may contain directory entries. They are not payload members.
        return {n:z.read(n) for n in names if not n.endswith("/")}
def make_notice_slice(entries):
    ensure_names(list(entries))
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in sorted(entries.items()):
            i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0))
            i.compress_type=zipfile.ZIP_DEFLATED
            i.external_attr=0o644<<16
            z.writestr(i,b)
    return out.getvalue()
def verify_slice(b,expected):
    contents=zentries(b)
    ensure_names(list(contents))
    require(roster(contents)==expected,"slice missing, changed or unexpected member")
    return contents
def files(man,pg):
    p=man["packaging"]
    return p["files"]+p.get("perPostgresql",{}).get(str(pg),{}).get("files",[])
def notices(fs):
    xs=[x for x in fs if "zip" in x["targets"] and "install" not in x["targets"]]
    ensure_names([x["destination"] for x in xs])
    return {x["destination"]:x for x in xs}
def read_material(m):
    if isinstance(m,str):return Path(m).read_bytes()
    require(set(m)=={"base64"},"exact material path or base64")
    return base64.b64decode("".join(m["base64"].split()),validate=True)
def historical_input(info, material):
    zpath=Path(material["zip"]);raw=zpath.read_bytes()
    if info["mode"]=="exact-public-review-pin":
        pinraw=Path(material["pin"]).read_bytes()
        require(git_blob(pinraw)==info["source"]["pinBlob"],"historical public review pin drift")
        p=parse(pinraw);a=p["artifact"]
        require(a["id"]==info["artifact"] and desc(raw)=={"bytes":a["bytes"],"sha256":a["sha256"]},"historical whole original")
        outer=zentries(raw)
        require(roster(outer)==p["outerMembers"],"historical outer member pin")
        inner=outer[p["innerName"]]
        members=zentries(inner)
        require(roster(members)==p["innerMembers"],"historical inner member pin")
        provenance={"artifact":a["id"],"outer":desc(raw),"inner":desc(inner),"pinSource":info["source"],"pinType":info["mode"]}
        watched={str(zpath):desc(raw),material["pin"]:desc(pinraw)}
    else:
        require(desc(raw)=={"bytes":info["outerBytes"],"sha256":info["outerSha"]},"retained lock outer digest")
        outer=zentries(raw)
        inner=outer[info["innerName"]]
        require(sha(inner)==info["innerSha"],"retained lock inner digest")
        members=zentries(inner)
        provenance={"artifact":info["artifact"],"outer":desc(raw),"inner":desc(inner),"pinSource":info["source"],"pinType":info["mode"]}
        watched={str(zpath):desc(raw)}
    return members,provenance,watched
def run(spec, material):
    ext=spec["extension"]
    oldpath=Path(material["baselineManifest"]);oldraw=oldpath.read_bytes()
    newraw=read_material(material["manifest"])
    require(sha(oldraw)==spec["baselineManifestSha256"],"baseline manifest digest")
    require(git_blob(newraw)==spec["manifestBlob"],"effective selected manifest blob")
    old=parse(oldraw);new=parse(newraw)
    require(old["upstream"]==new["upstream"] and old["postgresql"]==new["postgresql"],"upstream/PG selection changed")
    require(new["license"]["verifyAgainstUpstream"] is True,"ordinary license check retained")
    watched={str(oldpath):desc(oldraw)}
    actual={}
    for s in spec["sources"]:
        d=s["destination"];v=read_material(material["sources"][d])
        require(git_blob(v)==s["blob"] and desc(v)=={"bytes":s["bytes"],"sha256":s["sha256"]},"source byte identity")
        actual[d]=v
    rows=[]
    for pg in spec["majors"]:
        slot=ext+"|"+str(pg); oldf=files(old,pg); newf=files(new,pg)
        require([x for x in oldf if "install" in x["targets"]]==[x for x in newf if "install" in x["targets"]],slot+" install declaration changes")
        a=notices(oldf); b=notices(newf)
        d={dest:v for dest,v in b.items() if dest not in a or a[dest]!=v}
        require(set(a)<=set(b),slot+" removed zip-only notice")
        selected={s["destination"]:s for s in spec["sources"] if pg in s["majors"]}
        require(set(d)==set(selected),slot+" declaration delta outside approved source lock")
        for dest,s in selected.items():
            f=d[dest];require(f["source"]==s["sourceKind"] and f["path"]==s["path"] and f["targets"]==["zip"],slot+" source/destination pin")
            if s.get("manifestPin"):
                lic=new["license"];ls=lic.get("files",[])+lic.get("perPostgresql",{}).get(str(pg),[])
                matches=[x for x in ls if x["repositoryPath"]==s["path"]]
                require(len(matches)==1 and matches[0]["sha256"]==s["manifestPin"]==s["sha256"],slot+" existing explicit license pin")
        # Baseline declarations remain exact. Only exercise actual delta payload; no fabricated baseline.
        payload={n:actual[n] for n in selected}
        expect=roster(payload)
        scratch=make_notice_slice(payload)
        verify_slice(scratch,expect)
        require(scratch==make_notice_slice(payload),"deterministic in-memory slice")
        negative=[]
        def denied(label,callback):
            try:callback()
            except (ValueError,zipfile.BadZipFile):negative.append(label)
            else:raise ValueError("negative accepted: "+label)
        first=next(iter(payload))
        denied("missing",lambda:verify_slice(make_notice_slice({k:v for k,v in payload.items() if k!=first}),expect))
        denied("altered",lambda:verify_slice(make_notice_slice({**payload,first:payload[first]+b"\n"}),expect))
        denied("unplanned",lambda:verify_slice(make_notice_slice({**payload,"UNPLANNED-NOTICE":b"x"}),expect))
        denied("case duplicate",lambda:make_notice_slice({**payload,first.lower() if first.lower()!=first else first.upper():b"x"}))
        hist=None
        if slot in spec["historical"] and slot in material.get("historical",{}):
            members,prov,watch=historical_input(spec["historical"][slot],material["historical"][slot])
            watched.update(watch)
            member_results={}
            for dest,s in selected.items():
                prior=members.get(dest)
                member_results[dest]={"expected":expect[dest],"observed":desc(prior) if prior is not None else None,
                                      "state":"MATCH" if prior==payload[dest] else ("ABSENT" if prior is None else "DIFFERENT")}
            unchanged_names=set(b)-set(d)
            base_keep={n:members[n] for n in unchanged_names if n in members}
            base_required_missing=sorted(n for n in unchanged_names if n not in members and not b[n].get("optional",False))
            optional_missing=sorted(n for n in unchanged_names if n not in members and b[n].get("optional",False))
            full_payload={**base_keep,**payload}
            full_pass=False;full_slice=None
            if not base_required_missing:
                require(set(full_payload)|set(optional_missing)==set(b),"full reference notice coverage")
                fs=make_notice_slice(full_payload)
                verify_slice(fs,roster(full_payload))
                require(all(full_payload[n]==members[n] for n in base_keep),"historical unchanged notice byte drift")
                # No claim about now built inputs, no original license policy or build validated here.
                full_pass=True;full_slice={"descriptorOnly":desc(fs),"memberRoster":roster(full_payload)}
            hist={"source":prov,"actualHistoricalDeltaMemberResults":member_results,
                  "historicalAllDeltaMatch":all(m["state"]=="MATCH" for m in member_results.values()),
                  "referenceFullNoticeSlicePassed":full_pass,
                  "historicalBaselineMembersReused":len(base_keep),"requiredUnchangedMembersAbsent":base_required_missing,
                  "optionalUnchangedMembersAbsent":optional_missing,"referenceFullNoticeSlice":full_slice}
        rows.append({"slot":slot,"pgMajor":pg,"sourceIdentity":new["upstream"],
                     "effectiveManifest":{"head":spec["head"],"blob":spec["manifestBlob"],"sha256":sha(newraw)},
                     "baselineManifestSha256":spec["baselineManifestSha256"],"installDeclarationCount":len([x for x in newf if "install" in x["targets"]]),
                     "zipOnlyDeclaredCount":len(b),"unchangedZipOnlyDeclaredCount":len(set(b)-set(d)),
                     "addedDestinations":sorted(n for n in d if n not in a),
                     "replacedDestinations":sorted(n for n in d if n in a),
                     "expectedDeltaMembers":expect,"expectedFullZipOnlyDeclarations":b,
                     "deltaSliceRehearsal":{"passed":True,"descriptorOnly":desc(scratch),"negativeDenied":negative},
                     "historical":hist,"finalZipNoticeClosure":"HOLD_ACTUAL_FINAL_ZIP_AND_ORDINARY_LICENSE_CHECK","formalBindingCount":0})
    require(all(desc(Path(p).read_bytes())==v for p,v in watched.items()),"input mutation")
    return {"extension":ext,"sourcePathsVerified":len(actual),"results":rows,"actualFileInputsUnchanged":len(watched)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spec");p.add_argument("--spec-json")
    p.add_argument("--material");p.add_argument("--material-json")
    p.add_argument("--extension")
    a=p.parse_args()
    s=parse(Path(a.spec).read_bytes()) if a.spec else json.loads(a.spec_json)
    if "groups" in s:
        matches=[g for g in s["groups"] if g["extension"]==a.extension]
        require(len(matches)==1,"exact extension group");s=matches[0]
    m=parse(Path(a.material).read_bytes()) if a.material else json.loads(a.material_json)
    print(json.dumps(run(s,m),sort_keys=True))
if __name__=="__main__":main()
