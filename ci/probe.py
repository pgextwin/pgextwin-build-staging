"""Exercise only the exact retained timeseries package and exact F07 dependencies inside one LocalService cluster."""
import hashlib,json,os,queue,re,runpy,secrets,socket,subprocess,threading,time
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
SQL_USER="timeseries18_admin"

def need(ok,reason):
    if not ok:
        raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def psql_failure_fact(message, code):
    # Bounded classification only; never emit error text or query text.
    states=re.findall(r"(?m)^(?:ERROR|FATAL|PANIC):\s*([0-9A-Z]{5}):",message[:65536])
    return {"exitCode":code,"sqlstates":states[:8]}

def invoke(exe,args,timeout=20,allow=False):
    r=subprocess.run([str(exe),*map(str,args)],env=env,cwd=W,
                     stdin=subprocess.DEVNULL,capture_output=True,encoding="utf-8",errors="replace",timeout=timeout)
    if not allow and r.returncode!=0 and Path(exe).stem.lower()=="psql":result["lastPsqlFailure"]=psql_failure_fact(r.stderr,r.returncode)
    need(allow or r.returncode==0,"TOOL_EXIT_"+re.sub(r"[^A-Z0-9_]","_",Path(exe).stem.upper()))
    return r

def tool(name,args,timeout=20,allow=False):
    return invoke(BIN/(name+".exe"),args,timeout,allow)

def attest(pid=0):
    s=(B/"pwsh.txt").read_text().strip()
    t=json.loads(invoke(s,["-NoProfile","-NonInteractive","-File",B/"attest.ps1","-OwnedPid",pid],25).stdout)
    need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True and (pid==0 or t.get("pid")==pid),"TOKEN_OR_PID")
    return t

def psql_args(db,user=SQL_USER):
    return ["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-v","VERBOSITY=verbose","-h","127.0.0.1","-p",str(port),"-U",user,"-d",db]

def q(db,sql):
    return tool("psql",psql_args(db)+["-c",sql]).stdout.strip()

def own_postmaster():
    pid_file=data/"postmaster.pid"
    r=pid_file.read_text().splitlines()
    need(len(r)>3 and int(r[0])==p.pid and int(r[3])==port and p.poll() is None,"OWNED_SERVER_PID")
    return attest(p.pid)

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

def start_server(label):
    global p,suite_started,suite_started_count
    need(p is None and not (data/"postmaster.pid").exists(),"FRESH_POSTMASTER_START")
    with (W/(label+".stdout")).open("xb") as stdout,(W/(label+".stderr")).open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-U",SQL_USER,"-d","postgres","-t",1],4,True).returncode==0:
            break
        time.sleep(.4)
    else:raise ValueError("POSTMASTER_NOT_READY")
    return own_postmaster()

def stop_server():
    global p
    need(p is not None,"OWNED_SERVER_MISSING");own_postmaster()
    tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
    p.wait(timeout=10)
    need(p.returncode==0 and not (data/"postmaster.pid").exists(),"NORMAL_STOP_FAILED")
    p=None

def read_cluster(server):
    info=json.loads(q("postgres","SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,"
        "'encoding',current_setting('server_encoding'),'listen',current_setting('listen_addresses'),"
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),"
        "'pgStart',extract(epoch FROM pg_postmaster_start_time())::text, 'preload',current_setting('shared_preload_libraries')) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname=current_database()"))
    checks={"serverVersionNum":info["n"]==PIN["serverVersionNum"],"serverVersion":info["version"].split()[0]==PIN["pgVersion"],
        "ownedDataDirectory":Path(info["data"]).resolve()==data,"collateC":info["collate"]=="C","ctypeC":info["ctype"]=="C",
        "encodingUTF8":info["encoding"]=="UTF8","listenLoopbackOnly":info["listen"]=="127.0.0.1",
        "connectedLoopbackOnly":info["connected"]=="127.0.0.1"}
    need(all(checks.values()),"SERVER_VERSION_SETTINGS")
    return {**info,"checks":checks,"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}

def fixed_members():
    specs={"timeseries":PIN,**PIN["dependencies"]}
    for spec in specs.values():
        for n in spec["install"]:
            f=PG/n;x=spec["innerMembers"][n]
            need(f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LIVE_MEMBER_PIN")


def dependency_facts(staged):
    x=staged["localSdkLibpq"];f=BIN/"libpq.dll"
    need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LOCAL_SDK_LIBPQ_PIN")
    return {"bytes":f.stat().st_size,"sha256":sha(f)}

def required_cron_module(t):
    dll="lib/pg_cron.dll";expected=PIN["dependencies"]["pg_cron"]["innerMembers"][dll]
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_PG_CRON_MODULE")
    return t

class Session:
    def __init__(self,name,user=SQL_USER):
        self.err=(W/(name+".stderr")).open("xb")
        self.proc=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres",user)],cwd=W,env=env,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err,text=True,encoding="utf-8")
        self.lines=queue.Queue()
        def receive():
            for line in self.proc.stdout:self.lines.put(line.rstrip("\r\n"))
            self.lines.put(None)
        threading.Thread(target=receive,daemon=True).start()
    def send(self,text):
        need(self.proc.poll() is None,"SESSION_ENDED")
        self.proc.stdin.write(text.rstrip()+"\n");self.proc.stdin.flush()
    def one(self,timeout=20):
        row=self.lines.get(timeout=timeout);need(row is not None,"SESSION_ENDED");return row
    def query(self,text):
        self.send(text);return self.one()
    def close(self,normal=False):
        try:
            if self.proc.poll() is None:
                if normal:self.send("\\q")
                else:self.proc.stdin.close()
                try:self.proc.wait(timeout=8)
                except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=8)
            if normal:need(self.proc.returncode==0,"SESSION_EXIT")
        finally:self.err.close()

def main():
    global p,port,data,phase,cleanup_ok,suite_started,suite_started_count,suite_exit
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()) is not None,"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1")
    result["runnerToken"]=attest()
    phase="VERIFY_WINDOWS_TOOLS"
    staged=json.loads(STAGE.read_bytes())
    result["toolVersions"]={}
    for name in ("psql","postgres","pg_ctl","initdb","pg_isready"):
        exe=BIN/(name+".exe"); expected=staged["tools"]["bin/"+exe.name]
        need(exe.is_absolute() and exe.stat().st_size==expected["bytes"] and sha(exe)==expected["sha256"],"LIVE_TOOL_PIN")
        out=invoke(exe,["--version"]).stdout.splitlines()
        need(out and re.search(r"(?<![0-9])"+re.escape(PIN["pgVersion"])+r"(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
        result["toolVersions"][name]={**expected,"version":out[0],"launchExit":0}
    phase="LOCAL_CLUSTER_PREFLIGHT"
    need((B/"egress.json").is_file(),"EGRESS_READBACK_REQUIRED")
    e=json.loads((B/"egress.json").read_bytes())
    verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    expected_programs=[str(BIN/(n+".exe")) for n in ("postgres","psql","pg_ctl","initdb")]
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_cron'\ncron.database_name = 'postgres'\ncron.use_background_workers = on\ncron.log_run = on\ncron.max_running_jobs = 1\nmax_worker_processes = 20\ntimezone = 'UTC'\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="CURRENT_TIMESERIES_PRELOAD"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_cron","PG_CRON_PRELOAD_ONLY")
    result["postmasterCronModule"]=required_cron_module(server)
    suite_started=True;suite_started_count=1
    phase="CREATE_CURRENT_EXTENSIONS_AND_INACTIVE_OWN_JOBS"
    q("postgres","BEGIN; CREATE EXTENSION pg_partman; CREATE EXTENSION pg_cron; CREATE EXTENSION timeseries; DO $f$ BEGIN PERFORM cron.alter_job(jobid, active := false) FROM cron.job WHERE jobname IN ('partman-maintenance','timeseries-compression'); END; $f$; COMMIT;")
    api=json.loads(q("postgres","SELECT json_build_object('timeseries',(SELECT extversion FROM pg_extension WHERE extname='timeseries'),'pg_partman',(SELECT extversion FROM pg_extension WHERE extname='pg_partman'),'pg_cron',(SELECT extversion FROM pg_extension WHERE extname='pg_cron'),'cronDatabase',current_setting('cron.database_name'),'backgroundWorkers',current_setting('cron.use_background_workers'),'logRun',current_setting('cron.log_run'),'maxRunning',current_setting('cron.max_running_jobs'),'utcDay',current_date::text);"))
    need(all(api[k]==v for k,v in {"timeseries":"0.2.1","pg_partman":"5.5.1","pg_cron":"1.6","cronDatabase":"postgres","backgroundWorkers":"on","logRun":"on","maxRunning":"1"}.items()),"CURRENT_EXACT_DEPENDENCY_APIS")
    result["currentApi"]=api
    def jobs_now():
        return json.loads(q("postgres","SELECT COALESCE(json_agg(json_build_object('jobId',jobid,'name',jobname,'schedule',schedule,'command',command,'database',database,'username',username,'active',active) ORDER BY jobname),'[]'::json) FROM cron.job;"))
    jobs=jobs_now()
    need(len(jobs)==2 and {x["name"] for x in jobs}=={"partman-maintenance","timeseries-compression"} and all(not x["active"] and x["database"]=="postgres" and x["username"]==SQL_USER for x in jobs),"OWN_INACTIVE_REGISTERED_JOB_ROSTER")
    maintenance=next(x for x in jobs if x["name"]=="partman-maintenance")
    jobid=maintenance["jobId"]
    need(isinstance(jobid,int) and jobid>0 and maintenance["schedule"]=="@hourly" and maintenance["command"]=="SELECT run_maintenance();","EXACT_UPSTREAM_JOB_COMMAND")
    result["registeredJobs"]=jobs
    phase="OWN_CURRENT_AND_OLD_PARTITIONS"
    session=None;normal=False;enabled=False
    try:
        session=Session("timeseries-owned")
        session.send("CREATE SCHEMA tsdiag; CREATE TABLE tsdiag.measurements(ts timestamptz NOT NULL,id integer NOT NULL,val integer NOT NULL) PARTITION BY RANGE(ts);")
        session.query("SELECT enable_ts_table('tsdiag.measurements',partition_duration := INTERVAL '1 day',partition_lead_time := INTERVAL '2 days',initial_table_start := date_trunc('day',now())-INTERVAL '5 days');")
        session.send("INSERT INTO tsdiag.measurements VALUES (date_trunc('day',now())-INTERVAL '4 days'+INTERVAL '12 hours',1,10),(date_trunc('day',now())+INTERVAL '12 hours',2,20);")
        def state():
            return json.loads(session.query("SELECT json_build_object('rows',COALESCE((SELECT json_agg(json_build_object('id',id,'val',val,'partition',tableoid::oid::bigint,'utcDay',to_char(ts AT TIME ZONE 'UTC','YYYY-MM-DD')) ORDER BY id) FROM tsdiag.measurements),'[]'::json),'attached',COALESCE((SELECT json_agg(inhrelid::bigint ORDER BY inhrelid::bigint) FROM pg_inherits WHERE inhparent='tsdiag.measurements'::regclass),'[]'::json));"))
        before=state()
        need(len(before["rows"])==2 and [(x["id"],x["val"]) for x in before["rows"]]==[(1,10),(2,20)] and all(x["partition"] in before["attached"] for x in before["rows"]) and before["rows"][0]["partition"]!=before["rows"][1]["partition"],"DISTINCT_ACTUAL_OLD_AND_CURRENT_PARTITIONS")
        old_oid=before["rows"][0]["partition"];current_oid=before["rows"][1]["partition"]
        need(isinstance(old_oid,int) and 0<old_oid<=4294967295 and isinstance(current_oid,int) and 0<current_oid<=4294967295,"OWNED_PARTITION_OIDS")
        result["before"]=before
        session.query("SELECT set_ts_retention_policy('tsdiag.measurements',INTERVAL '2 days');")
        cfg=json.loads(session.query("SELECT json_build_object('retention',(SELECT retention_duration::text FROM ts_config WHERE table_id='tsdiag.measurements'::regclass),'partmanRetention',(SELECT retention::text FROM part_config WHERE parent_table='tsdiag.measurements'),'keepTable',(SELECT retention_keep_table FROM part_config WHERE parent_table='tsdiag.measurements'),'automaticMaintenance',(SELECT automatic_maintenance FROM part_config WHERE parent_table='tsdiag.measurements'));"))
        need(cfg=={"retention":"2 days","partmanRetention":"2 days","keepTable":True,"automaticMaintenance":"on"},"CURRENT_RETENTION_POLICY_AND_DEFAULT_KEEP")
        # The upstream's default keeps the detached relation, so require exact
        # parent membership/row semantics; do not claim physical deletion.
        result["retentionPolicy"]=cfg
        pid=int(session.query("SELECT pg_backend_pid();"));need(pid>0 and pid!=p.pid,"ACTUAL_SQL_BACKEND")
        # The owned SQL backend already inherits pg_cron preload; actual
        # maintenance itself is the scheduler's separately reported job PID.
        beforeModule=required_cron_module(attest(pid));result["loadedBefore"]=beforeModule
        need(q("postgres",f"SELECT count(*) FROM cron.job_run_details WHERE jobid={jobid};")=="0","NO_PRIOR_JOB_RUN")
        phase="ACTUAL_REGISTERED_CRON_MAINTENANCE"
        activation=float(q("postgres","SELECT extract(epoch FROM clock_timestamp());"))
        # Only the existing, exact upstream registered job is accelerated
        # temporarily in this owned disposable cluster. No command edit,
        # manual run_maintenance invocation, OS clock change or compression.
        q("postgres",f"SELECT cron.alter_job({jobid},schedule := '5 seconds',active := true);")
        enabled=True
        active=jobs_now();m=next(x for x in active if x["jobId"]==jobid)
        need(m=={**maintenance,"schedule":"5 seconds","active":True} and all(not x["active"] for x in active if x["jobId"]!=jobid),"ONLY_FIXED_MAINTENANCE_JOB_ACTIVATED")
        result["diagnosticJob"]=m;result["activationEpoch"]=activation;result["clockModified"]=False
        deadline=time.monotonic()+55
        def history():
            return json.loads(q("postgres",f"SELECT COALESCE(json_agg(json_build_object('runId',runid,'jobId',jobid,'pid',job_pid,'database',database,'username',username,'command',command,'status',status,'startEpoch',extract(epoch FROM start_time),'finished',end_time IS NOT NULL) ORDER BY runid),'[]'::json) FROM cron.job_run_details WHERE jobid={jobid};"))
        completed=[]
        while time.monotonic()<deadline:
            rows=history()
            need(not any(x["status"]=="failed" for x in rows),"ACTUAL_MAINTENANCE_WORKER_FAILED")
            completed=[x for x in rows if x["status"]=="succeeded" and x["finished"]]
            if completed:break
            time.sleep(.3)
        need(bool(completed),"ACTUAL_MAINTENANCE_WORKER_TIMEOUT")
        q("postgres",f"SELECT cron.alter_job({jobid},active := false);");enabled=False
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            rows=history()
            if rows and all(x["finished"] for x in rows):break
            time.sleep(.2)
        need(rows and all(x["finished"] and x["status"]=="succeeded" and isinstance(x["pid"],int) and x["pid"]>0 and x["pid"]!=pid and x["database"]=="postgres" and x["username"]==SQL_USER and x["command"]==maintenance["command"] and x["startEpoch"]>=activation for x in rows),"ACTUAL_COMPLETED_MAINTENANCE_JOB_HISTORY")
        need(all(not x["active"] for x in jobs_now()),"ALL_OWN_JOBS_DISABLED")
        result["maintenanceHistory"]=rows
        phase="ACTUAL_RETENTION_AFTER_WORKER"
        after=state()
        need(after["rows"]==[before["rows"][1]] and current_oid in after["attached"] and old_oid not in after["attached"],"ACTUAL_OLD_PARTITION_DETACHED_CURRENT_DATA_PRESERVED")
        retained=json.loads(session.query(f"SELECT json_build_object('oldRelationRetained',EXISTS(SELECT 1 FROM pg_class WHERE oid={old_oid}::oid),'oldNoParent',NOT EXISTS(SELECT 1 FROM pg_inherits WHERE inhrelid={old_oid}::oid),'currentStillAttached',EXISTS(SELECT 1 FROM pg_inherits WHERE inhrelid={current_oid}::oid AND inhparent='tsdiag.measurements'::regclass));"))
        need(retained=={"oldRelationRetained":True,"oldNoParent":True,"currentStillAttached":True},"DEFAULT_RETAIN_RELATION_NOT_PHYSICAL_DROP")
        result["after"]=after;result["retentionBoundary"]=retained
        result["actualUtcDayAfter"]=session.query("SELECT current_date::text;")
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"SQL_BACKEND_CHANGED")
        afterModule=required_cron_module(attest(pid));need(afterModule==beforeModule,"CRON_MODULE_CHANGED")
        result["loadedAfter"]=afterModule
        normal=True
    finally:
        if enabled:q("postgres",f"SELECT cron.alter_job({jobid},active := false);")
        if session is not None:
            session.close(normal)
            if not normal:
                errfile=W/"timeseries-owned.stderr"
                if errfile.is_file():
                    with errfile.open("rb") as ef:
                        result["sessionFailure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","SELECT cron.unschedule('partman-maintenance'); SELECT cron.unschedule('timeseries-compression');")
    need(q("postgres","SELECT count(*) FROM cron.job;")=="0","OWN_CRON_JOBS_REMOVED")
    q("postgres","DROP SCHEMA tsdiag CASCADE; DROP EXTENSION timeseries; DROP EXTENSION pg_cron; DROP EXTENSION pg_partman;")
    clean=json.loads(q("postgres","SELECT json_build_object('schemaAbsent',to_regnamespace('tsdiag') IS NULL,'extensionsAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname IN ('timeseries','pg_cron','pg_partman')));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    pgpass.unlink()
    result["credentialFileRemoved"]=not pgpass.exists()
    need(result["credentialFileRemoved"],"PRIVATE_CREDENTIAL_CLEANUP")
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])+sum(len(d["install"]) for d in PIN["dependencies"].values())
    result["targetInstallMembersMatched"]=len(PIN["install"])
    result["dependencyInstallMembersMatched"]={n:len(d["install"]) for n,d in PIN["dependencies"].items()}
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_REGISTERED_TIMESERIES_RETENTION_WORKER"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        cred=W/"pgpass"
        if cred.exists():cred.unlink()
        result["credentialFileRemovedFinal"]=not cred.exists()
    except Exception:
        result["credentialFileRemovedFinal"]=False
    try:
        if p is not None:stop_server()
        cleanup_ok=p is None and (not (data/"postmaster.pid").exists() if "data" in globals() else True)
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if (not cleanup_ok or not result["credentialFileRemovedFinal"]) and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","timeseries-owned.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
