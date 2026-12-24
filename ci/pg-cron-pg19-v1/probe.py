"""Exercise only the exact retained pg_cron package inside one LocalService cluster."""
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
SQL_USER="cron19_admin"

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

def psql_args(db):
    return ["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-v","VERBOSITY=verbose","-h","127.0.0.1","-p",str(port),"-U",SQL_USER,"-d",db]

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
    for n in PIN["install"]:
        f=PG/n; x=PIN["innerMembers"][n]
        need(f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LIVE_MEMBER_PIN")


def dependency_facts(staged):
    x=staged["localSdkLibpq"];f=BIN/"libpq.dll"
    need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LOCAL_SDK_LIBPQ_PIN")
    return {"bytes":f.stat().st_size,"sha256":sha(f)}
def required_module(t):
    dll=PIN["install"][0];expected=PIN["innerMembers"][dll]
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_CRON_MODULE")
    return t

class Session:
    def __init__(self,name):
        self.err=(W/(name+".stderr")).open("xb")
        self.proc=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres")],cwd=W,env=env,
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_cron'\ncron.database_name = 'postgres'\ncron.use_background_workers = on\ncron.log_run = on\ncron.max_running_jobs = 2\nmax_worker_processes = 20\ncron.timezone = 'GMT'\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="PRELOAD_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_cron","CRON_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    phase="CURRENT_API_AND_OWNED_DATABASES"
    q("postgres","CREATE EXTENSION pg_cron; CREATE ROLE cron_probe_owner LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE ROLE cron_probe_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; GRANT USAGE ON SCHEMA cron TO cron_probe_owner,cron_probe_reader;")
    q("postgres","CREATE DATABASE pgextwin_cron_target;")
    for db in ("postgres","pgextwin_cron_target"):
        q(db,"CREATE TABLE public.pgextwin_cron_probe(marker text, db text, actor text, worker_pid integer, happened timestamptz); ALTER TABLE public.pgextwin_cron_probe OWNER TO cron_probe_owner;")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_cron'),'database',current_setting('cron.database_name'),'backgroundWorkers',current_setting('cron.use_background_workers')::boolean,'logRun',current_setting('cron.log_run')::boolean,'maxJobs',current_setting('cron.max_running_jobs')::int,'maxWorkers',current_setting('max_worker_processes')::int,'timezone',current_setting('cron.timezone'),'ownerLocalOnly',(SELECT rolcanlogin AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls) AND rolpassword IS NULL FROM pg_authid WHERE rolname='cron_probe_owner'),'readerOrdinary',(SELECT NOT (rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls) FROM pg_roles WHERE rolname='cron_probe_reader'),'readerScheduleDenied',NOT has_function_privilege('cron_probe_reader','cron.schedule_in_database(text,text,text,text,text,boolean)','EXECUTE'));"))
    need(api=={"version":"1.6","database":"postgres","backgroundWorkers":True,"logRun":True,"maxJobs":2,"maxWorkers":20,"timezone":"GMT","ownerLocalOnly":True,"readerOrdinary":True,"readerScheduleDenied":True},"CURRENT_CRON_API_SETTINGS")
    result["currentApi"]=api
    # Worker role has LOGIN metadata needed by pg_cron, no password and no
    # elevated privileges. Workers use internal database connections only.
    session=None;normal=False
    try:
        session=Session("cron-probe")
        pid=int(session.query("SELECT pg_backend_pid();"));need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
        before=required_module(attest(pid));result["loadedBefore"]=before
        phase="ACTUAL_INACTIVE_CROSS_DATABASE_JOBS"
        jobs={}
        markers={"postgres":"local_owned","pgextwin_cron_target":"target_owned"}
        for db,marker in markers.items():
            # Closed literal SQL only, confined to our own table and database.
            command=f"INSERT INTO public.pgextwin_cron_probe VALUES ('{marker}',current_database(),current_user,pg_backend_pid(),clock_timestamp())"
            schedule_sql=f"SELECT cron.schedule_in_database('pgextwin_{marker}','2 seconds',$cmd$"+command+f"$cmd$,'{db}','cron_probe_owner',false);"
            jid=int(q("postgres",schedule_sql))
            need(jid>0 and jid not in jobs.values(),"JOB_IDENTITY")
            jobs[db]=jid
        ida,idb=jobs["postgres"],jobs["pgextwin_cron_target"]
        def roster():
            return json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('id',jobid,'db',database,'actor',username,'active',active,'name',jobname,'schedule',schedule) ORDER BY jobid),'[]'::json) FROM cron.job WHERE jobid IN ({ida},{idb});"))
        def history():
            return json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('id',jobid,'runid',runid,'pid',job_pid,'db',database,'actor',username,'status',status,'message',return_message,'start',extract(epoch from start_time)::float8,'end',extract(epoch from end_time)::float8) ORDER BY runid),'[]'::json) FROM cron.job_run_details WHERE jobid IN ({ida},{idb});"))
        def actual_rows(db):
            return json.loads(q(db,"SELECT coalesce(json_agg(json_build_object('marker',marker,'db',db,'actor',actor,'pid',worker_pid,'epoch',extract(epoch from happened)::float8) ORDER BY happened,worker_pid),'[]'::json) FROM public.pgextwin_cron_probe;"))
        initial=roster();result["inactiveJobs"]=initial
        need(len(initial)==2 and all(x["id"]==jobs[x["db"]] and x["actor"]=="cron_probe_owner" and x["active"] is False and x["name"]=="pgextwin_"+markers[x["db"]] and x["schedule"]=="2 seconds" for x in initial),"ACTUAL_SCHEDULE_METADATA")
        need(history()==[] and all(actual_rows(db)==[] for db in markers),"INACTIVE_JOB_NO_EXECUTION")
        phase="ACTUAL_ORDINARY_RLS_AND_SCHEDULE_DENIAL"
        def rls(role):
            return json.loads(q("postgres",f"SET ROLE {role}; SELECT json_build_object('role',current_user,'jobs',(SELECT count(*) FROM cron.job WHERE jobid IN ({ida},{idb})),'history',(SELECT count(*) FROM cron.job_run_details WHERE jobid IN ({ida},{idb})));"))
        owner=rls("cron_probe_owner");reader=rls("cron_probe_reader")
        need(owner=={"role":"cron_probe_owner","jobs":2,"history":0} and reader=={"role":"cron_probe_reader","jobs":0,"history":0},"ACTUAL_JOB_RLS")
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE cron_probe_reader; SELECT cron.schedule_in_database('pgextwin_denied','2 seconds','SELECT 1','postgres','cron_probe_reader',false);"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr and q("postgres","SELECT count(*) FROM cron.job;")=="2","ACTUAL_SCHEDULE_PERMISSION")
        result["initialRoleVisibility"]={"owner":owner,"unrelatedReader":reader,"deniedSqlstate":"42501"}
        phase="REAL_BACKGROUND_WORKER_JOBS"
        for jid in (ida,idb):q("postgres",f"SELECT cron.alter_job({jid},active := true);")
        active=roster();need(len(active)==2 and all(x["active"] for x in active),"JOB_ENABLE_READBACK")
        result["enabledJobs"]=active
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            hp=history();rows={db:actual_rows(db) for db in markers}
            result["lastHistory"]=hp;result["lastRows"]=rows
            completed=[x for x in hp if x["status"]=="succeeded"]
            if all(sum(x["id"]==jobs[db] for x in completed)>=2 and len(rows[db])>=2 for db in markers):break
            need(not any(x["status"]=="failed" for x in hp),"REAL_JOB_EXECUTION_FAILURE")
            time.sleep(.4)
        else:raise ValueError("REAL_MULTIDB_JOB_TIMEOUT")
        phase="DEACTIVATE_AND_SETTLE"
        for jid in (ida,idb):q("postgres",f"SELECT cron.alter_job({jid},active := false);")
        inactive=roster();need(len(inactive)==2 and all(not x["active"] for x in inactive),"JOB_DEACTIVATE_READBACK")
        result["deactivatedJobs"]=inactive
        # Allow one scheduler interval to consume its invalidation, then
        # wait until no owned run remains in progress; do not kill any worker.
        time.sleep(2.5)
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            hp=history()
            if hp and all(x["status"] in ("succeeded","failed") and x["end"] is not None for x in hp):break
            time.sleep(.35)
        else:raise ValueError("OWNED_JOBS_DID_NOT_DRAIN")
        rows={db:actual_rows(db) for db in markers}
        result["settledHistory"]=hp;result["settledRows"]=rows
        need(len(hp)==len({x["runid"] for x in hp}) and all(x["status"]=="succeeded" and x["message"]=="INSERT 0 1" and x["actor"]=="cron_probe_owner" and x["id"]==jobs[x["db"]] and x["start"]>0 and x["end"]>=x["start"] and x["pid"]>0 for x in hp),"EXACT_SUCCESSFUL_JOB_HISTORY")
        for db,rr in rows.items():
            hh=[x for x in hp if x["db"]==db]
            need(len(rr)==len(hh) and len(rr)>=2,"EXACT_HISTORY_ROW_COUNTS")
            need(all(x["marker"]==markers[db] and x["db"]==db and x["actor"]=="cron_probe_owner" and x["pid"]>0 for x in rr),"REAL_EXECUTING_DATABASE_AND_ROLE")
            # Match actual database rows to actual worker history PID and time.
            for x in rr:
                observed=[y for y in hh if y["pid"]==x["pid"] and y["start"]<=x["epoch"]<=y["end"]]
                need(len(observed)==1,"REAL_WORKER_PID_AND_HISTORY_WINDOW")
            for y in hh:
                need(sum(x["pid"]==y["pid"] and y["start"]<=x["epoch"]<=y["end"] for x in rr)==1,"EXACT_HISTORY_TO_EXECUTION")
        owner=rls("cron_probe_owner");reader=rls("cron_probe_reader")
        need(owner=={"role":"cron_probe_owner","jobs":2,"history":len(hp)} and reader=={"role":"cron_probe_reader","jobs":0,"history":0},"ACTUAL_HISTORY_RLS")
        result["historyRoleVisibility"]={"owner":owner,"unrelatedReader":reader}
        phase="NO_FURTHER_RUNS_AFTER_DISABLE"
        start=time.monotonic()
        time.sleep(4.5)
        end=time.monotonic();observed=history();after_rows={db:actual_rows(db) for db in markers}
        need(end-start>=4.5 and observed==hp and after_rows==rows,"DEACTIVATION_NO_FURTHER_EXECUTION")
        result["deactivationQuietWindow"]={"elapsedSeconds":end-start,"sameHistory":True,"sameRows":True,"workerRuns":len(hp)}
        phase="UNSCHEDULE_OWNED_JOBS"
        need(all(q("postgres",f"SELECT cron.unschedule({jid});")=="t" for jid in (ida,idb)) and roster()==[],"OWNED_UNSCHEDULE")
        result["unscheduledJobs"]=[ida,idb]
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==before,"LIVE_CRON_MODULE_CHANGED")
        result["loadedAfter"]=after
        normal=True
    finally:
        if session is not None:
            session.close(normal)
            if not normal:
                errfile=W/"cron-probe.stderr"
                if errfile.is_file():
                    with errfile.open("rb") as ef:
                        result["sessionFailure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgextwin_cron_probe; DROP EXTENSION pg_cron;")
    q("postgres","DROP DATABASE pgextwin_cron_target;")
    q("postgres","DROP ROLE cron_probe_owner,cron_probe_reader;")
    clean=json.loads(q("postgres","SELECT json_build_object('rolesAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('cron_probe_owner','cron_probe_reader')),'tableAbsent',to_regclass('public.pgextwin_cron_probe') IS NULL,'databaseAbsent',NOT EXISTS(SELECT 1 FROM pg_database WHERE datname='pgextwin_cron_target'),'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_cron'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_CRON_MULTIDB_REAL_WORKERS_HISTORY_AND_DISABLE"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        if p is not None:stop_server()
        cleanup_ok=p is None and (not (data/"postmaster.pid").exists() if "data" in globals() else True)
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","cron-probe.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
