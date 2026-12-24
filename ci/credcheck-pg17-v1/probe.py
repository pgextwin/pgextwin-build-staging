"""Exercise the exact retained credcheck same-byte DLL on PG17.12 only."""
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

def credcheck_api():
    """Exact historical SQL policy and Win32 persistence assertions in a private disposable cluster."""
    global smoke_started,smoke_count,smoke_exit,phase,p
    def module(t):
        expected=PIN["innerMembers"]["lib/credcheck.dll"]
        need(t["pid"]>0 and t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/"lib/credcheck.dll","LOADED_PRELOAD_DLL_BINDING")
        return t
    def trusted():
        got=json.loads(q("postgres","SELECT json_build_object('preload',current_setting('shared_preload_libraries'),'lastlog',current_setting('credcheck.lastlog'));"))
        need(got=={"preload":"credcheck","lastlog":"on"},"FIXED_SETTINGS")
        return got
    def observations():
        return json.loads(q("postgres","SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='credcheck'),'history',(SELECT count(*) FROM pg_password_history WHERE rolename='cc_smoke_user'),'boot',(SELECT count(*) FROM pg_lastlog WHERE type='boot'),'shutdown',(SELECT count(*) FROM pg_lastlog WHERE type='shutdown'),'banned',credcheck_is_banned('cc_smoke_user'),'role',(SELECT count(*) FROM pg_roles WHERE rolname='cc_smoke_user'));"))
    def verify_obs(got,restarted=False):
        need(got["version"]=="6.0.0" and got["history"]==2 and got["role"]==1 and got["banned"] is False and got["boot"]>=(2 if restarted else 1) and (got["shutdown"]>=1 if restarted else got["shutdown"]>=0),"ACTUAL_HISTORY_LASTLOG")
    first_sql=B/"verify.sql";second_sql=B/"verify-after-restart.sql"
    for sql,key in ((first_sql,"verify"),(second_sql,"restart")):
        spec=PIN["smoke"][key];need(sql.resolve()==sql and sql.stat().st_size==spec["bytes"] and sha(sql)==spec["sha256"],"FIXED_HISTORICAL_SQL")
    phase="CREDCHECK_FIRST_CLUSTER"
    result["firstTrustedSettings"]=trusted()
    first=module(own_postmaster());result["firstPostmaster"]=first
    need(q("postgres","SELECT count(*) FROM pg_roles WHERE rolname='cc_smoke_user';")=="0","SYNTHETIC_ROLE_ALREADY_EXISTS")
    phase="CREDCHECK_FIXED_LOCAL_POLICY_SQL"
    smoke_started=True;smoke_count+=1
    fixture=tool("psql",psql_args("postgres")+["-f",first_sql],130);result["fixtureExit"]=fixture.returncode
    got=observations();verify_obs(got);result["firstActual"]=got
    result["fixedVerifyGuardCompleted"]=True
    result["firstPostmasterBeforeStop"]=module(own_postmaster());need(result["firstPostmasterBeforeStop"]==first,"FIRST_POSTMASTER_CHANGED")
    phase="CREDCHECK_NORMAL_RESTART"
    stop=tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
    p.wait(timeout=10);need(stop.returncode==0 and p.returncode==0 and not (data/"postmaster.pid").exists(),"FIRST_NORMAL_STOP")
    result["firstNormalStop"]=True;p=None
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
    settings=json.loads(q("postgres","SELECT json_build_object('data',current_setting('data_directory'),'port',current_setting('port'),'listen',current_setting('listen_addresses'),'connected',pg_catalog.host(inet_server_addr()),'version',current_setting('server_version_num'));"))
    need(Path(settings["data"]).resolve()==data and settings["port"]==str(port) and settings["listen"]==settings["connected"]=="127.0.0.1" and settings["version"]==PIN["serverVersionNum"],"SECOND_CLUSTER_IDENTITY")
    result["secondSettings"]=settings
    phase="CREDCHECK_PERSISTED_READBACK"
    got=observations();verify_obs(got,True);result["secondActualBeforeCleanup"]=got
    phase="CREDCHECK_FIXED_RESTART_SQL"
    fixture=tool("psql",psql_args("postgres")+["-f",second_sql],120);smoke_exit=fixture.returncode;smoke_count+=1
    result["restartFixtureExit"]=smoke_exit;result["fixedRestartGuardCompleted"]=True
    result["fixtureCleanup"]=json.loads(q("postgres","SELECT json_build_object('ext',(SELECT count(*) FROM pg_extension WHERE extname='credcheck'),'role',(SELECT count(*) FROM pg_roles WHERE rolname='cc_smoke_user'));"))
    need(result["fixtureCleanup"]=={"ext":0,"role":0},"ORIGINAL_FIXTURE_CLEANUP")
    # Original backing-file presence only. Do not read, hash or return password/history contents.
    result["backingFilesPresent"]={n:(data/n).is_file() and not (data/n).is_symlink() and (data/n).resolve().parent==data for n in ("pg_password_history","credcheck.lastlog")}
    need(all(result["backingFilesPresent"].values()),"ORIGINAL_BACKING_FILES")
    result["secondPostmasterAfter"]=module(own_postmaster());need(result["secondPostmasterAfter"]==second,"SECOND_POSTMASTER_CHANGED")
    result["ownedScratchClusterOnly"]=True;result["realAuthFailureAttempted"]=False;result["backingFileContentsReturned"]=False;result["cracklibTested"]=False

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
            need(out and re.search(r"(?<![0-9])"+re.escape(PIN["pgVersion"])+r"(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nstatement_timeout = '60s'\nshared_preload_libraries = 'credcheck'\ncredcheck.lastlog = on\n")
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
    phase="STAGED_PACKAGE_AND_CREDCHECK"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='credcheck'")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_CREDCHECK_API"
    credcheck_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["newBuildClosure"]="HOLD_NOT_RUN";result["status"]="PASS_REPRESENTATIVE_CREDCHECK_POLICY_HISTORY_RESTART_AND_LOADED_DLL"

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
