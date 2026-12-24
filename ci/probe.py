"""Exercise only the exact retained independent pg_wait_sampling Windows port package inside one LocalService cluster."""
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
SQL_USER="waitsample16_admin"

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_WAIT_SAMPLING_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_wait_sampling'\npg_wait_sampling.history_size = 5000\npg_wait_sampling.history_period = 50\npg_wait_sampling.profile_period = 50\npg_wait_sampling.profile_pid = on\npg_wait_sampling.profile_queries = none\npg_wait_sampling.sample_cpu = off\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="PRELOAD_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_wait_sampling","WAIT_SAMPLING_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    q("postgres","CREATE EXTENSION pg_wait_sampling; CREATE ROLE waitsample_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE TABLE public.pgextwin_wait_probe (id integer PRIMARY KEY,pad integer NOT NULL); INSERT INTO public.pgextwin_wait_probe VALUES (1,1),(2,2);")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_wait_sampling'),'currentColumns',(SELECT count(*) FROM pg_attribute WHERE attrelid='public.pg_wait_sampling_current'::regclass AND attnum>0 AND NOT attisdropped),'historyColumns',(SELECT count(*) FROM pg_attribute WHERE attrelid='public.pg_wait_sampling_history'::regclass AND attnum>0 AND NOT attisdropped),'profileColumns',(SELECT count(*) FROM pg_attribute WHERE attrelid='public.pg_wait_sampling_profile'::regclass AND attnum>0 AND NOT attisdropped),'historySize',current_setting('pg_wait_sampling.history_size')::integer,'historyPeriod',current_setting('pg_wait_sampling.history_period')::integer,'profilePeriod',current_setting('pg_wait_sampling.profile_period')::integer,'profilePid',current_setting('pg_wait_sampling.profile_pid')::boolean,'profileQueries',current_setting('pg_wait_sampling.profile_queries'),'sampleCpu',current_setting('pg_wait_sampling.sample_cpu')::boolean,'roleOrdinary',NOT (SELECT rolsuper FROM pg_roles WHERE rolname='waitsample_reader'),'resetDenied',NOT has_function_privilege('waitsample_reader','public.pg_wait_sampling_reset_profile()','EXECUTE'));"))
    need(api=={"version":"1.1","currentColumns":4,"historyColumns":5,"profileColumns":5,"historySize":5000,"historyPeriod":50,"profilePeriod":50,"profilePid":True,"profileQueries":"none","sampleCpu":False,"roleOrdinary":True,"resetDenied":True},"WAIT_SAMPLING_CURRENT_API")
    result["currentApi"]=api
    phase="TWO_REAL_LOCK_WAITS"
    blocker=w1=w2=None;normal=False
    try:
        blocker=Session("blocker");w1=Session("waiter1");w2=Session("waiter2")
        bp=int(blocker.query("SELECT pg_backend_pid();"));p1=int(w1.query("SELECT pg_backend_pid();"));p2=int(w2.query("SELECT pg_backend_pid();"))
        need(len({bp,p1,p2,p.pid})==4,"DISTINCT_OWNED_SESSIONS")
        before={str(k):required_module(attest(k)) for k in (p1,p2)}
        result["loadedBefore"]=before
        need(blocker.query("BEGIN; WITH u AS (UPDATE public.pgextwin_wait_probe SET pad=pad RETURNING id) SELECT count(*) FROM u;")=="2","TWO_ROWS_LOCKED")
        anchor=q("postgres","SELECT extract(epoch FROM clock_timestamp())::text")
        need(re.fullmatch(r"[0-9]+(?:[.][0-9]+)?",anchor) is not None,"SAMPLE_START_CLOCK")
        w1.send("SELECT id FROM public.pgextwin_wait_probe WHERE id=1 FOR UPDATE;")
        w2.send("SELECT id FROM public.pgextwin_wait_probe WHERE id=2 FOR UPDATE;")
        result["sessions"]={"blockerPid":bp,"waiterPids":[p1,p2],"postmasterPid":p.pid,"sampleStartEpoch":anchor}
        ids=f"{p1},{p2}"
        deadline=time.monotonic()+35
        live=[];curr=[];history=[];profile=[]
        while time.monotonic()<deadline:
            live=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('pid',pid,'type',wait_event_type,'event',wait_event,'state',state,'blockers',pg_blocking_pids(pid),'sameDb',datname=current_database()) ORDER BY pid),'[]'::json) FROM pg_stat_activity WHERE pid IN ({ids})"))
            if len(live)!=2 or not all(x["type"]=="Lock" and x["event"] and x["state"]=="active" and x["blockers"]==[bp] and x["sameDb"] is True for x in live):
                time.sleep(.25);continue
            curr=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('pid',c.pid,'type',c.event_type,'event',c.event,'queryid',c.queryid::text) ORDER BY c.pid),'[]'::json) FROM (SELECT * FROM pg_wait_sampling_get_current({p1}) UNION ALL SELECT * FROM pg_wait_sampling_get_current({p2})) c JOIN pg_stat_activity a ON a.pid=c.pid WHERE a.wait_event_type='Lock' AND c.event_type=a.wait_event_type AND c.event=a.wait_event"))
            history=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('pid',h.pid,'type',h.event_type,'event',h.event,'queryid',h.queryid::text,'timestamp',extract(epoch FROM h.ts)::text) ORDER BY h.pid),'[]'::json) FROM (SELECT DISTINCT ON (h.pid) h.* FROM pg_wait_sampling_history h JOIN pg_stat_activity a ON a.pid=h.pid WHERE h.pid IN ({ids}) AND h.event_type=a.wait_event_type AND h.event=a.wait_event AND h.event_type='Lock' AND extract(epoch FROM h.ts)>={anchor} ORDER BY h.pid,h.ts DESC) h"))
            profile=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('pid',h.pid,'type',h.event_type,'event',h.event,'queryid',h.queryid::text,'count',h.count) ORDER BY h.pid),'[]'::json) FROM pg_wait_sampling_profile h JOIN pg_stat_activity a ON a.pid=h.pid WHERE h.pid IN ({ids}) AND h.event_type=a.wait_event_type AND h.event=a.wait_event AND h.event_type='Lock'"))
            if len(curr)==len(history)==len(profile)==2 and all(x['count']>0 for x in profile):break
            time.sleep(.25)
        else:raise ValueError("REAL_MULTISESSION_SAMPLE_NOT_OBSERVED")
        expected=[(x["pid"],x["type"],x["event"]) for x in live]
        need({x["pid"] for x in live}=={p1,p2} and all([(x["pid"],x["type"],x["event"]) for x in seq]==expected for seq in (curr,history,profile)),"EXACT_CURRENT_HISTORY_PROFILE_LINK")
        need(all(x["queryid"]=="0" for seq in (curr,history,profile) for x in seq) and all(float(x["timestamp"])>=float(anchor) for x in history) and all(x["count"]>0 for x in profile),"FRESH_PER_PID_SAMPLE_PROFILE_NONE")
        result["actualLockWaits"]=live;result["currentSamples"]=curr;result["historySamples"]=history;result["profileSamples"]=profile
        # Ordinary role may read documented views but cannot reset.
        phase="PROFILE_PRIVILEGE_AND_RESET"
        plain=json.loads(q("postgres",f"SET ROLE waitsample_reader; SELECT json_build_object('role',current_user,'profileRows',(SELECT count(*) FROM pg_wait_sampling_profile WHERE pid IN ({ids}) AND event_type='Lock'));"))
        need(plain["role"]=="waitsample_reader" and plain["profileRows"]>=2,"ORDINARY_PROFILE_READ")
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE waitsample_reader; SELECT pg_wait_sampling_reset_profile();"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"ORDINARY_PROFILE_RESET_NOT_DENIED")
        result["reader"]={**plain,"resetSqlstate":"42501","roleMode":"SET ROLE, not separate LOGIN"}
        blocker.send("COMMIT;");need(blocker.query("SELECT 1;")=="1","BLOCKER_COMMIT")
        need(w1.one()=="1" and w2.one()=="2","WAITERS_RELEASED")
        need(int(w1.query("SELECT pg_backend_pid();"))==p1 and int(w2.query("SELECT pg_backend_pid();"))==p2,"WAITER_ID_CHANGED")
        after={str(k):required_module(attest(k)) for k in (p1,p2)}
        need(after==before,"LIVE_WAITER_MODULE_CHANGED")
        result["loadedAfter"]=after
        # Both waiters are now idle, still same owned backends. Their prior
        # Lock profile must survive until explicit administrative reset.
        old=json.loads(q("postgres",f"SELECT json_build_object('oldLockRows',(SELECT count(*) FROM pg_wait_sampling_profile WHERE pid IN ({ids}) AND event_type='Lock'),'liveLockWaiters',(SELECT count(*) FROM pg_stat_activity WHERE pid IN ({ids}) AND wait_event_type='Lock'));"))
        need(old["oldLockRows"]>=2 and old["liveLockWaiters"]==0,"LOCK_ROWS_OR_RELEASE")
        q("postgres","SELECT pg_wait_sampling_reset_profile();")
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            cleared=json.loads(q("postgres",f"SELECT json_build_object('oldLockRows',(SELECT count(*) FROM pg_wait_sampling_profile WHERE pid IN ({ids}) AND event_type='Lock'),'liveLockWaiters',(SELECT count(*) FROM pg_stat_activity WHERE pid IN ({ids}) AND wait_event_type='Lock'));"))
            if cleared["oldLockRows"]==0 and cleared["liveLockWaiters"]==0:break
            time.sleep(.25)
        else:raise ValueError("PROFILE_RESET_NOT_OBSERVED")
        result["reset"]={"before":old,"after":cleared,"calledAsAdmin":True}
        normal=True
    finally:
        try:
            if blocker is not None:blocker.close(normal)
        finally:
            try:
                if w1 is not None:w1.close(normal)
            finally:
                if w2 is not None:w2.close(normal)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgextwin_wait_probe; DROP ROLE waitsample_reader; DROP EXTENSION pg_wait_sampling;")
    clean=json.loads(q("postgres","SELECT json_build_object('roleAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='waitsample_reader'),'tableAbsent',to_regclass('public.pgextwin_wait_probe') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_wait_sampling'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False;result["independentWindowsPort"]=True;result["upstreamWindowsCompilationSupported"]=False
    result["queryScope"]="profile_queries=none; per-query pg_stat_statements is not tested"
    suite_exit=0;result["status"]="PASS_WAIT_SAMPLING_REAL_LOCK_HISTORY_PROFILE_RESET"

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
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","blocker.stderr","waiter1.stderr","waiter2.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
