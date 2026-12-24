"""Local representative current HTTP package diagnostic; upstream suite and TLS explicitly not run."""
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
SQL_USER="http18_admin"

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

def worker_api():
    """Actual local representative HTTP API in one non-elevated backend; never a full upstream suite."""
    global smoke_started,smoke_count,smoke_exit,phase
    fixture_bytes=(B/"local-fixture.py").read_bytes()
    smoke_bytes=(B/"historical-smoke.sql").read_bytes()
    need(len(fixture_bytes)==PIN["fixture"]["bytes"] and hashlib.sha256(fixture_bytes).hexdigest()==PIN["fixture"]["sha256"],"FIXTURE_PIN")
    need(len(smoke_bytes)==PIN["smoke"]["bytes"] and hashlib.sha256(smoke_bytes).hexdigest()==PIN["smoke"]["sha256"],"HISTORICAL_SQL_PIN")
    handler=runpy.run_path(str(B/"local-fixture.py"))["Handler"]
    import http.server
    observed=[]
    class Witness(handler):
        def _handle(self):
            # Log only local method/path; never query contents, credentials or request body.
            observed.append((self.command,self.path.split("?",1)[0]))
            return super()._handle()
        do_GET=_handle
        do_POST=_handle
        do_PUT=_handle
        do_PATCH=_handle
        do_DELETE=_handle
        do_HEAD=_handle
    httpd=http.server.ThreadingHTTPServer(("127.0.0.1",0),Witness)
    host,fixture_port=httpd.server_address
    need(host=="127.0.0.1" and 1024<=fixture_port<=65535 and fixture_port!=port,"FIXTURE_LOOPBACK")
    thread=threading.Thread(target=httpd.serve_forever,daemon=True)
    try:
        thread.start()
        result["fixture"]={"bind":"127.0.0.1","port":fixture_port,"historicalHandlerSha256":PIN["fixture"]["sha256"],"localOnly":True}
        def need_module(ob):
            target=PIN["innerMembers"]["lib/http.dll"]
            need(ob["moduleSha256"]==target["sha256"] and Path(ob["modulePath"]).resolve()==PG/"lib/http.dll","LOADED_DLL_BINDING")
            return ob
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
                def one(timeout=30):
                    line=lines.get(timeout=timeout);need(line is not None,"API_SESSION_ENDED")
                    return line
                send("\\set VERBOSITY verbose")
                smoke_started=True;smoke_count+=1
                send("CREATE EXTENSION http VERSION '1.7';")
                # A fixed C function call loads the DLL before observing it.
                send("SELECT json_build_object('backend',pg_backend_pid(),'version',e.extversion,'encoded',public.urlencode('a b&c=1'::varchar)) FROM pg_extension e WHERE e.extname='http';")
                api=json.loads(one())
                need(type(api["backend"]) is int and api["backend"]>0 and api["backend"]!=p.pid and api["version"]=="1.7" and api["encoded"]=="a+b%26c%3D1","PUBLIC_API_BINDING")
                result["installedApi"]=api
                required=("public.http(public.http_request)","public.http_set_curlopt(character varying,character varying)","public.http_reset_curlopt()","public.http_list_curlopt()","public.urlencode(character varying)","public.http_get(character varying)","public.http_post(character varying,character varying,character varying)","public.http_put(character varying,character varying,character varying)","public.http_patch(character varying,character varying,character varying)","public.http_delete(character varying)","public.http_head(character varying)")
                vals=",".join("('"+x+"')" for x in required)
                send("SELECT json_object_agg(x.signature,EXISTS(SELECT 1 FROM pg_depend d JOIN pg_proc p ON p.oid=d.objid JOIN pg_extension e ON e.oid=d.refobjid WHERE d.classid='pg_proc'::regclass AND d.refclassid='pg_extension'::regclass AND d.deptype='e' AND e.extname='http' AND p.oid=to_regprocedure(x.signature))) FROM (VALUES "+vals+") x(signature);")
                membership=json.loads(one())
                need(membership=={x:True for x in required},"HTTP_API_MEMBERSHIP")
                result["apiMembership"]=membership
                result["backendModuleBefore"]=need_module(attest(api["backend"]))
                phase="REPRESENTATIVE_HTTP_LOCAL_SQL"
                original=smoke_bytes.decode("utf-8")
                need(original.count("CREATE EXTENSION http;")==1 and original.count("DROP EXTENSION http;")==1,"SMOKE_BOUNDARY")
                # Only bracket CREATE/DROP to observe the same backend before and after.
                # Every assertion and expected value in the historical DO body is left unchanged.
                replay=original.replace("CREATE EXTENSION http;","",1).replace("DROP EXTENSION http;","",1)
                replay=replay.replace("@@EXPECTED_SQL_VERSION@@","1.7").replace("@@BASE_URL@@",f"http://127.0.0.1:{fixture_port}")
                need("@@" not in replay and "https://" not in replay and set(re.findall(r"http://[^/'\\s]+",replay))=={f"http://127.0.0.1:{fixture_port}"},"SMOKE_LOCAL_URLS")
                replay_path=W/"local-smoke.sql"
                with replay_path.open("xb") as fh:fh.write(replay.encode("utf-8"))
                send("\\i '"+replay_path.as_posix()+"'")
                send("\\echo PGEXTWIN_HTTP_SMOKE_DONE")
                output=[]
                for _ in range(10):
                    line=one(60)
                    if line=="PGEXTWIN_HTTP_SMOKE_DONE":break
                    output.append(line)
                else:raise ValueError("SMOKE_COMPLETION_MISSING")
                need(output==["10000"],"GUC_SHOW_OUTPUT")
                expected=[("GET","/status/202"),("GET","/headers"),("GET","/echo"),("POST","/echo"),("PUT","/echo"),("PATCH","/echo"),("DELETE","/echo"),("HEAD","/headers"),("GET","/echo")]
                need(observed==expected,"ACTUAL_LOCAL_HTTP_REQUESTS")
                result.update(historicalSqlSha256=PIN["smoke"]["sha256"],executedSqlSha256=sha(replay_path),
                              actualLocalRequests=[{"method":m,"path":p0} for m,p0 in observed],actualLocalRequestCount=len(observed),
                              historicalAssertionsPassed=True,httpTlsExecuted=False,externalHttpExecuted=False)
                result["backendModuleAfter"]=need_module(attest(api["backend"]))
                need(result["backendModuleBefore"]==result["backendModuleAfter"],"BACKEND_MODULE_CHANGED")
                send("SELECT pg_backend_pid();");need(one()==str(api["backend"]),"BACKEND_PID_CHANGED")
                send("DROP EXTENSION http;")
                send("SELECT count(*) FROM pg_extension WHERE extname='http';");need(one()=="0","EXTENSION_CLEANUP")
                result["extensionRemoved"]=True
                send("\\q");cp.wait(timeout=10);smoke_exit=cp.returncode;need(smoke_exit==0,"MODULE_SESSION_EXIT")
            finally:
                if cp.poll() is None:
                    cp.stdin.close()
                    try:cp.wait(timeout=8)
                    except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)
    finally:
        if thread.is_alive():
            httpd.shutdown();thread.join(timeout=5)
        httpd.server_close()
        result["fixtureStopped"]=not thread.is_alive()
        need(result["fixtureStopped"],"FIXTURE_CLEANUP")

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
    expected_programs=[str(BIN/"postgres.exe"),str(BIN/"psql.exe")]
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
    phase="STAGED_PACKAGE_AND_HTTP_API"
    result["installedBefore"]=installed_facts()
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='http'")=="0","SMOKE_DB_NOT_EMPTY")
    phase="REPRESENTATIVE_HTTP_LOCAL_API"
    worker_api()
    result["installedAfter"]=installed_facts();need(result["installedAfter"]==result["installedBefore"],"INSTALLED_MEMBER_CHANGED")
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='http'")=="0","EXTENSION_CLEANUP")
    result["extensionRemoved"]=True;smoke_exit=0;result["status"]="PASS_REPRESENTATIVE_HTTP_LOCAL_API"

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
    result.update(smokeStarted=smoke_started,actualRepresentativeSmokeRan=smoke_started,launchCount=smoke_count,smokeExit=smoke_exit,
                  upstreamFullSuiteRan=False,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):result["status"]="SMOKE_INCOMPLETE"
    (W/"work-facts.json").write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
