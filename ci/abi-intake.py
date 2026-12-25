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
    dlls=[n for n in inside if n.lower().endswith((".dll",".exe"))]
    need(dlls==["lib/rum.dll"],"EXPECTED_SINGLE_AMD64_DLL")
    amd64(inside["lib/rum.dll"],dll=True)
    info=json.loads(inside["PACKAGE-INFO.json"])
    need(info["upstream"]==PIN["upstream"] and info["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         info["postgresql"]["major"]==PIN["pgMajor"] and info["postgresql"]["installation"]["packageVersion"]==PIN["oldRuntime"]["oldChocolateyPackageVersion"] and
         info["source"]["packagingRepository"]==PIN["repo"] and info["source"]["packagingCommit"]==a["head"] and
         info["workflowRun"]["id"]==a["run"] and info["workflowRun"]["attempt"]==a["attempt"] and info["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s]); packages=sb["packages"]
    root_pkgs=[p for p in packages if p["name"]==z.removesuffix(".zip")]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(packages)==2 and len(root_pkgs)==1 and any(ch["algorithm"]=="SHA256" and ch["checksumValue"]==sha(files[z]) for ch in root_pkgs[0]["checksums"]),"SPDX_SUBJECT")
    need(all(p["licenseDeclared"]==p["licenseConcluded"]=="NOASSERTION" for p in packages),"ORIGINAL_SPDX_UNCHANGED")
    need(sha(inside["LICENSE"])==PIN["notice"]["sha256"] and len(inside["LICENSE"])==PIN["notice"]["bytes"],"NOTICE_BODY")
    ctl=inside[PIN["install"][0]]
    need(re.search(rb"(?m)^default_version\s*=\s*'1\.3'\s*$",ctl) is not None and
         re.search(rb"(?m)^module_pathname\s*=\s*'\$libdir/rum'\s*$",ctl) is not None,"CONTROL_VERSION")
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
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in (PIN["artifact"]["sha256"],PIN["sdk"]["sha256"],PIN["integratedProposal"]["sha256"],PIN["integratedProposal"]["sourceTar"]["sha256"],"1688c1c0a1dff444c51bbda858ebd43c3ce70c940e820f42e8a146426631c918","e33bdd2d77e2fbafe84deed9dc5f782d793de14693b00524d904c4c3022def0c") and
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

def verify_prior_provenance(prior, jobs):
    """Pin the exact historical attempt and successful job; never infer a job's success from the matrix run."""
    a=PIN["artifact"]
    need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["head_branch"],prior["status"],prior["conclusion"],
          prior["event"],prior["name"],prior["workflow_id"],prior["path"],prior["repository"]["id"],prior["head_repository"]["id"])==
         (a["run"],a["attempt"],a["head"],a["ref"],"completed",a["runConclusion"],
          a["runEvent"],a["runName"],a["workflowId"],a["workflowPath"],PIN["repoId"],PIN["repoId"]),"PRIOR_RUN_IDENTITY")
    roster=jobs["jobs"]
    need(jobs["total_count"]==a["jobCount"] and len(roster)==a["jobCount"] and
         len({j["id"] for j in roster})==len(roster),"PRIOR_JOB_ROSTER")
    by_id=[j for j in roster if j["id"]==a["job"]]
    by_name=[j for j in roster if j["name"]==a["jobName"]]
    need(len(by_id)==len(by_name)==1 and by_id[0]["id"]==by_name[0]["id"],"PRIOR_JOB_SELECTION")
    j=by_id[0]
    need((j["id"],j["name"],j["run_id"],j["run_attempt"],j["head_sha"],j["head_branch"],j["status"],j["conclusion"])==
         (a["job"],a["jobName"],a["run"],a["attempt"],a["head"],a["ref"],"completed","success"),"PRIOR_JOB_IDENTITY")
    steps=[{"number":s["number"],"name":s["name"],"status":s["status"],"conclusion":s["conclusion"]} for s in j["steps"]]
    need(steps==[{"number":s["number"],"name":s["name"],"status":"completed","conclusion":"success"} for s in a["stepRoster"]],
         "PRIOR_JOB_STEPS")
    return {"run":prior["id"],"attempt":prior["run_attempt"],"head":prior["head_sha"],"ref":prior["head_branch"],
            "workflowId":prior["workflow_id"],"runStatus":prior["status"],"runConclusion":prior["conclusion"],
            "jobCount":len(roster),"jobId":j["id"],"jobName":j["name"],"jobStatus":j["status"],"jobConclusion":j["conclusion"],
            "steps":steps}


def main(base, report_path):
    result={"scope":PIN["scope"],"status":"HOLD_NOT_RUN","actualSuiteRan":False,"actualRuntimeRan":False,
            "newBuildClosure":"HOLD_NOT_RUN","productAcceptance":False,"upstreamApproved":False,"patchedCanaryRan":False,
            "sourceProposalCompiled":False,"vendorCoreBinding":None,"abiProbeCompiled":False,"abiProbeLinked":False}
    def save():
        report_path.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    phase="IDENTITY"
    try:
        receipt=identity()
        result.update({"runId":int(os.environ["GITHUB_RUN_ID"]),"runAttempt":1,"head":os.environ["GITHUB_SHA"],
                       "ref":PIN["ref"],"preflight":receipt})
        need(subprocess.check_output(["git","-C",str(BASE.parent),"rev-parse","HEAD"],timeout=15,text=True).strip()==os.environ["GITHUB_SHA"],"CHECKOUT_HEAD")
        prop=PIN["integratedProposal"]
        verify_bytes((BASE.parent/prop["patchPath"]).read_bytes(),prop,"INTEGRATED_INERT_PATCH")
        result["sourceProposal"]={k:prop[k] for k in ("bytes","sha256","hunks","sourceTar","postimages")}
        a=PIN["artifact"];s=PIN["sdk"]
        phase="PRIOR_METADATA"
        route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
        md=gh_api(route); prov=md["workflow_run"]
        need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"],md["expires_at"])==
             (a["id"],a["bytes"],"sha256:"+a["sha256"],False,a["expiresAt"])
             and (prov["id"],prov["repository_id"],prov["head_repository_id"],prov["head_sha"],prov["head_branch"])==
             (a["run"],PIN["repoId"],PIN["repoId"],a["head"],a["ref"]),"PRIOR_ARTIFACT_METADATA")
        prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
        jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/{a["attempt"]}/jobs?per_page=100')
        result["historicalProvenance"]=verify_prior_provenance(prior,jobs)
        identity()
        phase="PRIOR_STATIC_ONLY"
        raw=base/"prior-artifact.zip";gh_api(route+"/zip",raw)
        members=verify_original(raw.read_bytes())
        write_new(base/"old/rum.dll",members["lib/rum.dll"])
        raw.unlink()
        result["historicalPackage"]={"artifactId":a["id"],"outerBytes":a["bytes"],"outerSha256":a["sha256"],
           "packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],"nativeDll":PIN["innerMembers"]["lib/rum.dll"],
           "notice":PIN["notice"],"membersVerified":len(PIN["innerMembers"]),"usedFor":"STATIC_COMPARATOR_ONLY_NOT_PATCH_OR_RUNTIME",
           "oldDllExecuted":False,"outerRemoved":not raw.exists()}
        phase="SDK_EXACT_GET"
        identity()
        dest=base/s["filename"];url=s["url"]
        need(url=="https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip","SDK_ORIGIN")
        run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https",
             "--connect-timeout","20","--max-time","220","--max-filesize",str(s["bytes"]),
             "--write-out","%{http_code}|%{url_effective}","-o",str(dest),url],
             check=True,timeout=225,capture_output=True,text=True)
        need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
        phase="SDK_CLOSURE"
        required=set(PIN["abi"]["requiredMembers"])
        facts={};headers={};tool_facts={};seen=set()
        with zipfile.ZipFile(dest) as z:
            es=z.infolist()
            need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
            for e in es:
                n=archive_safe(e)
                need(n.casefold() not in seen,"SDK_PATH_COLLISION")
                seen.add(n.casefold())
                if e.is_dir() or not n.startswith("pgsql/"):continue
                rel=n[len("pgsql/"):]
                if rel in s["tools"]:
                    spec=s["tools"][rel];b=z.read(e);verify_bytes(b,spec,"SDK_TOOL")
                    amd64(b,False);tool_facts[rel]={"bytes":len(b),"sha256":sha(b),"machine":"AMD64"}
                if rel=="bin/libpq.dll":
                    b=z.read(e);amd64(b,True)
                    tool_facts[rel]={"bytes":len(b),"sha256":sha(b),"machine":"AMD64","origin":"DERIVED_EXACT_WHOLE_SDK"}
                if rel.startswith("include/") or rel in ("bin/postgres.exe","lib/postgres.lib"):
                    b=z.read(e);p=base/n;write_new(p,b)
                    fact={"bytes":len(b),"sha256":sha(b)}
                    need(p.stat().st_size==fact["bytes"] and file_sha(p)==fact["sha256"],"SDK_MEMBER_POST_EXTRACT")
                    if rel.startswith("include/"):headers[rel]=fact
                    if rel in required:facts[rel]=fact
            need(set(tool_facts)==(set(s["tools"])|{"bin/libpq.dll"}),"SDK_TOOL_CLOSURE")
            missing=sorted(required-set(facts))
            if missing:
                result["missingSdkRequiredMembers"]=missing
                raise ValueError("SDK_REQUIRED_MEMBERS_MISSING")
            config=[x for x in headers if x.rsplit("/",1)[-1].startswith("pg_config") and x.endswith(".h")]
            need(len(config)>0,"SDK_GENERATED_CONFIG_HEADERS")
            amd64((base/"pgsql/bin/postgres.exe").read_bytes(),False)
            ar=(base/"pgsql/lib/postgres.lib").read_bytes()
            need(ar.startswith(b"!<arch>\n"),"SDK_IMPORT_LIB_FORMAT")
        header_roster=json.dumps(headers,sort_keys=True,separators=(",",":")).encode()
        dest.unlink()
        result["sdk"]={"filename":s["filename"],"bytes":s["bytes"],"sha256":s["sha256"],
            "entryCount":len(es),"requiredMembers":facts,"toolMembers":tool_facts,
            "headerRosterCount":len(headers),"headerRosterSha256":sha(header_roster),
            "generatedConfigHeaders":{k:headers[k] for k in config},"archiveRemoved":not dest.exists()}
        result["intakeStatus"]="PASS_STATIC_OLD_PACKAGE_AND_SDK_INTAKE"
        result["phase"]="ABI_COMPILER_NEXT"
        save()
        return 0
    except Exception as e:
        result["phase"]=phase
        result["errorType"]=type(e).__name__
        m=str(e)
        result["errorCode"]=m if isinstance(e,ValueError) and re.fullmatch(r"[A-Z][A-Z0-9_]{2,80}",m) else "UNCLASSIFIED_STAGE_ERROR"
        save()
        return 1

if __name__=="__main__":
    if len(sys.argv)!=3:sys.exit(1)
    sys.exit(main(Path(sys.argv[1]).resolve(strict=True),Path(sys.argv[2])))
