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

def verify_one(b,spec,primary=False):
    a=spec["artifact"];modules=spec["nativeModules"]
    verify_bytes(b,a,"ARTIFACT_OUTER")
    files=closed_zip(b,spec["outerMembers"])
    z=spec["innerName"];s=spec["spdxName"]
    sum_names=[z,s]+(["F07-DEPENDENCIES.json"] if primary else [])
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in sum_names},"ORIGINAL_SUMS")
    inside=closed_zip(files[z],spec["innerMembers"])
    for dll in modules:amd64(inside[dll],True)
    i=json.loads(inside["PACKAGE-INFO.json"])
    need(i["upstream"]==spec["upstream"] and i["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         i["postgresql"]["major"]==16 and i["source"]["packagingRepository"]==PIN["repo"] and
         i["source"]["packagingCommit"]==a["head"] and i["workflowRun"]["id"]==a["run"] and
         i["workflowRun"]["attempt"]==a["attempt"] and i["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s])
    def match(row,digest):
        return any(c["algorithm"]=="SHA256" and c["checksumValue"]==digest for c in row.get("checksums",[]))
    need(sb["spdxVersion"]=="SPDX-2.3" and
         sum(x["name"]==z.removesuffix(".zip") and match(x,sha(files[z])) for x in sb["packages"])==1 and
         all(sum(x["fileName"]==dll and match(x,sha(inside[dll])) for x in sb.get("files",[]))==1 for dll in modules),"SPDX_SUBJECT")
    need("LICENSE" in inside and set(spec["install"])=={n for n in inside if n.startswith("share/extension/") or n in modules},"EXACT_INSTALL_AND_NOTICE")
    need(set(n for n in inside if n.startswith("lib/"))==set(modules),"EXACT_NATIVE_ROSTER")
    need(all(x["licenseDeclared"]==x["licenseConcluded"]=="NOASSERTION" for x in sb["packages"]),"ORIGINAL_SPDX_UNCHANGED")
    if primary:
        readme=inside["UPSTREAM-README.md"];sql=inside["share/extension/timeseries--0.2.1.sql"];control=inside["share/extension/timeseries.control"]
        need(sha(readme)==PIN["upstreamScope"]["readmeSha256"] and b"Once an hour, any partitions falling entirely outside the retention window" in readme,"FIXED_UPSTREAM_RETENTION_SCOPE")
        need(sha(sql)==PIN["upstreamScope"]["currentSqlSha256"] and b"SELECT cron.schedule('partman-maintenance', '@hourly', $$SELECT run_maintenance();$$);" in sql and b"SET retention=new_retention" in sql and b"requires = 'pg_cron, pg_partman'" in control,"FIXED_REGISTERED_MAINTENANCE_API")
        need(sha(files["F07-DEPENDENCIES.json"])==PIN["dependencyLockSha256"],"EXACT_F07_LOCK")
        lock=json.loads(files["F07-DEPENDENCIES.json"])
        need(lock["pgMajor"]==16 and lock["publicationAuthorized"] is False and set(lock["providers"])==set(PIN["dependencies"]),"F07_LOCK_SCOPE")
        for name,dep in PIN["dependencies"].items():
            row=lock["providers"][name];a=dep["artifact"]
            need(row["pgMajor"]==16 and (row["artifactId"],row["artifactOuterBytes"],row["artifactOuterSHA256"],row["providerRun"],row["providerAttempt"],row["providerCommit"])==(a["id"],a["bytes"],a["sha256"],a["run"],a["attempt"],a["head"]),"F07_LOCK_DEPENDENCY_IDENTITY")
            need(row["originalZipName"]==dep["innerName"] and row["originalZipBytes"]==dep["outerMembers"][dep["innerName"]]["bytes"] and row["originalZipSHA256"]==dep["outerMembers"][dep["innerName"]]["sha256"] and row["spdxSHA256"]==dep["outerMembers"][dep["spdxName"]]["sha256"],"F07_LOCK_DEPENDENCY_PACKAGE")
            need(row["files"]=={n:dep["innerMembers"][n]["sha256"] for n in dep["install"]} and row["nativeSHA256"]==dep["innerMembers"][dep["nativeModules"][0]]["sha256"],"F07_LOCK_DEPENDENCY_INSTALL_BYTES")
    return inside

def verify_originals(raws):
    need(set(raws)=={"timeseries","pg_cron","pg_partman"},"EXACT_THREE_ORIGINALS")
    return {"timeseries":verify_one(raws["timeseries"],PIN,True),**{n:verify_one(raws[n],d) for n,d in PIN["dependencies"].items()}}

def identity():
    g=os.environ
    need(g.get("PV_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and
         g.get("PV_REPO_ID")==str(PIN["repoId"]) and g.get("PV_REPO_PRIVATE")=="false" and
         g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and
         g.get("RUNNER_OS")=="Windows" and g.get("RUNNER_ARCH")=="X64" and
         g.get("PV_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PV_ALLOW_EDB")=="true" and g.get("PV_ALLOW_PRIOR")=="true" and g.get("PV_ALLOW_CRON")=="true" and g.get("PV_ALLOW_PARTMAN")=="true","DENIED_FOUR_READS_REQUIRE_APPROVAL")
    s=g.get("PV_PREFLIGHT","").split(":")
    need(len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in (PIN["artifact"]["sha256"],PIN["sdk"]["sha256"],*(d["artifact"]["sha256"] for d in PIN["dependencies"].values())) and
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
    receipt=identity();s=PIN["sdk"]
    # Individually approved reads of exactly three fixed retained artifacts.
    specs={"timeseries":PIN,**PIN["dependencies"]}
    members={};packagefacts={}
    for name,spec in specs.items():
        a=spec["artifact"];route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
        md=gh_api(route);prov=md["workflow_run"]
        need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False) and (prov["id"],prov["repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],a["head"],a["ref"]),"PRIOR_ARTIFACT_METADATA")
        prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
        need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["status"],prior["conclusion"])==(a["run"],1,a["head"],"completed","success"),"PRIOR_RUN_IDENTITY")
        job=gh_api(f'repos/{PIN["repo"]}/actions/jobs/{a["priorJob"]}')
        need(job["id"]==a["priorJob"] and job["run_id"]==a["run"] and job["status"]=="completed" and job["conclusion"]=="success","PRIOR_JOB_IDENTITY")
        raw=base/(name+"-original.zip");gh_api(route+"/zip",raw)
        need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
        members[name]=verify_one(raw.read_bytes(),spec,name=="timeseries");raw.unlink()
        packagefacts[name]={"artifactId":a["id"],"artifactName":a["name"],"priorRun":a["run"],"priorJob":a["priorJob"],"priorPackageHead":a["head"],"outerSha256":a["sha256"],"packageSha256":spec["outerMembers"][spec["innerName"]]["sha256"],"spdxSha256":spec["outerMembers"][spec["spdxName"]]["sha256"],"notices":{n:spec["innerMembers"][n] for n in spec["innerMembers"] if n=="LICENSE" or n.startswith("LICENSES/")},"installedMembers":{n:spec["innerMembers"][n] for n in spec["install"]},"priorArchiveRemoved":not raw.exists()}
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip","SDK_ORIGIN")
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
    need(dep is not None,"REQUIRED_LOCAL_SDK_LIBPQ")
    dest.unlink()
    tools={n:tool_fact(base/"pgsql"/n,v) for n,v in s["tools"].items()}
    installed={}
    for name,spec in specs.items():
        for n in spec["install"]:
            need(n not in installed,"NO_PROVIDER_PATH_COLLISION")
            write_new(base/"pgsql"/n,members[name][n]);installed[n]=spec["innerMembers"][n]
    write_new(base/"staged.json",json.dumps({"preflight":receipt,"packages":packagefacts,"dependencyLockSha256":PIN["dependencyLockSha256"],"installedMembers":installed,"sdkSha256":s["sha256"],"tools":tools,"localSdkLibpq":dep,"noticeReadbackMatched":True,"sdkZipRemoved":not dest.exists(),"priorArchivesRemoved":all(x["priorArchiveRemoved"] for x in packagefacts.values())},indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-originals"]:
        verify_originals(dict(zip(("timeseries","pg_cron","pg_partman"),[Path(n).read_bytes() for n in sys.argv[2:]])))
        print("ORIGINAL_TIMESERIES_WITH_EXACT_F07_DEPENDENCIES_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
