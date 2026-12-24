"""Validate retained packaging and stage only a separately authorized diagnostic input."""
import hashlib, io, json, os, re, shutil, stat, struct, subprocess, sys, time, zipfile
from pathlib import Path
BASE = Path(__file__).resolve().parent
PIN = json.loads((BASE/"pin.json").read_bytes())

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

def pe_imports(b):
    e=struct.unpack_from("<I",b,60)[0]
    n=struct.unpack_from("<H",b,e+6)[0]; opt=struct.unpack_from("<H",b,e+20)[0]; sections=e+24+opt
    entries=[struct.unpack_from("<IIII",b,sections+40*j+8) for j in range(n)]
    def off(r):
        matches=[p+r-v for vs,v,rs,p in entries if v<=r<v+max(vs,rs)]
        need(len(matches)==1 and 0<=matches[0]<len(b),"PE_IMPORT_OFFSET");return matches[0]
    imp=struct.unpack_from("<I",b,e+24+112+8)[0]; k=off(imp); names=[]
    for _ in range(100):
        desc=struct.unpack_from("<IIIII",b,k)
        if not any(desc):return names
        m=off(desc[3]);names.append(b[m:b.index(0,m)].decode("ascii"));k+=20
    raise ValueError("PE_IMPORT_BOUND")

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

def verify_original(b):
    a=PIN["artifact"]
    verify_bytes(b,a,"ARTIFACT_OUTER")
    files=closed_zip(b,PIN["outerMembers"]); z=PIN["innerName"]; s=PIN["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in (s,z)},"ORIGINAL_SUMS")
    inside=closed_zip(files[z],PIN["innerMembers"])
    amd64(inside["lib/pg_repack.dll"],dll=True)
    amd64(inside["bin/pg_repack.exe"],dll=False)
    for name,expected in PIN["nativeImports"].items():need(pe_imports(inside[name])==expected,"ORIGINAL_PE_IMPORTS")
    need([n for n in inside if n.lower().endswith((".dll",".exe"))]==["bin/pg_repack.exe","lib/pg_repack.dll"],"NATIVE_MEMBER_ROSTER")
    info=json.loads(inside["PACKAGE-INFO.json"])
    need(info["upstream"]==PIN["upstream"] and info["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         info["postgresql"]["major"]==PIN["pgMajor"] and info["postgresql"]["installation"]["packageVersion"]==PIN["oldRuntime"]["oldChocolateyPackageVersion"] and
         info["source"]["packagingRepository"]==PIN["repo"] and info["source"]["packagingCommit"]==a["head"] and
         info["workflowRun"]["id"]==a["run"] and info["workflowRun"]["attempt"]==a["attempt"] and info["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s]); packages=sb["packages"]
    def checks(p,expected):
        return any(ch["algorithm"]=="SHA256" and ch["checksumValue"]==expected for ch in p["checksums"])
    roots=[p for p in packages if p["name"]==z.removesuffix(".zip")]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(roots)==1 and checks(roots[0],sha(files[z])),"SPDX_SUBJECT")
    for name in ("lib/pg_repack.dll","bin/pg_repack.exe"):
        rows=[f for f in sb["files"] if f["fileName"]==name]
        need(len(rows)==1 and checks(rows[0],sha(inside[name])),"SPDX_NATIVE_SUBJECT")
    need(all(p["licenseDeclared"]==p["licenseConcluded"]=="NOASSERTION" for p in packages),"ORIGINAL_SPDX_UNCHANGED")
    verify_bytes(inside["COPYRIGHT"],PIN["notice"],"NOTICE_BODY")
    for name,item in PIN["sourceFiles"].items():
        content=(BASE/name).read_bytes()
        verify_bytes(content,item,"PUBLIC_FIXED_SOURCE_FILE")
        need(hashlib.sha1(b"blob "+str(len(content)).encode()+b"\0"+content).hexdigest()==item["gitBlob"],"PUBLIC_FIXED_SOURCE_BLOB")
    need(inside["COPYRIGHT"]==(BASE/"COPYRIGHT.txt").read_bytes(),"FIXED_NOTICE")
    ctl=inside["share/extension/pg_repack.control"]
    need(re.search(rb"(?m)^default_version\s*=\s*'1\.5\.3'\s*$",ctl) is not None,"CONTROL_VERSION")
    manifest=json.loads((BASE/"extension.json").read_bytes())
    need(manifest["upstream"]==PIN["upstream"] and manifest["packaging"]["sqlVersion"]==PIN["extensionSqlVersion"]=="1.5.3" and
         set(PIN["install"])=={"lib/pg_repack.dll","bin/pg_repack.exe","share/extension/pg_repack.control","share/extension/pg_repack--1.5.3.sql"},"ORIGINAL_INSTALL_ROSTER")
    verify_bytes(inside["POSTGRESQL-COPYRIGHT"],PIN["additionalNotices"]["POSTGRESQL-COPYRIGHT"],"ADDITIONAL_POSTGRESQL_NOTICE")
    need(inside["POSTGRESQL-COPYRIGHT"]==(BASE/"COPYRIGHT.postgresql").read_bytes() and
         json.loads((BASE/"postgresql-sources.json").read_bytes())[PIN["pgVersion"]]["copyrightSha256"]==sha(inside["POSTGRESQL-COPYRIGHT"]),"FIXED_POSTGRESQL_SOURCE_NOTICE")
    historic=(BASE/"historical-smoke-test.ps1").read_bytes()
    captured=re.search(rb"(?m)^\s*@'\r?\n(.*?)\r?\n'@ \| Set-Content -LiteralPath \$setupSql",historic,re.S)
    need(captured is not None,"ORIGINAL_FIXED_SQL")
    original=captured.group(1).replace(b"\r\n",b"\n")+b"\n"
    fixed=(BASE/"setup.sql").read_bytes();verify_bytes(fixed,PIN["smoke"],"SETUP_SQL")
    need(original==fixed and b"--table public.pgextwin_repack_probe --no-order" in historic and PIN["smoke"]["cleanupQuery"].encode() in historic,"ORIGINAL_FIXED_SQL_AND_CLI")
    return inside

def identity():
    g=os.environ
    need(g.get("PT_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and
         g.get("PT_REPO_ID")==str(PIN["repoId"]) and g.get("PT_REPO_PRIVATE")=="false" and
         g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and
         g.get("RUNNER_OS")=="Windows" and g.get("RUNNER_ARCH")=="X64" and
         g.get("PT_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PT_ALLOW_EDB")=="true" and g.get("PT_ALLOW_PRIOR")=="true","DENIED_TWO_READS_REQUIRE_APPROVAL")
    s=g.get("PT_PREFLIGHT","").split(":")
    need(len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and
         s[5]==PIN["sdk"]["sha256"] and -60<=int(time.time())-int(s[3])<=900,"DENIED_APPROVAL_AND_FRESHNESS")
    return {"issuedEpoch":int(s[3]),"approvalRecordSha256":s[4]}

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

def main(base):
    receipt=identity();a=PIN["artifact"];s=PIN["sdk"]
    # The two exact GET origins below are never reached without individual approvals.
    route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
    md=gh_api(route); prov=md["workflow_run"]
    need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False) and
         (prov["id"],prov["repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],a["head"],a["ref"]),
         "PRIOR_ARTIFACT_METADATA")
    prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
    need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["head_branch"],prior["status"],prior["conclusion"])==
         (a["run"],1,a["head"],a["ref"],"completed",a["runConclusion"]),"PRIOR_RUN_IDENTITY")
    jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1/jobs')
    matches=[j for j in jobs["jobs"] if j["id"]==a["job"]]
    need(len(matches)==1,"PRIOR_TARGET_JOB")
    job=matches[0]
    need((job["id"],job["name"],job["run_id"],job["run_attempt"],job["head_sha"],job["head_branch"],job["status"],job["conclusion"])==
         (a["job"],a["jobName"],a["run"],1,a["head"],a["ref"],"completed","success") and
         [[x["number"],x["name"],x["status"],x["conclusion"]] for x in job["steps"]]==a["jobSteps"] and
         len(job["steps"])==13 and all(x["status"]=="completed" and x["conclusion"]==("skipped" if x["number"]==5 and x["name"]=="Fetch non-GitHub upstream by pinned identity" else "success") for x in job["steps"]),"PRIOR_TARGET_JOB")
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()

    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need((len(es)==s["entryCount"] if "entryCount" in s else 0<len(es)<=50000) and
             sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        observed_count=len(es)
        seen=set(); derived={}; sdk_omitted={}
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.casefold() in s["optionalSameExtensionExactOmissions"]:
                with z.open(e) as member: digest=hashlib.file_digest(member,"sha256").hexdigest()
                sdk_omitted[n]={"bytes":e.file_size,"sha256":digest};continue
            if not e.is_dir() and n.casefold() in s["clientDependencyMembers"]:
                need(n.casefold() not in derived,"SDK_CLIENT_DEPENDENCY_DUPLICATE")
                payload=z.read(e);amd64(payload,True)
                derived[n.casefold()]={"bytes":len(payload),"sha256":sha(payload)}
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
    need(set(derived)==set(s["clientDependencyMembers"]),"SDK_EXACT_CLIENT_DEPENDENCY_ROSTER")
    need(all(not (base/n).exists() for n in sdk_omitted),"SDK_EXACT_TARGET_OVERLAP_NOT_MATERIALIZED")
    dest.unlink()
    client_dependencies={n:{**tool_fact(base/n,v,True),"pinOrigin":"VERIFIED_WHOLE_SDK_EXACT_MEMBER_DERIVED"} for n,v in derived.items()}
    tools={n:{**tool_fact(base/"pgsql"/n,v,n.endswith(".dll")),"pinOrigin":"PG15_FIXED_PREVIOUS_VALIDATED_READBACK"} for n,v in s["tools"].items()}
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"sdkEntryCount":observed_count,"sdkClientDependencies":client_dependencies,"sdkTargetOverlapOmitted":sdk_omitted,"tools":tools,"notice":PIN["innerMembers"]["COPYRIGHT"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"sqlOnly":False,"spdxDeclared":"NOASSERTION","spdxConcluded":"NOASSERTION","noticeReadbackMatched":True,"additionalNotices":PIN["additionalNotices"],"fixture":PIN["smoke"],"sourceFilesVerified":len(PIN["sourceFiles"]),"priorTargetJobId":a["job"],"priorRunConclusion":prior["conclusion"],"priorJobSteps":len(job["steps"]),"newBuildClosure":"HOLD_NOT_RUN"
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        print("ORIGINAL_NATIVE_SQL_AND_NOTICE_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
