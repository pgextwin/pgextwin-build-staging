"""Exercise only the exact retained timescaledb package inside one LocalService cluster."""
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
SQL_USER="timescale17_admin"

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
def require_modules(t,full=True):
    names=set(PIN["nativeModules"])
    expected=names if full else {"lib/timescaledb.dll"}
    observed=set(t["modules"])
    need(expected<=observed<=names and t["tslModules"]==0,"LIVE_APACHE_NATIVE_ROSTER")
    for n,x in t["modules"].items():
        need(x["sha256"]==PIN["innerMembers"][n]["sha256"] and Path(x["path"]).resolve()==PG/n,"LIVE_TIMESCALE_DUAL_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'timescaledb'\ntimescaledb.telemetry_level = 'off'\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="CURRENT_TIMESCALE_APACHE_PRELOAD"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="timescaledb","TIMESCALE_PRELOAD")
    result["postmasterLoader"]=require_modules(server,False)
    suite_started=True;suite_started_count=1
    phase="CURRENT_COMPOSITE_KEY_HYPERTABLE"
    writer=None;reader=None;normal=False
    try:
        writer=Session("timescale-writer")
        writer.send("CREATE EXTENSION timescaledb; CREATE TABLE public.pgextwin_ts_upsert(ts timestamptz NOT NULL,device integer NOT NULL,val integer NOT NULL,PRIMARY KEY(ts,device));")
        writer.query("SELECT create_hypertable('public.pgextwin_ts_upsert',by_range('ts',INTERVAL '1 day'));")
        api=json.loads(writer.query("SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='timescaledb'),'license',current_setting('timescaledb.license'),'telemetry',current_setting('timescaledb.telemetry_level'),'hypertableCount',(SELECT count(*) FROM timescaledb_information.hypertables WHERE hypertable_schema='public' AND hypertable_name='pgextwin_ts_upsert'));"))
        need(api=={"version":"2.32.2","license":"apache","telemetry":"off","hypertableCount":1},"CURRENT_APACHE_HYPERTABLE")
        result["currentApi"]=api
        writer.send("INSERT INTO public.pgextwin_ts_upsert VALUES ('2026-01-01 01:00:00+00',1,10),('2026-01-01 01:00:00+00',2,20),('2026-01-02 01:00:00+00',1,30);")
        def snapshot(sess,expected):
            state=json.loads(sess.query("SELECT json_build_object('rows',COALESCE((SELECT json_agg(json_build_object('day',to_char(ts AT TIME ZONE 'UTC','YYYY-MM-DD'),'device',device,'val',val,'chunk',tableoid::oid::bigint) ORDER BY ts,device) FROM public.pgextwin_ts_upsert),'[]'::json),'chunks',COALESCE((SELECT json_agg(chunkrel::oid::bigint ORDER BY chunkrel::oid::bigint) FROM show_chunks('public.pgextwin_ts_upsert') AS c(chunkrel)),'[]'::json));"))
            actual=[(x["day"],x["device"],x["val"]) for x in state["rows"]]
            need(actual==expected and len(actual)==len({(d,k) for d,k,v in actual}),"ACTUAL_COMPOSITE_KEY_ROWS")
            by_day={}
            for x in state["rows"]:
                need(isinstance(x["chunk"],int) and x["chunk"]>0,"ACTUAL_CHUNK_OID")
                by_day.setdefault(x["day"],set()).add(x["chunk"])
            need(all(len(v)==1 for v in by_day.values()),"DAY_CHUNK_ROUTING")
            distinct={x for v in by_day.values() for x in v}
            need(len(distinct)==len(by_day) and set(state["chunks"])==distinct and len(state["chunks"])==len(distinct),"ACTUAL_SHOW_CHUNKS_MATCH_TABLEOID")
            return state
        initial=[("2026-01-01",1,10),("2026-01-01",2,20),("2026-01-02",1,30)]
        committed=[("2026-01-01",1,11),("2026-01-01",2,20),("2026-01-02",1,30),("2026-01-02",2,40)]
        changed=[("2026-01-01",1,111),("2026-01-01",2,20),("2026-01-02",2,40),("2026-01-03",1,50)]
        result["initial"]=snapshot(writer,initial)
        phase="ACTUAL_COMPOSITE_KEY_UPSERT"
        writer.send("INSERT INTO public.pgextwin_ts_upsert VALUES ('2026-01-01 01:00:00+00',1,11),('2026-01-02 01:00:00+00',2,40) ON CONFLICT (ts,device) DO UPDATE SET val=EXCLUDED.val;")
        base=snapshot(writer,committed)
        need(base["chunks"]==result["initial"]["chunks"],"UPSERT_MUST_USE_EXISTING_TWO_CHUNKS")
        result["committedUpsert"]=base
        reader=Session("timescale-reader")
        need(snapshot(reader,committed)==base,"INDEPENDENT_BASELINE")
        wpid=int(writer.query("SELECT pg_backend_pid();"));rpid=int(reader.query("SELECT pg_backend_pid();"))
        need(wpid>0 and rpid>0 and wpid!=rpid and wpid!=p.pid and rpid!=p.pid,"TWO_ACTUAL_SQL_BACKENDS")
        result["backendPids"]={"writer":wpid,"reader":rpid}
        wb=require_modules(attest(wpid));rb=require_modules(attest(rpid))
        result["loadedBefore"]={"writer":wb,"reader":rb}
        phase="ACTUAL_UPSERT_DELETE_AND_NEW_CHUNK_IN_TRANSACTION"
        def change():
            writer.send("BEGIN; INSERT INTO public.pgextwin_ts_upsert VALUES ('2026-01-01 01:00:00+00',1,111),('2026-01-03 01:00:00+00',1,50) ON CONFLICT (ts,device) DO UPDATE SET val=EXCLUDED.val; DELETE FROM public.pgextwin_ts_upsert WHERE ts='2026-01-02 01:00:00+00' AND device=1;")
        change();transient=snapshot(writer,changed)
        newly=set(transient["chunks"])-set(base["chunks"])
        need(len(newly)==1 and set(base["chunks"])<=set(transient["chunks"]),"ACTUAL_NEW_CHUNK_BEFORE_ROLLBACK")
        oid=next(iter(newly));need(isinstance(oid,int) and 0<oid<=4294967295,"OWNED_TRANSIENT_CHUNK_OID")
        result["inTransaction"]=transient;result["transientChunkOid"]=oid
        phase="ACTUAL_TRANSACTIONAL_CHUNK_ROLLBACK"
        writer.send("ROLLBACK;")
        rolled=snapshot(writer,committed);readRolled=snapshot(reader,committed)
        need(rolled==base and readRolled==base,"ROLLED_BACK_DATA_AND_CHUNK_CATALOG")
        absent=json.loads(writer.query(f"SELECT json_build_object('chunkClassAbsent',NOT EXISTS(SELECT 1 FROM pg_class WHERE oid={oid}::oid));"))
        need(absent=={"chunkClassAbsent":True},"ROLLED_BACK_CHUNK_RELATION_REMAINS")
        result["rolledBack"]=rolled;result["readerAfterRollback"]=readRolled;result["transientRelationAbsent"]=absent["chunkClassAbsent"]
        phase="ACTUAL_COMMITTED_REPLAY"
        change();writer.send("COMMIT;")
        final=snapshot(writer,changed);readFinal=snapshot(reader,changed)
        need(final==readFinal and len(set(final["chunks"])-set(base["chunks"]))==1 and set(base["chunks"])<=set(final["chunks"]),"COMMITTED_REPLAY_AND_NEW_CHUNK")
        result["committedReplay"]=final;result["readerAfterCommit"]=readFinal
        need(int(writer.query("SELECT pg_backend_pid();"))==wpid and int(reader.query("SELECT pg_backend_pid();"))==rpid,"ACTUAL_BACKEND_CHANGED")
        wa=require_modules(attest(wpid));ra=require_modules(attest(rpid))
        need(wa==wb and ra==rb,"LIVE_TIMESCALE_MODULES_CHANGED")
        result["loadedAfter"]={"writer":wa,"reader":ra}
        normal=True
    finally:
        for sess,label in ((reader,"timescale-reader"),(writer,"timescale-writer")):
            if sess is not None:
                sess.close(normal)
                if not normal:
                    errfile=W/(label+".stderr")
                    if errfile.is_file():
                        with errfile.open("rb") as ef:
                            result[label+"Failure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),sess.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgextwin_ts_upsert; DROP EXTENSION timescaledb CASCADE;")
    clean=json.loads(q("postgres","SELECT json_build_object('tableAbsent',to_regclass('public.pgextwin_ts_upsert') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='timescaledb'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    pgpass.unlink()
    result["credentialFileRemoved"]=not pgpass.exists()
    need(result["credentialFileRemoved"],"PRIVATE_CREDENTIAL_CLEANUP")
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_APACHE_HYPERTABLE_UPSERT_AND_TRANSACTIONAL_CHUNK"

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
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","timescale-writer.stderr","timescale-reader.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
