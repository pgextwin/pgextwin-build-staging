"""Exercise only the exact current pgsentinel package inside one LocalService cluster."""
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
SQL_USER="sentinel19_admin"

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
    deps=staged["localSdkDependency"]
    need(set(PIN["sdkLocalDependency"]["required"])<=set(deps),"SDK_LOCAL_DEP_REQUIRED")
    for n,x in deps.items():
        f=PG/n
        need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"SDK_DEPENDENCY_LIVE_PIN")
    return deps

def required_module(t):
    dll=PIN["install"][0];expected=PIN["innerMembers"][dll]
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_PGSENTINEL_MODULE")
    dep="lib/pg_stat_statements.dll";spec=result["sdkTestDependencyBefore"][dep]
    need(t["pgssModuleSha256"]==spec["sha256"] and Path(t["pgssModulePath"]).resolve()==PG/dep,"LIVE_PGSS_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_stat_statements,pgsentinel'\ncompute_query_id = on\npg_stat_statements.track = all\ntrack_activity_query_size = 2048\npgsentinel.db_name = 'postgres'\npgsentinel_pgssh.enable = on\npgsentinel_ash.sampling_period = 1\npgsentinel_ash.track_idle_trans = off\n")

    fixed_members();result["sdkTestDependencyBefore"]=dependency_facts(staged)
    phase="PRELOAD_AND_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_stat_statements,pgsentinel","ASH_PRELOAD")
    result["postmasterModule"]=required_module(server)
    # Initial SQL is only current SQL version, including PostgreSQL's bundled
    # pg_stat_statements as the exact SDK's local dependency. No explicit old-version recreation.
    suite_started=True;suite_started_count=1
    q("postgres","CREATE EXTENSION pg_stat_statements; CREATE EXTENSION pgsentinel; CREATE ROLE sentinel_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE TABLE public.pgextwin_sentinel_probe(id int PRIMARY KEY, pad int NOT NULL); INSERT INTO public.pgextwin_sentinel_probe VALUES (1,1);")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pgsentinel'),"
        "'pgssVersion',(SELECT extversion FROM pg_extension WHERE extname='pg_stat_statements'),"
        "'historyColumns',(SELECT count(*) FROM pg_attribute WHERE attrelid='public.pg_active_session_history'::regclass AND attnum>0 AND NOT attisdropped),"
        "'statHistoryColumns',(SELECT count(*) FROM pg_attribute WHERE attrelid='public.pg_stat_statements_history'::regclass AND attnum>0 AND NOT attisdropped),"
        "'historyBinding',(SELECT prosrc FROM pg_proc WHERE oid='public.pg_active_session_history()'::regprocedure),"
        "'statBinding',(SELECT prosrc FROM pg_proc WHERE oid='public.pg_stat_statements_history()'::regprocedure),"
        "'rawFunctionPublicDenied', NOT has_function_privilege('sentinel_reader','public.get_parsedinfo(integer)','EXECUTE'),"
        "'pgssh',current_setting('pgsentinel_pgssh.enable'),'period',current_setting('pgsentinel_ash.sampling_period'),"
        "'queryId',current_setting('compute_query_id'),'track',current_setting('pg_stat_statements.track'),"
        "'dbName',current_setting('pgsentinel.db_name'),'readerNonSuper', NOT (SELECT rolsuper FROM pg_roles WHERE rolname='sentinel_reader'))"))
    need(api["version"]=="1.5.2" and re.fullmatch(r"[0-9]+\.[0-9]+",api["pgssVersion"]) and api["historyColumns"]==29 and api["statHistoryColumns"]==24
        and api["historyBinding"]=="pg_active_session_history_1_5" and api["statBinding"]=="pg_stat_statements_history" and api["rawFunctionPublicDenied"] is True
        and api["readerNonSuper"] is True and api["pgssh"]=="on" and api["period"]=="1" and api["queryId"]=="on" and api["track"]=="all" and api["dbName"]=="postgres","CURRENT_PGSENTINEL_API")
    result["currentApi"]=api
    phase="EXACT_SAMPLE_QUERY_AND_REAL_LOCK"
    s0=s1=None;normal=False
    try:
        s0=Session("blocker"); s1=Session("waiter")
        bpid=int(s0.query("SELECT pg_backend_pid();"));wpid=int(s1.query("SELECT pg_backend_pid();"))
        need(len({bpid,wpid,p.pid})==3,"DISTINCT_BACKENDS")
        before=required_module(attest(wpid))
        # Warm the same statement once so an actual completed pgss entry
        # already exists during the second execution's lock wait.
        sql="SELECT id FROM public.pgextwin_sentinel_probe WHERE id=1 FOR UPDATE;"
        need(s1.query(sql)=="1","WARM_QUERY")
        need(s0.query("BEGIN; UPDATE public.pgextwin_sentinel_probe SET pad=pad WHERE id=1 RETURNING id;")=="1","LOCK_HOLDER")
        sample_start=q("postgres","SELECT extract(epoch FROM clock_timestamp())::text")
        s1.send(sql)
        result["sessions"]={"blockerPid":bpid,"waiterPid":wpid,"postmasterPid":p.pid,"sampleStartEpoch":sample_start}
        deadline=time.monotonic()+35
        while time.monotonic()<deadline:
            live=json.loads(q("postgres",f"SELECT coalesce((SELECT json_build_object('pid',pid,'q',query_id::text,'active',state,'waitType',wait_event_type,'blockers',pg_blocking_pids(pid),'sameDb',datname=current_database(),'text',query) FROM pg_stat_activity WHERE pid={wpid}),'{{}}'::json)"))
            if live.get("waitType")=="Lock" and live.get("blockers")==[bpid] and live.get("q") not in (None,"0"):break
            time.sleep(.3)
        else:raise ValueError("REAL_LOCK_WAIT_NOT_OBSERVED")
        need(live["pid"]==wpid and live["sameDb"] is True and live["active"]=="active" and live["text"].rstrip(";")==sql.rstrip(";"),"LOCK_WAIT_IDENTITY")
        qid=int(live["q"]);result["actualLockWait"]={k:v for k,v in live.items() if k!="text"}
        need(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?",sample_start) is not None,"SAMPLE_START_CLOCK")
        anchor=sample_start
        # Fresh exact ASH row and linked pgssh row from the same database
        # and user. A warmed statement must have a positive completed call.
        phase="ASH_PGSSH_JOIN"
        deadline=time.monotonic()+40
        while time.monotonic()<deadline:
            a=json.loads(q("postgres",f"SELECT coalesce((SELECT json_build_object('pid',pid,'datid',datid,'user',usesysid,'queryid',queryid::text,'nestedQueryid',nested_queryid::text,'blockers',blockers,'blockerPid',blockerpid,'blockerState',blocker_state,'waitType',wait_event_type,'state',state,'cmdType',cmdtype,'sampleEpoch',extract(epoch FROM ash_time)::text,'textMatch',rtrim(top_level_query,';')='{sql.rstrip(';')}') FROM pg_active_session_history WHERE pid={wpid} AND datid=(SELECT oid FROM pg_database WHERE datname=current_database()) AND usesysid=(SELECT oid FROM pg_roles WHERE rolname=current_user) AND queryid={qid} AND blockerpid={bpid} AND blockers=1 AND wait_event_type='Lock' AND extract(epoch FROM ash_time)>={anchor} ORDER BY ash_time DESC LIMIT 1),'{{}}'::json)"))
            if not a:
                time.sleep(.4);continue
            ash_epoch=a["sampleEpoch"];need(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?",ash_epoch) is not None,"SAMPLE_TIMESTAMP")
            h=json.loads(q("postgres",f"SELECT coalesce((SELECT json_build_object('qid',queryid::text,'user',userid,'db',dbid,'calls',calls,'rows',rows,'totalExecMs',total_exec_time,'sampleEpoch',extract(epoch FROM ash_time)::text) FROM pg_stat_statements_history WHERE queryid={qid} AND userid=(SELECT oid FROM pg_roles WHERE rolname=current_user) AND dbid=(SELECT oid FROM pg_database WHERE datname=current_database()) AND calls>=1 AND extract(epoch FROM ash_time)={ash_epoch} ORDER BY ash_time DESC LIMIT 1),'{{}}'::json)"))
            if a and h:break
            time.sleep(.4)
        else:raise ValueError("EXACT_ASH_PGSSH_LINK_NOT_OBSERVED")
        need(a["pid"]==wpid and a["blockerPid"]==bpid and a["blockers"]==1 and a["blockerState"]=="idle in transaction"
          and a["waitType"]=="Lock" and a["state"]=="active" and a["cmdType"]=="SELECT" and a["textMatch"] is True
          and a["queryid"]==h["qid"]==str(qid) and a["sampleEpoch"]==h["sampleEpoch"] and a["datid"]==h["db"] and a["user"]==h["user"] and h["calls"]>=1
          and h["rows"]>=1 and h["totalExecMs"]>=0,"ASH_PGSSH_SAME_QUERY_LINK")
        result["sampledAsh"]=a;result["sampledPgssh"]=h
        # Test the current source's privacy contract with an ordinary SQL role
        # against an already sampled row, without passing private query strings to the receipt.
        phase="CURRENT_READER_PRIVILEGES"
        red=json.loads(q("postgres","SET ROLE sentinel_reader; "
            +f"SELECT coalesce((SELECT json_build_object('textMasked',query='<insufficient privilege>' AND top_level_query='<insufficient privilege>','idsMasked',queryid IS NULL AND nested_queryid IS NULL,'role',current_user) FROM pg_active_session_history WHERE pid={wpid} AND blockerpid={bpid} AND wait_event_type='Lock' AND extract(epoch FROM ash_time)>={anchor} ORDER BY ash_time DESC LIMIT 1),'{{}}'::json)"))
        need(red=={"textMasked":True,"idsMasked":True,"role":"sentinel_reader"},"ORDINARY_READER_ASH_PRIVACY")
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE sentinel_reader; SELECT count(*) FROM public.get_parsedinfo(pg_backend_pid());"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"GET_PARSEDINFO_NOT_DENIED")
        result["readerPrivacy"]={**red,"rawFunctionDenied":True,"sqlstate":"42501"}
        phase="REAL_UNLOCK_AND_COUNTER"
        s0.send("COMMIT;");need(s0.query("SELECT 1;")=="1","BLOCKER_COMMIT")
        need(s1.one(20)=="1","WAITER_COMPLETED_AFTER_UNLOCK")
        need(int(s1.query("SELECT pg_backend_pid();"))==wpid,"WAITER_BACKEND_CHANGED")
        second=required_module(attest(wpid));need(second==before,"LIVE_WAITER_MODULE_CHANGED")
        result["waiterModuleBefore"]=before;result["waiterModuleAfter"]=second
        final=json.loads(q("postgres",f"SELECT coalesce((SELECT json_build_object('qid',queryid::text,'calls',calls,'rows',rows) FROM pg_stat_statements WHERE queryid={qid} AND userid=(SELECT oid FROM pg_roles WHERE rolname=current_user) AND dbid=(SELECT oid FROM pg_database WHERE datname=current_database()) AND toplevel),'{{}}'::json)"))
        need(final.get("qid")==str(qid) and final["calls"]>=h["calls"]+1 and final["rows"]>=h["rows"]+1,"PGSS_COMPLETED_COUNTER")
        result["afterUnlockPgss"]=final
        normal=True
    finally:
        # Release the owned blocker first; wait client's only possible wait is
        # on that owned transaction. No unrelated PID is signalled.
        try:
            if s0 is not None:s0.close(normal)
        finally:
            if s1 is not None:s1.close(normal)
    q("postgres","DROP ROLE sentinel_reader; DROP TABLE public.pgextwin_sentinel_probe;")
    need(q("postgres","SELECT count(*) FROM pg_roles WHERE rolname='sentinel_reader'")=="0","TEMP_ROLE_CLEANUP")
    result["testRoleRemoved"]=True
    fixed_members();result["sdkTestDependencyAfter"]=dependency_facts(staged)
    need(result["sdkTestDependencyAfter"]==result["sdkTestDependencyBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    suite_exit=0;result["status"]="PASS_PGSENTINEL_ASH_PGSSH_BLOCKER"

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
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","blocker.stderr","waiter.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
