"""Exercise only the exact retained anon package inside one LocalService cluster."""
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
SQL_USER="anon17_admin"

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

def psql_args(db,user=SQL_USER):
    return ["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-v","VERBOSITY=verbose","-h","127.0.0.1","-p",str(port),"-U",user,"-d",db]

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
    need(t["moduleSha256"]==expected["sha256"] and Path(t["modulePath"]).resolve()==PG/dll,"LIVE_ANON_MODULE")
    return t

class Session:
    def __init__(self,name,user=SQL_USER):
        self.err=(W/(name+".stderr")).open("xb")
        self.proc=subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres",user)],cwd=W,env=env,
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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'anon'\n")
    fixed_members();result["sdkLibpqBefore"]=dependency_facts(staged)
    phase="CURRENT_ANON_PRELOAD"
    server=start_server("owned-server");result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="anon","ANON_PRELOAD")
    result["postmasterModule"]=required_module(server)
    suite_started=True;suite_started_count=1
    phase="CURRENT_PARTIAL_MASK_AND_EQUAL_ORDINARY_ROLES"
    admin=None;masked=None;plain=None;normal=False
    try:
        admin=Session("anon-admin")
        admin.send("CREATE EXTENSION anon; ALTER DATABASE postgres SET anon.transparent_dynamic_masking TO true;")
        api=json.loads(admin.query("SELECT json_build_object('version',(SELECT extversion FROM pg_extension WHERE extname='anon'),'directPartial',anon.partial('AB123456CD',2,'******',2),'directPartialSecond',anon.partial('XY654321ZZ',2,'******',2));"))
        need(api=={"version":"3.4.0","directPartial":"AB******CD","directPartialSecond":"XY******ZZ"},"CURRENT_DOCUMENTED_PARTIAL_FUNCTION")
        result["currentApi"]=api
        admin.send("CREATE TABLE public.anon_probe(id integer PRIMARY KEY,token text NOT NULL,category text NOT NULL); INSERT INTO public.anon_probe VALUES(1,'AB123456CD','one'),(2,'XY654321ZZ','two'); SECURITY LABEL FOR anon ON COLUMN public.anon_probe.token IS 'MASKED WITH FUNCTION anon.partial(token,2,$$******$$,2)';")
        # Two private generated credentials for two equal narrow-ACL ordinary
        # local LOGIN roles; neither can alter or write the owned test table.
        mpass=secrets.token_hex(30);ppass=secrets.token_hex(30)
        admin.send(f"CREATE ROLE anon_probe_masked LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '{mpass}';")
        admin.send(f"CREATE ROLE anon_probe_plain LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '{ppass}';")
        admin.send("SECURITY LABEL FOR anon ON ROLE anon_probe_masked IS 'MASKED'; REVOKE ALL ON TABLE public.anon_probe FROM PUBLIC; GRANT SELECT ON TABLE public.anon_probe TO anon_probe_masked,anon_probe_plain;")
        rolefacts=json.loads(admin.query("SELECT json_build_object('ordinaryRoles',(SELECT count(*) FROM pg_roles WHERE rolname IN ('anon_probe_masked','anon_probe_plain') AND rolcanlogin AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)),'scramRoles',(SELECT count(*) FROM pg_authid WHERE rolname IN ('anon_probe_masked','anon_probe_plain') AND rolpassword LIKE 'SCRAM-SHA-256$%'),'hbaScram',(SELECT count(*)>0 AND bool_and(auth_method='scram-sha-256') FROM pg_hba_file_rules WHERE type='host' AND 'all'=ANY(database) AND error IS NULL),'noBroadRead',NOT pg_has_role('anon_probe_masked','pg_read_all_data','MEMBER') AND NOT pg_has_role('anon_probe_plain','pg_read_all_data','MEMBER'),'maskedOnlyLabel',(SELECT count(*)=1 FROM pg_shseclabel WHERE provider='anon' AND objoid IN (SELECT oid FROM pg_roles WHERE rolname IN ('anon_probe_masked','anon_probe_plain')) AND label='MASKED' AND objoid=(SELECT oid FROM pg_roles WHERE rolname='anon_probe_masked')));"))
        need(rolefacts=={"ordinaryRoles":2,"scramRoles":2,"hbaScram":True,"noBroadRead":True,"maskedOnlyLabel":True},"TWO_EQUAL_ORDINARY_SCRAM_ROLES")
        result["roleFacts"]=rolefacts
        acl=json.loads(admin.query("SELECT json_agg(json_build_object('role',r,'select',has_table_privilege(r::name,'public.anon_probe','SELECT'),'insert',has_table_privilege(r::name,'public.anon_probe','INSERT'),'update',has_table_privilege(r::name,'public.anon_probe','UPDATE'),'delete',has_table_privilege(r::name,'public.anon_probe','DELETE')) ORDER BY r) FROM unnest(ARRAY['anon_probe_masked','anon_probe_plain']::text[]) AS roles(r);"))
        expected_acl=[{"role":r,"select":True,"insert":False,"update":False,"delete":False} for r in ("anon_probe_masked","anon_probe_plain")]
        need(acl==expected_acl,"ACTUAL_IDENTICAL_NARROW_ACLS")
        result["localAcl"]=acl
        with pgpass.open("a",encoding="ascii") as pf:
            pf.write(f"127.0.0.1:{port}:*:anon_probe_masked:{mpass}\n127.0.0.1:{port}:*:anon_probe_plain:{ppass}\n")
        del mpass,ppass
        phase="REAL_MASKED_AND_ORDINARY_LOGIN"
        masked=Session("anon-masked","anon_probe_masked")
        plain=Session("anon-plain","anon_probe_plain")
        def identify(sess,role):
            fact=json.loads(sess.query("SELECT json_build_object('pid',pg_backend_pid(),'current',current_user,'session',session_user,'ordinary',NOT(SELECT rolsuper FROM pg_roles WHERE rolname=current_user));"))
            need(fact["pid"]>0 and fact["pid"]!=p.pid and fact=={"pid":fact["pid"],"current":role,"session":role,"ordinary":True},"REAL_ORDINARY_LOGIN")
            return fact
        mi=identify(masked,"anon_probe_masked");pi=identify(plain,"anon_probe_plain")
        need(mi["pid"]!=pi["pid"],"TWO_DISTINCT_REAL_LOGINS")
        result["actualLogins"]={"masked":mi,"plain":pi}
        mb=required_module(attest(mi["pid"]));pb=required_module(attest(pi["pid"]))
        result["loadedBefore"]={"masked":mb,"plain":pb}
        def actual_rows(sess):
            # Direct projection: the fixed upstream quick-start's operation,
            # using only synthetic token strings, never actual personal data.
            sess.send("SELECT id,token,category FROM public.anon_probe ORDER BY id;")
            sess.send("\\echo PGEXTWIN_ANON_ROWS_END")
            rows=[]
            for _ in range(4):
                line=sess.one()
                if line=="PGEXTWIN_ANON_ROWS_END":break
                rows.append(line.split("|"))
            else:raise ValueError("ACTUAL_ROWS_MARKER_MISSING")
            return rows
        raw=[["1","AB123456CD","one"],["2","XY654321ZZ","two"]]
        expected=[["1","AB******CD","one"],["2","XY******ZZ","two"]]
        phase="ACTUAL_ROLE_SELECTIVE_FUNCTION_MASKING"
        got_masked=actual_rows(masked);got_plain=actual_rows(plain);got_admin=actual_rows(admin)
        need(got_masked==expected and got_plain==raw and got_admin==raw,"FUNCTION_MASKING_MUST_BE_ROLE_SPECIFIC")
        result["maskedRows"]=got_masked
        # Return actual masked synthetic values and booleans for the two raw
        # comparisons; no raw unmasked values are copied to the receipt.
        result["ordinaryPlainRowsMatch"]=got_plain==raw
        result["adminRawRowsMatch"]=got_admin==raw
        result["rawRowsExposedInReceipt"]=False
        need(actual_rows(masked)==expected and actual_rows(plain)==raw,"REPEAT_MASKING_ROLE_ISOLATION")
        result["repeatRoleSeparation"]=True
        result["originalDataUnchanged"]=actual_rows(admin)==raw
        need(result["originalDataUnchanged"],"DYNAMIC_MASK_MUST_NOT_WRITE_SOURCE")
        need(identify(masked,"anon_probe_masked")==mi and identify(plain,"anon_probe_plain")==pi,"ORDINARY_LOGIN_CHANGED")
        ma=required_module(attest(mi["pid"]));pa=required_module(attest(pi["pid"]))
        need(ma==mb and pa==pb,"LIVE_ANON_MODULE_CHANGED")
        result["loadedAfter"]={"masked":ma,"plain":pa}
        normal=True
    finally:
        for sess,label in ((plain,"anon-plain"),(masked,"anon-masked"),(admin,"anon-admin")):
            if sess is not None:
                sess.close(normal)
                if not normal:
                    errfile=W/(label+".stderr")
                    if errfile.is_file():
                        with errfile.open("rb") as ef:
                            result[label+"Failure"]=psql_failure_fact(ef.read(65536).decode("utf-8",errors="replace"),sess.proc.returncode)
    phase="SQL_CLEANUP"
    q("postgres","DROP TABLE public.anon_probe; DROP ROLE anon_probe_masked,anon_probe_plain; ALTER DATABASE postgres RESET anon.transparent_dynamic_masking; DROP EXTENSION anon;")
    clean=json.loads(q("postgres","SELECT json_build_object('tableAbsent',to_regclass('public.anon_probe') IS NULL,'extensionAbsent',NOT EXISTS(SELECT 1 FROM pg_extension WHERE extname='anon'),'rolesAbsent',NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname IN ('anon_probe_masked','anon_probe_plain')));"))
    need(all(clean.values()),"TEMP_SQL_CLEANUP");result["sqlObjectsRemoved"]=clean
    pgpass.unlink()
    result["credentialFileRemoved"]=not pgpass.exists()
    need(result["credentialFileRemoved"],"PRIVATE_CREDENTIAL_CLEANUP")
    fixed_members();result["sdkLibpqAfter"]=dependency_facts(staged)
    need(result["sdkLibpqAfter"]==result["sdkLibpqBefore"],"SDK_DEPENDENCY_CHANGED")
    result["fixedInstallMembersMatched"]=len(PIN["install"])
    result["upstreamFullSuiteRan"]=False
    suite_exit=0;result["status"]="PASS_ANON_PARTIAL_REAL_MASKED_AND_UNMASKED_EQUAL_ACLS"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        cred=W/"pgpass"
        if cred.exists():cred.unlink()
        result["credentialFileRemovedFinal"]=not cred.exists()
    except Exception:
        result["credentialFileRemovedFinal"]=False
    try:
        if p is not None:stop_server()
        cleanup_ok=p is None and (not (data/"postmaster.pid").exists() if "data" in globals() else True)
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if (not cleanup_ok or not result["credentialFileRemovedFinal"]) and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    wanted=[W/n for n in ("owned-server.stdout","owned-server.stderr","anon-admin.stderr","anon-masked.stderr","anon-plain.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
