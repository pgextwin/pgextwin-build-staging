"""Exercise the exact retained safeupdate same-byte DLL on PG15.20 only."""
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
SQL_USER="safeupdate16_admin"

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

def need_module(ob):
    expected=PIN["innerMembers"]["lib/safeupdate.dll"]
    need(ob["moduleSha256"]==expected["sha256"] and Path(ob["modulePath"]).resolve()==PG/"lib/safeupdate.dll","LOADED_DLL_BINDING")
    return ob

def safeupdate_mode(mode):
    """Use the exact original admission functional SQL in each original activation mode."""
    global smoke_started,smoke_count,smoke_exit,phase
    smoke=B/"functional.sql"
    need(smoke.resolve()==smoke and smoke.stat().st_size==PIN["smoke"]["bytes"] and sha(smoke)==PIN["smoke"]["sha256"],"SAFEUPDATE_SMOKE_PIN")
    phase="SAFEUPDATE_"+mode.replace("-","_").upper()
    m={"mode":mode};result["modeEvidence"].append(m)
    with (W/"api.stderr").open("ab") as err:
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
            send("SELECT json_build_object('pid',pg_backend_pid(),'preload',current_setting('shared_preload_libraries'),'enabled',current_setting('safeupdate.enabled',true));")
            state=json.loads(one());pid=state["pid"]
            need(pid>0 and pid!=p.pid,"OWNED_BACKEND")
            m["backendPid"]=pid;m["settingsBefore"]=state;m["moduleBefore"]=attest(pid)
            if mode=="session-load":
                need(state=={"pid":pid,"preload":"","enabled":None} and m["moduleBefore"]["modulePath"] is None and m["moduleBefore"]["moduleSha256"] is None,"SESSION_LOAD_CONTROL")
                send("LOAD 'safeupdate';")
            elif mode=="shared-preload":
                need(state=={"pid":pid,"preload":"safeupdate","enabled":"on"},"SHARED_PRELOAD_CONTROL")
                need_module(m["moduleBefore"])
                m["postmasterModule"]=need_module(own_postmaster())
            else:raise ValueError("INVALID_ACTIVATION_MODE")
            send("SELECT json_build_object('pid',pg_backend_pid(),'enabled',current_setting('safeupdate.enabled',true));")
            activated=json.loads(one())
            need(activated=={"pid":pid,"enabled":"on"},"ACTIVE_GUARD_GUC");m["settingsActivated"]=activated
            m["moduleActivated"]=need_module(attest(pid))
            need(m["moduleBefore"]["processCreatedUtcTicks"]==m["moduleActivated"]["processCreatedUtcTicks"],"BACKEND_PROCESS_CHANGED")
            send("\\i '"+smoke.as_posix()+"'")
            smoke_started=True;smoke_count+=1
            mark=one(30)
            need(mark==PIN["smoke"]["marker"],"SAFEUPDATE_FIXED_DML_ASSERTIONS")
            m["marker"]=mark
            send("SELECT json_build_object('pid',pg_backend_pid(),'rows',(SELECT json_agg(v ORDER BY id) FROM safeupdate_check),'enabled',current_setting('safeupdate.enabled',true));")
            after=json.loads(one());need(after=={"pid":pid,"rows":[11,20],"enabled":"on"},"SAFEUPDATE_FINAL_ROWS_GUC")
            m["finalRows"]=after["rows"];m["modeChecks"]="UNQUALIFIED_UPDATE_DELETE_AND_CTE_REJECTED_QUALIFIED_DML_OK"
            m["moduleAfter"]=need_module(attest(pid));need(m["moduleAfter"]==m["moduleActivated"],"MODULE_IDENTITY_CHANGED")
            send("DROP TABLE safeupdate_check;")
            send("SELECT to_regclass('pg_temp.safeupdate_check') IS NULL;")
            need(one()=="t","TEMP_TABLE_CLEANUP");m["tempTableRemoved"]=True
            send("\\q");cp.wait(timeout=10);smoke_exit=cp.returncode;need(smoke_exit==0,"API_SESSION_EXIT")
            m["exit"]=smoke_exit
        finally:
            if cp.poll() is None:
                cp.stdin.close()
                try:cp.wait(timeout=8)
                except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)

def start_cluster(label,preload):
    global p,phase
    phase="LOCAL_CLUSTER_"+label.upper().replace("-","_")
    args=["-D",str(data)]
    if preload:args+=["-c","shared_preload_libraries=safeupdate"]
    with (W/(label+".out")).open("xb") as stdout,(W/(label+".err")).open("xb") as stderr:
        p=subprocess.Popen([str(BIN/"postgres.exe"),*args],cwd=W,env=env,stdout=stdout,stderr=stderr)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        need(p.poll() is None,"POSTMASTER_EXIT")
        if tool("pg_isready",["-q","-h","127.0.0.1","-p",port,"-t",1],4,True).returncode==0:break
        time.sleep(.4)
    else:raise ValueError("POSTMASTER_NOT_READY")
    server=own_postmaster()
    if preload:need_module(server)
    else:need(server["modulePath"] is None and server["moduleSha256"] is None,"UNEXPECTED_PRELOADED_POSTMASTER")
    info=json.loads(q("postgres","SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,'encoding',current_setting('server_encoding'),"
        "'listen',current_setting('listen_addresses'),'connected',pg_catalog.host(pg_catalog.inet_server_addr()),"
        "'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'timezone',current_setting('TimeZone'),'preload',current_setting('shared_preload_libraries')) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
    checks={
        "serverVersionNum":info["n"]==PIN["serverVersionNum"],"serverVersion":info["version"].split()[0]==PIN["pgVersion"],
        "ownedDataDirectory":Path(info["data"]).resolve()==data,"collateC":info["collate"]=="C","ctypeC":info["ctype"]=="C",
        "encodingUTF8":info["encoding"]=="UTF8","listenLoopbackOnly":info["listen"]=="127.0.0.1","connectedLoopbackOnly":info["connected"]=="127.0.0.1",
        "preloadExpected":info["preload"]==("safeupdate" if preload else "")}
    need(all(checks.values()),"SERVER_VERSION_SETTINGS")
    result["clusters"].append({"mode":label,"checks":checks,"info":{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmaster":server})

def normal_stop():
    global p
    own_postmaster()
    tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
    p.wait(timeout=10);need(p.returncode==0 and not (data/"postmaster.pid").exists(),"NORMAL_POSTMASTER_STOP")
    p=None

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
    tool("initdb",["-D",data,"-U",SQL_USER,"--auth=scram-sha-256","--pwfile="+str(pfile),"--encoding=UTF8","--locale=C"],70)
    pfile.unlink()
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nstatement_timeout = '60s'\n")
    result["modeEvidence"]=[];result["clusters"]=[]
    result["installedBefore"]=installed_facts()
    start_cluster("session-load",False)
    safeupdate_mode("session-load")
    first=result["clusters"][0]["postmaster"]
    normal_stop();result["firstNormalStop"]=True
    start_cluster("shared-preload",True)
    second=result["clusters"][1]["postmaster"]
    need(first["processCreatedUtcTicks"]!=second["processCreatedUtcTicks"],"POSTMASTER_RESTART_IDENTITY")
    safeupdate_mode("shared-preload")
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    need(smoke_count==2 and all(m.get("exit")==0 for m in result["modeEvidence"]),"BOTH_ACTIVATION_MODES")
    result["newBuildClosure"]="HOLD_NOT_RUN";result["status"]="PASS_REPRESENTATIVE_SAFEUPDATE_BOTH_HOOK_MODES_AND_LOADED_DLL"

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
