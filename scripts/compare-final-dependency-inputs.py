#!/usr/bin/env python3
"""Local read-only comparator for the retained central dependency and selected SDK inputs.
No fetching, extraction, staging, PostgreSQL execution, signing or admission.
"""
import argparse,hashlib,io,json,pathlib,re,stat,zipfile

MAX_PACKAGE=256*1024*1024
MAX_UNCOMPRESSED=1024*1024*1024
MAX_MEMBERS=32768
INSTALL=re.compile(r"(?:lib/[A-Za-z0-9_.+-]+\.dll|share/extension/[A-Za-z0-9_.+-]+\.(?:sql|control))")
def need(ok,why):
    if not ok: raise ValueError(why)
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(m):return sha(json.dumps(m,separators=(",",":"),sort_keys=True).encode())
def raw_fact(b):return [len(b),sha(b)]
def safe(n):
    return (n and not n.startswith("/") and "\\" not in n and "\0" not in n
            and not any(c in n for c in ':*?"<>|') and all(ord(c)>=32 and ord(c)!=127 for c in n)
            and all(x not in ("",".","..") and not x.endswith((" ",".")) for x in n.split("/")))
def guard_regular(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and not getattr(s,"st_file_attributes",0)&0x400,
         "local regular non-reparse file required")
    return s
def closed_roster(raw,allow_dirs=False):
    need(0<len(raw)<=MAX_PACKAGE,"package size maximum")
    facts={};seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        need(0<len(entries)<=MAX_MEMBERS and sum(x.file_size for x in entries)<=MAX_UNCOMPRESSED,"bounded ZIP roster")
        for x in entries:
            n=x.filename[:-1] if x.is_dir() else x.filename
            need(safe(n) and n.casefold() not in seen,"unsafe/duplicate member")
            seen.add(n.casefold())
            mode=stat.S_IFMT((x.external_attr>>16)&0xffff)
            if x.is_dir():
                need(allow_dirs and x.file_size==0 and mode in (0,stat.S_IFDIR),"unexpected ZIP directory")
                continue
            need(mode in (0,stat.S_IFREG) and not x.flag_bits&1,"unsupported ZIP member")
            b=z.read(x)
            need(len(b)==x.file_size,"ZIP member length")
            facts[n]=raw_fact(b)
    return facts
def provider_old(raw,spec):
    need(raw_fact(raw)==[spec["outer_bytes"],spec["outer_sha256"]],"retained provider outer identity")
    outer=closed_roster(raw)
    need(len(outer)==spec["outer_count"] and sum(x[0] for x in outer.values())==spec["outer_max_total_bytes"]
         and canon(outer)==spec["outer_member_roster_sha256"],"retained provider exact outer roster")
    path=spec["inner_path"]
    need(outer.get(path)==[spec["inner_bytes"],spec["inner_sha256"]],"retained provider inner identity")
    with zipfile.ZipFile(io.BytesIO(raw)) as z: inner=z.read(path)
    members=closed_roster(inner)
    need(len(members)==spec["inner_count"] and sum(x[0] for x in members.values())==spec["inner_max_total_bytes"]
         and canon(members)==spec["inner_member_roster_sha256"],"retained provider exact inner roster")
    install={p:v for p,v in members.items() if INSTALL.fullmatch(p)}
    need(set(install)==set(spec["install_paths"]) and canon(install)==spec["install_roster_sha256"],"retained provider install roster")
    return {"provider_slot_key":spec["provider_slot_key"],"retained_artifact_id":spec["retained_artifact_id"],
            "retained_outer_sha256":sha(raw),"retained_inner_sha256":sha(inner),
            "verified_install_roster":install,"verified_inner_member_count":len(members),
            "formalBindingCount":0},inner
def compare_final(raw,spec,old_members):
    need(set(old_members)==set(spec["install_paths"]) and canon(old_members)==spec["install_roster_sha256"],"baseline member map invalid")
    facts=closed_roster(raw,allow_dirs=True)
    install={p:v for p,v in facts.items() if INSTALL.fullmatch(p)}
    extra_runtime=[n for n in facts if n not in install and n.casefold().startswith(("lib/","share/extension/","bin/"))]
    changed={n:{"retained":old_members[n],"actual":install[n]} for n in sorted(set(old_members)&set(install))
             if old_members[n]!=install[n]}
    added=sorted(set(install)-set(old_members));removed=sorted(set(old_members)-set(install))
    same=not(changed or added or removed or extra_runtime)
    return {"provider_slot_key":spec["provider_slot_key"],"actualInnerBytes":len(raw),"actualInnerSha256":sha(raw),
            "actualInstallMemberCount":len(install),"actualInstallRosterSha256":canon(install),
            "retainedInstallRosterSha256":spec["install_roster_sha256"],"changed":changed,"added":added,"removed":removed,
            "extraRuntimePaths":sorted(extra_runtime),"sameProviderInstallBytesOnly":same,
            "consumerRetestReviewNeeded":not same,"noticeAndOtherMembersReview":"SEPARATE_REQUIRED",
            "finalRuntimeDependencyBinding":"NOT_PROVIDED","formalBindingCount":0}

def verify_sdk(path,spec):
    before=guard_regular(path)
    need(before.st_size==spec["archive_bytes"],"SDK whole archive size")
    with path.open("rb") as f:
        h=hashlib.sha256()
        while True:
            b=f.read(1024*1024)
            if not b:break
            h.update(b)
        need(h.hexdigest()==spec["archive_sha256"],"SDK whole archive SHA256")
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            ent=z.infolist()
            need(len(ent)==spec["entry_count"],"SDK whole archive entry count")
            selected={}
            for n,expected in spec["member_specs"].items():
                need(n.startswith("pgsql/") and safe(n),"selected SDK member path")
                matches=[x for x in ent if x.filename.casefold()==n.casefold()]
                need(len(matches)==1 and matches[0].filename==n and not matches[0].is_dir()
                     and matches[0].file_size==expected[0] and not matches[0].flag_bits&1,
                     "SDK selected member identity")
                b=z.read(matches[0]);need(raw_fact(b)==expected,"SDK selected member bytes")
                selected[n[6:]]=raw_fact(b)
        need(canon(selected)==spec["member_roster_sha256"],"SDK observed relative roster SHA")
    after=guard_regular(path)
    need((before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),"SDK input changed during verification")
    return {"pgMajor":spec["pg_major"],"actualArchiveBytes":after.st_size,"actualArchiveSha256":spec["archive_sha256"],
            "actualSelectedMemberCount":len(selected),"actualSelectedRosterSha256":canon(selected),
            "finalConsumerSdkBinding":"NOT_PROVIDED","formalBindingCount":0}

def edge_inventory(lock):
    providers={x["provider_slot_key"]:x for x in lock["providers"]}
    sdk={x["pg_major"]:x for x in lock["sdk"]}
    central=[];special=[];ordinary=[]
    for x in lock["consumers"]:
        n=x["consumer_slot_key"];name,pg=n.rsplit("|",1);pg=int(pg)
        need(x["sdk_major"]==pg and pg in sdk,"same-major SDK")
        for provider in x["central_provider_keys"]:
            need(provider in providers and int(provider.rsplit("|",1)[1])==pg,"same-major provider")
            central.append([n,provider])
        if name.startswith("pgfr_"):special.append([n,pg])
        else:ordinary.append([n,pg])
    need(len(central)==len({tuple(x) for x in central})==20 and len(special)==len({tuple(x) for x in special})==8
         and len(ordinary)==4,"exact consumer edge roster")
    return {"centralProviderEdges":20,"specialSdkEdges":8,"timeseriesOrdinarySdkBindings":4,
            "consumers":len(lock["consumers"]),"finalBridgeRuntimeBindings":0}

# Same previously reviewed public input as #622 (standalone CLI boundary only).
REVIEWED_ROOT_BYTES = 130166
REVIEWED_ROOT_SHA256 = "4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b"
REVIEWED_ROOT_BLOB = "554bb8a4c206d691081a7144232e9e1343536114"
def reviewed_root(path):
    # The caller's lock/plan must not define its own trust anchor.
    need(path.is_file() and not path.is_symlink() and
         path.stat().st_size == REVIEWED_ROOT_BYTES,"EXACT_REVIEWED_ROOT_REQUIRED")
    raw=path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    need(len(raw)==REVIEWED_ROOT_BYTES and hashlib.sha256(raw).hexdigest()==REVIEWED_ROOT_SHA256
         and blob==REVIEWED_ROOT_BLOB,"EXACT_REVIEWED_ROOT_REQUIRED")
    return json.loads(raw)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lock",required=True,type=pathlib.Path)
    p.add_argument("--mode",required=True,choices=("retained-provider","final-provider","sdk","inventory"))
    p.add_argument("--provider-slot")
    p.add_argument("--pg",type=int)
    p.add_argument("--file",type=pathlib.Path)
    a=p.parse_args()
    try:
        data=reviewed_root(a.lock)
    except (ValueError,OSError,KeyError,TypeError):
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":"EXACT_REVIEWED_ROOT_REQUIRED","formalBindingCount":0}))
        return 2
    lock=data["retainedBridgeLock"]
    if a.mode=="inventory":res=edge_inventory(lock)
    elif a.mode=="sdk":
        matches=[x for x in lock["sdk"] if x["pg_major"]==a.pg]
        need(len(matches)==1 and a.file is not None,"exact SDK slot/file required")
        res=verify_sdk(a.file,matches[0])
    else:
        provider=[x for x in lock["providers"] if x["provider_slot_key"]==a.provider_slot]
        need(len(provider)==1 and a.file is not None,"exact provider slot/file required")
        spec=provider[0];s=guard_regular(a.file)
        need(s.st_size<=MAX_PACKAGE,"bounded local provider bytes")
        b=a.file.read_bytes()
        if a.mode=="retained-provider":
            res,_=provider_old(b,spec);res.pop("verified_install_roster",None)
        else:res=compare_final(b,spec,data["actualRetainedProviderInstallMembers"][a.provider_slot])
    print(json.dumps(res,sort_keys=True,indent=2))
    if a.mode=="final-provider" and not res["sameProviderInstallBytesOnly"]:return 2
    return 0
if __name__=="__main__":
    raise SystemExit(main())
