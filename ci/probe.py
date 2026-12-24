"""Exercise only the exact retained pg_qualstats package inside one LocalService cluster."""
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
SQL_USER="qualstats16_admin"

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_QUALSTATS_MODULE")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_qualstats'\npg_qualstats.sample_rate = 1\npg_qualstats.track_constants = on\npg_qualstats.resolve_oids = off\npg_qualstats.track_pg_catalog = off\nmax_parallel_workers_per_gather = 0\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="PRELOAD_CURRENT_EXTENSION"
    server=start_server("preload-on");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_qualstats","QUALSTATS_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    q("postgres","CREATE EXTENSION pg_qualstats; CREATE ROLE qualstats_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS; CREATE TABLE public.pgextwin_qstats_probe(id integer,payload integer,bucket integer); CREATE TABLE public.pgextwin_qstats_join(id integer); INSERT INTO public.pgextwin_qstats_probe SELECT g,g%10,(g/10)%10 FROM generate_series(0,199) g; INSERT INTO public.pgextwin_qstats_join SELECT g FROM generate_series(0,19) g; ANALYZE public.pgextwin_qstats_probe; ANALYZE public.pgextwin_qstats_join;")
    api=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_qualstats'),'enabled',current_setting('pg_qualstats.enabled')::boolean,'sampleRate',current_setting('pg_qualstats.sample_rate')::numeric,'trackConstants',current_setting('pg_qualstats.track_constants')::boolean,'resolveOids',current_setting('pg_qualstats.resolve_oids')::boolean,'trackCatalog',current_setting('pg_qualstats.track_pg_catalog')::boolean,'roleOrdinary',NOT (SELECT rolsuper FROM pg_roles WHERE rolname='qualstats_reader'),'resetDenied',NOT has_function_privilege('qualstats_reader','public.pg_qualstats_reset()','EXECUTE'),'probeOid','public.pgextwin_qstats_probe'::regclass::oid,'joinOid','public.pgextwin_qstats_join'::regclass::oid,'intEqOid','=(integer,integer)'::regoperator::oid);"))
    need(api["version"]=="2.1.4" and api["enabled"] is True and api["sampleRate"]==1 and api["trackConstants"] is True and api["resolveOids"] is False and api["trackCatalog"] is False and api["roleOrdinary"] is True and api["resetDenied"] is True and len({api["probeOid"],api["joinOid"],api["intEqOid"]})==3,"QUALSTATS_CURRENT_API")
    result["currentApi"]=api
    session=None;normal=False
    try:
        session=Session("qual-probe")
        pid=int(session.query("SELECT pg_backend_pid();"));need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
        before=required_module(attest(pid));result["loadedBefore"]=before
        probe=api["probeOid"];join=api["joinOid"];op=api["intEqOid"]
        phase="SIMPLE_PREDICATE_COUNTS_AND_CONSTANTS"
        q("postgres","SELECT pg_qualstats_reset();")
        # No indexes; sequential filter of exactly 200 rows, 20 matches.
        # Two identical constant=3 executions and one constant=7 execution.
        matches=[int(session.query(f"SELECT count(*) FROM public.pgextwin_qstats_probe WHERE payload={n};")) for n in (3,3,7)]
        need(matches==[20,20,20],"ACTUAL_FILTER_RESULTS");result["simpleQueryRows"]=matches
        rows=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('pidRelation',lrelid,'attnum',lattnum,'opno',opno,'qualnodeid',qualnodeid::text,'uniquequalnodeid',uniquequalnodeid::text,'occurrences',occurences,'executions',execution_count,'filtered',nbfiltered,'constant',constvalue,'eval',eval_type) ORDER BY occurences,uniquequalnodeid),'[]'::json) FROM pg_qualstats WHERE lrelid={probe} AND lattnum=2 AND opno={op} AND rrelid IS NULL AND eval_type='f'"))
        need(len(rows)==2 and all(x["pidRelation"]==probe and x["attnum"]==2 and x["opno"]==op and x["eval"]=="f" and x["constant"] for x in rows),"SIMPLE_QUAL_ROSTER")
        need(len({x["qualnodeid"] for x in rows})==1 and len({x["uniquequalnodeid"] for x in rows})==2 and len({x["constant"] for x in rows})==2,"NORMALIZED_VS_CONSTANT_HASH")
        need([(x["occurrences"],x["executions"],x["filtered"]) for x in rows]==[(1,200,180),(2,400,360)],"EXACT_FILTER_COUNTS")
        result["simpleQuals"]=rows
        phase="INDEX_ADVISOR_OUTPUT_ONLY"
        adv=json.loads(q("postgres","SELECT pg_qualstats_index_advisor(min_filter=>50,min_selectivity=>30);"))
        expected="CREATE INDEX ON public.pgextwin_qstats_probe USING btree (payload)"
        selected=[x["ddl"] for x in adv.get("indexes",[]) if isinstance(x,dict) and x.get("ddl")==expected]
        need(selected==[expected] and isinstance(adv.get("unoptimised"),list),"INDEX_ADVISOR_OWNED_DDL")
        need(q("postgres",f"SELECT count(*) FROM pg_index WHERE indrelid={probe};")=="0","ADVICE_NOT_EXECUTED")
        result["indexAdvisor"]={"expectedOwnedDDL":expected,"matched":True,"actualIndexCount":0,"ddlExecuted":False}
        phase="ORDINARY_MASK_AND_RESET"
        masked=json.loads(q("postgres",f"SET ROLE qualstats_reader; SELECT json_build_object('role',current_user,'masked',(SELECT count(*) FROM pg_qualstats WHERE lrelid={probe} AND lattnum=2 AND opno={op} AND eval_type='f' AND constvalue='<insufficient privilege>'));"))
        need(masked["role"]=="qualstats_reader" and masked["masked"]==2,"CONSTANT_PRIVACY")
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE qualstats_reader; SELECT pg_qualstats_reset();"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"RESET_PRIVILEGE")
        result["reader"]={**masked,"resetSqlstate":"42501","mode":"SET ROLE, not separate LOGIN"}
        q("postgres","SELECT pg_qualstats_reset();")
        need(q("postgres",f"SELECT count(*) FROM pg_qualstats WHERE lrelid={probe} OR rrelid={probe};")=="0","RESET_NOT_CLEARED")
        result["adminResetCleared"]=True
        phase="AND_PARENT_GROUP"
        need(session.query("SELECT count(*) FROM public.pgextwin_qstats_probe WHERE payload=3 AND bucket=1;")=="2","ACTUAL_AND_QUERY")
        androws=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('relid',lrelid,'attnum',lattnum,'qualid',qualid::text,'uniquequalid',uniquequalid::text,'opno',opno) ORDER BY lattnum),'[]'::json) FROM pg_qualstats WHERE lrelid={probe} AND lattnum IN (2,3) AND opno={op} AND rrelid IS NULL AND qualid IS NOT NULL"))
        need(len(androws)==2 and [x["attnum"] for x in androws]==[2,3] and len({x["qualid"] for x in androws})==1 and len({x["uniquequalid"] for x in androws})==1 and all(x["qualid"] not in (None,"0") for x in androws),"AND_PARENT_SAME_GROUP")
        qualid=int(androws[0]['qualid'])
        grouped=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('relid',relid,'attnums',attnums,'qualid',qualid::text,'opno',opno)),'[]'::json) FROM pg_qualstats_all WHERE relid={probe} AND opno={op} AND qualid={qualid}::bigint"))
        need(any(sorted(x["attnums"])==[2,3] and x["qualid"]==androws[0]["qualid"] for x in grouped),"ALL_VIEW_AND_COLUMNS")
        result["andGroup"]={"actualRows":2,"children":androws,"grouped":grouped}
        q("postgres","SELECT pg_qualstats_reset();")
        need(q("postgres",f"SELECT count(*) FROM pg_qualstats WHERE lrelid={probe} OR rrelid={probe};")=="0","RESET_AFTER_AND")
        phase="ACTUAL_JOIN_PREDICATE"
        session.send("SET enable_hashjoin=off; SET enable_mergejoin=off;")
        need(session.query("SELECT count(*) FROM public.pgextwin_qstats_probe a JOIN public.pgextwin_qstats_join b ON a.id=b.id;")=="20","ACTUAL_JOIN_QUERY")
        jr=json.loads(q("postgres",f"SELECT coalesce(json_agg(json_build_object('lrelid',lrelid,'lattnum',lattnum,'rrelid',rrelid,'rattnum',rattnum,'opno',opno,'occurrences',occurences,'executions',execution_count,'filtered',nbfiltered)),'[]'::json) FROM pg_qualstats WHERE ((lrelid={probe} AND rrelid={join}) OR (lrelid={join} AND rrelid={probe})) AND opno={op} AND lattnum=1 AND rattnum=1"))
        need(bool(jr) and all(x["occurrences"]>0 and x["executions"]>0 and {x["lrelid"],x["rrelid"]}=={probe,join} for x in jr),"JOIN_BOTH_REAL_RELATIONS")
        result["joinPredicate"]={"actualRows":20,"records":jr}
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==before,"LIVE_QUALSTATS_MODULE_CHANGED")
        result["loadedAfter"]=after
        normal=True
    finally:
        if session is not None:
            try:session.close(normal)
            finally:
                if not normal:
                    f=W/"qual-probe.stderr"
                    with f.open("rb") as stream:result["ownedSessionFailure"]=psql_failure_fact(stream.read(65536).decode("utf-8",errors="replace"),session.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","SELECT pg_qualstats_reset(); DROP TABLE public.pgextwin_qstats_join,public.pgextwin_qstats_probe; DROP ROLE qualstats_reader; DROP EXTENSION pg_qualstats;")
    clean=json.loads(q("postgres","SELECT json_build_object('roleAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='qualstats_reader'),'tablesAbsent',to_regclass('public.pgextwin_qstats_probe') IS NULL AND to_regclass('public.pgextwin_qstats_join') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='pg_qualstats'));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False;result["advisorDDLExecuted"]=False
    suite_exit=0;result["status"]="PASS_QUALSTATS_REAL_COUNTS_AND_JOIN_ADVISOR"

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
    wanted=[W/n for n in ("preload-on.stdout","preload-on.stderr","qual-probe.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
