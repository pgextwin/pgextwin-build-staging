"""Exercise only the exact retained pgTAP SQL-only package inside one LocalService cluster."""
import hashlib,json,os,queue,re,runpy,secrets,socket,subprocess,sys,threading,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; suite_started=False; suite_started_count=0; suite_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","suiteStarted":False,"actualSuiteRan":False,"upstreamApproved":False,"productAcceptance":False}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="tap18reg_admin"

def need(ok,reason):
    if not ok:
        raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def invoke(exe,args,timeout=20,allow=False):
    r=subprocess.run([str(exe),*map(str,args)],env=env,cwd=W,
                     stdin=subprocess.DEVNULL,capture_output=True,encoding="utf-8",errors="replace",timeout=timeout)
    need(allow or r.returncode==0,"TOOL_EXIT_"+re.sub(r"[^A-Z0-9_]","_",Path(exe).stem.upper()))
    return r

def tool(name,args,timeout=20,allow=False):
    return invoke(BIN/(name+".exe"),args,timeout,allow)

def attest(pid=0):
    s=(B/"pwsh.txt").read_text().strip()
    t=json.loads(invoke(s,["-NoProfile","-NonInteractive","-File",B/"attest.ps1","-OwnedPid",pid],25).stdout)
    need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True and (pid==0 or t.get("pid")==pid),"TOKEN_OR_PID")
    return t

def psql_args(db):
    return ["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-h","127.0.0.1","-p",str(port),"-U",SQL_USER,"-d",db]

def q(db,sql):
    return tool("psql",psql_args(db)+["-c",sql]).stdout.strip()

def own_postmaster():
    pid_file=data/"postmaster.pid"
    r=pid_file.read_text().splitlines()
    need(len(r)>3 and int(r[0])==p.pid and int(r[3])==port and p.poll() is None,"OWNED_SERVER_PID")
    return attest(p.pid)

def installed_facts():
    got={}
    for name in PIN["install"]:
        p=PG/name;expected=PIN["innerMembers"][name]
        need(p.resolve()==p and p.is_file() and not p.is_symlink() and p.stat().st_size==expected["bytes"] and sha(p)==expected["sha256"],"INSTALLED_MEMBER_CHANGED")
        got[name]={"bytes":p.stat().st_size,"sha256":sha(p)}
    return got

def contrib_facts(staged):
    got={}
    missing=staged["sdkContribMissing"]
    result["sdkContribMissing"]=missing
    need(not missing,"MISSING_FIXED_SDK_CONTRIB_INPUT")
    need(set(staged["sdkContribMembers"])==set(PIN["suite"]["dependencyNames"]),"SDK_CONTRIB_ROSTER")
    for name,m in staged["sdkContribMembers"].items():
        need(m and f"share/extension/{name}.control" in m and f"lib/{name}.dll" in m,"SDK_CONTRIB_ROSTER")
        got[name]={}
        for n,spec in m.items():
            f=PG/n
            need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==spec["bytes"] and sha(f)==spec["sha256"],"SDK_CONTRIB_MEMBER_CHANGED")
            got[name][n]=dict(spec)
    return got

def exercised(argv,child,cwd,seconds,stdout,stderr):
    # Same fixed E1 runner and read-only upstream input; no fixture mutation.
    global suite_started,suite_started_count,suite_exit
    output=W/"upstream-regress-output"
    inp=B/"fixtures/test"
    need(Path(argv[0])==PG/PIN["regressPath"] and suite_started_count==0 and cwd==inp and stdout.parent==stderr.parent==output,"WRONG_SUITE_EXECUTABLE_OR_LOCAL_SCOPE")
    args=list(map(str,argv))
    expect_args=[a for a in args if a.startswith("--expecteddir")]
    correct_expect_args=[] if PIN["pgMajor"]==15 else ["--expecteddir="+str(inp)]
    schedule_args=[a for a in args if a.startswith("--schedule=")]
    need(schedule_args==["--schedule="+str(B/"fixtures"/n) for n in PIN["suite"]["scheduleFiles"]] and "--max-connections=1" in args and "--inputdir="+str(inp) in args and expect_args==correct_expect_args and "--outputdir="+str(output) in args and "--use-existing" in args,"UPSTREAM_SCHEDULE_OR_DIRECTORIES")
    need(all(not re.search(r'[&|<>"%^!\r\n]',str(x)) for x in argv),"SUITE_UNSAFE_ARGUMENT")
    result["executionContract"]={"inputDir":str(inp),"expectedBase":str(inp),"expectedDirArguments":expect_args,"outputDir":str(output),"invocationCwd":str(B/"fixtures"),"scheduleArguments":schedule_args,"serialConnections":1,"orderedTests":PIN["suite"]["order"],"useExisting":True,"originalMakefileOptions":PIN["suite"]["declaredRegressOpts"],"extensionLoadedByReviewedFixture":False}
    with stdout.open("xb") as out,stderr.open("xb") as err:
        with subprocess.Popen([str(x) for x in argv],cwd=B/"fixtures",env=child,stdin=subprocess.DEVNULL,stdout=out,stderr=err) as x:
            suite_started=True;suite_started_count+=1
            try:suite_exit=x.wait(timeout=min(seconds,300))
            except subprocess.TimeoutExpired:
                x.kill();x.wait(timeout=8);raise
    return suite_exit

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

def main():
    global p,port,data,phase,cleanup_ok
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()) is not None,"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1")
    result["runnerToken"]=attest()
    phase="VERIFY_WINDOWS_TOOLS"
    staged=json.loads(STAGE.read_bytes())
    diff=Path(PIN["gitDiff"]["path"])
    version_tools={"psql":BIN/"psql.exe","pg_regress":PG/PIN["regressPath"],"diff":diff}
    result["toolVersions"]={}
    for name,exe in version_tools.items():
        staged_name="git-diff" if name=="diff" else str(exe.relative_to(PG).as_posix())
        expected=staged["tools"][staged_name]
        need(exe.is_absolute() and exe.stat().st_size==expected["bytes"] and sha(exe)==expected["sha256"],"LIVE_TOOL_PIN")
        out=invoke(exe,["--version"]).stdout.splitlines()
        need(out and ((name=="diff" and "diff" in out[0].lower()) or
             (name!="diff" and re.search(r"(?<![0-9])"+re.escape(PIN["pgVersion"])+r"(?![.0-9])",out[0]))),"LIVE_TOOL_VERSION")
        result["toolVersions"][name]={**expected,"version":out[0],"launchExit":0}
    phase="LOCAL_CLUSTER_PREFLIGHT"
    need((B/"egress.json").is_file(),"EGRESS_READBACK_REQUIRED")
    e=json.loads((B/"egress.json").read_bytes())
    verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    expected_programs=[str(BIN/"postgres.exe"),str(BIN/"psql.exe"),str(PG/PIN["regressPath"]),str(diff)]
    need(verifier(e,expected_programs),"EGRESS_NOT_BOUND")
    result["runnerEgress"]=e
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    need(1024<=port<=65535,"LOOPBACK_PORT")
    pfile=W/"initpass";pgpass=W/"pgpass"
    pw=secrets.token_hex(30)
    pfile.write_text(pw+"\n",encoding="ascii")
    pgpass.write_text(f"127.0.0.1:{port}:*:{SQL_USER}:{pw}\n",encoding="ascii")
    del pw
    env["PGPASSFILE"]=str(pgpass)
    data=W/"db"
    tool("initdb",["-D",data,"-U",SQL_USER,"--auth=scram-sha-256","--pwfile="+str(pfile),"--encoding=UTF8","--locale=C"],70)
    pfile.unlink()
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\n")
    with (W/"postgres.out").open("xb") as stdout,(W/"postgres.err").open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-t",1],4,True).returncode==0:
            break
        time.sleep(.4)
    else:raise ValueError("POSTMASTER_NOT_READY")
    server=own_postmaster()
    phase="LOOPBACK_DB"
    info=json.loads(q("postgres","SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,"
        "'encoding',current_setting('server_encoding'),'listen',current_setting('listen_addresses'),"
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'timezone',current_setting('TimeZone')) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
    # host(inet) returns the actual address, whereas an explicit text cast
    # retains the /32 prefix. Never broaden the exact 127.0.0.1 comparison.
    db_checks={
        "serverVersionNum":info["n"]==PIN["serverVersionNum"],
        "serverVersion":info["version"].split()[0]==PIN["pgVersion"],
        "ownedDataDirectory":Path(info["data"]).resolve()==data,
        "collateC":info["collate"]=="C",
        "ctypeC":info["ctype"]=="C",
        "encodingUTF8":info["encoding"]=="UTF8",
        "listenLoopbackOnly":info["listen"]=="127.0.0.1",
        "connectedLoopbackOnly":info["connected"]=="127.0.0.1",
    }
    result["loopbackDbChecks"]=db_checks
    result["loopbackDbFailedChecks"]=[k for k,v in db_checks.items() if not v]
    result["legacyInetTextHadExpectedSlash32"]=info["connectedText"]=="127.0.0.1/32"
    # Do not return arbitrary unexpected addresses in the failure receipt.
    need(all(db_checks.values()),"SERVER_VERSION_SETTINGS")
    result["cluster"]={**{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}
    db="pgextwin_regress_"+secrets.token_hex(8)
    q("postgres","CREATE DATABASE "+db)
    need(q(db,"SELECT count(*) FROM pg_extension WHERE extname='pgtap'")=="0","REGRESSION_DB_NOT_EMPTY")
    phase="SDK_CONTRIB_PREFLIGHT"
    result["installedBefore"]=installed_facts()
    result["dependencyMembersBefore"]=contrib_facts(staged)
    available=json.loads(q(db,"SELECT coalesce(json_object_agg(name,default_version),'{}'::json) FROM pg_available_extensions WHERE name IN ('citext','isn','ltree')"))
    result["sdkContribAvailable"]=available
    need(set(available)==set(PIN["suite"]["dependencyNames"]) and all(isinstance(x,str) and x for x in available.values()),"MISSING_REQUIRED_CONTRIB")
    need(q(db,"SELECT count(*) FROM pg_extension WHERE extname IN ('pgtap','citext','isn','ltree')")=="0","REGRESSION_DB_NOT_EMPTY")
    result["libpqSha256"]=sha(PG/"bin/libpq.dll")
    lp=PG/"bin/libpq.dll";lpin=staged["derivedLibpqZipMember"]
    need(staged["derivedLibpqPinOrigin"]==PIN["sdk"]["derivedLibpq"]["pinOrigin"] and staged["sdkSha256"]==PIN["sdk"]["sha256"] and staged["tools"]["bin/libpq.dll"]["machine"]=="AMD64" and staged["tools"]["bin/libpq.dll"]["sha256"]==lpin["sha256"] and staged["tools"]["bin/libpq.dll"]["bytes"]==lpin["bytes"] and lp.stat().st_size==lpin["bytes"] and result["libpqSha256"]==lpin["sha256"],"LIBPQ_PIN")
    phase="V2_RUNNER_PROFILES"
    src=B/"fixtures"; rp=B/"runner-v2.py"; rb=rp.read_bytes()
    need(hashlib.sha1(b"blob "+str(len(rb)).encode()+b"\0"+rb).hexdigest()==PIN["runnerLocaleFixPostimage"],"V2_LOCALE_FIXED_RUNNER_PIN")
    m=runpy.run_path(str(rp)); activate=m["execute"]
    activate.__globals__["run_tool"]=exercised
    manifest_key=sha(B/"pin.json")
    slot={"pgMajor":PIN["pgMajor"],"postgresqlVersion":PIN["pgVersion"],"recipeSHA256":manifest_key,"upstream":{"upstreamCommit":PIN["upstream"]["commit"]}}
    profile={"harness":"pg-regress","sourceState":"REVIEWED_FIXED_COMPLETE","inputDir":"test","regressOpts":PIN["suite"]["declaredRegressOpts"],"scheduleFiles":PIN["suite"]["scheduleFiles"],"regress":[],
             "fixedGitBlobs":{k:v["gitBlob"] for k,v in PIN["suite"]["members"].items()}}
    receipt={"upstreamCommit":PIN["upstream"]["commit"],"recipeSHA256":manifest_key,"pgVersion":PIN["pgVersion"],"sourceRoot":str(src),
      "inputs":{k:v["sha256"] for k,v in PIN["suite"]["members"].items()},"officialOrder":PIN["suite"]["order"],
      "pgRoot":str(PG),"pgData":str(data),"port":port,"user":SQL_USER,"database":db,
      "postmasterStartedEpoch":info["pgStart"],"pgpassFile":"pgpass","psqlSha256":staged["tools"]["bin/psql.exe"]["sha256"],
      "harnessSha256":staged["tools"][PIN["regressPath"]]["sha256"],"toolRoot":str(diff.parent),"diffPath":"diff.exe",
      "diffSha256":staged["tools"]["git-diff"]["sha256"],"approvedPrivateScope":True,"outboundEgressBlocked":True}
    phase="UPSTREAM_SQL_REGRESSION"
    x=activate(slot,profile,receipt,W)
    result["runnerResult"]=x
    # The immutable prior ZIP is the runner slot input pin, not a current recipe closure.
    result["inputBindingFieldMeaning"]="runner recipeSHA256 is the SHA of the diagnostic pin manifest only; the current effective Build recipe is not joined"
    result["diagnosticPinSha256"]=manifest_key
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["libpqSha256After"]=sha(lp);need(result["libpqSha256After"]==lpin["sha256"] and lp.stat().st_size==lpin["bytes"],"LIBPQ_PIN")
    result["dependencyMembersAfter"]=contrib_facts(staged);need(result["dependencyMembersAfter"]==result["dependencyMembersBefore"],"SDK_CONTRIB_MEMBER_CHANGED")
    result["declaredCases"]=39;result["setupCases"]=2;result["functionalTestFiles"]=37;result["matchedCases"]=0
    result["upstreamFullSuiteRan"]=False
    if x["status"]=="PASS_REVIEWED_SCOPE" and x["passed"]==39 and x["skipReasons"]=={}:
        api=json.loads(q(db,"SELECT json_build_object('installed',e.extversion,'sqlVersion',public.pgtap_version()::text,'osName',public.os_name(),'api',(SELECT json_object_agg(x.signature,EXISTS(SELECT 1 FROM pg_depend d WHERE d.classid='pg_proc'::regclass AND d.objid=to_regprocedure(x.signature) AND d.refclassid='pg_extension'::regclass AND d.refobjid=e.oid AND d.deptype='e')) FROM (VALUES ('public.plan(integer)'),('public.ok(boolean,text)'),('public.finish(boolean)'),('public.pgtap_version()')) x(signature))) FROM pg_extension e WHERE e.extname='pgtap'"))
        need(api["installed"]=="1.3.4" and api["sqlVersion"]=="1.3" and api["osName"]=="MSWin32" and api["api"]=={n:True for n in ("public.plan(integer)","public.ok(boolean,text)","public.finish(boolean)","public.pgtap_version()")},"POST_SUITE_SQL_API")
        result["installedApiAfter"]=api
        result["matchedCases"]=39
        # The original expected fixtures intentionally include TAP not-ok,
        # TODO and SKIP sub-scenarios. Do not claim each inner assertion passed.
        result["verdictMeaning"]="pg_regress compared every unchanged output to an upstream expectation; intentional nested TAP failures, TODO and SKIP are not converted to assertion pass counts"
        result["status"]="PASS_UPSTREAM_SERIAL_INSTALLCHECK_39_OF_39"
    else: result["status"]="SUITE_FAILED" if suite_exit not in (0,None) else "SUITE_INCOMPLETE"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        if p is not None:
            own_postmaster()
            tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
            p.wait(timeout=10)
            cleanup_ok=p.returncode==0 and not (data/"postmaster.pid").exists()
        else: cleanup_ok=True
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    logs=W/"upstream-regress-output"
    if logs.is_dir():
        allowed_names={"regression.diffs","regression.out","harness.stdout","harness.stderr"}
        wanted=sorted([p for p in logs.iterdir() if p.is_file() and p.name in allowed_names]+
                      [logs/"results"/(n+".out") for n in PIN["suite"]["order"] if (logs/"results"/(n+".out")).is_file()])
        result["logFileDigests"]={p.relative_to(W).as_posix():{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
        stdout=logs/"harness.stdout"
        if stdout.is_file():
            b=stdout.read_text(encoding="utf-8",errors="replace")
            seen={}
            for m in re.finditer(r"(?m)^(not ok|ok)\s+([0-9]+)\s*-?\s*([a-z0-9_]+)\b",b):
                if m.group(3) in PIN["suite"]["order"]:
                    seen[m.group(3)]={"reportedOk":m.group(1)=="ok","ordinal":int(m.group(2))}
            if PIN["pgMajor"]==15 and not seen:
                for i,m in enumerate(re.finditer(r"(?m)^test\s+([a-z0-9_]+)\s+\.\.\.\s+(ok|FAILED)\b",b),1):
                    if m.group(1) in PIN["suite"]["order"]:
                        seen[m.group(1)]={"reportedOk":m.group(2)=="ok","ordinal":i}
            result["harnessReportedCases"]=seen
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
