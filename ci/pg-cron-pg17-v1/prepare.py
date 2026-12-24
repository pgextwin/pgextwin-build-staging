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
    a=PIN["artifact"];dll=PIN["install"][0]
    verify_bytes(b,a,"ARTIFACT_OUTER")
    files=closed_zip(b,PIN["outerMembers"])
    z=PIN["innerName"]; s=PIN["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in (s,z)},"ORIGINAL_SUMS")
    inside=closed_zip(files[z],PIN["innerMembers"])
    amd64(inside[dll],True)
    i=json.loads(inside["PACKAGE-INFO.json"])
    need(i["upstream"]==PIN["upstream"] and i["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         i["postgresql"]["major"]==PIN["pgMajor"] and i["source"]["packagingRepository"]==PIN["repo"] and
         i["source"]["packagingCommit"]==a["head"] and i["workflowRun"]["id"]==a["run"] and
         i["workflowRun"]["attempt"]==a["attempt"] and i["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s])
    def match(row,digest):
        return any(c["algorithm"]=="SHA256" and c["checksumValue"]==digest for c in row.get("checksums",[]))
    need(sb["spdxVersion"]=="SPDX-2.3" and
         sum(x["name"]==z.removesuffix(".zip") and match(x,sha(files[z])) for x in sb["packages"])==1 and
         sum(x["fileName"]==dll and match(x,sha(inside[dll])) for x in sb["files"])==1,"SPDX_SUBJECT")
    need("LICENSE" in inside and set(PIN["install"])=={n for n in inside if n.startswith("share/extension/") or n==dll},"CRON_INSTALL_AND_NOTICE")
    need(all(x["licenseDeclared"]==x["licenseConcluded"]=="NOASSERTION" for x in sb["packages"]),"ORIGINAL_SPDX_UNCHANGED")
    readme=inside["UPSTREAM-README.md"]
    need(sha(readme)==PIN["upstreamScope"]["readmeSha256"] and all(x in readme for x in (b"cron.schedule_in_database",b"cron.use_background_workers",b"cron.job_run_details",b"cron.alter_job",b"RLS policy")),"FIXED_UPSTREAM_SCOPE")
    need(all(n in inside for n in ("LICENSES/VIXIE-CRON-NOTICE.txt","LICENSES/UC-BERKELEY-BITSTRING-NOTICE.txt","LICENSES/THIRD-PARTY-SOURCES.json")),"EXACT_THIRD_PARTY_NOTICE_SET")
    for n in ("share/extension/pg_cron--1.2--1.3.sql","share/extension/pg_cron--1.3--1.4.sql"):
        need(sha(inside[n])==PIN["innerMembers"][n]["sha256"],"FIXED_SQL_API")
    need(b"REVOKE ALL ON FUNCTION cron.schedule_in_database" in inside["share/extension/pg_cron--1.3--1.4.sql"] and b"ENABLE ROW LEVEL SECURITY" in inside["share/extension/pg_cron--1.2--1.3.sql"],"FIXED_CRON_PERMISSION_API")
    return inside

def identity():
    g=os.environ
    need(g.get("PV_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and
         g.get("PV_REPO_ID")==str(PIN["repoId"]) and g.get("PV_REPO_PRIVATE")=="false" and
         g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and
         g.get("RUNNER_OS")=="Windows" and g.get("RUNNER_ARCH")=="X64" and
         g.get("PV_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PV_ALLOW_EDB")=="true" and g.get("PV_ALLOW_PRIOR")=="true","DENIED_TWO_READS_REQUIRE_APPROVAL")
    s=g.get("PV_PREFLIGHT","").split(":")
    need(len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in (PIN["artifact"]["sha256"],PIN["sdk"]["sha256"]) and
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
    need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["status"],prior["conclusion"])==
         (a["run"],1,a["head"],"completed","success"),"PRIOR_RUN_IDENTITY")
    jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1/jobs')
    matches=[q for q in jobs["jobs"] if q["id"]==a["priorJob"]]
    need(len(matches)==1,"PRIOR_TARGET_JOB")
    j=matches[0]
    need(j["name"]==a["jobName"] and j["run_id"]==a["run"] and j["status"]=="completed" and j["conclusion"]=="success" and [[x["number"],x["name"],x["status"],x["conclusion"]] for x in j["steps"]]==a["jobSteps"] and len(j["steps"])==12 and all(x["status"]=="completed" and x["conclusion"]=="success" for x in j["steps"]),"PRIOR_TARGET_JOB_EXACT")
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    dep=None
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        seen=set()
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
                if n=="pgsql/bin/libpq.dll":
                    b=z.read(e);amd64(b,True);dep=tool_fact(p,{"bytes":len(b),"sha256":sha(b)},True)
    need(dep is not None and {k:dep[k] for k in ("bytes","sha256")}==PIN["sdkLocalDependency"]["sameMajorActualPin"],"REQUIRED_LOCAL_SDK_LIBPQ_EXACT_PREVIOUS_PIN")
    dest.unlink()
    tools={n:tool_fact(base/"pgsql"/n,v) for n,v in s["tools"].items()}
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"tools":tools,"notice":PIN["innerMembers"]["LICENSE"],"notices":{n:PIN["innerMembers"][n] for n in PIN["innerMembers"] if n=="LICENSE" or n.startswith("LICENSES/")},"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "localSdkLibpq":dep,"priorTargetJob":a["priorJob"],"priorJobSteps":12,"noticeReadbackMatched":True,"sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists()
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        print("ORIGINAL_CRON_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
