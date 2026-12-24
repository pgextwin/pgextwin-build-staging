"""Exercise only the exact retained pg_incremental package inside one LocalService cluster."""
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
SQL_USER="incremental17_admin"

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
    for n in PIN["install"]:
        f=PG/n; x=PIN["innerMembers"][n]
        need(f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LIVE_MEMBER_PIN")


def dependency_facts(staged):
    x=staged["localSdkLibpq"];f=BIN/"libpq.dll"
    need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LOCAL_SDK_LIBPQ_PIN")
    return {"bytes":f.stat().st_size,"sha256":sha(f)}
def required_module(t):
    dll=PIN["install"][0];expected=PIN["innerMembers"][dll]
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_INCREMENTAL_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = ''\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="CURRENT_CLUSTER_START"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="","NO_PRELOAD_DIAGNOSTIC")
    suite_started=True;suite_started_count=1
    phase="CURRENT_SEQUENCE_PIPELINE"
    session=None;normal=False
    try:
        session=Session("incremental-sequence")
        session.send("CREATE EXTENSION pg_incremental;")
        session.send("CREATE SCHEMA inc_probe; CREATE TABLE inc_probe.source(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,val integer NOT NULL); CREATE TABLE inc_probe.processed(id bigint PRIMARY KEY,val integer NOT NULL); CREATE TABLE inc_probe.gate(fail boolean NOT NULL); INSERT INTO inc_probe.gate VALUES(false); INSERT INTO inc_probe.source(val) VALUES(10),(20);")
        # Owned deterministic fixture: a failed command has already made two writes
        # and observed the in-flight checkpoint before explicitly raising.
        # The actual extension must roll back BOTH writes and progress.
        session.send("""CREATE FUNCTION inc_probe.apply_range(lo bigint,hi bigint) RETURNS void LANGUAGE plpgsql AS $f$
DECLARE written integer; checkpoint bigint;
BEGIN
    INSERT INTO inc_probe.processed SELECT id,val FROM inc_probe.source WHERE id BETWEEN lo AND hi ORDER BY id;
    GET DIAGNOSTICS written = ROW_COUNT;
    IF (SELECT fail FROM inc_probe.gate) THEN
        SELECT last_processed_sequence_number INTO checkpoint FROM incremental.sequence_pipelines WHERE pipeline_name='pgextwin_seq_recovery';
        IF written<>2 OR lo<>3 OR hi<>4 OR checkpoint IS DISTINCT FROM 4 THEN
            RAISE EXCEPTION 'unexpected failure-fixture range or progress';
        END IF;
        RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='pgextwin controlled post-write rollback rows=2 range=3..4 checkpoint=4';
    END IF;
END;
$f$;""")
        session.query("SELECT incremental.create_sequence_pipeline('pgextwin_seq_recovery',source_table_name := 'inc_probe.source',command := 'SELECT inc_probe.apply_range($1,$2)',schedule := NULL,execute_immediately := false);")
        api=json.loads(session.query("SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_incremental'),'schema',(SELECT n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='pg_incremental'),'pipelineCount',(SELECT count(*) FROM incremental.pipelines WHERE pipeline_name='pgextwin_seq_recovery'),'cronAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_cron'),'fileListDefault',current_setting('incremental.default_file_list_function'));"))
        need(api=={"version":"1.6","schema":"pg_catalog","pipelineCount":1,"cronAbsent":True,"fileListDefault":"lake_file.list"},"CURRENT_API_AND_MANUAL_MODE")
        result["currentApi"]=api
        pid=int(session.query("SELECT pg_backend_pid();"))
        need(pid>0 and pid!=p.pid,"ACTUAL_PIPELINE_BACKEND")
        before=required_module(attest(pid));result["loadedBefore"]=before
        def state():
            return json.loads(session.query("SELECT json_build_object('checkpoint',(SELECT last_processed_sequence_number FROM incremental.sequence_pipelines WHERE pipeline_name='pgextwin_seq_recovery'),'source',COALESCE((SELECT json_agg(json_build_object('id',id,'val',val) ORDER BY id) FROM inc_probe.source),'[]'::json),'processed',COALESCE((SELECT json_agg(json_build_object('id',id,'val',val) ORDER BY id) FROM inc_probe.processed),'[]'::json),'fail',(SELECT fail FROM inc_probe.gate));"))
        first=[{"id":1,"val":10},{"id":2,"val":20}]
        added=[{"id":3,"val":30},{"id":4,"val":40}]
        initial=state();need(initial=={"checkpoint":None,"source":first,"processed":[],"fail":False},"INITIAL_UNPROCESSED_SEQUENCE_STATE")
        result["initial"]=initial
        phase="FIRST_ACTUAL_SEQUENCE_COMMIT"
        session.send("CALL incremental.execute_pipeline('pgextwin_seq_recovery');")
        committed=state();need(committed=={"checkpoint":2,"source":first,"processed":first,"fail":False},"FIRST_ATOMIC_CHECKPOINT_AND_WRITES")
        result["firstCommit"]=committed
        session.send("INSERT INTO inc_probe.source(val) VALUES(30),(40); UPDATE inc_probe.gate SET fail=true;")
        ready=state();need(ready=={"checkpoint":2,"source":first+added,"processed":first,"fail":True},"READY_FOR_FAILED_BATCH")
        result["beforeFailure"]=ready
        phase="ACTUAL_POST_WRITE_FAILURE"
        failure=tool("psql",psql_args("postgres")+["-c","CALL incremental.execute_pipeline('pgextwin_seq_recovery');"],allow=True)
        fact=psql_failure_fact(failure.stderr,failure.returncode)
        expected="pgextwin controlled post-write rollback rows=2 range=3..4 checkpoint=4"
        need(failure.returncode!=0 and fact["sqlstates"]==["P0001"] and expected in failure.stderr,"ACTUAL_POST_WRITE_AND_PROGRESS_ERROR")
        result["controlledFailure"]={**fact,"actualRowsWrittenBeforeError":2,"actualRangeBeforeError":[3,4],"observedCheckpointBeforeError":4,"exactMarkerMatched":True}
        rolled=state()
        need(rolled==ready,"ROLLBACK_MUST_RESTORE_BOTH_CHECKPOINT_AND_WRITES")
        result["afterFailure"]=rolled
        phase="ACTUAL_SAME_RANGE_RETRY"
        session.send("UPDATE inc_probe.gate SET fail=false;")
        session.send("CALL incremental.execute_pipeline('pgextwin_seq_recovery');")
        retried=state();need(retried=={"checkpoint":4,"source":first+added,"processed":first+added,"fail":False},"RETRY_COMMITS_EXACTLY_ONCE")
        result["afterRetry"]=retried
        phase="ACTUAL_EMPTY_NEXT_BATCH"
        session.send("CALL incremental.execute_pipeline('pgextwin_seq_recovery');")
        idle=state();need(idle==retried,"NO_DUPLICATE_ON_NEXT_BATCH")
        result["afterNoNewRows"]=idle
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"PIPELINE_BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==before,"LIVE_INCREMENTAL_MODULE_CHANGED")
        result["loadedAfter"]=after
        phase="SQL_CLEANUP"
        session.query("SELECT incremental.drop_pipeline('pgextwin_seq_recovery');")
        dropped=json.loads(session.query("SELECT json_build_object('pipelineAbsent',NOT EXISTS(SELECT 1 FROM incremental.pipelines WHERE pipeline_name='pgextwin_seq_recovery'),'checkpointAbsent',NOT EXISTS(SELECT 1 FROM incremental.sequence_pipelines WHERE pipeline_name='pgextwin_seq_recovery'));"))
        need(all(dropped.values()),"PIPELINE_CLEANUP")
        result["pipelineDropped"]=dropped
        normal=True
    finally:
        if session is not None:
            session.close(normal)
            if not normal:
                errfile=W/"incremental-sequence.stderr"
                if errfile.is_file():
                    with errfile.open("rb") as ef:
                        result["sessionFailure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    q("postgres","DROP SCHEMA inc_probe CASCADE; DROP EXTENSION pg_incremental;")
    clean=json.loads(q("postgres","SELECT json_build_object('fixtureSchemaAbsent',to_regnamespace('inc_probe') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_incremental'),'extensionSchemaAbsent',to_regnamespace('incremental') IS NULL);"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    pgpass.unlink()
    result["credentialFileRemoved"]=not pgpass.exists()
    need(result["credentialFileRemoved"],"PRIVATE_CREDENTIAL_CLEANUP")
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_SEQUENCE_ATOMIC_CHECKPOINT_AND_EXACTLY_ONCE_RETRY"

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
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","incremental-sequence.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
