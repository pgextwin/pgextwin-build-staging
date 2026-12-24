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
    need(all(not n.lower().endswith((".dll",".exe")) for n in inside),"EXPECTED_SQL_ONLY_PACKAGE")
    info=json.loads(inside["PACKAGE-INFO.json"])
    need(info["upstream"]==PIN["upstream"] and info["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         info["postgresql"]["major"]==PIN["pgMajor"] and info["postgresql"]["installation"]["packageVersion"]==PIN["oldRuntime"]["oldChocolateyPackageVersion"] and
         info["source"]["packagingRepository"]==PIN["repo"] and info["source"]["packagingCommit"]==a["head"] and
         info["workflowRun"]["id"]==a["run"] and info["workflowRun"]["attempt"]==a["attempt"] and info["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s]); packages=sb["packages"]
    need(sb["spdxVersion"]=="SPDX-2.3" and len(packages)==1 and packages[0]["name"]==z.removesuffix(".zip") and any(ch["algorithm"]=="SHA256" and ch["checksumValue"]==sha(files[z]) for ch in packages[0]["checksums"]),"SPDX_SUBJECT")
    need(packages[0]["licenseDeclared"]==packages[0]["licenseConcluded"]=="NOASSERTION","ORIGINAL_SPDX_UNCHANGED")
    need(inside["UPSTREAM-README.md"][PIN["notice"]["readmeSliceStartsAtByte"]:]==inside["LICENSE"] and sha(inside["LICENSE"])==PIN["notice"]["sha256"],"NOTICE_BODY")
    ctl=inside[PIN["install"][0]];need(re.search(rb"(?m)^default_version\s*=\s*'1\.3\.4'\s*$",ctl) is not None,"CONTROL_VERSION")
    return inside

def verify_fixtures(src):
    kit=PIN["suite"]["sourceMembers"]
    need({str(p.relative_to(src).as_posix()) for p in src.rglob("*") if p.is_file()}==set(kit),"FIXTURE_ROSTER")
    for n,spec in kit.items():
        p=src/n
        need(p.is_file() and not p.is_symlink(),"FIXTURE_TYPE")
        b=p.read_bytes();verify_bytes(b,spec,"FIXTURE")
        need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==spec["gitBlob"],"FIXTURE_BLOB")
    need(sha((src/"LICENSE").read_bytes())==PIN["notice"]["sha256"],"FIXTURE_LICENSE")
    mk=(src/"Makefile").read_bytes()
    need(b"REGRESS = --schedule $(TB_DIR)/run.sch" in mk and b"REGRESS_OPTS = --inputdir=test --max-connections=$(PARALLEL_CONN) --schedule $(SETUP_SCH) $(REGRESS_CONF)" in mk and b"SETUP_SCH = test/schedule/main.sch" in mk,"FIXED_SCHEDULE_DECLARATION")
    need(b'for f in $(SERIAL_SCHEDULE_TESTS); do echo "test: $$f"; done' in mk and b'for f in $(IGNORE_TESTS); do echo "ignore: $$f"; done;' in mk,"FIXED_SERIAL_GENERATION")
    need((src/"test/schedule/main.sch").read_bytes()==b"test: build\ntest: create\n","SETUP_SCHEDULE_ORDER")
    cases=sorted(p.stem for p in (src/"test/sql").glob("*.sql"))
    need(cases==PIN["suite"]["testNames"] and len(cases)==37,"FIXED_TEST_FILES")
    need(PIN["suite"]["parallelConn"]==1 and PIN["suite"]["order"]==["build","create",*cases],"OFFICIAL_SERIAL_ORDER")
    return cases

def stage_generated(src,members):
    # Reproduce the pinned Makefile's literal test/sql/%.sql wrapper and serial
    # schedule. The build test reads the exact already verified packaged SQL
    # from sql/pgtap.sql; no shell, Perl, old package or original redownload.
    cases=verify_fixtures(src)
    generated={}
    for n in ("build","create"):
        rel=f"test/schedule/{n}.sql"
        generated[f"test/sql/{n}.sql"]=b"\\unset ECHO\n-- GENERATED FILE! DO NOT EDIT!\n-- Original file: "+rel.encode()+b"\n"+(src/rel).read_bytes()
    generated["test/build/run.sch"]="".join("test: "+n+"\n" for n in cases).encode()
    generated["sql/pgtap.sql"]=members["share/extension/pgtap--1.3.4.sql"]
    need(set(generated)==set(PIN["suite"]["generatedMembers"]),"GENERATED_FIXTURE_ROSTER")
    for n,b in generated.items():
        spec=PIN["suite"]["generatedMembers"][n];verify_bytes(b,spec,"GENERATED")
        need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==spec["gitBlob"],"GENERATED_FIXTURE_BLOB")
        write_new(src/n,b)
    need({p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()}==set(PIN["suite"]["members"]),"FINAL_FIXTURE_ROSTER")
    return {n:PIN["suite"]["generatedMembers"][n] for n in generated}

def sdk_contrib_readback(z,es):
    # Only inspect the explicitly named standard contrib modules inside the
    # exact SDK archive (outer SHA checked before entering ZipFile).
    selected={};missing=[]
    names={e.filename for e in es if not e.is_dir()}
    for name in PIN["suite"]["dependencyNames"]:
        ctl=f"pgsql/share/extension/{name}.control"
        lib=f"pgsql/lib/{name}.dll"
        sql=sorted(n for n in names if re.fullmatch(r"pgsql/share/extension/"+name+r"--[^/]+\.sql",n))
        wanted=[ctl,lib,*sql]
        absent=[n for n in (ctl,lib) if n not in names]
        if not any(re.fullmatch(r"pgsql/share/extension/"+name+r"--[^/-]+(?:\.[^/-]+)*\.sql",n) for n in sql):
            absent.append(f"pgsql/share/extension/{name}--<base>.sql")
        missing.extend(absent)
        rows={}
        for n in wanted:
            if n not in names:continue
            b=z.read(n)
            rows[n.removeprefix("pgsql/")]={"bytes":len(b),"sha256":sha(b)}
            if n==lib:amd64(b,dll=True);rows[n.removeprefix("pgsql/")]["machine"]="AMD64"
        selected[name]=rows
    return selected,missing

def verify_contrib_extracted(base,selected):
    for group in selected.values():
        for n,spec in group.items():
            f=base/"pgsql"/n
            need(f.is_file() and not f.is_symlink() and f.stat().st_size==spec["bytes"] and file_sha(f)==spec["sha256"],"SDK_CONTRIB_MEMBER_BYTES")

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

def main(base):
    receipt=identity();a=PIN["artifact"];s=PIN["sdk"]
    verify_fixtures(BASE.parent/"fixtures")
    # The two exact GET origins below are never reached without individual approvals.
    route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
    md=gh_api(route); prov=md["workflow_run"]
    need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False) and
         (prov["id"],prov["repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],a["head"],a["ref"]),
         "PRIOR_ARTIFACT_METADATA")
    prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
    jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/{a["attempt"]}/jobs?per_page=100')
    provenance=verify_prior_provenance(prior,jobs)
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()
    src=BASE.parent/"fixtures"; shutil.copytree(src,base/"fixtures")
    generated=stage_generated(base/"fixtures",members)
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        # The complete same-version SDK is already SHA-bound. Only derive the explicitly named local libpq member.
        dh=s['derivedLibpq'];need(dh['path']=='bin/libpq.dll' and dh['path'] not in s['tools'],'DERIVED_LIBPQ_SCOPE')
        libpq_es=[e for e in es if e.filename=='pgsql/'+dh['path']]
        need(len(libpq_es)==1 and not libpq_es[0].is_dir(),'MISSING_FIXED_SDK_LIBPQ')
        libpq_bytes=z.read(libpq_es[0]);amd64(libpq_bytes,dll=True)
        libpq_pin={'bytes':len(libpq_bytes),'sha256':sha(libpq_bytes)}
        del libpq_bytes
        deps,missing=sdk_contrib_readback(z,es)
        seen=set()
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
    dest.unlink()
    verify_contrib_extracted(base,deps)
    tools={n:tool_fact(base/"pgsql"/n,v,n.endswith(".dll")) for n,v in s["tools"].items()}
    tools[dh['path']]=tool_fact(base/'pgsql'/dh['path'],libpq_pin,dll=True)
    diff=PIN["gitDiff"];tools["git-diff"]=tool_fact(Path(diff["path"]),diff)
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],"historicalProvenance":provenance,
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"tools":tools,"derivedLibpqPinOrigin":dh["pinOrigin"],"derivedLibpqZipMember":libpq_pin,"notice":PIN["innerMembers"]["LICENSE"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "fixtureLicenseSha256":PIN["suite"]["members"]["LICENSE"]["sha256"],"spdxDeclared":"NOASSERTION","spdxConcluded":"NOASSERTION","noticeReadbackMatched":True,"suiteOrder":PIN["suite"]["order"],"sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"fixturesExpanded":len(PIN["suite"]["members"]),"sourceFixtureCount":len(PIN["suite"]["sourceMembers"]),"generatedFixtures":generated,"sdkContribMembers":deps,"sdkContribMissing":missing,"sdkContribPinOrigin":"DERIVED_FROM_EXACT_SDK_ARCHIVE_AND_RECHECKED","sqlOnly":True,"sdkEntryCount":len(es)
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        verify_fixtures(BASE.parent/"fixtures")
        print("ORIGINAL_AND_FIXTURES_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
