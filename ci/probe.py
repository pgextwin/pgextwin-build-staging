"""Exercise only the exact retained plan_filter package inside one LocalService cluster."""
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
SQL_USER="planfilter17_admin"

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

def load_extension_fixture(db):
    # Native module only. Witness LOAD in a separate owned postgres DB
    # session; upstream test owns its regression session and LOAD.
    with (W/"api.stderr").open("xb") as err:
        cp=subprocess.Popen([str(BIN/"psql.exe"),*psql_args(db)],cwd=W,env=env,
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf-8")
        try:
            lines=queue.Queue()
            def receive():
                for l in cp.stdout:lines.put(l.rstrip("\r\n"))
                lines.put(None)
            threading.Thread(target=receive,daemon=True).start()
            def send(text):
                cp.stdin.write(text.rstrip()+"\n");cp.stdin.flush()
            def one():
                line=lines.get(timeout=20);need(line is not None,"MODULE_SESSION_ENDED");return line
            send("SELECT pg_backend_pid();")
            pid=int(one());need(pid>0 and pid!=p.pid,"MODULE_BACKEND_ID")
            before=attest(pid);need(before["modulePath"] is None and before["moduleSha256"] is None,"UNEXPECTED_PRELOADED_PLAN_FILTER")
            send("LOAD 'plan_filter';")
            send("SELECT json_build_object('pid',pg_backend_pid(),'db',current_database(),'loaded',current_setting('plan_filter.module_loaded'),'statement',current_setting('plan_filter.statement_cost_limit')::float8,'transaction',current_setting('plan_filter.transaction_cost_limit')::float8,'selectOnly',current_setting('plan_filter.filter_select_only')::boolean);")
            api=json.loads(one())
            need(api=={"pid":pid,"db":db,"loaded":"on","statement":0,"transaction":0,"selectOnly":False},"PLAN_FILTER_LOAD_AND_GUCS")
            after=attest(pid);expected=PIN["innerMembers"]["lib/plan_filter.dll"]["sha256"]
            need(after["moduleSha256"]==expected and Path(after["modulePath"]).resolve()==PG/"lib/plan_filter.dll" and before["processCreatedUtcTicks"]==after["processCreatedUtcTicks"],"SAME_BACKEND_PLAN_FILTER_DLL")
            send("SELECT pg_backend_pid();");need(one()==str(pid),"BACKEND_CHANGED")
            second=attest(pid);need(second==after,"MODULE_CHANGED")
            send("\\q");cp.wait(timeout=10);need(cp.returncode==0,"MODULE_SESSION_EXIT")
            return {"loadedInSeparateOwnedFixtureDb":True,"nativeLoad":api,"before":before,"after":after,"second":second}
        finally:
            if cp.poll() is None:
                cp.stdin.close()
                try:cp.wait(timeout=8)
                except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)

def exercised(argv,child,cwd,seconds,stdout,stderr):
    # Upstream SQL and expected files stay unchanged; separate writable output.
    global suite_started,suite_started_count,suite_exit
    output=W/"upstream-regress-output"
    inp=B/"fixtures"
    need(Path(argv[0])==PG/PIN["regressPath"] and suite_started_count==0 and cwd==inp and stdout.parent==stderr.parent==output,"WRONG_SUITE_EXECUTABLE_OR_LOCAL_SCOPE")
    need(list(map(str,argv))[-1:]==PIN["suite"]["runOrder"] and str("--inputdir="+str(inp)) in list(map(str,argv)) and (("--expecteddir="+str(inp)) not in list(map(str,argv)) if PIN["pgMajor"]==15 else ("--expecteddir="+str(inp)) in list(map(str,argv))) and str("--outputdir="+str(output)) in list(map(str,argv)) and "--use-existing" in argv,"UPSTREAM_ORDER_OR_DIRECTORIES")
    need(all(not re.search(r'[&|<>"%^!\r\n]',str(x)) for x in argv),"SUITE_UNSAFE_ARGUMENT")
    result["executionContract"]={"inputDir":str(inp),"expectedBase":str(inp),"outputDir":str(output),"invocationCwd":str(output),"orderedTests":PIN["suite"]["runOrder"],"useExisting":True,"originalMakefileOptions":PIN["suite"]["declaredRegressOpts"],"heldCases":PIN["suite"]["skip"]}
    with stdout.open("xb") as out,stderr.open("xb") as err:
        with subprocess.Popen([str(x) for x in argv],cwd=output,env=child,stdin=subprocess.DEVNULL,stdout=out,stderr=err) as x:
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
    need(q(db,"SELECT current_setting('plan_filter.module_loaded',true) IS NULL")=="t","REGRESSION_SESSION_NOT_CLEAN")
    phase="EXACT_LOAD_EXTENSION_FIXTURE"
    result["installedBefore"]=installed_facts()
    dep=staged["localSdkLibpq"];f=BIN/"libpq.dll"
    need(f.resolve()==f and f.stat().st_size==dep["bytes"] and sha(f)==dep["sha256"],"LOCAL_SDK_LIBPQ_PIN")
    result["sdkLibpqBefore"]={"bytes":f.stat().st_size,"sha256":sha(f)}
    # Keep loaded-image witness separate. No plan_filter SQL extension exists.
    result["packageApi"]=load_extension_fixture("postgres")
    need(q(db,"SELECT current_setting('plan_filter.module_loaded',true) IS NULL")=="t","REGRESSION_FIXTURE_CONTAMINATION")

    phase="V2_RUNNER_PROFILES"
    src=B/"fixtures"; rp=B/"runner-v2.py"; rb=rp.read_bytes()
    need(hashlib.sha1(b"blob "+str(len(rb)).encode()+b"\0"+rb).hexdigest()==PIN["runnerLocaleFixPostimage"],"V2_LOCALE_FIXED_RUNNER_PIN")
    m=runpy.run_path(str(rp)); activate=m["execute"]
    activate.__globals__["run_tool"]=exercised
    manifest_key=sha(B/"pin.json")
    slot={"pgMajor":PIN["pgMajor"],"postgresqlVersion":PIN["pgVersion"],"recipeSHA256":manifest_key,"upstream":{"upstreamCommit":PIN["upstream"]["commit"]}}
    profile={"harness":"pg-regress","sourceState":"REVIEWED_FIXED_COMPLETE","inputDir":".","regressOpts":[],"regress":PIN["suite"]["order"],
             "fixedGitBlobs":{k:v["gitBlob"] for k,v in PIN["suite"]["members"].items()},"skip":PIN["suite"]["skip"]}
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
    result["sdkLibpqAfter"]={"bytes":f.stat().st_size,"sha256":sha(f)}
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"LOCAL_SDK_LIBPQ_CHANGED")
    result["declaredCases"]=1;result["selectedCases"]=1;result["heldCases"]={}
    result["upstreamFullSuiteRan"]=False
    if x["status"]=="PASS_REVIEWED_SCOPE" and x["passed"]==1:
        need(q(db,"SELECT current_setting('plan_filter.module_loaded',true) IS NULL")=="t","SESSION_ONLY_LOAD_LEAK")
        need(q(db,"SELECT count(*) FROM pg_roles WHERE rolname='regress_plan_filter_user'")=="0","ROLE_CLEANUP")
        need(q(db,"SELECT to_regclass('public.plan_filter_test') IS NULL AND to_regclass('public.plan_filter_xact_test') IS NULL")=="t","TABLE_CLEANUP")
        result["upstreamFullSuiteRan"]=True;result["upstreamScope"]="single declared SQL REGRESS case"
        result["status"]="PASS_UPSTREAM_PLAN_FILTER_REGRESS_1_OF_1"
    else:
        result["status"]="SUITE_FAILED" if suite_exit not in (0,None) else "SUITE_INCOMPLETE"
        dp=W/"upstream-regress-output"/"regression.diffs"
        if dp.is_file():
            raw_d=dp.read_bytes()
            result["regressionDiffsBytes"]=len(raw_d)
            result["regressionDiffsTruncated"]=len(raw_d)>24576
            result["regressionDiffs"]=raw_d[:24576].decode("utf-8",errors="replace")
    result["moduleOnly"]=True;result["sourceVersion"]="1.0.0"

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
