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
    amd64(inside["lib/h3.dll"],dll=True)
    need([n for n in inside if n.lower().endswith((".dll",".exe"))]==["lib/h3.dll"],"NATIVE_MEMBER_ROSTER")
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
    dllrows=[f for f in sb["files"] if f["fileName"]=="lib/h3.dll"]
    need(len(dllrows)==1 and checks(dllrows[0],sha(inside["lib/h3.dll"])),"SPDX_DLL_SUBJECT")
    need(all(p["licenseDeclared"]==p["licenseConcluded"]=="NOASSERTION" for p in packages),"ORIGINAL_SPDX_UNCHANGED")
    verify_bytes(inside["LICENSE"],PIN["notice"],"NOTICE_BODY")
    for name,item in PIN["sourceFiles"].items():
        content=(BASE/name).read_bytes()
        verify_bytes(content,item,"PUBLIC_FIXED_SOURCE_FILE")
        need(hashlib.sha1(b"blob "+str(len(content)).encode()+b"\0"+content).hexdigest()==item["gitBlob"],"PUBLIC_FIXED_SOURCE_BLOB")
    need(inside["LICENSE"]==(BASE/"LICENSE.txt").read_bytes(),"FIXED_NOTICE")
    verify_bytes((BASE/"functional.sql").read_bytes(),PIN["smoke"],"ORIGINAL_H3_SMOKE")
    ctl=inside["share/extension/h3.control"]
    need(re.search(rb"(?m)^default_version\s*=\s*'unreleased'\s*$",ctl) is not None and re.search(rb"(?m)^requires\s*=\s*''\s*$",ctl) is not None,"CONTROL_VERSION_AND_NO_DEPENDENCIES")
    manifest=json.loads((BASE/"extension.json").read_bytes())
    sql={n for n in PIN["install"] if n.startswith("share/extension/h3--") and n.endswith(".sql")}
    updates=sql-{"share/extension/h3--unreleased.sql"}
    need(len(updates)==manifest["packaging"]["files"][3]["expectedCount"]==39 and
         {"share/extension/"+x for x in manifest["packaging"]["files"][3]["requiredMatches"]}<=updates and
         "share/extension/h3--unreleased.sql" in sql and
         manifest["upstream"]==PIN["upstream"] and manifest["packaging"]["sqlVersion"]==PIN["extensionSqlVersion"]=="unreleased" and
         set(PIN["install"])==sql|{"lib/h3.dll","share/extension/h3.control"} and not any("h3_postgis" in n for n in inside),"ORIGINAL_CORE_ONLY_ROSTER")
    for n,ni in PIN["additionalNotices"].items():
        verify_bytes(inside[n],ni,"ADDITIONAL_NOTICE")
        need(inside[n]==(BASE/n.split("/")[-1]).read_bytes(),"FIXED_SOURCE_NOTICE")
    need(inside["PGEXTWIN-README.md"]==(BASE/"PGEXTWIN-README.md").read_bytes(),"FIXED_PACKAGE_NOTICE")
    historic=(BASE/"historical-smoke-test.ps1").read_bytes()
    captured=re.search(rb"(?m)^\s*\$sqlBody = @'\r?\n(.*?)\r?\n'@",historic,re.S)
    need(captured is not None,"ORIGINAL_FIXED_SQL")
    original=captured.group(1).replace(b"\r\n",b"\n").replace(b"@@EXPECTED_SQL_VERSION@@",b"unreleased")+b"\n"
    setup=(BASE/"setup.sql").read_bytes();cleanup=(BASE/"cleanup.sql").read_bytes()
    verify_bytes(setup,PIN["smoke"]["setup"],"SETUP_SQL");verify_bytes(cleanup,PIN["smoke"]["cleanup"],"CLEANUP_SQL")
    need(original==(BASE/"functional.sql").read_bytes()==setup+cleanup and original.count(b"DO $$")==1 and cleanup==b"DROP EXTENSION h3;\n","ORIGINAL_FIXED_SQL")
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
         len(job["steps"])==12 and all(x["status"]=="completed" and x["conclusion"]=="success" for x in job["steps"]),"PRIOR_TARGET_JOB")
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()

    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need((len(es)==s["entryCount"] if "entryCount" in s else 0<len(es)<=50000) and
             sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        observed_count=len(es)
        seen=set()
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
    dest.unlink()
    tools={n:{**tool_fact(base/"pgsql"/n,v,n.endswith(".dll")),"pinOrigin":"PG17_VARIABLES_V6_FIXED_READBACK"} for n,v in s["tools"].items()}
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"sdkEntryCount":observed_count,"tools":tools,"notice":PIN["innerMembers"]["LICENSE"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"sqlOnly":False,"spdxDeclared":"NOASSERTION","spdxConcluded":"NOASSERTION","noticeReadbackMatched":True,"additionalNotices":PIN["additionalNotices"],"fixture":PIN["smoke"],"sourceFilesVerified":len(PIN["sourceFiles"]),"priorTargetJobId":a["job"],"priorRunConclusion":prior["conclusion"],"priorJobSteps":len(job["steps"]),"newBuildClosure":"HOLD_NOT_RUN"
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        print("ORIGINAL_NATIVE_SQL_AND_NOTICE_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
