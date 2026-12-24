"""Exercise only the exact current pg_partman package inside one LocalService cluster."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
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
SQL_USER="partman16_admin"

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
    if label=="preload-on":result["bgwStartAttempted"]=True
    with (W/(label+".stdout")).open("xb") as stdout,(W/(label+".stderr")).open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
        if label=="preload-on":
            suite_started=True;suite_started_count+=1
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

def fixture(n):
    f=B/n;x=PIN["smoke"]["bgwPhase1Fixture"][n]
    need(f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LIVE_FIXTURE_PIN")
    tool("psql",psql_args("postgres")+["-f",str(f)],60)
    need(sha(f)==x["sha256"],"FIXTURE_CHANGED")

# The exact historical count query, with an owned disposable parent only.
COUNT_SQL="SELECT count(*) FROM pg_inherits WHERE inhparent='public.pgextwin_bgw_parent'::regclass"
WORKERS_SQL=("SELECT coalesce(json_agg(json_build_object('pid',pid,'backendStart',backend_start::text)), '[]'::json) "
 "FROM pg_stat_activity WHERE application_name='pg_partman dynamic background worker' "
 "AND backend_type='pg_partman background worker' AND usename='partman_maintainer' AND datname='postgres' "
 "AND position('run_maintenance_proc' in query)>0")

def workers():
    return json.loads(q("postgres",WORKERS_SQL))

def required_module(t):
    dll=PIN["install"][0];expected=PIN["innerMembers"][dll]
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_BGW_MODULE_PIN")
    return t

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
    fixed_members()
    phase="SQL_SETUP_WITHOUT_PRELOAD"
    initial=start_server("preload-off")
    result["withoutPreload"]=read_cluster(initial)
    need(result["withoutPreload"]["preload"]=="" and initial["moduleSha256"] is None,"UNEXPECTED_INITIAL_PRELOAD")
    result["sqlSetupStarted"]=True
    fixture("bgw-setup.sql")
    api=json.loads(q("postgres","SELECT json_build_object('version',e.extversion,'schema',n.nspname,"
        "'maintainerNonSuperuser',NOT (SELECT rolsuper FROM pg_roles WHERE rolname='partman_maintainer'),"
        "'maintenanceProc', EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace s ON s.oid=p.pronamespace WHERE s.nspname='partman' AND p.proname='run_maintenance_proc' AND p.prokind='p'),"
        "'routedRows',(SELECT count(*) FROM public.pgextwin_bgw_parent WHERE tableoid<>'public.pgextwin_bgw_parent'::regclass)) "
        "FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='pg_partman'"))
    # The historical setup itself called create_parent by its named public API;
    # do not invent a signature constraint beyond that successful real call.
    need(api["version"]=="5.5.1" and api["schema"]=="partman" and api["maintainerNonSuperuser"] is True
         and api["maintenanceProc"] is True and api["routedRows"]==1,"CURRENT_API_AND_ROLE")
    api["createParentNamedCallExecuted"]=True;result["currentApi"]=api
    expected=int(q("postgres",COUNT_SQL));need(expected>=2,"INITIAL_CHILD_COUNT")
    fixture("bgw-drop.sql");fixture("bgw-grants.sql")
    remaining=int(q("postgres",COUNT_SQL));need(remaining==expected-1,"CONTROLLED_CHILD_REMOVAL")
    stop_server();result["initialCleanStop"]=True
    phase="BGW_PRELOAD_START"
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:
        f.write("\nshared_preload_libraries = 'pg_partman_bgw'\npg_partman_bgw.dbname = 'postgres'\n"
                "pg_partman_bgw.role = 'partman_maintainer'\npg_partman_bgw.interval = 2\n"
                "pg_partman_bgw.maintenance_wait = 8\npg_partman_bgw.jobmon = off\n"
                "log_min_messages = debug1\nlog_line_prefix = '%m [%p] '\n")
    server=start_server("preload-on")
    result["withPreload"]=read_cluster(server)
    need(result["withPreload"]["preload"]=="pg_partman_bgw","BGW_PRELOAD_SETTING")
    result["postmasterModule"]=required_module(server)
    g=json.loads(q("postgres","SELECT json_build_object('dbname',current_setting('pg_partman_bgw.dbname'),"
       "'role',current_setting('pg_partman_bgw.role'),'interval',current_setting('pg_partman_bgw.interval'),"
       "'wait',current_setting('pg_partman_bgw.maintenance_wait'),'jobmon',current_setting('pg_partman_bgw.jobmon'))"))
    need(g=={"dbname":"postgres","role":"partman_maintainer","interval":"2","wait":"8","jobmon":"off"},"BGW_GUC_READBACK")
    result["bgwGucs"]=g
    # A documented bounded wait after maintenance gives the dynamic worker a
    # live observation window, but never performs the maintenance manually.
    phase="BGW_AUTOMATIC_REPLENISH_AND_LIVE_MODULE"
    observed={};timeout=time.monotonic()+90
    while time.monotonic()<timeout:
        for row in workers():
            pid=row["pid"]
            if pid in observed:continue
            log_before=len((W/"preload-on.stderr").read_bytes())
            try:t=attest(pid)
            except (ValueError,subprocess.TimeoutExpired):
                if row not in workers():continue
                raise
            if row not in workers():continue
            required_module(t)
            need(t["pid"]==pid,"DYNAMIC_WORKER_PID")
            observed[pid]={"logStartByte":log_before,"backend":row,"module":t,"role":"partman_maintainer","applicationName":"pg_partman dynamic background worker",
                           "database":"postgres","sameBackendAfterProcessObservation":True}
        log_bytes=(W/"preload-on.stderr").read_bytes()
        log=log_bytes.decode("utf-8",errors="replace")
        need(not re.search(r"FATAL:|permission denied|could not load library",log,re.I),"BGW_FATAL_OR_PERMISSION")
        matched=[pid for pid in observed if re.search(r"\["+str(pid)+r"\]\s+DEBUG(?:1)?:\s+[^\r\n]*run_maintenance_proc[^\r\n]*called by role partman_maintainer on database postgres",log_bytes[observed[pid]["logStartByte"]:].decode("utf-8",errors="replace"))]
        recovered=int(q("postgres",COUNT_SQL))
        if matched and recovered>=expected:
            result["bgwEvidence"]={"expectedChildren":expected,"afterControlledDrop":remaining,"recoveredChildren":recovered,
                "dynamicWorker":observed[matched[0]],"samePidMaintenanceLogObserved":True,"matchedLogAppendedAfterObservationStarted":True,"manualMaintenanceInvoked":False}
            break
        time.sleep(.25)
    else:raise ValueError("BGW_LIVE_MODULE_OR_REPLENISHMENT_TIMEOUT")
    fixed_members()
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    suite_exit=0;result["status"]="PASS_CURRENT_BGW_LOAD"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
    if result.get("sqlSetupStarted") and not suite_started:result["bgwSuiteStarted"]=False;result["setupOnlyExecution"]=True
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
    wanted=[W/n for n in ("preload-off.stdout","preload-off.stderr","preload-on.stdout","preload-on.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
