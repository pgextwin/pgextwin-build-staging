"""Diagnostic-only RUM exact-source build intake and packaging. Never run DLL/DB."""
import hashlib,io,json,os,re,shutil,stat,struct,subprocess,sys,time,zipfile,tarfile
from pathlib import Path
BASE=Path(__file__).resolve().parent
PIN=json.loads((BASE/"pin.json").read_bytes())
def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(value):
    return hashlib.sha256(value).hexdigest()

def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verify_bytes(b, spec, what):
    need(len(b)==spec["bytes"] and sha(b)==spec["sha256"], "PIN_"+what)

def tool_fact(path, spec, dll=False):
    p = path.resolve(strict=True)
    need(p == path and p.is_file() and not p.is_symlink(), "NONCANONICAL_BINARY")
    need(p.stat().st_size==spec["bytes"] and file_sha(p)==spec["sha256"], "BINARY_PIN")
    amd64(p.read_bytes(),dll)
    return {"path":str(p),"bytes":spec["bytes"],"sha256":spec["sha256"],"machine":"AMD64"}

def amd64(b,dll=False):
    need(len(b)>64 and b[:2]==b"MZ","DOS_PE")
    start=struct.unpack_from("<I",b,60)[0]
    need(64<=start<=len(b)-26 and b[start:start+4]==b"PE\0\0","PE_SIGNATURE")
    m=struct.unpack_from("<H",b,start+4)[0]
    flag,magic=struct.unpack_from("<HH",b,start+22)
    need(m==0x8664 and magic==0x20b and flag&2 and bool(flag&0x2000)==dll,"PE_AMD64_ARCH")

def closed_zip(b, spec):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        es=z.infolist()
        need(len(es)==len(spec) and len(es)==len({e.filename.casefold() for e in es})
             and {e.filename for e in es}==set(spec),"ZIP_ROSTER")
        for e in es:
            need(not e.is_dir() and e.file_size==spec[e.filename]["bytes"] and not e.flag_bits&1
                 and stat.S_IFMT(e.external_attr>>16) in (0,stat.S_IFREG),"ZIP_MEMBER_SIZE_OR_TYPE")
        out={n:z.read(n) for n in spec}
        for n,data in out.items():
            verify_bytes(data,spec[n],"ZIP_MEMBER")
        return out

def gh_api(route, out=None):
    a=["gh","api","--method","GET","-H","X-GitHub-Api-Version: 2022-11-28",route]
    if out is not None:
        with out.open("xb") as f:subprocess.run(a,check=True,stdout=f,timeout=60)
    else:
        return json.loads(subprocess.check_output(a,timeout=25))

def archive_safe(e):
    n=e.filename.rstrip("/") if e.is_dir() else e.filename
    reserved={"CON","NUL","AUX","PRN"} | {f"{x}{i}" for x in ("COM","LPT") for i in "123456789¹²³"}
    need(n and not any(x in ("",".","..") or x.endswith((".", " ")) or x.split(".")[0].upper() in reserved or
                       any(ord(c)<32 or c in ':\\*?"<>|' for c in x) for x in n.split("/")) and
         stat.S_IFMT(e.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR) and not e.flag_bits&1,"SDK_ARCHIVE_PATH")
    return n

def write_new(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)

def apply_patch(base,patch):
 out=dict(base); total=0; modified=[]; path=None; positions={}; lines=patch.splitlines(keepends=True);i=0
 while i<len(lines):
  line=lines[i]
  if line.startswith("diff --git a/"):
   paths=line.strip().split(); path=paths[2][2:]; assert paths[3][2:]==path;modified.append(path);positions[path]=(0,0,[])
   i+=1;continue
  if not line.startswith("@@ "):i+=1;continue
  assert path and path in base
  old_start,old_n,new_start,new_n=[int(s) if s is not None else 1 for s in re.match(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',line).groups()]
  src=base[path].splitlines(keepends=True); offset,current,buf=positions[path]
  start=old_start-1 if old_n else old_start
  assert start>=current and new_start-1==start+offset,(path,line,start,offset)
  buf.extend(src[current:start]); i+=1; old=[];new=[]
  while i<len(lines) and not lines[i].startswith(("diff --git a/","@@ ")):
   x=lines[i]; assert x[0] in " +-",(path,x[:40])
   if x[0] in " -":old.append(x[1:].encode())
   if x[0] in " +":new.append(x[1:].encode())
   i+=1
  assert len(old)==old_n and len(new)==new_n,(path,line,len(old),len(new))
  assert src[start:start+old_n]==old,(path,line)
  buf.extend(new);positions[path]=(offset+new_n-old_n,start+old_n,buf);total+=1
 for path in modified:
  off,current,buf=positions[path];out[path]=b"".join(buf+base[path].splitlines(keepends=True)[current:])
 return out,total,modified

def apply_pg19_exact_context(base,patch):
    # The first patch shifts offsets in three files. The PG19-only patch must
    # match each complete old hunk uniquely at or after the preceding hunk;
    # no fuzz/whitespace matching and full final postimage pin below.
    out=dict(base);path=None;changed=[];count=0;positions={}
    ls=patch.splitlines(keepends=True);i=0
    while i<len(ls):
        line=ls[i]
        if line.startswith("diff --git a/"):
            ps=line.strip().split();path=ps[2][2:]
            need(ps[3][2:]==path and path in base and path not in positions,"PG19_PATCH_PATH")
            changed.append(path);positions[path]=0;i+=1;continue
        if not line.startswith("@@ "):i+=1;continue
        need(path in positions,"PG19_PATCH_HUNK_PATH")
        m=re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@",line)
        need(m is not None,"PG19_PATCH_HUNK_HEADER")
        oldn=int(m.group(2)) if m.group(2) is not None else 1
        newn=int(m.group(4)) if m.group(4) is not None else 1
        i+=1;old=[];new=[]
        while i<len(ls) and not ls[i].startswith(("diff --git a/","@@ ")):
            x=ls[i];need(x[0] in " +-","PG19_PATCH_HUNK_CONTENT")
            if x[0] in " -":old.append(x[1:].encode())
            if x[0] in " +":new.append(x[1:].encode())
            i+=1
        need(len(old)==oldn and len(new)==newn,"PG19_PATCH_HUNK_LENGTH")
        rows=out[path].splitlines(keepends=True)
        valid=[j for j in range(positions[path],len(rows)-oldn+1) if rows[j:j+oldn]==old]
        need(len(valid)==1,"PG19_PATCH_UNIQUE_CONTEXT")
        j=valid[0]
        out[path]=b"".join(rows[:j]+new+rows[j+oldn:])
        positions[path]=j+newn;count+=1
    return out,count,changed

def identity():
    g=os.environ
    need(g.get("PV_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and g.get("PV_REPO_ID")==str(PIN["repoId"]) and
         g.get("PV_REPO_PRIVATE")=="false" and g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and g.get("RUNNER_OS")=="Windows" and
         g.get("RUNNER_ARCH")=="X64" and g.get("PV_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),"DENIED_IDENTITY")
    need(all(g.get(k)=="true" for k in ("PV_ALLOW_EDB","PV_ALLOW_PRIOR","PV_ALLOW_SOURCE","PV_ALLOW_OUTPUT")),"DENIED_APPROVALS")
    a=PIN["anchorReceipt"];s=g.get("PV_PREFLIGHT","").split(":")
    need(a["approvalFileRehash"]=={"fileName":"approval-pr557.json","bytes":1120,"recordedEpoch":a["issuedEpoch"],"sha256":a["approvalRecordSha256"],"status":"MATCH_MUSE_ACTUAL_FILE_REHASH"},"ANCHOR_GENUINE_REHASH_PIN")
    need(g.get("PV_PRIOR_APPROVAL")==a["approvalRecordSha256"] and len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in
         (a["approvalRecordSha256"],a["sha256"],a["readbackSha256"],PIN["sdk"]["sha256"],PIN["source"]["sha256"],PIN["proposal"]["sha256"],PIN["pg19Compat"]["sha256"],PIN["oldArtifactExcluded"]["sha256"],a["priorTargetDllSha256"],a["priorSdkSha256"],
          PIN["priorFailedBuild"]["approvalFileRehash"]["sha256"],PIN["priorFailedBuild"]["sha256"],PIN["priorFailedBuild"]["readbackSha256"],
          "1688c1c0a1dff444c51bbda858ebd43c3ce70c940e820f42e8a146426631c918","e33bdd2d77e2fbafe84deed9dc5f782d793de14693b00524d904c4c3022def0c") and
         s[5]==PIN["sdk"]["sha256"] and -60<=int(time.time())-int(s[3])<=900,"DENIED_FRESH_INDIVIDUAL_APPROVAL")
    return {"issuedEpoch":int(s[3]),"approvalRecordSha256":s[4],"priorApprovalFileRehashProvided":g["PV_PRIOR_APPROVAL"]}

def read_anchor_receipt(base):
    a=PIN["anchorReceipt"];root=f'repos/{PIN["repo"]}/actions'
    md=gh_api(f'{root}/artifacts/{a["id"]}')
    prov=md["workflow_run"]
    need((md["id"],md["name"],md["size_in_bytes"],md["digest"],md["expired"],md["expires_at"])==
         (a["id"],a["name"],a["bytes"],"sha256:"+a["sha256"],False,a["expiresAt"]) and
         (prov["id"],prov["repository_id"],prov["head_repository_id"],prov["head_sha"],prov["head_branch"])==
         (a["run"],PIN["repoId"],PIN["repoId"],a["head"],a["ref"]),"ANCHOR_ARTIFACT_IDENTITY")
    run=gh_api(f'{root}/runs/{a["run"]}/attempts/1')
    need((run["id"],run["run_attempt"],run["head_sha"],run["head_branch"],run["status"],run["conclusion"],run["event"],run["path"],run["workflow_id"],run["name"],run["repository"]["id"],run["head_repository"]["id"])==
        (a["run"],1,a["head"],a["ref"],"completed","success","workflow_dispatch",".github/workflows/fleet-rehearsal.yml",a["workflowId"],a["runName"],PIN["repoId"],PIN["repoId"]),"ANCHOR_RUN_IDENTITY")
    alljobs=gh_api(f'{root}/runs/{a["run"]}/attempts/1/jobs?per_page=100')
    need(alljobs["total_count"]==len(alljobs["jobs"])==1,"ANCHOR_JOB_COUNT")
    j=alljobs["jobs"][0]
    need((j["id"],j["name"],j["run_id"],j["run_attempt"],j["head_sha"],j["head_branch"],j["status"],j["conclusion"])==
         (a["job"],"verify",a["run"],1,a["head"],a["ref"],"completed","success"),"ANCHOR_JOB_IDENTITY")
    need([{"number":s["number"],"name":s["name"],"status":s["status"],"conclusion":s["conclusion"]} for s in j["steps"]]==
         [dict(s,status="completed",conclusion="success") for s in a["steps"]],"ANCHOR_STEP_ROSTER")
    identity()
    dest=base/"anchor-receipt.zip";gh_api(f'{root}/artifacts/{a["id"]}/zip',dest)
    raw=dest.read_bytes();verify_bytes(raw,a,"ANCHOR_OUTER")
    b=closed_zip(raw,{"readback.json":{"bytes":a["readbackBytes"],"sha256":a["readbackSha256"]}})["readback.json"]
    d=json.loads(b);r=d["result"];s=d["stage"];c=r["canary"]
    need((d["scope"],d["repo"],d["commit"],d["ref"],str(d["run"]),d["attempt"])==
        ("RUM_PG16_16_FINAL_TEN_TARGET_CANARY_AND_UPSTREAM_REGRESS",PIN["repo"],a["head"],"refs/heads/"+a["ref"],str(a["run"]),1),"ANCHOR_IDENTITY")
    need(s["preflight"]["approvalRecordSha256"]==a["approvalRecordSha256"] and s["preflight"]["issuedEpoch"]==a["issuedEpoch"],"ANCHOR_APPROVAL_POINTER")
    need(r["status"]=="PASS_CANARY_AND_UPSTREAM_REGRESS_35_OF_35" and r["actualSuiteRan"] is True and r["suiteExit"]==0 and
         r["declaredCases"]==r["matchedCases"]==35 and r["launchCount"]==1 and
         r["runnerResult"]["status"]=="PASS_REVIEWED_SCOPE" and r["runnerResult"]["passed"]==35 and
         c["status"]=="PASS_DIFFERENTIAL_CANARY" and c["totalCases"]==c["passedCases"]==len(c["cases"])==51 and c["failedCases"]==0 and
         len({x["case"] for x in c["cases"]})==51 and all(x["passed"] is True for x in c["cases"]),
         "ANCHOR_ACTUAL_DIAGNOSTIC_PASS")
    need(s["artifactId"]==a["priorTargetArtifact"] and s["sdkSha256"]==a["priorSdkSha256"] and
         s["nativeDll"]=={"bytes":a["priorTargetDllBytes"],"sha256":a["priorTargetDllSha256"]} and
         s["candidateProfile"]["selectedDesign"]["patchSha256"]==PIN["proposal"]["sha256"] and
         r["formalBindingCount"]==d["formalBindingCount"]==0 and not d["productAcceptance"] and
         r["cleanupSafe"] and r["normalServerStopOrNotStarted"] and all(d[k] is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")),
         "ANCHOR_SUPPLY_AND_CLEANUP")
    witnesses=[x[k] for x in c["cases"] for k in ("loadedBefore","loadedAfter") if k in x]
    need(len(witnesses)==88 and all(w["loadedDllBytes"]==a["priorTargetDllBytes"] and w["loadedDllSha256"]==a["priorTargetDllSha256"] and w["ownedPostgresExe"] is True for w in witnesses),"ANCHOR_DLL_WITNESSES")
    dest.unlink()
    return {"artifactId":a["id"],"outerSha256":a["sha256"],"readbackSha256":a["readbackSha256"],"run":a["run"],"job":a["job"],"head":a["head"],"approvalPointer":a["approvalRecordSha256"],"originalApprovalRehashAttestedByMuseInput":True,"originalApprovalFileIndependentlyReadOnRunner":False,"outerRemoved":True,"role":"PG16_ANCHOR_CANARY_ONLY_NOT_PG19_ABI_OR_DLL"}

def exact_get(dest,url,expected,max_time):
    identity()
    p=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
       "--max-time",str(max_time),"--max-filesize",str(expected["bytes"]),"--write-out","%{http_code}|%{url_effective}",
       "-o",str(dest),url],check=True,timeout=max_time+10,capture_output=True,text=True)
    need(p.stdout=="200|"+url and dest.stat().st_size==expected["bytes"] and file_sha(dest)==expected["sha256"],"EXACT_ORIGIN_BYTES")

def valid_source_path(n):
    return bool(n and all(re.fullmatch(r"[A-Za-z0-9_.+\-]+",x) and x not in (".","..") and not x.endswith(("."," ")) and
      x.split(".")[0].upper() not in ({"CON","NUL","AUX","PRN"}|{f"{a}{i}" for a in ("COM","LPT") for i in "123456789"}) for x in n.split("/")))

def prepare_source(base):
    s=PIN["source"];prop=PIN["proposal"]
    need(s["url"]=="https://codeload.github.com/postgrespro/rum/tar.gz/d66640112d88572d21dc93ff873cafe3b11c9521","SOURCE_ORIGIN")
    dest=base/"source.tar.gz";exact_get(dest,s["url"],s,60)
    patch=(BASE.parent/prop["patchPath"]).read_bytes();verify_bytes(patch,prop,"TARGET_PATCH")
    with tarfile.open(dest,"r:gz") as t:
        es=t.getmembers();need(len(es)==s["memberCount"],"SOURCE_TAR_ENTRIES")
        files={};seen=set();dirs=0
        for e in es:
            n=e.name.rstrip("/")
            need((n==s["root"] or n.startswith(s["root"]+"/")) and valid_source_path(n) and n.casefold() not in seen,"SOURCE_TAR_PATH")
            seen.add(n.casefold())
            if e.isdir():dirs+=1;continue
            rel=n[len(s["root"])+1:]
            need(e.isfile() and rel in s["files"] and e.size==s["files"][rel]["bytes"],"SOURCE_MEMBER_TYPE_OR_SIZE")
            b=t.extractfile(e).read();verify_bytes(b,s["files"][rel],"SOURCE_MEMBER");files[rel]=b
        need(dirs==s["dirCount"] and set(files)==set(s["files"]) and sum(len(x) for x in files.values())<=(64<<20),"SOURCE_FILE_ROSTER")
    fixed,count,changed=apply_patch(files,patch.decode("utf-8"))
    need(count==prop["hunks"]==21 and set(changed)==set(prop["postimages"]) and set(fixed)==set(files),"SOURCE_PATCH_HUNKS")
    for n in files:
        if n in prop["postimages"]:
            spec=prop["postimages"][n]
            need((len(files[n]),sha(files[n]),len(fixed[n]),sha(fixed[n]))==(spec["oldBytes"],spec["oldSha256"],spec["newBytes"],spec["newSha256"]),"SOURCE_PATCH_POSTIMAGE")
        else:need(fixed[n]==files[n],"SOURCE_UNEXPECTED_CHANGE")
    extra=PIN["pg19Compat"]
    raw_extra=(BASE.parent/extra["patchPath"]).read_bytes();verify_bytes(raw_extra,extra,"PG19_COMPAT_PATCH")
    need(hashlib.sha1(b"blob "+str(len(raw_extra)).encode()+b"\0"+raw_extra).hexdigest()==extra["gitBlob"],"PG19_COMPAT_BLOB")
    base_fixed=fixed
    fixed,extra_count,extra_changed=apply_pg19_exact_context(base_fixed,raw_extra.decode("utf-8"))
    need(extra_count==extra["hunks"]==35 and set(extra_changed)==set(extra["changed"]) and set(fixed)==set(files),"PG19_COMPAT_HUNKS")
    need({n for n in files if fixed[n]!=files[n]}==set(extra["stackPostimages"]) and len(extra["stackPostimages"])==10,"PG19_STACK_ROSTER")
    for n,spec in extra["stackPostimages"].items():
        need((len(files[n]),sha(files[n]),len(base_fixed[n]),sha(base_fixed[n]),len(fixed[n]),sha(fixed[n]))==
            (spec["oldBytes"],spec["oldSha256"],spec["baseBytes"],spec["baseSha256"],spec["newBytes"],spec["newSha256"]),"PG19_STACK_POSTIMAGE")
    need(sum(n.startswith("expected/") for n in files)==53 and all(fixed[n]==files[n] for n in files if n.startswith("expected/")),"SOURCE_EXPECTED_UNCHANGED")
    funcs=set()
    for n in s["tus"]:
        funcs.update(re.findall(rb"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",fixed[n]))
    basic=(b"extract_value",b"extract_query",b"compare_prefix");dist=(b"config",b"distance",b"left_distance",b"right_distance",b"outer_distance",b"key_distance")
    for kind,suffixes in ((b"RUM_SUPPORT",basic),(b"RUM_SUPPORT_DIST",basic+dist)):
        for m in re.findall(rb"(?m)^\s*"+kind+rb"\s*\(\s*([A-Za-z0-9_]+)\s*,",fixed["src/btree_rum.c"]):
            if m!=b"type":funcs.update(b"rum_"+m+b"_"+x for x in suffixes)
    symbols=sorted(x.decode() for x in ({b"Pg_magic_func",b"_PG_init"}|funcs|{b"pg_finfo_"+f for f in funcs}))
    need(len(funcs)==152 and symbols==s["exports"] and len(symbols)==306,"SOURCE_EXPORT_ROSTER")
    for n,b in fixed.items():write_new(base/"source"/n,b)
    dest.unlink()
    return {"url":s["url"],"archiveBytes":s["bytes"],"archiveSha256":s["sha256"],"filesVerified":len(files),
       "hunks":count+extra_count,"baseHunks":count,"pg19Hunks":extra_count,"basePostimages":prop["postimages"],"pg19CompatSha256":extra["sha256"],"postimages":extra["stackPostimages"],"expectedUnchanged":53,"translationUnits":s["tus"],"exports":symbols,"archiveRemoved":True}

def prepare_sdk(base):
    s=PIN["sdk"]
    need(s["url"]=="https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip","SDK_ORIGIN")
    dest=base/s["filename"];exact_get(dest,s["url"],s,220)
    required=set(PIN["abi"]["requiredMembers"]);facts={};headers={};seen=set()
    with zipfile.ZipFile(dest) as z:
        es=z.infolist();need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        for entry in es:
            n=archive_safe(entry);need(n.casefold() not in seen,"SDK_COLLISION");seen.add(n.casefold())
            if entry.is_dir() or not n.startswith("pgsql/"):continue
            rel=n[len("pgsql/"):]
            if rel.startswith("include/") or rel in ("bin/postgres.exe","lib/postgres.lib"):
                b=z.read(entry);write_new(base/n,b);fact={"bytes":len(b),"sha256":sha(b)}
                need(file_sha(base/n)==fact["sha256"],"SDK_MEMBER_POST_EXTRACT")
                if rel.startswith("include/"):headers[rel]=fact
                if rel in required:facts[rel]=fact
        need(set(facts)==required,"SDK_REQUIRED_MEMBER_ROSTER")
        roster=sha(json.dumps(headers,sort_keys=True,separators=(",",":")).encode())
        need(len(headers)>0,"SDK_HEADER_ROSTER_EMPTY")
        verify_bytes((base/"pgsql/bin/postgres.exe").read_bytes(),s["postgresExe"],"PG19_POSTGRES_EXE")
        amd64((base/"pgsql/bin/postgres.exe").read_bytes())
        header=(base/"pgsql/include/server/pg_config.h").read_bytes()
        need(re.search(rb"(?m)^\s*#\s*define\s+PG_VERSION_NUM\s+190000\b",header) is not None,"PG19_VERSION_HEADER")
        need((base/"pgsql/lib/postgres.lib").read_bytes().startswith(b"!<arch>\n"),"SDK_IMPORT_LIB")
    dest.unlink()
    return {"filename":s["filename"],"bytes":s["bytes"],"sha256":s["sha256"],"entryCount":len(es),
       "requiredMembers":facts,"headerRosterCount":len(headers),"headerRosterSha256":roster,"headerFacts":headers,"archiveRemoved":True,"pinOrigin":"DERIVED_AFTER_EXACT_WHOLE_PG19_SDK_SHA_AND_REHASHED","pgVersionNumFromHeader":190000}

def intake(base,receipt):
    r={"scope":PIN["scope"],"status":"HOLD_NOT_RUN","phase":"IDENTITY","formalBindingCount":0,"productAcceptance":False,
       "actualRuntimeRan":False,"actualSuiteRan":False,"patchedCanaryRan":False,"sourceProposalCompiled":False,"newBuildClosure":"HOLD_NOT_RUN","cleanupSafe":False,
       "vendorCoreBinding":None}
    phase="IDENTITY"
    try:
        r.update({"runId":int(os.environ["GITHUB_RUN_ID"]),"runAttempt":1,"head":os.environ["GITHUB_SHA"],"ref":PIN["ref"],"preflight":identity()})
        need(subprocess.check_output(["git","-C",str(BASE.parent),"rev-parse","HEAD"],timeout=15,text=True).strip()==r["head"],"CHECKOUT_HEAD")
        phase="PG16_ANCHOR_RECEIPT";r["priorAnchorReceipt"]=read_anchor_receipt(base)
        phase="SOURCE_EXACT_PREPARE";r["source"]=prepare_source(base)
        phase="SDK_EXACT_PREPARE";r["sdk"]=prepare_sdk(base)
        r["intakeStatus"]="PASS_TARGET_SOURCE_EXACT_PG19_SDK_INTAKE";r["phase"]="BUILD_NEXT";rc=0
    except Exception as e:
        r["phase"]=phase;r["failureType"]=type(e).__name__
        m=str(e);r["failureCode"]=m if isinstance(e,ValueError) and re.fullmatch(r"[A-Z][A-Z0-9_]{2,100}",m) else "UNCLASSIFIED_STAGE_ERROR";rc=1
    receipt.write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    return rc

def pe_tables(b,dll):
    amd64(b,dll)
    pe=struct.unpack_from("<I",b,60)[0];opt=pe+24;sz=struct.unpack_from("<H",b,pe+20)[0];nsec=struct.unpack_from("<H",b,pe+6)[0]
    sections=[]
    for i in range(nsec):
        o=opt+sz+i*40;vs,va,rs,rp=struct.unpack_from("<IIII",b,o+8);sections.append((va,rs,rp))
    def off(rva,n=1):
        hits=[rp+(rva-va) for va,rs,rp in sections if va<=rva and rva+n<=va+rs]
        need(len(hits)==1 and 0<=hits[0]<=len(b)-n,"PE_RVA");return hits[0]
    def cstr(rva):
        o=off(rva);e=b.find(b"\0",o);need(o<e<=o+1024,"PE_STRING")
        x=b[o:e].decode("ascii");need(all(32<c<127 for c in map(ord,x)),"PE_ASCII");return x
    erva,esize=struct.unpack_from("<II",b,opt+112);need(erva and esize>=40,"PE_EXPORT_DIR")
    h=off(erva,40);nf,nn,funcs,names,ords=struct.unpack_from("<IIIII",b,h+20)
    need(0<nn<=nf<=40000,"PE_EXPORT_COUNTS")
    exports=[];ordset=set()
    for i in range(nn):
        n=cstr(struct.unpack_from("<I",b,off(names+4*i,4))[0]);o=struct.unpack_from("<H",b,off(ords+2*i,2))[0]
        need(o<nf,"PE_EXPORT_ORDINAL")
        addr=struct.unpack_from("<I",b,off(funcs+4*o,4))[0]
        need(addr and (not dll or not (erva<=addr<erva+esize)),"PE_FORWARD_OR_MISSING_EXPORT")
        exports.append(n);ordset.add(o)
    need(len(set(exports))==len(exports) and (not dll or len(ordset)==nn==nf),"PE_EXPORT_NAMES")
    irva,isize=struct.unpack_from("<II",b,opt+120);imports={}
    if irva:
        for i in range(4096):
            p=off(irva+20*i,20);lookup,stamp,chain,name,iat=struct.unpack_from("<IIIII",b,p)
            if not any((lookup,stamp,chain,name,iat)):break
            module=cstr(name).lower();need(re.fullmatch(r"[a-z0-9_.-]+\.(dll|exe)",module) and module not in imports,"PE_IMPORT_MODULE")
            values=[]
            for k in range(65536):
                v=struct.unpack_from("<Q",b,off((lookup or iat)+8*k,8))[0]
                if not v:break
                values.append("#"+str(v&0xffff) if v>>63 else cstr(int(v)+2))
            else:raise ValueError("PE_IMPORT_UNTERMINATED")
            need(values and len(set(values))==len(values),"PE_IMPORT_NAMES");imports[module]=sorted(values)
        else:raise ValueError("PE_IMPORT_UNTERMINATED")
    return {"exports":sorted(exports),"imports":imports,"machine":"AMD64"}

def package(base,receipt):
    r=json.loads(receipt.read_bytes());phase="PACKAGE_INPUT"
    try:
        need(r["status"]=="HOLD_NOT_RUN" and r["sourceProposalCompiled"] is True and r["compile"]["passed"]==15 and r["link"]["exit"]==0 and
             PIN["compilerMode"]["standard"]=="/std:c17" and r["compile"]["flags"].count("/std:c17")==1,"BUILD_OUTPUT_GATE")
        src=base/"source";dll=(base/"build/rum.dll").read_bytes();actual=pe_tables(dll,True)
        pg=pe_tables((base/"pgsql/bin/postgres.exe").read_bytes(),False)
        need(actual["exports"]==PIN["source"]["exports"] and len(actual["exports"])==306,"ACTUAL_EXPORT_NAMES")
        sym=actual["imports"].get("postgres.exe",[]);need(sym and set(sym)<=set(pg["exports"]),"POSTGRES_IMPORT_UNRESOLVED")
        allowed={"postgres.exe","kernel32.dll","ntdll.dll","vcruntime140.dll","vcruntime140_1.dll","ucrtbase.dll","msvcrt.dll","msvcp140.dll","ws2_32.dll","advapi32.dll","bcrypt.dll","user32.dll"}
        need(all(m in allowed or re.fullmatch(r"api-ms-win-crt-[a-z0-9-]+\.dll",m) for m in actual["imports"]),"UNEXPECTED_DLL_DEPENDENCY")
        for n,spec in PIN["source"]["files"].items():
            f=src/n;target=PIN["pg19Compat"]["stackPostimages"].get(n)
            expect={"bytes":target["newBytes"],"sha256":target["newSha256"]} if target else spec
            need(f.stat().st_size==expect["bytes"] and file_sha(f)==expect["sha256"],"SOURCE_POSTBUILD_DRIFT")
        observed=r["sdk"]
        need(observed["sha256"]==PIN["sdk"]["sha256"] and observed["pgVersionNumFromHeader"]==190000
             and set(observed["requiredMembers"])==set(PIN["abi"]["requiredMembers"]),"PG19_SDK_FACT_SCOPE")
        sdkfacts={**observed["headerFacts"],**observed["requiredMembers"]}
        for n,spec in sdkfacts.items():
            f=base/"pgsql"/n;need(f.stat().st_size==spec["bytes"] and file_sha(f)==spec["sha256"],"SDK_POSTBUILD_DRIFT")
        phase="PACKAGE_CREATE"
        files={"lib/rum.dll":dll,"LICENSE":(src/"LICENSE").read_bytes(),"UPSTREAM-README.md":(src/"README.md").read_bytes(),
               "PGEXTWIN-README.md":b"Unsigned diagnostic-only RUM build from #550 for PG19.0. Do not deploy as a product. Isolated canary pending.\n",
               "share/extension/rum.control":(src/"rum.control").read_bytes(),"share/extension/rum--1.3.sql":(src/"rum_init.sql").read_bytes()}
        for n in ("rum--1.0--1.1.sql","rum--1.1--1.2.sql","rum--1.2--1.3.sql"):files["share/extension/"+n]=(src/n).read_bytes()
        verify_bytes(files["LICENSE"],PIN["notice"],"LICENSE")
        meta={"schemaVersion":1,"purpose":"DIAGNOSTIC_BUILD_SUPPLY_ONLY","name":"rum","version":"1.3.15","sqlVersion":"1.3",
              "upstream":PIN["upstream"],"postgresql":{"major":19,"testedVersion":"19.0","installation":{"provider":"EDB_EXACT_BINARY_SDK","archiveSha256":PIN["sdk"]["sha256"]}},
              "source":{"packagingRepository":PIN["repo"],"packagingCommit":r["head"],"targetPatchSha256":PIN["proposal"]["sha256"],"pg19CompatPatchSha256":PIN["pg19Compat"]["sha256"],"postimages":PIN["pg19Compat"]["stackPostimages"]},
              "workflowRun":{"id":r["runId"],"attempt":1,"ref":"refs/heads/"+PIN["ref"]},
              "diagnostic":{"newBuildClosure":"BUILT_STATIC_ONLY_RUNTIME_HOLD","vendorCoreBinding":None,"actualSuiteRan":False,"formalBindingCount":0,"productAcceptance":False}}
        files["PACKAGE-INFO.json"]=(json.dumps(meta,indent=2)+"\n").encode()
        files["PACKAGE-INFO.txt"]=("RUM 1.3.15 / PostgreSQL 19.0 / #550 "+PIN["proposal"]["sha256"]+"\nDiagnostic build only; Windows runtime/canary and formal acceptance HOLD.\n").encode()
        need(len(files)==11,"PACKAGE_ROSTER")
        out=base/"package";out.mkdir();zipname,spdxname,sumname=PIN["canonicalOutput"]
        zp=out/zipname
        with zipfile.ZipFile(zp,"w",compression=zipfile.ZIP_DEFLATED) as z:
            for n,b in sorted(files.items()):
                info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,b)
        spec={n:{"bytes":len(b),"sha256":sha(b)} for n,b in files.items()}
        need(closed_zip(zp.read_bytes(),spec)==files,"PACKAGE_READBACK")
        # A truthful diagnostic SPDX manifest of actual package files, not a
        # claimed external Syft scan or full dependency/license certification.
        zsha=file_sha(zp);pkgid="SPDXRef-RUM"
        sp={"spdxVersion":"SPDX-2.3","dataLicense":"CC0-1.0","SPDXID":"SPDXRef-DOCUMENT","name":zipname+" diagnostic file manifest",
            "documentNamespace":"https://github.com/"+PIN["repo"]+"/diagnostic-spdx/"+zsha,
            "creationInfo":{"created":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"creators":["Tool: pgextwin-diagnostic-manifest-1"]},
            "documentDescribes":[pkgid],"packages":[{"name":zipname,"SPDXID":pkgid,"versionInfo":"1.3.15","downloadLocation":"NOASSERTION",
             "filesAnalyzed":True,"packageVerificationCode":{"packageVerificationCodeValue":hashlib.sha1("".join(sorted(hashlib.sha1(b).hexdigest() for b in files.values())).encode()).hexdigest()},
             "checksums":[{"algorithm":"SHA256","checksumValue":zsha}],"licenseDeclared":"PostgreSQL","licenseConcluded":"NOASSERTION",
             "licenseInfoFromFiles":["NOASSERTION"],"copyrightText":"NOASSERTION","externalRefs":[],"comment":"Diagnostic file manifest only. No external scanner or dependency/license closure claimed."}],
            "files":[],"relationships":[]}
        for i,(n,b) in enumerate(sorted(files.items()),1):
            fid=f"SPDXRef-File-{i}";sp["files"].append({"fileName":"./"+n,"SPDXID":fid,"checksums":[{"algorithm":"SHA1","checksumValue":hashlib.sha1(b).hexdigest()},{"algorithm":"SHA256","checksumValue":sha(b)}],
            "licenseConcluded":"NOASSERTION","licenseInfoInFiles":["NOASSERTION"],"copyrightText":"NOASSERTION"})
            sp["relationships"].append({"spdxElementId":pkgid,"relationshipType":"CONTAINS","relatedSpdxElement":fid})
        (out/spdxname).write_text(json.dumps(sp,indent=2)+"\n",encoding="utf-8")
        (out/sumname).write_text(zsha+"  "+zipname+"\n"+file_sha(out/spdxname)+"  "+spdxname+"\n",encoding="ascii")
        facts={n:{"bytes":(out/n).stat().st_size,"sha256":file_sha(out/n)} for n in PIN["canonicalOutput"]}
        r["package"]={"files":facts,"innerMembers":spec,"nativeDll":spec["lib/rum.dll"],"exports":actual["exports"],"imports":actual["imports"],
                      "postgresImportCount":len(sym),"postgresExportCount":len(pg["exports"]),"postgresMissingSymbols":[],"spdxManifestType":"DIAGNOSTIC_ACTUAL_FILE_HASH_MANIFEST","expectedUnchanged":53,
                      "sourcePostbuildFilesVerified":len(PIN["source"]["files"]),"sdkPostbuildMembersVerified":len(observed["requiredMembers"]),"sdkPostbuildHeadersVerified":len(observed["headerFacts"]),"actualPg19CompileLinkAbiOnly":True}
        r["packageStatus"]="PASS_DIAGNOSTIC_PACKAGE_STATIC";r["phase"]="PACKAGE_COMPLETE";rc=0
    except Exception as e:
        r["phase"]=phase;r["failureType"]=type(e).__name__
        m=str(e);r["failureCode"]=m if isinstance(e,ValueError) and re.fullmatch(r"[A-Z][A-Z0-9_]{2,100}",m) else "UNCLASSIFIED_STAGE_ERROR";rc=1
    receipt.write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    return rc

if __name__=="__main__":
    if len(sys.argv)!=4 or sys.argv[1] not in ("intake","package"):sys.exit(1)
    sys.exit((intake if sys.argv[1]=="intake" else package)(Path(sys.argv[2]).resolve(strict=True),Path(sys.argv[3])))
