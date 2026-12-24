"""Exercise only the exact retained pg_store_plans package inside one LocalService cluster."""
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
SQL_USER="storeplans18_admin"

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_STORE_PLANS_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_store_plans'\npg_store_plans.plan_format = 'text'\ncompute_query_id = on\nmax_parallel_workers_per_gather = 0\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="PRELOAD_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_store_plans","STORE_PLANS_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    phase="CURRENT_API_AND_OWNED_FIXTURE"
    q("postgres","CREATE EXTENSION pg_store_plans; CREATE ROLE storeplans_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE TABLE public.pgextwin_sp_probe(id integer); INSERT INTO public.pgextwin_sp_probe SELECT g FROM generate_series(1,200) g; CREATE INDEX pgextwin_sp_probe_idx ON public.pgextwin_sp_probe(id); ANALYZE public.pgextwin_sp_probe;")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_store_plans'),'queryIdMode',current_setting('compute_query_id'),'format',(SELECT setting FROM pg_settings WHERE name='pg_store_plans.plan_format'),'roleOrdinary',NOT (SELECT rolsuper FROM pg_roles WHERE rolname='storeplans_reader'),'resetDenied',NOT has_function_privilege('storeplans_reader','public.pg_store_plans_reset()','EXECUTE'),'adminOid',(SELECT oid FROM pg_roles WHERE rolname=current_user),'dbOid',(SELECT oid FROM pg_database WHERE datname=current_database()));"))
    need(api["version"]=="1.10" and api["queryIdMode"]=="on" and api["format"]=="text" and api["roleOrdinary"] and api["resetDenied"],"CURRENT_API_PLAN_FORMAT")
    result["currentApi"]=api
    def stats_reset_info():
        return json.loads(q("postgres","SELECT json_build_object('statsReset',extract(epoch from stats_reset)::float8,'dealloc',dealloc) FROM pg_store_plans_info;"))
    roster_sql="SELECT coalesce(json_agg(json_build_object('userid',userid,'dbid',dbid,'queryid',queryid::text,'planid',planid::text,'plan',plan,'calls',calls,'rows',rows,'first',extract(epoch from first_call)::float8,'last',extract(epoch from last_call)::float8) ORDER BY calls,planid),'[]'::json) FROM pg_store_plans WHERE calls>0 AND plan LIKE '%pgextwin_sp_probe%' AND queryid<>0"
    def roster():
        return json.loads(q("postgres",roster_sql))
    session=None;normal=False
    try:
        session=Session("store-probe")
        pid=int(session.query("SELECT pg_backend_pid();"));need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
        before=required_module(attest(pid));result["loadedBefore"]=before
        q("postgres","SELECT pg_store_plans_reset();")
        first_reset=stats_reset_info();result["firstReset"]=first_reset
        need(first_reset["statsReset"] and first_reset["statsReset"]>0 and first_reset["dealloc"]>=0,"RESET_INFO_BASELINE")
        # Two actual executions of exactly the same SELECT with a real sequential scan,
        # and three with a real index scan, using only an owned table and index.
        phase="ACTUAL_SEQUENTIAL_PLAN"
        session.send("SET enable_seqscan=on; SET enable_indexscan=off; SET enable_indexonlyscan=off; SET enable_bitmapscan=off;")
        sql="SELECT id FROM public.pgextwin_sp_probe WHERE id=17;"
        seq=[int(session.query(sql)) for _ in range(2)]
        need(seq==[17,17],"SEQUENTIAL_RESULT")
        phase="ACTUAL_INDEX_PLAN"
        session.send("SET enable_seqscan=off; SET enable_indexscan=on; SET enable_indexonlyscan=off; SET enable_bitmapscan=off;")
        idx=[int(session.query(sql)) for _ in range(3)]
        need(idx==[17,17,17],"INDEX_RESULT")
        result["actualRows"]={"seq":seq,"index":idx}
        phase="ACTUAL_PLAN_ID_AND_COUNTERS"
        measured=roster();result["actualPlans"]=measured
        need(len(measured)==2 and all(x["userid"]==api["adminOid"] and x["dbid"]==api["dbOid"] and x["queryid"] not in ("0",None) and x["planid"] not in ("0",None) and x["rows"]==x["calls"] and x["first"]>0 and x["last"]>=x["first"] for x in measured),"ACTUAL_PLAN_RECORDS")
        need(len({x["queryid"] for x in measured})==1 and len({x["planid"] for x in measured})==2,"DISTINCT_PLANS_SAME_QUERY")
        seqp=[x for x in measured if re.search(r"\bSeq Scan\b",x["plan"]) and "pgextwin_sp_probe" in x["plan"]]
        idxp=[x for x in measured if re.search(r"\bIndex Scan\b",x["plan"]) and "pgextwin_sp_probe_idx" in x["plan"]]
        need(len(seqp)==len(idxp)==1 and seqp[0]["calls"]==2 and idxp[0]["calls"]==3,"ACTUAL_SEQ_AND_INDEX_SCAN_COUNTS")
        result["planTypes"]={"seqPlanid":seqp[0]["planid"],"indexPlanid":idxp[0]["planid"],"queryid":seqp[0]["queryid"],"seqCalls":seqp[0]["calls"],"indexCalls":idxp[0]["calls"]}
        phase="ORDINARY_RESET_PERMISSION"
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE storeplans_reader; SELECT pg_store_plans_reset();"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"RESET_PRIVILEGE")
        result["ordinaryReset"]={"sqlstate":"42501","mode":"SET ROLE, not separate LOGIN"}
        phase="ADMIN_RESET"
        q("postgres","SELECT pg_store_plans_reset();")
        # Filter precisely the two previously captured plan IDs. The monitoring
        # queries are not evidence for the measured workload.
        ids=sorted(int(x["planid"]) for x in measured)
        need(all(-(1<<63)<=i<(1<<63) for i in ids),"PLAN_ID_BOUNDS")
        cleared=q("postgres",f"SELECT count(*) FROM pg_store_plans WHERE planid IN (\'{ids[0]}\'::bigint,\'{ids[1]}\'::bigint);")
        need(cleared=="0","RESET_ACTUAL_PLAN_IDS_NOT_CLEARED")
        last_reset=stats_reset_info();need(last_reset["statsReset"]>first_reset["statsReset"] and last_reset["dealloc"]>=0,"RESET_TIMESTAMP_NOT_ADVANCED")
        result["adminResetCleared"]={"priorPlanIds":list(map(str,ids)),"remaining":0,"first":first_reset,"after":last_reset}
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==before,"LIVE_STORE_PLANS_MODULE_CHANGED")
        result["loadedAfter"]=after
        normal=True
    finally:
        if session is not None:
            session.close(normal)
            if not normal:
                errfile=W/"store-probe.stderr"
                if errfile.is_file():
                    with errfile.open("rb") as ef:
                        result["sessionFailure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgextwin_sp_probe; DROP ROLE storeplans_reader; DROP EXTENSION pg_store_plans;")
    clean=json.loads(q("postgres","SELECT json_build_object('roleAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='storeplans_reader'),'tableAbsent',to_regclass('public.pgextwin_sp_probe') IS NULL,'indexAbsent',to_regclass('public.pgextwin_sp_probe_idx') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_store_plans'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_STORE_PLANS_ACTUAL_DISTINCT_PLANS_COUNTS_RESET"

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
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","store-probe.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
