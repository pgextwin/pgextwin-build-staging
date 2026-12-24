"""Exercise only the exact retained pgq package inside one LocalService cluster."""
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
SQL_USER="pgq18_admin"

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
def required_modules(t):
    names=PIN["nativeModules"]
    need(set(t["modules"])==set(names),"LIVE_PGQ_MODULE_ROSTER")
    for n in names:
        expected=PIN["innerMembers"][n];x=t["modules"][n]
        need(x["sha256"]==expected["sha256"] and Path(x["path"]).resolve()==PG/n,"LIVE_PGQ_DUAL_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="CURRENT_NO_PRELOAD_CLUSTER"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="","PGQ_UNEXPECTED_PRELOAD")
    first_roles=q("postgres","SELECT count(*) FROM pg_roles WHERE rolname IN ('pgq_reader','pgq_writer','pgq_admin');")
    need(first_roles=="0","PGQ_ROLES_ALREADY_PRESENT")
    sa=sb=None;normal=False
    try:
        sa=Session("pgq-producer")
        pa=int(sa.query("SELECT pg_backend_pid();"));need(pa>0 and pa!=p.pid,"OWNED_PRODUCER_BACKEND")
        before=attest(pa);need(before["modules"]=={},"UNEXPECTED_PGQ_PRELOAD")
        result["producerBefore"]=before
        suite_started=True;suite_started_count=1
        phase="CURRENT_QUEUE_AND_CONSUMER_SETUP"
        sa.send("CREATE EXTENSION pgq;")
        api=json.loads(sa.query("SELECT json_build_object('version',e.extversion,'schema',n.nspname,'roles',(SELECT count(*) FROM pg_roles WHERE rolname IN ('pgq_reader','pgq_writer','pgq_admin'))) FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='pgq';"))
        need(api=={"version":"3.5.3","schema":"pg_catalog","roles":3},"PGQ_CURRENT_SQL")
        result["currentApi"]=api
        queue_name="pgextwin_probe_q";consumer_a="pgextwin_probe_a";consumer_b="pgextwin_probe_b"
        need(sa.query("SELECT pgq.create_queue('pgextwin_probe_q');")=="1","ACTUAL_QUEUE_CREATE")
        for name in (consumer_a,consumer_b):
            need(sa.query(f"SELECT pgq.register_consumer('{queue_name}','{name}');")=="1","ACTUAL_CONSUMER_REGISTER")
        sa.send("UPDATE pgq.queue SET queue_ticker_max_lag='0',queue_ticker_idle_period='0' WHERE queue_name='pgextwin_probe_q';")
        sa.send("CREATE TABLE public.pgq_probe_items(id integer PRIMARY KEY,label text NOT NULL); CREATE TRIGGER pgq_probe_json AFTER INSERT ON public.pgq_probe_items FOR EACH ROW EXECUTE FUNCTION pgq.jsontriga('pgextwin_probe_q');")
        def cursors():
            return json.loads(q("postgres","SELECT coalesce(json_agg(json_build_object('consumer',consumer_name,'last',last_tick,'current',current_batch,'next',next_tick) ORDER BY consumer_name),'[]'::json) FROM pgq.get_consumer_info('pgextwin_probe_q');"))
        initial=cursors();need(len(initial)==2 and [x["consumer"] for x in initial]==[consumer_a,consumer_b] and initial[0]["last"]==initial[1]["last"] and initial[0]["last"]>0 and all(x["current"] is None and x["next"] is None for x in initial),"INITIAL_CONSUMER_CURSORS")
        result["initialCursors"]=initial
        sb=Session("pgq-other-consumer")
        pb=int(sb.query("SELECT pg_backend_pid();"));need(pb>0 and pb not in (pa,p.pid),"SECOND_ACTUAL_BACKEND")
        consumer_token=attest(pb);result["secondConsumerToken"]=consumer_token
        phase="REAL_COMMIT_AND_ROLLBACK_PRODUCER"
        # Same actual trigger function in one rolled-back and one committed transaction.
        sa.send("BEGIN; INSERT INTO public.pgq_probe_items VALUES(99,'rolled_back'); ROLLBACK;")
        sa.send("INSERT INTO public.pgq_probe_items VALUES(1,'alpha');")
        direct=int(sa.query("SELECT pgq.insert_event('pgextwin_probe_q','owned_type','owned_payload','extra1','extra2','extra3','extra4');"))
        need(direct>0,"DIRECT_EVENT_ID")
        table_rows=json.loads(sa.query("SELECT coalesce(json_agg(json_build_object('id',id,'label',label) ORDER BY id),'[]'::json) FROM public.pgq_probe_items;"))
        need(table_rows==[{"id":1,"label":"alpha"}],"ROLLED_BACK_TABLE_ROW")
        result["producerRows"]=table_rows;result["directEventId"]=direct
        loaded=required_modules(attest(pa));need(loaded["processCreatedUtcTicks"]==before["processCreatedUtcTicks"],"PRODUCER_BACKEND_CHANGED")
        result["producerLoaded"]=loaded
        # SQL ticker calls occur only after committed producer statements, not a daemon.
        tick1=int(q("postgres","SELECT pgq.ticker('pgextwin_probe_q');"));need(tick1>initial[0]["last"],"ACTUAL_FIRST_TICK")
        result["firstTick"]=tick1
        def get_batch(session,consumer):
            x=session.query(f"SELECT pgq.next_batch('{queue_name}','{consumer}');")
            return int(x) if x else None
        def events(session,batch_id):
            need(isinstance(batch_id,int) and 0<batch_id<(1<<63),"BATCH_ID_BOUND")
            return json.loads(session.query(f"SELECT coalesce(json_agg(json_build_object('id',ev_id,'time',ev_time::text,'retry',ev_retry,'type',ev_type,'data',ev_data,'extras',json_build_array(ev_extra1,ev_extra2,ev_extra3,ev_extra4)) ORDER BY ev_id),'[]'::json) FROM pgq.get_batch_events({batch_id});"))
        phase="TWO_ACTUAL_INDEPENDENT_CONSUMERS"
        ba=get_batch(sa,consumer_a);bb=get_batch(sb,consumer_b)
        need(ba and bb and ba!=bb,"DISTINCT_ACTIVE_BATCH_IDS")
        ea=events(sa,ba);eb=events(sb,bb)
        result["firstBatches"]={"a":ba,"b":bb,"eventsA":ea,"eventsB":eb}
        need(len(ea)==2 and ea==eb and len({x["id"] for x in ea})==2 and all(x["retry"] in (0,None) for x in ea),"TWO_COMMITTED_EVENTS_NO_ROLLBACK")
        expected_direct={"id":direct,"type":"owned_type","data":"owned_payload","extras":["extra1","extra2","extra3","extra4"]}
        d=[x for x in ea if x["id"]==direct]
        need(len(d)==1 and all(d[0][k]==value for k,value in expected_direct.items()),"DIRECT_EVENT_EXACT_EXTRAS")
        tr=[x for x in ea if x["id"]!=direct];need(len(tr)==1,"TRIGGER_EVENT_ROSTER")
        tr=tr[0];payload=json.loads(tr["data"]);type_info=json.loads(tr["type"])
        # Fixed v3.5.3 triggers/jsontriga.c fill_json_type() emits structured
        # JSON op/table/pkey, not the I:id format of the non-JSON trigger.
        need(type_info=={"op":"INSERT","table":["public","pgq_probe_items"],"pkey":["id"]} and tr["extras"][0] in ("public.pgq_probe_items","pgq_probe_items",'"public"."pgq_probe_items"') and isinstance(payload,dict) and set(payload)=={"id","label"} and str(payload["id"])=="1" and payload["label"]=="alpha","JSON_TRIGGER_ACTUAL_PAYLOAD")
        result["triggerPayload"]={"id":tr["id"],"type":tr["type"],"typeDecoded":type_info,"table":tr["extras"][0],"payload":payload}
        active=cursors();need(len(active)==2 and active[0]=={"consumer":consumer_a,"last":initial[0]["last"],"current":ba,"next":tick1} and active[1]=={"consumer":consumer_b,"last":initial[1]["last"],"current":bb,"next":tick1},"TWO_ACTIVE_CURSORS")
        result["activeCursors"]=active
        need(get_batch(sb,consumer_b)==bb and events(sb,bb)==eb,"UNACKNOWLEDGED_BATCH_ID_REUSED")
        result["unackedBReused"]=True
        phase="REAL_OWNER_SCOPED_RETRY_AND_ACK"
        need(sa.query(f"SELECT pgq.event_retry({ba},{direct},0);")=="1","EVENT_RETRY_INSERT")
        need(sa.query(f"SELECT pgq.event_retry({ba},{direct},0);")=="0","DUPLICATE_RETRY_NOT_SUPPRESSED")
        retry=json.loads(q("postgres","SELECT coalesce(json_agg(json_build_object('id',rq.ev_id,'retry',rq.ev_retry,'consumer',c.co_name,'data',rq.ev_data,'extras',json_build_array(rq.ev_extra1,rq.ev_extra2,rq.ev_extra3,rq.ev_extra4))), '[]'::json) FROM pgq.retry_queue rq JOIN pgq.subscription s ON s.sub_id=rq.ev_owner AND s.sub_queue=rq.ev_queue JOIN pgq.consumer c ON c.co_id=s.sub_consumer;"))
        need(retry==[{"id":direct,"retry":1,"consumer":consumer_a,"data":"owned_payload","extras":["extra1","extra2","extra3","extra4"]}],"REAL_RETRY_OWNER")
        result["retryQueueBeforeTransfer"]=retry
        need(sa.query(f"SELECT pgq.finish_batch({ba});")=="1","ACK_FIRST_A")
        need(sa.query(f"SELECT pgq.finish_batch({ba});")=="0","DUPLICATE_ACK_NOT_SUPPRESSED")
        after_a=cursors();need(after_a==[{"consumer":consumer_a,"last":tick1,"current":None,"next":None},active[1]],"A_ACK_DOES_NOT_ADVANCE_B")
        need(get_batch(sb,consumer_b)==bb and events(sb,bb)==eb,"B_RETAINED_ACTIVE_BATCH")
        result["afterOnlyAckA"]=after_a;result["bAfterAckAUnchanged"]=True
        need(sb.query(f"SELECT pgq.finish_batch({bb});")=="1","ACK_FIRST_B")
        result["afterBothAck"]=cursors()
        need(result["afterBothAck"]==[{"consumer":name,"last":tick1,"current":None,"next":None} for name in (consumer_a,consumer_b)],"BOTH_FIRST_ACK_CURSORS")
        phase="REAL_RETRY_TRANSFER_AND_VISIBILITY"
        need(q("postgres","SELECT pgq.maint_retry_events();")=="1","ACTUAL_RETRY_TRANSFER")
        need(q("postgres","SELECT pgq.maint_retry_events();")=="0" and q("postgres","SELECT count(*) FROM pgq.retry_queue;")=="0","RETRY_QUEUE_DRAIN")
        tick2=int(q("postgres","SELECT pgq.ticker('pgextwin_probe_q');"));need(tick2>tick1,"ACTUAL_RETRY_TICK")
        ra=get_batch(sa,consumer_a);rb=get_batch(sb,consumer_b)
        need(ra and ra not in (ba,bb) and (rb is None or rb not in (ba,bb,ra)),"RETRY_BATCH_IDENTITY")
        revents=events(sa,ra);other=events(sb,rb) if rb is not None else []
        result["retryBatches"]={"tick":tick2,"a":ra,"b":rb,"eventsA":revents,"eventsB":other}
        need(len(revents)==1 and revents[0]["retry"]==1 and all(revents[0][k]==value for k,value in expected_direct.items()) and revents[0]["time"]==d[0]["time"],"ACTUAL_SAME_EVENT_RETRY_PAYLOAD")
        need(other==[],"RETRY_LEAKED_TO_OTHER_CONSUMER")
        need(sa.query(f"SELECT pgq.finish_batch({ra});")=="1","ACK_RETRY_A")
        if rb is not None:need(sb.query(f"SELECT pgq.finish_batch({rb});")=="1","ACK_EMPTY_B")
        need(get_batch(sa,consumer_a) is None and get_batch(sb,consumer_b) is None,"FINAL_BATCHES_EMPTY")
        final=cursors();need(len(final)==2 and all(x["current"] is None and x["next"] is None for x in final) and final[0]["last"]==tick2,"FINAL_IDLE_CURSORS")
        result["finalCursors"]=final;result["retryTransferredCount"]=1;result["retryQueueRemaining"]=0
        need(int(sa.query("SELECT pg_backend_pid();"))==pa and int(sb.query("SELECT pg_backend_pid();"))==pb,"ACTUAL_BACKEND_IDENTITY")
        after=required_modules(attest(pa));need(after==loaded,"LIVE_PGQ_MODULES_CHANGED")
        second_after=attest(pb);need(second_after["pid"]==pb and second_after["processCreatedUtcTicks"]==consumer_token["processCreatedUtcTicks"],"SECOND_BACKEND_CHANGED")
        result["producerAfter"]=after;result["secondConsumerAfter"]=second_after
        phase="QUEUE_AND_CONSUMER_CLEANUP"
        for name in (consumer_a,consumer_b):need(sa.query(f"SELECT pgq.unregister_consumer('{queue_name}','{name}');")=="1","ACTUAL_CONSUMER_UNREGISTER")
        need(sa.query("SELECT pgq.drop_queue('pgextwin_probe_q');")=="1" and cursors()==[],"ACTUAL_QUEUE_DROP")
        result["queueDropped"]=True
        normal=True
    finally:
        for session,label in ((sb,"pgq-other-consumer"),(sa,"pgq-producer")):
            if session is not None:
                session.close(normal)
                if not normal:
                    errfile=W/(label+".stderr")
                    if errfile.is_file():
                        with errfile.open("rb") as ef:
                            result[label+"Failure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.pgq_probe_items; DROP EXTENSION pgq;")
    q("postgres","DROP ROLE IF EXISTS pgq_admin,pgq_reader,pgq_writer;")
    clean=json.loads(q("postgres","SELECT json_build_object('rolesAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('pgq_reader','pgq_writer','pgq_admin')),'tableAbsent',to_regclass('public.pgq_probe_items') IS NULL,'schemaAbsent',to_regnamespace('pgq') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pgq'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_PGQ_REAL_CONSUMER_CURSORS_AND_OWNER_RETRY"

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
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","pgq-producer.stderr","pgq-other-consumer.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
