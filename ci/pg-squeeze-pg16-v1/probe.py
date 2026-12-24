"""Exercise the exact retained pg_squeeze same-byte DLL on PG16.16 only."""
import hashlib,json,os,queue,re,runpy,secrets,socket,subprocess,sys,threading,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; smoke_started=False; smoke_count=0; smoke_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","smokeStarted":False,"actualRepresentativeSmokeRan":False,"upstreamFullSuiteRan":False,"productAcceptance":False}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="postgres"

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

def installed_facts():
    got={}
    for name in PIN["install"]:
        p=PG/name; expected=PIN["innerMembers"][name]
        need(p.resolve()==p and p.is_file() and not p.is_symlink() and p.stat().st_size==expected["bytes"] and sha(p)==expected["sha256"],"INSTALLED_MEMBER_BYTES")
        got[name]={"bytes":p.stat().st_size,"sha256":sha(p)}
    return got

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

def pg_squeeze_api():
    """Original three squeeze calls, TOAST, and the actual autostart/stop lifecycle."""
    global smoke_started,smoke_count,smoke_exit,phase,p
    def module(t):
        expected=PIN["innerMembers"]["lib/pg_squeeze.dll"]
        need(t["pid"]>0 and t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/"lib/pg_squeeze.dll","LOADED_PRELOAD_DLL_BINDING")
        return t
    def trusted():
        got=json.loads(q("postgres","SELECT json_build_object('preload',current_setting('shared_preload_libraries'),'wal',current_setting('wal_level'),'plugins',current_setting('output_plugin_libraries'));"))
        need(got=={"preload":"pg_squeeze","wal":"logical","plugins":"pg_squeeze"},"FIXED_TRUSTED_PLUGIN_SETTINGS")
        return got
    smoke=B/"functional.sql";need(smoke.stat().st_size==PIN["smoke"]["bytes"] and sha(smoke)==PIN["smoke"]["sha256"],"FIXED_SETUP_PIN")
    phase="PG_SQUEEZE_FIRST_CLUSTER"
    result["firstTrustedSettings"]=trusted()
    first=module(own_postmaster());result["firstPostmaster"]=first
    phase="PG_SQUEEZE_FIXED_TABLE_TOAST_SQL"
    smoke_started=True;smoke_count+=1
    fixture=tool("psql",psql_args("postgres")+["-c","SET statement_timeout = 30000","-f",smoke],130);result["fixtureExit"]=fixture.returncode
    got=json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='pg_squeeze'),"
        "'aRows',(SELECT count(*) FROM a),'aValues',(SELECT bool_and(i BETWEEN 1 AND 10 AND j IS NOT DISTINCT FROM i) FROM a),"
        "'descIndex',to_regclass('public.a_i_idx_desc') IS NOT NULL,'bRows',(SELECT count(*) FROM b),'bCopyRows',(SELECT count(*) FROM b_copy),"
        "'toastMismatches',(SELECT count(*) FROM b FULL JOIN b_copy USING(i) WHERE b.i IS NULL OR b_copy.i IS NULL OR b.t IS DISTINCT FROM b_copy.t));"))
    need(got=={"version":"1.9","aRows":10,"aValues":True,"descIndex":True,"bRows":10,"bCopyRows":10,"toastMismatches":0},"ACTUAL_TABLE_AND_TOAST")
    result["actualTableToast"]=got;result["fixedGuardBlocksCompleted"]=PIN["smoke"]["guardBlocks"];result["fixedSqueezeCallsCompleted"]=PIN["smoke"]["squeezeCalls"]
    result["firstPostmasterBeforeStop"]=module(own_postmaster());need(result["firstPostmasterBeforeStop"]==first,"FIRST_POSTMASTER_CHANGED")
    phase="PG_SQUEEZE_NORMAL_RESTART"
    stop=tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
    p.wait(timeout=10);need(stop.returncode==0 and p.returncode==0 and not (data/"postmaster.pid").exists(),"FIRST_NORMAL_STOP")
    result["firstNormalStop"]=True;p=None
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:f.write("\nsqueeze.worker_autostart = 'postgres'\nsqueeze.worker_role = 'postgres'\n")
    with (W/"postgres2.out").open("xb") as stdout,(W/"postgres2.err").open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),"-D",str(data)],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"SECOND_POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-t",1],4,True).returncode==0:break
        time.sleep(.4)
    else:raise ValueError("SECOND_POSTMASTER_NOT_READY")
    second=module(own_postmaster());need(second["pid"]!=first["pid"] and second["processCreatedUtcTicks"]!=first["processCreatedUtcTicks"],"DISTINCT_RESTART_PROCESS")
    result["secondPostmaster"]=second;result["secondTrustedSettings"]=trusted()
    settings=json.loads(q("postgres","SELECT json_build_object('role',current_setting('squeeze.worker_role'),'autostart',current_setting('squeeze.worker_autostart'),'data',current_setting('data_directory'),'port',current_setting('port'),'listen',current_setting('listen_addresses'),'connected',pg_catalog.host(inet_server_addr()),'version',current_setting('server_version_num'));"))
    need(settings["role"]==settings["autostart"]=="postgres" and Path(settings["data"]).resolve()==data and settings["port"]==str(port) and settings["listen"]==settings["connected"]=="127.0.0.1" and settings["version"]=="160016","SECOND_CLUSTER_IDENTITY")
    result["secondSettings"]=settings
    phase="PG_SQUEEZE_WORKER_AUTOSTART"
    def wait_worker(present,seconds):
        deadline=time.monotonic()+seconds;observations=0
        while time.monotonic()<deadline:
            time.sleep(PIN["smoke"]["pollSeconds"]);observations+=1
            r=tool("psql",psql_args("postgres")+["-c","SET statement_timeout = 30000","-c",PIN["smoke"]["workerQuery"]],20)
            if r.stdout.strip()==("t" if present else "f"):return {"present":present,"observations":observations,"timeoutSeconds":seconds}
        raise ValueError("SQUEEZE_WORKER_WAIT_TIMEOUT")
    result["autostartWorker"]=wait_worker(True,PIN["smoke"]["autostartSeconds"])
    workers=json.loads(q("postgres","SELECT coalesce(json_agg(pid),'[]') FROM pg_stat_activity WHERE backend_type='squeeze worker' AND datname='postgres';"))
    need(len(workers)>0 and all(isinstance(i,int) and i>0 and i!=second["pid"] for i in workers),"ACTUAL_WORKER_PID")
    result["workerModules"]=[module(attest(i)) for i in workers]
    phase="PG_SQUEEZE_WORKER_STOP"
    stop=tool("psql",psql_args("postgres")+["-c","SET statement_timeout = 30000","-c",PIN["smoke"]["stopQuery"]],40);smoke_exit=stop.returncode
    result["stopWorkerExit"]=smoke_exit;result["stoppedWorker"]=wait_worker(False,PIN["smoke"]["stopSeconds"])
    result["secondPostmasterAfter"]=module(own_postmaster());need(result["secondPostmasterAfter"]==second,"SECOND_POSTMASTER_CHANGED")
    result["ownedScratchClusterOnly"]=True

def main():
    global p,port,data,phase,cleanup_ok,smoke_started,smoke_count,smoke_exit
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()) is not None,"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1");result["runnerToken"]=attest()
    phase="VERIFY_WINDOWS_TOOLS"
    staged=json.loads(STAGE.read_bytes()); result["toolVersions"]={}
    for name,expected in PIN["sdk"]["tools"].items():
        exe=PG/name; observed=staged["tools"][name]
        need(exe.is_absolute() and observed["bytes"]==expected["bytes"]==exe.stat().st_size and observed["sha256"]==expected["sha256"]==sha(exe) and observed["machine"]=="AMD64","LIVE_TOOL_PIN")
        if name.endswith(".exe"):
            out=invoke(exe,["--version"]).stdout.splitlines()
            need(out and re.search(r"(?<![0-9])16\.16(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
            result["toolVersions"][name]={**observed,"version":out[0],"launchExit":0}
        else:result["libpqByteReadback"]=observed
    phase="LOCAL_CLUSTER_PREFLIGHT"
    need((B/"egress.json").is_file(),"EGRESS_READBACK_REQUIRED")
    e=json.loads((B/"egress.json").read_bytes())
    verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    expected_programs=[str(BIN/x) for x in ("postgres.exe","psql.exe","pg_ctl.exe","initdb.exe")]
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
    # Avoid PostgreSQL's reserved pg_ role prefix.
    # Same non-elevated SCRAM cluster and exact argv except the valid private role.
    need(not SQL_USER.lower().startswith("pg_"),"BOOTSTRAP_ROLE_RESERVED")
    phase="INITDB_OWNED_CLUSTER"
    initialized=tool("initdb",["-D",data,"-U",SQL_USER,"--auth=scram-sha-256","--pwfile="+str(pfile),"--encoding=UTF8","--locale=C"],70,True)
    output=(initialized.stdout+"\n"+initialized.stderr).lower()
    classes={
        "RESERVED_SUPERUSER_NAME":("superuser name","pg_","reserved"),
        "ACCESS_DENIED":("access is denied",),
        "PERMISSION_DENIED":("permission denied",),
        "LOCALE_ERROR":("invalid locale",),
        "CHILD_EXIT":("child process exited",),
        "DIRECTORY_EXISTS":("exists but is not empty",),
        "DISK_SPACE":("no space left",),
    }
    matched=[k for k,parts in classes.items() if all(x in output for x in parts)]
    result["initdbEvidence"]={"exit":initialized.returncode,"bootstrapRolePgPrefix":False,"outputEncoding":"decoded UTF-8, re-encoded UTF-8 for hash",
        "stdoutBytes":len(initialized.stdout.encode("utf-8")),"stdoutSha256":hashlib.sha256(initialized.stdout.encode("utf-8")).hexdigest(),
        "stderrBytes":len(initialized.stderr.encode("utf-8")),"stderrSha256":hashlib.sha256(initialized.stderr.encode("utf-8")).hexdigest(),
        "knownClasses":matched,"pgVersionFilePresent":(data/"PG_VERSION").is_file(),"configPresent":(data/"postgresql.conf").is_file()}
    need(initialized.returncode==0,"TOOL_EXIT_INITDB")
    phase="LOCAL_CLUSTER_PREFLIGHT"
    pfile.unlink()
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nstatement_timeout = '60s'\nshared_preload_libraries = 'pg_squeeze'\nwal_level = logical\noutput_plugin_libraries = 'pg_squeeze'\n")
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
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'timezone',current_setting('TimeZone')) "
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
    phase="STAGED_PACKAGE_AND_PG_SQUEEZE"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='pg_squeeze'")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_PG_SQUEEZE_API"
    pg_squeeze_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["newBuildClosure"]="HOLD_NOT_RUN";result["status"]="PASS_REPRESENTATIVE_PG_SQUEEZE_TABLE_TOAST_WORKER_AND_LOADED_DLL"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SMOKE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SMOKE_INCOMPLETE") if smoke_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
    # Keep only a bounded typed SQLSTATE and digest, never raw log text.
    err=W/"api.stderr"
    if err.is_file():
        b=err.read_bytes();result["apiStderrSha256"]=hashlib.sha256(b).hexdigest()
        m=re.search(rb"(?m)^(?:[^\r\n]*?: )?ERROR: +([0-9A-Z]{5}):",b)
        result["firstSqlState"]=m.group(1).decode("ascii") if m else None
finally:
    result["phase"]=phase
    try:
        if p is not None:
            own_postmaster()
            tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
            p.wait(timeout=10);cleanup_ok=p.returncode==0 and not (data/"postmaster.pid").exists()
        else:cleanup_ok=True
    except Exception:cleanup_ok=False
    credential_ok=False
    try:
        for n in ("pgpass","initpass"):
            f=W/n
            if f.exists():f.unlink()
        credential_ok=all(not (W/n).exists() for n in ("pgpass","initpass"))
    except OSError:credential_ok=False
    result["credentialFilesRemoved"]=credential_ok
    cleanup_ok=cleanup_ok and credential_ok
    result.update(smokeStarted=smoke_started,actualRepresentativeSmokeRan=smoke_started,launchCount=smoke_count,smokeExit=smoke_exit,
                  upstreamFullSuiteRan=False,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):result["status"]="SMOKE_INCOMPLETE"
    (W/"work-facts.json").write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
