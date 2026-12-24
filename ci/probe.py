"""Exercise only the exact retained PL/Lua package inside one LocalService cluster."""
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
SQL_USER="pllua16_admin"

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_PLLUA_MODULE")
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

def sql_failure_fact(session, label):
    # Never return the raw error text, command contents, diagnostics or paths.
    # Only bounded SQLSTATE, category and actual psql exit for owned fixture.
    file=W/(label+".stderr")
    data=b""
    if file.is_file():
        with file.open("rb") as stream:data=stream.read(65536)
    message=data.decode("utf-8",errors="replace")
    states=re.findall(r"(?m)^(?:ERROR|FATAL|PANIC):\s*([0-9A-Z]{5}):",message)
    m=message.lower()
    categories=[
        ("NATIVE_DEPENDENCY_MISSING",("could not load library","specified module could not be found")),
        ("NATIVE_SYMBOL_MISSING",("specified procedure could not be found",)),
        ("NATIVE_ACCESS_FILE",("could not access file",)),
        ("NATIVE_LOAD_ERROR",("could not load library",)),
        ("NATIVE_ABI_MAGIC",("incompatible library",)),
        ("NATIVE_ABI_MAGIC",("missing magic block",)),
        ("PERMISSION_DENIED",("permission denied",)),
        ("UNDEFINED_FUNCTION",("function","does not exist")),
        ("SYNTAX_ERROR",("syntax error",)),
        ("BACKEND_CONNECTION_ENDED",("server closed the connection unexpectedly",))]
    category=next((name for name,parts in categories if all(x in m for x in parts)), "SQLSTATE_ONLY" if states else "UNCLASSIFIED")
    return {"psqlExit":session.proc.returncode,"sqlstates":states[:8],"category":category,"stderrBytes":file.stat().st_size if file.is_file() else 0}

def milestone(session,phase_name,sql):
    marker="PLLUA_STAGE_OK_"+phase_name
    need(re.fullmatch(r"[A-Z0-9_]{1,70}",phase_name) is not None,"INVALID_STAGE_NAME")
    need(session.query(sql.rstrip(";")+"; SELECT '"+marker+"';")==marker,"STAGE_ACK_MISSING")
    result["completedSqlStages"].append(phase_name)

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
    phase="CURRENT_LANGUAGE_AND_API"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="","UNEXPECTED_PRELOAD")
    session=None;normal=False
    try:
        session=Session("language-probe")
        pid=int(session.query("SELECT pg_backend_pid();"))
        need(pid>0 and pid!=p.pid,"SAME_OWNED_BACKEND")
        before=attest(pid)
        need(before["modulePath"] is None and before["moduleSha256"] is None,"UNEXPECTED_PLLUA_PRELOAD")
        result["backendBefore"]=before
        suite_started=True;suite_started_count=1
        result["completedSqlStages"]=[]
        phase="CREATE_EXTENSION_PLLUA"
        milestone(session,phase,"CREATE EXTENSION pllua")
        result["afterTrustedExtensionImage"]=attest(pid)
        phase="CREATE_EXTENSION_PLLUAU"
        milestone(session,phase,"CREATE EXTENSION plluau")
        result["afterUntrustedExtensionImage"]=attest(pid)
        phase="CREATE_ORDINARY_ROLE"
        milestone(session,phase,"CREATE ROLE pllua_probe_user NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS")
        phase="CREATE_OWNED_SCHEMA"
        milestone(session,phase,"CREATE SCHEMA lua_probe AUTHORIZATION pllua_probe_user")
        phase="CURRENT_LANGUAGE_AND_API"
        api=json.loads(session.query("SELECT json_build_object('pid',pg_backend_pid(),'ext',(SELECT json_object_agg(extname,extversion) FROM pg_extension WHERE extname IN ('pllua','plluau')),'lang',(SELECT json_object_agg(lanname,lanpltrusted) FROM pg_language WHERE lanname IN ('pllua','plluau')),'handlers',(SELECT json_object_agg(lanname,lanplcallfoid::regprocedure::text) FROM pg_language WHERE lanname IN ('pllua','plluau')),'trustedUsage',has_language_privilege('pllua_probe_user','pllua','USAGE'),'untrustedUsage',has_language_privilege('pllua_probe_user','plluau','USAGE'),'ordinaryRole',(SELECT NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls OR rolcanlogin) FROM pg_roles WHERE rolname='pllua_probe_user'));"))
        result["currentApiObserved"]=api
        # PG REL_16_16 acldefault(OBJECT_LANGUAGE) grants PUBLIC USAGE by default;
        # has_language_privilege reports that ACL, not permission to create an
        # untrusted function. Keep the later actual non-superuser CREATE denial.
        # The retained plluau--2.0.sql has CREATE LANGUAGE and no REVOKE.
        need(api=={"pid":pid,"ext":{"pllua":"2.0","plluau":"2.0"},"lang":{"pllua":True,"plluau":False},"handlers":{"pllua":"pllua_call_handler()","plluau":"plluau_call_handler()"},"trustedUsage":True,"untrustedUsage":True,"ordinaryRole":True},"CURRENT_TRUSTED_UNTRUSTED_SQL_API")
        result["currentApi"]=api
        result["untrustedUsageMeaning"]="catalog default ACL only; actual ordinary untrusted CREATE must still fail SQLSTATE42501"
        phase="CREATE_ADMIN_UNTRUSTED_FUNCTION"
        milestone(session,phase,"CREATE FUNCTION lua_probe.admin_lua_version() RETURNS text LANGUAGE plluau AS $lua$ return _VERSION $lua$")
        phase="CALL_ADMIN_UNTRUSTED_FUNCTION"
        need(session.query("SELECT lua_probe.admin_lua_version();")=="Lua 5.4","ADMIN_UNTRUSTED_LANGUAGE_CALL")
        result["untrustedAdminVersion"]="Lua 5.4"
        loaded=required_module(attest(pid))
        need(loaded["processCreatedUtcTicks"]==before["processCreatedUtcTicks"],"BACKEND_CHANGED")
        result["backendLoaded"]=loaded
        phase="ORDINARY_TRUSTED_SPI_AND_SUBTRANSACTION"
        phase="SET_ORDINARY_ROLE"
        milestone(session,phase,"SET ROLE pllua_probe_user")
        phase="CREATE_ORDINARY_TABLE"
        milestone(session,phase,"CREATE TABLE lua_probe.rollback_rows(id integer PRIMARY KEY)")
        need(session.query("SELECT current_user||':'||pg_backend_pid()::text;")=="pllua_probe_user:"+str(pid),"ORDINARY_ROLE_SESSION")
        # Source-backed current APIs: fixed README describes ordinary trusted
        # language environment, spi.prepare/execute and pcall subtransactions.
        phase="CREATE_TRUSTED_SPI"
        milestone(session,phase,"CREATE FUNCTION lua_probe.trusted_spi(i integer) RETURNS integer LANGUAGE pllua AS $lua$ local s = spi.prepare('SELECT $1::integer AS v', {'integer'}); local t = s:execute(i); return t[1].v $lua$")
        phase="CREATE_TRUSTED_ENV"
        milestone(session,phase,"CREATE FUNCTION lua_probe.trusted_env() RETURNS boolean LANGUAGE pllua AS $lua$ return io == nil and (os == nil or os.execute == nil) $lua$")
        phase="CREATE_TRUSTED_ROLLBACK"
        milestone(session,phase,"CREATE FUNCTION lua_probe.trusted_rollback() RETURNS integer LANGUAGE pllua AS $lua$ local ok, err = pcall(function() spi.execute('INSERT INTO lua_probe.rollback_rows VALUES (1)'); spi.error('22012','owned rollback probe') end); if ok then error('expected inner SQL error') end; spi.execute('INSERT INTO lua_probe.rollback_rows VALUES (2)'); return #spi.execute('SELECT id FROM lua_probe.rollback_rows') $lua$")
        phase="CALL_TRUSTED_SPI_ENV_AND_ROLLBACK"
        observed=json.loads(session.query("SELECT json_build_object('pid',pg_backend_pid(),'role',current_user,'preparedResult',lua_probe.trusted_spi(42),'trustedRestrictedEnvironment',lua_probe.trusted_env(),'subtransactionResult',lua_probe.trusted_rollback());"))
        result["trustedObserved"]=observed
        need(observed=={"pid":pid,"role":"pllua_probe_user","preparedResult":42,"trustedRestrictedEnvironment":True,"subtransactionResult":1},"TRUSTED_SPI_AND_ROLLBACK")
        phase="VERIFY_SURVIVING_ROWS"
        rows=json.loads(session.query("SELECT json_agg(id ORDER BY id) FROM lua_probe.rollback_rows;"))
        result["survivingRowsObserved"]=rows
        need(rows==[2],"SUBTRANSACTION_REAL_ROWS")
        result["trustedRole"]={**observed,"rowsAfterSubtransaction":rows,"connectionRoleMode":"SET ROLE; not a separately authenticated LOGIN"}
        session.send("RESET ROLE;")
        # An ordinary role genuinely attempts CREATE FUNCTION in its own
        # schema. Do not invoke untrusted OS/library capabilities.
        phase="UNTRUSTED_ORDINARY_DENIAL"
        denied=tool("psql",psql_args("postgres")+["-v","VERBOSITY=verbose","-c","SET ROLE pllua_probe_user; CREATE FUNCTION lua_probe.denied_untrusted() RETURNS integer LANGUAGE plluau AS $lua$ return 1 $lua$;"],allow=True)
        need(denied.returncode!=0 and "42501" in denied.stderr,"UNTRUSTED_CREATE_NOT_DENIED")
        need(session.query("SELECT to_regprocedure('lua_probe.denied_untrusted()') IS NULL;")=="t","DENIED_FUNCTION_LEAK")
        result["untrustedOrdinaryDenial"]={"sqlstate":"42501","exitNonzero":True,"functionAbsent":True}
        need(int(session.query("SELECT pg_backend_pid();"))==pid,"BACKEND_CHANGED")
        after=required_module(attest(pid));need(after==loaded,"LIVE_PLLUA_MODULE_CHANGED")
        result["backendAfter"]=after
        phase="OWNED_CLEANUP"
        milestone(session,"DROP_SQL_TEST_OBJECTS","DROP SCHEMA lua_probe CASCADE; DROP ROLE pllua_probe_user; DROP EXTENSION plluau; DROP EXTENSION pllua")
        clean=json.loads(session.query("SELECT json_build_object('roleAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='pllua_probe_user'),'schemaAbsent',to_regnamespace('lua_probe') IS NULL,'langsAbsent',NOT EXISTS(SELECT 1 FROM pg_language WHERE lanname IN ('pllua','plluau')),'extensionsAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname IN ('pllua','plluau')));"))
        need(all(clean.values()),"TEMP_SQL_OBJECT_CLEANUP");result["sqlObjectsRemoved"]=clean
        normal=True
    finally:
        if session is not None:
            try:session.close(normal)
            finally:result["ownedSessionDiagnostic"]=sql_failure_fact(session,"language-probe")
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    result["sourceScope"]="upstream README representative SPI/pcall/trusted/untrusted, not full suite"
    suite_exit=0;result["status"]="PASS_PLLUA_TRUST_SPI_SUBTRANSACTION"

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
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","language-probe.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
