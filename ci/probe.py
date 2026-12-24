"""Exercise only the exact current pg_statviz package inside one LocalService cluster."""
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
SQL_USER="sv17_admin"
MONITOR_USER="sv17_monitor"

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

def psql_args(db,user=SQL_USER):
    return ["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-h","127.0.0.1","-p",str(port),"-U",user,"-d",db]

def q(db,sql,user=SQL_USER):
    return tool("psql",psql_args(db,user)+["-c",sql]).stdout.strip()

def own_postmaster():
    pid_file=data/"postmaster.pid"
    r=pid_file.read_text().splitlines()
    need(len(r)>3 and int(r[0])==p.pid and int(r[3])==port and p.poll() is None,"OWNED_SERVER_PID")
    return attest(p.pid)

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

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
    with (W/"postgres.out").open("xb") as stdout,(W/"postgres.err").open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-t",1],4,True).returncode==0:
            break
        time.sleep(.4)
    else:raise ValueError("POSTMASTER_NOT_READY")
    server=own_postmaster()
    phase="LOOPBACK_DB"
    info=json.loads(q("postgres","SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,"
        "'encoding',current_setting('server_encoding'),'listen',current_setting('listen_addresses'),"
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text ) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
    # host(inet) returns the actual address, whereas an explicit text cast
    # retains the /32 prefix. Never broaden the exact 127.0.0.1 comparison.
    db_checks={
        "serverVersionNum":info["n"]==PIN["serverVersionNum"],
        "serverVersion":info["version"].split()[0]==PIN["pgVersion"],
        "ownedDataDirectory":Path(info["data"]).resolve()==data,
        "collateC":info["collate"]=="C",
        "ctypeC":info["ctype"]=="C",
        "encodingUTF8":info["encoding"]=="UTF8",
        "listenLoopbackOnly":info["listen"]=="127.0.0.1",
        "connectedLoopbackOnly":info["connected"]=="127.0.0.1",
    }
    result["loopbackDbChecks"]=db_checks
    result["loopbackDbFailedChecks"]=[k for k,v in db_checks.items() if not v]
    result["legacyInetTextHadExpectedSlash32"]=info["connectedText"]=="127.0.0.1/32"
    # Do not return arbitrary unexpected addresses in the failure receipt.
    need(all(db_checks.values()),"SERVER_VERSION_SETTINGS")
    result["cluster"]={**{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}
    phase="FIXED_CURRENT_SQL_SMOKE"
    # Reuse only the known, version-pinned historical SQL smoke. No official
    # upstream REGRESS, Python, DLL or upgrade-sequence claim in this lane.
    data_sql=B/"smoke.sql"; input_hash=sha(data_sql)
    need(input_hash==PIN["smoke"]["sqlBody"]["sha256"] and data_sql.stat().st_size==PIN["smoke"]["sqlBody"]["bytes"],"LIVE_SMOKE_SQL")
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='pg_statviz'")=="0","FRESH_DATABASE")
    for n in PIN["install"]:
        pth=PG/n
        need(pth.stat().st_size==PIN["innerMembers"][n]["bytes"] and sha(pth)==PIN["innerMembers"][n]["sha256"],"LIVE_SQL_MEMBER_PIN")
    with (W/"smoke.stdout").open("xb") as stdout,(W/"smoke.stderr").open("xb") as stderr:
        with subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres"),"-f",str(data_sql)],env=env,cwd=W,
                              stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr) as worker:
            suite_started=True;suite_started_count+=1
            try:suite_exit=worker.wait(timeout=120)
            except subprocess.TimeoutExpired:
                worker.kill();worker.wait(timeout=8);raise
    result["sqlSmoke"]={"sqlSha256":input_hash,"exitStatus":suite_exit,"onErrorStop":True,
                         "historicalSmokeBodyReused":True,"noUpstreamRegressionClaim":True,"sqlOnly":True}
    if suite_exit!=0:
        result["status"]="SUITE_FAILED";return
    need(sha(data_sql)==input_hash,"SMOKE_INPUT_CHANGED")
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='pg_statviz'")=="0","DROP_EXTENSION_NOT_OBSERVED")
    result["sqlSmoke"].update(verifiedSqlMembers=len(PIN["install"]),assertionsPassed=True,
                               dropExtensionObserved=True,nativeDllApplicable=False,pythonExecuted=False)
    phase="PGMONITOR_PUBLIC_API"
    # Real login as a fresh locally generated non-superuser, not SET ROLE
    # or current_user inherited from a superuser connection. Never emit
    # password or raw command/log contents. Disposable owned cluster only.
    monitor_secret=secrets.token_hex(30)
    with pgpass.open("a",encoding="ascii") as f:
        f.write(f"127.0.0.1:{port}:*:{MONITOR_USER}:{monitor_secret}\n")
    sql=(f"CREATE ROLE {MONITOR_USER} LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '{monitor_secret}';"
         f" GRANT pg_monitor TO {MONITOR_USER}; CREATE EXTENSION pg_statviz;")
    setup=subprocess.run([str(BIN/"psql.exe"),*psql_args("postgres")],input=sql,env=env,cwd=W,
                         capture_output=True,encoding="utf-8",errors="replace",timeout=20)
    del monitor_secret,sql
    need(setup.returncode==0,"MONITOR_SETUP")
    del setup
    def monitor(sql):
        return q("postgres",sql,MONITOR_USER)
    actor=json.loads(monitor("SELECT json_build_object('current',current_user,'session',session_user,"
       "'superuser',r.rolsuper,'createrole',r.rolcreaterole,'createdb',r.rolcreatedb,"
       "'pgMonitor',pg_has_role(current_user,'pg_monitor','MEMBER'),"
       "'addr',pg_catalog.host(pg_catalog.inet_server_addr())) FROM pg_roles r WHERE r.rolname=current_user"))
    actor_ok=actor=={"current":MONITOR_USER,"session":MONITOR_USER,"superuser":False,
                    "createrole":False,"createdb":False,"pgMonitor":True,"addr":"127.0.0.1"}
    need(actor_ok,"MONITOR_ACTOR")
    result["pgMonitorApi"]={"separateLogin":True,"nonSuperuser":True,"pgMonitorMember":True,
                            "loopback":True,"fixtureVersion":PIN["extensionSqlVersion"]}
    m=result["pgMonitorApi"]
    need(monitor("SELECT extversion FROM pg_extension WHERE extname='pg_statviz'")=="1.3","MONITOR_EXTVERSION")
    need(monitor("SELECT to_regclass('pg_catalog.pg_stat_lock') IS NULL")=="t","PG19_LOCK_STATS_NOT_APPLICABLE")
    view_expected="t" if PIN["pgMajor"]>=16 else "f"
    need(monitor("SELECT to_regclass('pg_catalog.pg_stat_io') IS NOT NULL")==view_expected,"VERSION_IO_VIEW")
    m["ioDisposition"]=PIN["monitorApi"]["ioDisposition"]
    m["lockwaitDisposition"]=PIN["monitorApi"]["lockwaitDisposition"]
    need(monitor("SELECT count(*) FROM pgstatviz.snapshots")=="0","MONITOR_EMPTY_START")
    monitor("SELECT pgstatviz.snapshot()")
    time.sleep(.1)
    monitor("SELECT pgstatviz.snapshot()")
    stats_sql=("SELECT json_build_object('snapshots',(SELECT count(*) FROM pgstatviz.snapshots),"
       "'lockwait',(SELECT count(*) FROM pgstatviz.lockwait),"
       "'lockwaitArray',(SELECT count(*) FROM pgstatviz.lockwait WHERE jsonb_typeof(lockwait_stats)='array'),"
       "'io',(SELECT count(*) FROM pgstatviz.io),"
       "'wal',(SELECT count(*) FROM pgstatviz.wal),"
       "'buf',(SELECT count(*) FROM pgstatviz.buf),"
       "'conn',(SELECT count(*) FROM pgstatviz.conn),"
       "'db',(SELECT count(*) FROM pgstatviz.db))")
    def expected_counts(n):
        return {"snapshots":n,"lockwait":0,"lockwaitArray":0,
                "io":n if PIN["pgMajor"]>=16 else 0,"wal":n,"buf":n,"conn":n,"db":n}
    n=json.loads(monitor(stats_sql));m["beforeDelete"]=n
    need(n==expected_counts(2),"MONITOR_TWO_SNAPSHOTS")
    removed=monitor("WITH d AS (DELETE FROM pgstatviz.snapshots WHERE snapshot_tstamp < "
                    "(SELECT max(snapshot_tstamp) FROM pgstatviz.snapshots) RETURNING 1) SELECT count(*) FROM d")
    need(removed=="1","MONITOR_DELETE_OLDER")
    n=json.loads(monitor(stats_sql));m["afterDeleteOlder"]=n
    need(n==expected_counts(1),"MONITOR_CASCADE")
    monitor("SELECT pgstatviz.delete_snapshots()")
    n=json.loads(monitor(stats_sql));m["afterDeleteAll"]=n
    need(n==expected_counts(0),"MONITOR_DELETE_ALL")
    q("postgres","DROP EXTENSION pg_statviz; DROP ROLE "+MONITOR_USER)
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='pg_statviz'")=="0","MONITOR_DROP_EXTENSION")
    need(q("postgres","SELECT count(*) FROM pg_roles WHERE rolname='"+MONITOR_USER+"'")=="0","MONITOR_DROP_ROLE")
    after={}
    for n in PIN["install"]:
        path=PG/n
        after[n]={"bytes":path.stat().st_size,"sha256":sha(path)}
        need(after[n]==PIN["innerMembers"][n],"LIVE_SQL_MEMBER_CHANGED")
    m.update({"installedMembersAfter":after,"roleAndExtensionRemoved":True,"pg19LockwaitSnapshotRows":False,
              "actualLockContentionGenerated":False,"pythonUtilityExecuted":False})
    result["status"]="PASS_CURRENT_SQL_PGMONITOR"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        if p is not None:
            own_postmaster()
            tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
            p.wait(timeout=10)
            cleanup_ok=p.returncode==0 and not (data/"postmaster.pid").exists()
        else: cleanup_ok=True
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    wanted=[W/n for n in ("smoke.stdout","smoke.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
