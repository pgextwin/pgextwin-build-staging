"""Exercise the exact retained ip4r same-byte DLL on PG17.12 only."""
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
SQL_USER="ip4r16_admin"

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

def ip4r_api():
    """Exact archived SQL (transaction rolled back by the fixture) and API readback in the same live backend."""
    global smoke_started,smoke_count,smoke_exit,phase
    def need_module(ob):
        expected=PIN["innerMembers"]["lib/ip4r.dll"]
        need(ob["moduleSha256"]==expected["sha256"] and Path(ob["modulePath"]).resolve()==PG/"lib/ip4r.dll","LOADED_DLL_BINDING")
        return ob
    smoke=B/"gist-regression.sql"
    need(smoke.resolve()==smoke and smoke.stat().st_size==PIN["smoke"]["bytes"] and sha(smoke)==PIN["smoke"]["sha256"],"IP4R_SMOKE_PIN")
    with (W/"api.stderr").open("xb") as err:
        cp=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres")],cwd=W,env=env,
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf-8")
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
            send("SELECT pg_backend_pid();");before=int(one())
            need(before>0 and before!=p.pid,"OWNED_BACKEND")
            result["backendPid"]=before
            result["backendBefore"]=attest(before)
            need(result["backendBefore"]["modulePath"] is None and result["backendBefore"]["moduleSha256"] is None,"UNEXPECTED_PRELOADED_MODULE")
            phase="IP4R_GIST_AND_PORTABLE_REGRESSION"
            send("\\i '"+smoke.as_posix()+"'")
            smoke_started=True;smoke_count+=1
            # Seven SELECT void results are empty; no arbitrary nonempty output is accepted.
            deadline=time.monotonic()+65; blank=0
            while True:
                delay=deadline-time.monotonic();need(delay>0,"IP4R_FIXTURE_TIMEOUT")
                marker=one(delay)
                if marker=="":blank+=1;need(blank<=7,"IP4R_EXTRA_VOID_RESULTS");continue
                break
            need(blank==7 and marker=="IP4R_POSIX_FFS_SMOKE_OK assertions=8","IP4R_PORTABLE_ASSERTIONS")
            need(one(8)=="IP4R_GIST_REGRESSION_OK assertions=7","IP4R_GIST_ASSERTIONS")
            result.update(portableMarker=marker,gistMarker="IP4R_GIST_REGRESSION_OK assertions=7",portableAssertionsPassed=8,gistAssertionsPassed=7,voidResults=blank)
            phase="CURRENT_API_AND_MODULE"
            # The unchanged fixture deliberately rolls back schema and extension.
            send("SELECT json_build_object('pid',pg_backend_pid(),'extensionCount',(SELECT count(*) FROM pg_extension WHERE extname='ip4r'),'schemaCount',(SELECT count(*) FROM pg_namespace WHERE nspname='ip4r_rehearsal'));")
            need(json.loads(one())=={"pid":before,"extensionCount":0,"schemaCount":0},"ORIGINAL_FIXTURE_ROLLBACK")
            result["originalFixtureRollbackVerified"]=True
            result["moduleAfter"]=need_module(attest(before))
            need(result["backendBefore"]["processCreatedUtcTicks"]==result["moduleAfter"]["processCreatedUtcTicks"],"BACKEND_PROCESS_CHANGED")
            # Re-create from the same installed control/SQL to read actual native API binding.
            send("CREATE SCHEMA ip4r_readback; CREATE EXTENSION ip4r WITH SCHEMA ip4r_readback;")
            funcs={"ip4r_readback.ip4r_net_mask(ip4r_readback.ip4,ip4r_readback.ip4)":"ip4r_net_mask",
                   "ip4r_readback.ip6r_net_mask(ip4r_readback.ip6,ip4r_readback.ip6)":"ip6r_net_mask",
                   "ip4r_readback.gip4r_consistent(internal,ip4r_readback.ip4r,smallint,oid,internal)":"gip4r_consistent",
                   "ip4r_readback.gip6r_consistent(internal,ip4r_readback.ip6r,smallint,oid,internal)":"gip6r_consistent",
                   "ip4r_readback.gipr_consistent(internal,ip4r_readback.iprange,smallint,oid,internal)":"gipr_consistent"}
            vals=",".join("('"+k+"','"+v+"')" for k,v in funcs.items())
            send("SELECT json_build_object('pid',pg_backend_pid(),'version',e.extversion,'api',"
                 "(SELECT json_object_agg(x.signature,EXISTS(SELECT 1 FROM pg_depend d JOIN pg_proc p ON p.oid=d.objid "
                 "WHERE d.classid='pg_proc'::regclass AND p.oid=to_regprocedure(x.signature) AND d.refclassid='pg_extension'::regclass AND "
                 "d.refobjid=e.oid AND d.deptype='e' AND p.probin='$libdir/ip4r' AND p.prosrc=x.symbol)) FROM (VALUES "+vals+") x(signature,symbol))) "
                 "FROM pg_extension e WHERE e.extname='ip4r';")
            got=json.loads(one());need(got["pid"]==before and got["version"]=="2.4" and got["api"]=={k:True for k in funcs},"IP4R_CURRENT_API")
            result["installedApi"]=got
            send("SELECT json_build_object('pid',pg_backend_pid(),'mask',ip4r_readback.ip4r_net_mask('203.0.113.9'::ip4r_readback.ip4,'0.0.0.0'::ip4r_readback.ip4)::text);")
            need(json.loads(one())=={"pid":before,"mask":"0.0.0.0/0"},"BACKEND_RECHECK")
            result["moduleSecond"]=need_module(attest(before))
            need(result["moduleAfter"]==result["moduleSecond"],"MODULE_IDENTITY_CHANGED")
            send("DROP EXTENSION ip4r; DROP SCHEMA ip4r_readback;")
            send("SELECT count(*) FROM pg_extension WHERE extname='ip4r';");need(one()=="0","EXTENSION_CLEANUP")
            result["extensionRemoved"]=True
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
    tool("initdb",["-D",data,"-U",SQL_USER,"--auth=scram-sha-256","--pwfile="+str(pfile),"--encoding=UTF8","--locale=C"],70)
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
    phase="STAGED_PACKAGE_AND_IP4R"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='ip4r'")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_IP4R_API"
    ip4r_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    result["newBuildClosure"]="HOLD_NOT_RUN";result["status"]="PASS_REPRESENTATIVE_IP4R_API_AND_LOADED_DLL"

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
