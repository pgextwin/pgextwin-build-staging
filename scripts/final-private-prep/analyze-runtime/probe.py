"""Exercise actual new pgfr_analyze and exact record/cron outputs with fixed SDK pg_stat_statements on the selected fixed PG15–18 version."""
import hashlib,json,os,queue,re,runpy,secrets,socket,subprocess,sys,threading,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; smoke_started=False; smoke_count=0; smoke_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","smokeStarted":False,"actualRepresentativeSmokeRan":False,"upstreamFullSuiteRan":False,"productAcceptance":False}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="flight_analyze_admin"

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
    for name in PIN["install"]+PIN["dependency"]["install"]:
        p=PG/name; expected=(PIN["innerMembers"]|PIN["dependency"]["innerMembers"])[name]
        need(p.resolve()==p and p.is_file() and not p.is_symlink() and p.stat().st_size==expected["bytes"] and sha(p)==expected["sha256"],"INSTALLED_MEMBER_BYTES")
        got[name]={"bytes":p.stat().st_size,"sha256":sha(p)}
    return got

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

def local_dependency_facts(staged):
    deps=staged["localSdkDependency"]
    need(set(PIN["sdkLocalDependency"]["required"])<=set(deps) and any(n.endswith(".sql") for n in deps),"SDK_LOCAL_DEP_REQUIRED")
    for n,x in deps.items():
        f=PG/n
        need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"SDK_DEPENDENCY_LIVE_PIN")
    return {n:{"bytes":x["bytes"],"sha256":x["sha256"]} for n,x in deps.items()}

def required_module(ob):
    expect=PIN["dependency"]["innerMembers"]["lib/pg_cron.dll"]
    pgss=result["sdkDependencyBefore"]["lib/pg_stat_statements.dll"]
    need(ob["moduleSha256"]==expect["sha256"] and Path(ob["modulePath"]).resolve()==PG/"lib/pg_cron.dll" and ob["pgssModuleSha256"]==pgss["sha256"] and Path(ob["pgssModulePath"]).resolve()==PG/"lib/pg_stat_statements.dll","LOADED_CRON_PGSS_BINDING")
    return ob

def pgfr_analyze_api():
    """Exact fixed upstream-scope report scenario, followed by same-backend actual report counts."""
    global smoke_started,smoke_count,smoke_exit,phase
    full=B/"functional.sql";prefix=B/"functional-before-cleanup.sql";suffix=B/"functional-cleanup.sql"
    need(full.read_bytes()==prefix.read_bytes()+suffix.read_bytes() and sha(full)==PIN["smoke"]["sha256"] and sha(prefix)==PIN["smoke"]["beforeCleanup"]["sha256"] and sha(suffix)==PIN["smoke"]["cleanup"]["sha256"],"FIXED_ORIGINAL_SQL")
    with (W/"api.stderr").open("xb") as err:
        cp=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres")],cwd=W,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf-8")
        try:
            lines=queue.Queue()
            def receive():
                for line in cp.stdout:lines.put(line.rstrip("\r\n"))
                lines.put(None)
            threading.Thread(target=receive,daemon=True).start()
            def send(sql):
                cp.stdin.write(sql.rstrip()+"\n");cp.stdin.flush()
            def one(timeout=35):
                line=lines.get(timeout=timeout);need(line is not None,"API_SESSION_ENDED");return line
            send("\\set VERBOSITY verbose")
            send("SELECT pg_backend_pid();");pid=int(one());need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
            result["backendPid"]=pid;before=required_module(attest(pid));result["moduleBefore"]=before
            phase="PGFR_ANALYZE_FIXED_REPORT_SQL"
            output=W/"original-output.txt";send("\\o '"+output.as_posix()+"'")
            send("\\i '"+prefix.as_posix()+"'");smoke_started=True;smoke_count+=1
            send("\\o")
            send("SELECT json_build_object('pid',pg_backend_pid(),'analyze',(SELECT extversion FROM pg_extension WHERE extname='pgfr_analyze'),'record',(SELECT extversion FROM pg_extension WHERE extname='pgfr_record'),'cron',(SELECT extversion FROM pg_extension WHERE extname='pg_cron'),'pgss',(SELECT extversion FROM pg_extension WHERE extname='pg_stat_statements'),'snapshots',(SELECT count(*) FROM pgfr_record.snapshots),'disabledJobs',(SELECT count(*) FROM cron.job WHERE jobname LIKE 'pgfr_%'),'preflight',(SELECT count(*) FROM pgfr_analyze.preflight_check()),'summary',(SELECT count(*) FROM pgfr_analyze.summary_report(now()-interval '1 hour',now())),'performance',(SELECT count(*) FROM pgfr_analyze.performance_report(interval '1 hour')),'anomaly',(SELECT count(*) FROM pgfr_analyze.anomaly_report(now()-interval '1 hour',now())));")
            got=json.loads(one(75));result["actualReportCounts"]=got
            need(got["pid"]==pid and got["analyze"]==got["record"]=="2.32.1" and got["cron"]=="1.6" and got["pgss"]==PIN["pgssVersion"] and got["snapshots"]>=2 and got["disabledJobs"]==0 and all(type(got[k]) is int and got[k]>=1 for k in ("preflight","summary","performance")) and type(got["anomaly"]) is int and got["anomaly"]>=0,"PGFR_ANALYZE_ACTUAL_REPORT_COUNTS")
            result["fixedGuardBlocksCompleted"]=PIN["smoke"]["guardBlocks"]
            # The original only requires nonempty preflight/summary/performance; anomaly
            # was executed and counted, never upgraded to a fabricated positive assertion.
            result["originalAssertionsCompleted"]=["record_version","analyze_version","schema","snapshot_call","preflight_rows","summary_rows","performance_rows","anomaly_report_executed","disable"]
            raw=output.read_bytes();result["originalOutputBytes"]=len(raw);result["originalOutputSha256"]=hashlib.sha256(raw).hexdigest()
            after=required_module(attest(pid));need(after==before,"MODULE_IDENTITY_CHANGED");result["moduleAfter"]=after
            phase="PGFR_ANALYZE_ORIGINAL_DROP"
            send("\\i '"+suffix.as_posix()+"'")
            send("SELECT json_build_object('pid',pg_backend_pid(),'ext',(SELECT count(*) FROM pg_extension WHERE extname IN ('pgfr_analyze','pgfr_record','pg_cron','pg_stat_statements')),'analyzeSchemaRemoved',NOT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='pgfr_analyze'),'recordSchemaRemoved',NOT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='pgfr_record'),'cronSchemaRemoved',NOT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='cron'));")
            cleanup=json.loads(one());need(cleanup=={"pid":pid,"ext":0,"analyzeSchemaRemoved":True,"recordSchemaRemoved":True,"cronSchemaRemoved":True},"PGFR_ANALYZE_ORIGINAL_CLEANUP")
            result["fixtureCleanup"]=cleanup
            send("\\q");cp.wait(timeout=12);smoke_exit=cp.returncode;need(smoke_exit==0,"API_SESSION_EXIT")
        finally:
            if cp.poll() is None:
                cp.stdin.close()
                try:cp.wait(timeout=8)
                except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)

def main():
    global p,port,data,phase,cleanup_ok,smoke_started,smoke_count,smoke_exit
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()) is not None,"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1");result["runnerToken"]=attest()
    phase="VERIFY_WINDOWS_TOOLS"
    staged=json.loads(STAGE.read_bytes()); result["toolVersions"]={}
    for name,expected in PIN["sdk"]["tools"].items():
        exe=PG/name; observed=staged["tools"][name]
        need(exe.is_absolute() and observed["bytes"]==expected["bytes"]==exe.stat().st_size and observed["sha256"]==expected["sha256"]==sha(exe) and observed["machine"]=="AMD64","LIVE_TOOL_PIN")
        if name.endswith(".exe"):
            out=invoke(exe,["--version"]).stdout.splitlines()
            need(PIN["pgVersion"] in ("15.20","16.16","17.12","18.7") and out and re.search(r"(?<![0-9])"+re.escape(PIN["pgVersion"])+r"(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
            result["toolVersions"][name]={**observed,"version":out[0],"launchExit":0}
        else:result["libpqByteReadback"]=observed
    phase="LOCAL_CLUSTER_PREFLIGHT"
    need((B/"egress.json").is_file(),"EGRESS_READBACK_REQUIRED")
    e=json.loads((B/"egress.json").read_bytes())
    verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    expected_programs=[str(BIN/x) for x in ("postgres.exe","psql.exe","pg_ctl.exe","initdb.exe")]
    need(verifier(e,expected_programs),"EGRESS_NOT_BOUND")
    result["runnerEgress"]=e
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
        port=PIN["pgPort"];need(type(port) is int and 1024<=port<49152,"DECLARED_LOOPBACK_PORT")
        s.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1);s.bind(("127.0.0.1",port));need(s.getsockname()[1]==port,"DECLARED_LOOPBACK_BIND")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nstatement_timeout = '60s'\nshared_preload_libraries = 'pg_cron,pg_stat_statements'\ncron.database_name = 'postgres'\ncron.use_background_workers = on\nmax_worker_processes = 20\n")
    result["sdkDependencyBefore"]=local_dependency_facts(staged)
    with (W/"postgres.out").open("xb") as stdout,(W/"postgres.err").open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-t",1],4,True).returncode==0:
            break
        time.sleep(.4)
    else:raise ValueError("POSTMASTER_NOT_READY")
    server=own_postmaster();result["postmasterModule"]=required_module(server)
    phase="LOOPBACK_DB"
    info=json.loads(q("postgres","SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,"
        "'encoding',current_setting('server_encoding'),'listen',current_setting('listen_addresses'),"
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'timezone',current_setting('TimeZone'),'preload',current_setting('shared_preload_libraries'),'cronDb',current_setting('cron.database_name'),'cronWorkers',current_setting('cron.use_background_workers')) "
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
    db_checks.update(preload=info["preload"].replace(" ","")=="pg_cron,pg_stat_statements",cronDb=info["cronDb"]=="postgres",cronWorkers=info["cronWorkers"]=="on")
    result["loopbackDbChecks"]=db_checks
    result["loopbackDbFailedChecks"]=[k for k,v in db_checks.items() if not v]
    result["legacyInetTextHadExpectedSlash32"]=info["connectedText"]=="127.0.0.1/32"
    # Do not return arbitrary unexpected addresses in the failure receipt.
    need(all(db_checks.values()),"SERVER_VERSION_SETTINGS")
    result["cluster"]={**{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}
    phase="STAGED_PACKAGE_AND_PGFR_ANALYZE"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname IN ('pgfr_analyze','pgfr_record','pg_cron','pg_stat_statements')")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_PGFR_ANALYZE_API"
    pgfr_analyze_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["sdkDependencyAfter"]=local_dependency_facts(staged);need(result["sdkDependencyAfter"]==result["sdkDependencyBefore"],"SDK_DEPENDENCY_CHANGED")
    result["newBuildClosure"]="ACTUAL_NEW_PACKAGE_RUNTIME_OBSERVED_NOT_FORMAL";result["status"]="PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SMOKE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SMOKE_INCOMPLETE") if smoke_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
    # Keep only a bounded typed SQLSTATE and digest, never raw log text.
    err=W/"api.stderr"
    if err.is_file():
        b=err.read_bytes();result["apiStderrSha256"]=hashlib.sha256(b).hexdigest()
        m=re.search(rb"(?m)^(?:[^\r\n]*?: )?ERROR: +([0-9A-Z]{5}):",b)
        result["firstSqlState"]=m.group(1).decode("ascii") if m else None
finally:
    result["phase"]=phase
    try:
        if p is not None:
            own_postmaster()
            tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
            p.wait(timeout=10);cleanup_ok=p.returncode==0 and not (data/"postmaster.pid").exists()
        else:cleanup_ok=True
    except Exception:cleanup_ok=False
    credential_ok=False
    try:
        for n in ("pgpass","initpass"):
            f=W/n
            if f.exists():f.unlink()
        credential_ok=all(not (W/n).exists() for n in ("pgpass","initpass"))
    except OSError:credential_ok=False
    result["credentialFilesRemoved"]=credential_ok
    cleanup_ok=cleanup_ok and credential_ok
    result.update(smokeStarted=smoke_started,actualRepresentativeSmokeRan=smoke_started,launchCount=smoke_count,smokeExit=smoke_exit,
                  upstreamFullSuiteRan=False,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):result["status"]="SMOKE_INCOMPLETE"
    (W/"work-facts.json").write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
