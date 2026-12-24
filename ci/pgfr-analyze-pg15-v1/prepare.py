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
    a=PIN["artifact"];verify_bytes(b,a,"ARTIFACT_OUTER")
    f=closed_zip(b,PIN["outerMembers"]);z=PIN["innerName"];s=PIN["spdxName"]
    need(set(f["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(f[n])+"  "+n for n in (z,s)},"ORIGINAL_SUMS")
    inside=closed_zip(f[z],PIN["innerMembers"])
    need(not any(n.lower().endswith((".dll",".exe")) for n in inside),"ORIGINAL_SQL_ONLY_ROSTER")
    i=json.loads(inside["PACKAGE-INFO.json"])
    need(i["upstream"]==PIN["upstream"] and i["postgresql"]["major"]==PIN["pgMajor"] and i["postgresql"]["testedVersion"]==PIN["pgVersion"] and i["postgresql"]["installation"]["packageVersion"]==PIN["oldRuntime"]["oldChocolateyPackageVersion"] and i["source"]["packagingRepository"]==PIN["repo"] and i["source"]["packagingCommit"]==a["head"] and i["workflowRun"]["id"]==a["run"] and i["workflowRun"]["attempt"]==1 and i["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(f[s]);roots=[x for x in sb["packages"] if x["name"]==z.removesuffix(".zip")]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(roots)==1 and any(x["algorithm"]=="SHA256" and x["checksumValue"]==sha(f[z]) for x in roots[0]["checksums"]) and not sb.get("files") and all(x["licenseConcluded"]==x["licenseDeclared"]=="NOASSERTION" for x in sb["packages"]),"ORIGINAL_SQL_ONLY_SPDX")
    for n,x in PIN["sourceFiles"].items():
        c=(BASE/n).read_bytes();verify_bytes(c,x,"PUBLIC_FIXED_SOURCE")
        need(hashlib.sha1(b"blob "+str(len(c)).encode()+b"\0"+c).hexdigest()==x["gitBlob"],"PUBLIC_FIXED_SOURCE_BLOB")
    need(inside["LICENSE"]==(BASE/"LICENSE.txt").read_bytes() and inside["NOTICE"]==(BASE/"NOTICE.txt").read_bytes() and inside["PGEXTWIN-README.md"]==(BASE/"PGEXTWIN-README.md").read_bytes(),"ORIGINAL_NOTICES")
    manifest=json.loads((BASE/"extension.json").read_bytes());ctl=inside["share/extension/pgfr_analyze.control"]
    need(manifest["upstream"]==PIN["upstream"] and manifest["build"]["distribution"]=="sql-only" and manifest["packaging"]["sqlVersion"]==PIN["extensionSqlVersion"]=="2.32.1" and re.search(rb"(?m)^default_version\s*=\s*'2\.32\.1'\s*$",ctl) and re.search(rb"(?m)^requires\s*=\s*'pgfr_record'\s*$",ctl),"ORIGINAL_CONTROL")
    need(set(PIN["install"])=={"share/extension/pgfr_analyze.control","share/extension/pgfr_analyze--2.32.1.sql"} and all(sha(inside["share/extension/"+n])==v for n,v in PIN["lockedAdapterOutputs"].items()),"LOCKED_GENERATED_SQL")
    # Bind the historical dependency receipt, never publish or substitute its actual package.
    raw=f["PGCRON-DEPENDENCY.json"];verify_bytes(raw,PIN["originalDependencyReceipt"],"ORIGINAL_CRON_RECEIPT")
    w=json.loads(raw);d=PIN["dependency"];da=d["artifact"]
    need(w["schema"]=="pgextwin.pgfr-cron-stage/v1" and w["scope"]=="PRIVATE_UNSIGNED_NOT_FOR_RELEASE" and w["publicationAuthorized"] is False and w["productNotContainingDependency"] is True and w["pgMajor"]==PIN["pgMajor"] and w["providerRun"]==da["run"] and w["providerAttempt"]==da["attempt"] and w["providerCommit"]==da["head"] and w["providerRepoId"]==PIN["repoId"] and w["artifactId"]==da["id"] and w["artifactOuterBytes"]==da["bytes"] and w["artifactOuterSHA256"]==da["sha256"] and w["originalZipName"]==d["innerName"] and w["originalZipSHA256"]==d["outerMembers"][d["innerName"]]["sha256"] and w["files"]=={n:d["innerMembers"][n]["sha256"] for n in d["install"]} and w["nativeSHA256"]==d["innerMembers"]["lib/pg_cron.dll"]["sha256"] and w["dependencyLockSHA256"]==PIN["originalDependencyReceipt"]["lockSHA256"],"ORIGINAL_CRON_DEPENDENCY_BINDING")
    historical=(BASE/"historical-smoke-test.ps1").read_bytes()
    m=re.search(rb"(?m)^    \$sql = @'\r?\n(.*?)\r?\n'@",historical,re.S)
    need(m is not None,"ORIGINAL_SMOKE")
    original=m.group(1).replace(b"\r\n",b"\n")+b"\n"
    prefix=(BASE/"functional-before-cleanup.sql").read_bytes();suffix=(BASE/"functional-cleanup.sql").read_bytes()
    verify_bytes(original,PIN["smoke"],"SMOKE");verify_bytes(prefix,PIN["smoke"]["beforeCleanup"],"PREFIX");verify_bytes(suffix,PIN["smoke"]["cleanup"],"SUFFIX")
    need(original==prefix+suffix==(BASE/"functional.sql").read_bytes() and original.count(b"DO $$")==1 and suffix==b"DROP EXTENSION pgfr_analyze;\nDROP EXTENSION pgfr_record;\nDROP EXTENSION pg_stat_statements;\nDROP EXTENSION pg_cron;\n","EXACT_ORIGINAL_SMOKE_PARTITION")
    return inside

def verify_record(b):
    """Verify the actual retained current record dependency, not historical generated scratch SQL."""
    p=PIN["recordDependency"];a=p["artifact"];verify_bytes(b,a,"PGFR_RECORD_OUTER")
    f=closed_zip(b,p["outerMembers"]);z=p["innerName"];s=p["spdxName"]
    need(set(f["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(f[n])+"  "+n for n in (z,s)},"RECORD_SUMS")
    inside=closed_zip(f[z],p["innerMembers"])
    i=json.loads(inside["PACKAGE-INFO.json"])
    need(i["upstream"]==p["upstream"]==PIN["upstream"] and i["postgresql"]["major"]==PIN["pgMajor"] and i["postgresql"]["testedVersion"]==PIN["pgVersion"] and i["postgresql"]["installation"]["packageVersion"]==PIN["oldRuntime"]["oldChocolateyPackageVersion"] and i["source"]["packagingRepository"]==PIN["repo"] and i["source"]["packagingCommit"]==a["head"] and i["workflowRun"]["id"]==a["run"] and i["workflowRun"]["attempt"]==1 and i["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"DEPENDENCY_RECORD_PACKAGE_INFO")
    need(not any(n.lower().endswith((".dll",".exe")) for n in inside),"DEPENDENCY_RECORD_SQL_ONLY")
    sb=json.loads(f[s]);roots=[x for x in sb["packages"] if x["name"]==z.removesuffix(".zip")]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(roots)==1 and any(x["algorithm"]=="SHA256" and x["checksumValue"]==sha(f[z]) for x in roots[0]["checksums"]) and not sb.get("files") and all(x["licenseDeclared"]==x["licenseConcluded"]=="NOASSERTION" for x in sb["packages"]),"DEPENDENCY_RECORD_SPDX")
    need(inside["LICENSE"]==(BASE/"LICENSE.txt").read_bytes() and inside["NOTICE"]==(BASE/"NOTICE.txt").read_bytes(),"DEPENDENCY_SAME_UPSTREAM_NOTICES")
    verify_bytes(f["PGCRON-DEPENDENCY.json"],PIN["originalDependencyReceipt"],"RECORD_SAME_CRON_RECEIPT")
    need(p["originalDependencyReceipt"]==PIN["originalDependencyReceipt"],"DEPENDENCY_CRON_IDENTICAL")
    ctl=inside["share/extension/pgfr_record.control"]
    need(re.search(rb"(?m)^default_version\s*=\s*'2\.32\.1'\s*$",ctl) and re.search(rb"(?m)^requires\s*=\s*'pg_cron'\s*$",ctl) and set(p["install"])=={"share/extension/pgfr_record.control","share/extension/pgfr_record--2.32.1.sql"} and all(sha(inside["share/extension/"+n])==v for n,v in p["lockedAdapterOutputs"].items()),"EXACT_RETAINED_RECORD_CONTROL_SQL")
    return inside

def verify_dependency(b):
    p=PIN["dependency"];a=p["artifact"];verify_bytes(b,a,"PG_CRON_ARTIFACT")
    files=closed_zip(b,p["outerMembers"]);z=p["innerName"];s=p["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in (z,s)},"PG_CRON_SUMS")
    inside=closed_zip(files[z],p["innerMembers"]);amd64(inside["lib/pg_cron.dll"],dll=True)
    need([n for n in inside if n.lower().endswith((".dll",".exe"))]==["lib/pg_cron.dll"],"PG_CRON_DLL_ROSTER")
    info=json.loads(inside["PACKAGE-INFO.json"])
    need(info["upstream"]==p["upstream"] and info["upstream"]["version"]=="1.6.8" and info["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         info["postgresql"]["major"]==PIN["pgMajor"] and info["source"]["packagingRepository"]==PIN["repo"] and info["source"]["packagingCommit"]==a["head"] and
         info["workflowRun"]["id"]==a["run"] and info["workflowRun"]["attempt"]==a["attempt"] and info["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PG_CRON_PACKAGE_INFO")
    sb=json.loads(files[s]);packages=sb["packages"]
    def checks(p,expected):return any(ch["algorithm"]=="SHA256" and ch["checksumValue"]==expected for ch in p["checksums"])
    roots=[p for p in packages if p["name"]==z.removesuffix(".zip")]
    dllrows=[f for f in sb["files"] if f["fileName"]=="lib/pg_cron.dll"]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(roots)==1 and checks(roots[0],sha(files[z])) and len(dllrows)==1 and checks(dllrows[0],sha(inside["lib/pg_cron.dll"])),"PG_CRON_SPDX")
    need(all(p["licenseDeclared"]==p["licenseConcluded"]=="NOASSERTION" for p in packages),"PG_CRON_SPDX_UNCHANGED")
    verify_bytes(inside["LICENSE"],p["notice"],"PG_CRON_LICENSE")
    for n,x in p["additionalNotices"].items():verify_bytes(inside[n],x,"PG_CRON_NOTICE")
    sql={n for n in inside if n.startswith("share/extension/pg_cron--") and n.endswith(".sql")}
    need(len(sql)==8 and len(p["additionalNotices"])==3 and "share/extension/pg_cron--1.5--1.6.sql" in sql and set(p["install"])==sql|{"lib/pg_cron.dll","share/extension/pg_cron.control"},"PG_CRON_INSTALL_ROSTER")
    need(len(p["install"])==10 and sha(inside["lib/pg_cron.dll"])==PIN["dependency"]["innerMembers"]["lib/pg_cron.dll"]["sha256"],"EXACT_LOCKED_CRON")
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
    need(g.get("PT_ALLOW_EDB")=="true" and g.get("PT_ALLOW_PRIOR")=="true" and g.get("PT_ALLOW_PG_CRON")=="true" and g.get("PT_ALLOW_PGFR_RECORD")=="true","DENIED_FOUR_READS_REQUIRE_APPROVAL")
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

def verify_exact_job(j,a):
    """Permit only exact historical job outcome roster; no arbitrary skips or failures."""
    facts=[{"number":t["number"],"name":t["name"],"status":t["status"],"conclusion":t["conclusion"]} for t in j["steps"]]
    need(j["id"]==a["job"] and j["name"]==a["jobName"] and j["run_id"]==a["run"] and j["status"]=="completed" and j["conclusion"]=="success" and facts==a["jobSteps"],"PRIOR_TARGET_JOB_EXACT")
    expected=a["expectedConditionalSkip"]
    skipped=[t for t in facts if t["conclusion"]=="skipped"]
    need(skipped==([] if expected is None else [expected]) and all(t["status"]=="completed" and t["conclusion"] in ("success","skipped") for t in facts),"PRIOR_TARGET_JOB_STEP_OUTCOME")
    need(expected is None,"NO_PRIOR_SKIP_ALLOWED")
    return {"successSteps":sum(t["conclusion"]=="success" for t in facts),"conditionalSkip":skipped,"exactStepRoster":True}

def main(base):
    receipt=identity();a=PIN["artifact"];s=PIN["sdk"]
    # Both retained artifacts and the fixed SDK require distinct approvals.
    def get_retained(q,filename,validator):
        a=q["artifact"];route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
        md=gh_api(route);prov=md["workflow_run"]
        need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False) and
             (prov["id"],prov["repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],a["head"],a["ref"]),"PRIOR_ARTIFACT_METADATA")
        prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
        need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["status"],prior["conclusion"])==(a["run"],1,a["head"],"completed","success"),"PRIOR_RUN_IDENTITY")
        jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1/jobs');matches=[j for j in jobs["jobs"] if j["id"]==a["job"]]
        need(len(matches)==1,"PRIOR_TARGET_JOB_MISSING")
        jobFacts=verify_exact_job(matches[0],a)
        raw=base/filename;gh_api(route+"/zip",raw);need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
        members=validator(raw.read_bytes());raw.unlink()
        return members,md,raw,jobFacts
    members,md,raw,originalJobFacts=get_retained(PIN,"prior-artifact.zip",verify_original)
    dep=PIN["dependency"];h,hm,hr,dependencyJobFacts=get_retained(dep,"pg_cron-artifact.zip",verify_dependency)
    rp=PIN["recordDependency"];rec,rm,rr,recordJobFacts=get_retained(rp,"pgfr_record-artifact.zip",verify_record)
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    dependency={}
    required=set(PIN["sdkLocalDependency"]["required"])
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
                rel=n.removeprefix("pgsql/")
                if rel in required or re.fullmatch(r"share/extension/pg_stat_statements--[0-9.]+(?:--[0-9.]+)?[.]sql",rel):
                    x=z.read(e);spec={"bytes":len(x),"sha256":sha(x)}
                    if rel.endswith(".dll"):dependency[rel]=tool_fact(p,spec,True)
                    else:
                        need(p.stat().st_size==spec["bytes"] and file_sha(p)==spec["sha256"],"SDK_DEPENDENCY_EXTRACT")
                        dependency[rel]={"path":str(p),**spec}
    need(required<=set(dependency) and any(n.endswith(".sql") for n in dependency) and {n:{"bytes":v["bytes"],"sha256":v["sha256"]} for n,v in dependency.items()}==PIN["sdkLocalMemberPins"],"SDK_LOCAL_PGSS_REQUIRED_AND_EXACT_PREVIOUS_PIN")
    dest.unlink()
    tools={n:{**tool_fact(base/"pgsql"/n,v,n.endswith(".dll")),"pinOrigin":"PG15_FIXED_PREVIOUS_VALIDATED_READBACK"} for n,v in s["tools"].items()}
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    for n in dep["install"]:write_new(base/"pgsql"/n,h[n])
    for n in rp["install"]:write_new(base/"pgsql"/n,rec[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"sdkEntryCount":observed_count,"tools":tools,"notice":PIN["innerMembers"]["LICENSE"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"sqlOnly":True,"localSdkDependency":dependency,"originalDependencyReceipt":PIN["originalDependencyReceipt"],"additionalNotices":PIN["additionalNotices"],"dependencyArchiveRemoved":not hr.exists(),"recordArchiveRemoved":not rr.exists(),"recordDependency":{"artifactId":rp["artifact"]["id"],"artifactName":rm["name"],"priorPackageHead":rp["artifact"]["head"],"outerSha256":rp["artifact"]["sha256"],"packageSha256":rp["outerMembers"][rp["innerName"]]["sha256"],"spdxSha256":rp["outerMembers"][rp["spdxName"]]["sha256"],"notice":rp["notice"],"additionalNotices":rp["additionalNotices"],"installedMembers":{n:rp["innerMembers"][n] for n in rp["install"]},"sameHistoricalCronReceipt":True,"priorTargetJobId":rp["artifact"]["job"],"priorJobFacts":recordJobFacts,"priorDiagnostic":PIN["priorRecordDiagnostic"]},"dependency":{"artifactId":dep["artifact"]["id"],"artifactName":hm["name"],"priorPackageHead":dep["artifact"]["head"],"outerSha256":dep["artifact"]["sha256"],"packageSha256":dep["outerMembers"][dep["innerName"]]["sha256"],"spdxSha256":dep["outerMembers"][dep["spdxName"]]["sha256"],"notice":dep["innerMembers"]["LICENSE"],"additionalNotices":dep["additionalNotices"],"installedMembers":{n:dep["innerMembers"][n] for n in dep["install"]},"exactHistoricalDependencyReceipt":True,"priorTargetJobId":dep["artifact"]["job"],"priorJobFacts":dependencyJobFacts},"spdxDeclared":"NOASSERTION","spdxConcluded":"NOASSERTION","noticeReadbackMatched":True,"fixture":PIN["smoke"],"sourceFilesVerified":len(PIN["sourceFiles"]),"priorTargetJobId":a["job"],"priorJobFacts":originalJobFacts,"newBuildClosure":"HOLD_NOT_RUN"
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        print("ORIGINAL_SQL_ONLY_AND_LOCKED_DEPENDENCY_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
