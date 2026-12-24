"""Exercise retained duckdb_fdw original embedded local file and native modules."""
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
SQL_USER="duckdb_fdw17_admin"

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

def duckdb_fdw_api():
    """Exact historic embedded local DuckDB file, no external server or debug/peer load."""
    global smoke_started,smoke_count,smoke_exit,phase
    def get_runtime(pid):
        script=(B/"pwsh.txt").read_text().strip()
        r=json.loads(invoke(script,["-NoProfile","-NonInteractive","-File",B/"attest-runtime.ps1","-OwnedPid",pid],25).stdout)
        need(r["sid"]=="S-1-5-19" and r["localServiceNonElevated"] is True and r["pid"]==pid,"RUNTIME_TOKEN")
        return r
    def need_module(ob,dll):
        expected=PIN["innerMembers"]["lib/"+dll]
        need(ob["moduleSha256"]==expected["sha256"] and Path(ob["modulePath"]).resolve()==PG/"lib"/dll,"LOADED_DLL_BINDING")
        return ob
    full=B/"functional.template.sql";template=B/"setup.template.sql";cleanup=B/"cleanup.sql"
    for file,sp in ((full,PIN["smoke"]),(template,PIN["smoke"]["setup"]),(cleanup,PIN["smoke"]["cleanup"])):
        need(file.resolve()==file and file.stat().st_size==sp["bytes"] and sha(file)==sp["sha256"],"DUCKDB_FIXED_TEMPLATE_PIN")
    need(full.read_bytes()==template.read_bytes()+cleanup.read_bytes(),"FIXED_SEQUENCE")
    dbfile=W/"smoke.duckdb"
    need(dbfile.resolve()==dbfile and dbfile.parent==W and not dbfile.exists() and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_./-]+",dbfile.as_posix()) is not None,"OWNED_FRESH_DUCKDB_FILE")
    setup=W/"actual-setup.sql";data_bytes=template.read_bytes();need(data_bytes.count(b"@@DUCKDB_FILE@@")==1,"FIXED_PATH_TOKEN")
    with setup.open("xb") as f:f.write(data_bytes.replace(b"@@DUCKDB_FILE@@",dbfile.as_posix().encode("ascii")))
    result["localRenderedSQL"]={"bytes":setup.stat().st_size,"sha256":sha(setup),"singleOriginalToken":True,"ownedDuckdbFile":dbfile.as_posix()}
    with (W/"api.stderr").open("xb") as err:
        cp=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres")],cwd=W,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf-8")
        try:
            lines=queue.Queue()
            def receive():
                for line in cp.stdout:lines.put(line.rstrip("\r\n"))
                lines.put(None)
            threading.Thread(target=receive,daemon=True).start()
            def send(sql):
                cp.stdin.write(sql.rstrip()+"\n");cp.stdin.flush()
            def one(timeout=18):
                line=lines.get(timeout=timeout);need(line is not None,"API_SESSION_ENDED")
                return line
            send("\\set VERBOSITY verbose")
            send("SELECT pg_backend_pid();");before=int(one());need(before>0 and before!=p.pid,"OWNED_BACKEND")
            result["backendPid"]=before;result["fdwBefore"]=attest(before);result["runtimeBefore"]=get_runtime(before)
            need(all(x["modulePath"] is None and x["moduleSha256"] is None for x in (result["fdwBefore"],result["runtimeBefore"])),"UNEXPECTED_PRELOADED_MODULE")
            phase="DUCKDB_FDW_FIXED_LOCAL_FILE"
            send("\\i '"+setup.as_posix()+"'");smoke_started=True;smoke_count+=1
            row=one(100)
            if row=="":row=one(100) # original duckdb_execute() void result
            parts=row.split("|");need(len(parts)==3 and parts[0].startswith("v2.0.1") and parts[1:]==["no_peer_loaded","2"],"ORIGINAL_DUCKDB_SELECT")
            result["originalSelectRow"]=row
            send("SELECT json_build_object('pid',pg_backend_pid(),'version',(SELECT extversion FROM pg_extension WHERE extname='duckdb_fdw'),'duckVersion',duckdb_fdw_version(),'status',duckdb_fdw_runtime_compatibility_status(),'rows',(SELECT count(*) FROM duckdb_smoke_items),'labels',(SELECT string_agg(label,',' ORDER BY id) FROM duckdb_smoke_items));")
            got=json.loads(one(65));need(got=={"pid":before,"version":"2.0.2","duckVersion":parts[0],"status":"no_peer_loaded","rows":2,"labels":"alpha,beta"},"ACTUAL_DUCKDB_ROWS")
            result["fixedGuardBlocksCompleted"]=PIN["smoke"]["guardBlocks"];result["actualLocalRows"]=got
            result["fdwAfter"]=need_module(attest(before),"duckdb_fdw.dll");result["runtimeAfter"]=need_module(get_runtime(before),"duckdb.dll")
            need(all(x["processCreatedUtcTicks"]==result["fdwBefore"]["processCreatedUtcTicks"] for x in (result["runtimeBefore"],result["fdwAfter"],result["runtimeAfter"])),"SAME_BACKEND_PROCESS")
            need(dbfile.is_file() and dbfile.resolve()==dbfile and not dbfile.is_symlink() and dbfile.stat().st_size>0,"ACTUAL_LOCAL_FILE")
            result["localFilePresent"]={"bytes":dbfile.stat().st_size,"owned":True,"rawReturned":False}
            result["fdwSecond"]=need_module(attest(before),"duckdb_fdw.dll");result["runtimeSecond"]=need_module(get_runtime(before),"duckdb.dll")
            need(result["fdwSecond"]==result["fdwAfter"] and result["runtimeSecond"]==result["runtimeAfter"],"BOTH_MODULES_UNCHANGED")
            phase="DUCKDB_FDW_ORIGINAL_CLEANUP"
            send("\\i '"+cleanup.as_posix()+"'")
            send("SELECT json_build_object('pid',pg_backend_pid(),'ext',(SELECT count(*) FROM pg_extension WHERE extname='duckdb_fdw'),'server',(SELECT count(*) FROM pg_foreign_server WHERE srvname='duckdb_smoke_svr'),'foreignTableRemoved',to_regclass('duckdb_smoke_items') IS NULL);")
            removed=json.loads(one());need(removed=={"pid":before,"ext":0,"server":0,"foreignTableRemoved":True},"ORIGINAL_DUCKDB_CLEANUP")
            result["fixtureCleanup"]=removed
            result["externalServerUsed"]=False
            send("\\q");cp.wait(timeout=10);smoke_exit=cp.returncode;need(smoke_exit==0,"API_SESSION_EXIT")
        finally:
            if cp.poll() is None:
                cp.stdin.close()
                try:cp.wait(timeout=8)
                except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)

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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nstatement_timeout = '60s'\n")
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
    phase="STAGED_PACKAGE_AND_DUCKDB_FDW"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='duckdb_fdw'")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_DUCKDB_FDW_API"
    duckdb_fdw_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["newBuildClosure"]="HOLD_NOT_RUN";result["status"]="PASS_REPRESENTATIVE_DUCKDB_FDW_LOCAL_FILE_AND_BOTH_DLLS"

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
