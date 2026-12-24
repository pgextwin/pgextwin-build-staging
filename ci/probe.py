"""Exercise only the exact retained pg_stat_monitor package inside one LocalService cluster."""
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
SQL_USER="statmonitor16_admin"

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_STAT_MONITOR_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_stat_monitor'\npg_stat_monitor.pgsm_bucket_time = 5\npg_stat_monitor.pgsm_max_buckets = 8\ncompute_query_id = on\nmax_parallel_workers_per_gather = 0\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="PRELOAD_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_stat_monitor","STAT_MONITOR_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    phase="CURRENT_API_AND_BUCKET_SETTINGS"
    q("postgres","CREATE EXTENSION pg_stat_monitor; CREATE ROLE statmonitor_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE TABLE public.pgextwin_mon_probe(id integer); INSERT INTO public.pgextwin_mon_probe SELECT g FROM generate_series(1,7) g; ANALYZE public.pgextwin_mon_probe;")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_stat_monitor'),'binaryVersion',pg_stat_monitor_version(),'bucketSeconds',(SELECT setting::int FROM pg_settings WHERE name='pg_stat_monitor.pgsm_bucket_time'),'maxBuckets',(SELECT setting::int FROM pg_settings WHERE name='pg_stat_monitor.pgsm_max_buckets'),'queryIdMode',current_setting('compute_query_id'),'roleOrdinary',NOT (SELECT rolsuper FROM pg_roles WHERE rolname='statmonitor_reader'),'resetDenied',NOT has_function_privilege('statmonitor_reader','public.pg_stat_monitor_reset()','EXECUTE'),'adminOid',(SELECT oid FROM pg_roles WHERE rolname=current_user),'dbOid',(SELECT oid FROM pg_database WHERE datname=current_database()));"))
    need(api["version"]=="2.4" and "2.4" in api["binaryVersion"] and api["bucketSeconds"]==5 and api["maxBuckets"]==8 and api["queryIdMode"]=="on" and api["roleOrdinary"] and api["resetDenied"],"CURRENT_API_BUCKET_CONFIGURATION")
    result["currentApi"]=api
    # All measured data are from this single disposable cluster and the literal owned table/query.
    roster_sql="SELECT coalesce(json_agg(json_build_object('app',application_name,'bucket',bucket,'epoch',extract(epoch from bucket_start_time)::float8,'done',bucket_done,'userid',userid,'dbid',dbid,'client',host(client_ip),'qid',queryid::text,'calls',calls,'rows',rows,'relations',relations,'responseCalls',resp_calls) ORDER BY bucket_start_time,application_name),'[]'::json) FROM pg_stat_monitor WHERE query LIKE '%pgextwin_mon_probe%' AND application_name IN ('pgextwin_mon_a','pgextwin_mon_b') AND queryid<>0"
    def roster():
        return json.loads(q("postgres",roster_sql))
    def calls_by_app(rows,app):
        return sum(x["calls"] for x in rows if x["app"]==app)
    session=None;normal=False
    try:
        session=Session("monitor-probe")
        pid=int(session.query("SELECT pg_backend_pid();"));need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
        before=required_module(attest(pid));result["loadedBefore"]=before
        phase="REAL_APPLICATION_A_COUNTS"
        q("postgres","SELECT pg_stat_monitor_reset();")
        session.send("SET application_name='pgextwin_mon_a';")
        sql="SELECT count(*) FROM public.pgextwin_mon_probe WHERE id>0;"
        arows=[int(session.query(sql)) for _ in range(2)]
        need(arows==[7,7],"ACTUAL_A_ROWS")
        first=roster();result["firstBucketReadback"]=first
        need(bool(first) and calls_by_app(first,"pgextwin_mon_a")==2 and calls_by_app(first,"pgextwin_mon_b")==0 and all(x["epoch"]>0 for x in first),"ACTUAL_A_CALLS")
        # Use the observed bucket epoch and genuine database clock, never synthetic timestamps.
        phase="REAL_BUCKET_ROLLOVER"
        latest=max(x["epoch"] for x in first)
        deadline=time.monotonic()+12
        while time.monotonic()<deadline:
            now=float(q("postgres","SELECT extract(epoch from clock_timestamp());"))
            if now>=latest+api["bucketSeconds"]+0.5:break
            time.sleep(0.3)
        else:raise ValueError("REAL_BUCKET_INTERVAL_NOT_REACHED")
        result["observedBucketRollover"]={"firstLatestEpoch":latest,"realClockEpoch":now,"clockModified":False}
        phase="REAL_APPLICATION_B_AND_GROUPING"
        session.send("SET application_name='pgextwin_mon_b';")
        brows=[int(session.query(sql)) for _ in range(3)]
        need(brows==[7,7,7],"ACTUAL_B_ROWS")
        measured=roster();result["actualStats"]=measured;result["actualRows"]={"appA":arows,"appB":brows}
        a=[x for x in measured if x["app"]=="pgextwin_mon_a"]
        b=[x for x in measured if x["app"]=="pgextwin_mon_b"]
        need(bool(a) and bool(b) and calls_by_app(measured,"pgextwin_mon_a")==2 and calls_by_app(measured,"pgextwin_mon_b")==3,"EXACT_APP_CALL_COUNTS")
        need(min(x["epoch"] for x in b)>max(x["epoch"] for x in a) and all(x["done"] is True for x in a),"REAL_DISTINCT_FINISHED_BUCKETS")
        need(len({x["qid"] for x in measured})==1 and all(x["userid"]==api["adminOid"] and x["dbid"]==api["dbOid"] and x["client"]=="127.0.0.1" and x["rows"]==x["calls"] and any("pgextwin_mon_probe" in r for r in (x["relations"] or [])) for x in measured),"QUERY_IDENTITY_AND_RELATION_COUNTERS")
        # For each directly observed bucket/query pair compare the real per-query histogram API.
        phase="EXACT_HISTOGRAM_COUNTS"
        hist=[]
        for bucket,qid in sorted({(int(x["bucket"]),int(x["qid"])) for x in measured}):
            same=[x for x in measured if int(x["bucket"])==bucket and int(x["qid"])==qid]
            expected=sum(x["calls"] for x in same)
            need(0<=bucket<=2147483647 and -(1<<63)<=qid<(1<<63),"HISTOGRAM_ID_BOUNDS")
            need(all(x["responseCalls"] and sum(int(n) for n in x["responseCalls"])==x["calls"] and all(int(n)>=0 for n in x["responseCalls"]) for x in same),"EXACT_RESPONSE_BUCKET_COUNTS")
            rows=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('range',h.range,'freq',h.freq,'barLength',length(h.bar))),'[]'::json) FROM histogram({bucket}::integer,{qid}::bigint) AS h(range text,freq integer,bar text);"))
            need(bool(rows) and all(x["range"] and x["freq"]>=0 and 0<=x["barLength"]<=30 for x in rows) and sum(x["freq"] for x in rows)==expected,"HISTOGRAM_MATCHES_ACTUAL_CALLS")
            hist.append({"bucket":bucket,"queryid":str(qid),"expectedCalls":expected,"actualFrequency":sum(x["freq"] for x in rows),"ranges":len(rows),"observedHistogram":rows})
        result["histograms"]=hist
        phase="ORDINARY_RESET_PERMISSION"
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE statmonitor_reader; SELECT pg_stat_monitor_reset();"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"RESET_PRIVILEGE")
        result["ordinaryReset"]={"sqlstate":"42501","mode":"SET ROLE, not separate LOGIN"}
        phase="ADMIN_RESET"
        q("postgres","SELECT pg_stat_monitor_reset();")
        # The observer does not execute the measured workload or use either measured app name.
        need(roster()==[],"RESET_NOT_CLEARED")
        result["adminResetCleared"]=True
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==before,"LIVE_STAT_MONITOR_MODULE_CHANGED")
        result["loadedAfter"]=after
        normal=True
    finally:
        if session is not None:
            session.close(normal)
            if not normal:
                errfile=W/"monitor-probe.stderr"
                if errfile.is_file():
                    with errfile.open("rb") as ef:
                        result["sessionFailure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgextwin_mon_probe; DROP ROLE statmonitor_reader; DROP EXTENSION pg_stat_monitor;")
    clean=json.loads(q("postgres","SELECT json_build_object('roleAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='statmonitor_reader'),'tableAbsent',to_regclass('public.pgextwin_mon_probe') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_stat_monitor'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_STAT_MONITOR_ACTUAL_BUCKETS_HISTOGRAM_AND_RESET"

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
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","monitor-probe.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
