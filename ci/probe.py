"""Exercise only the exact current pg_partman package inside one LocalService cluster."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; suite_started=False; suite_started_count=0; suite_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","suiteStarted":False,"actualSuiteRan":False,"upstreamApproved":False,"productAcceptance":False,
        "plannedCases":8,"plannedAssertions":122,"harness":"PSQL_STRICT_FLAT_TAP_ON_UNCHANGED_UPSTREAM_INPUTS",
        "pgProveExecutableRan":False,"subfoldersExecuted":0,"upstreamSuiteScope":"RLS_MANUAL_ONLY","upstreamCIDeclaredPG19":False,"independentWindowsPG19Diagnosis":True}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="partman_rls19_admin"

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

def dependency_members():
    dep=PIN["testDependency"]
    for n in dep["install"]:
        x=dep["innerMembers"][n];f=PG/n
        need(f.stat().st_size==x["bytes"] and sha(f)==x["sha256"],"LIVE_TEST_DEPENDENCY_PIN")

def verify_empty():
    need(q("postgres","SELECT count(*) FROM partman.part_config")=="0","CASE_LEFT_PARTITION_CONFIG")
    need(q("postgres","SELECT count(*) FROM pg_namespace WHERE nspname IN ('partman_test','partman_retention_test','partman_source')")=="0","CASE_LEFT_TEST_SCHEMA")

def fixed_role_snapshot():
    raw=q("postgres","SELECT COALESCE(json_object_agg(rolname,json_build_object('login',rolcanlogin,'super',rolsuper,'createdb',rolcreatedb,"
         "'createrole',rolcreaterole,'replication',rolreplication,'bypassrls',rolbypassrls)), '{}'::json) FROM pg_catalog.pg_roles "
         "WHERE rolname IN ('partman_alpha','partman_beta','partman_maintenance')")
    return json.loads(raw)

def staged_memberships():
    return json.loads(q("postgres","SELECT COALESCE(json_agg(json_build_object('role',a.rolname,'member',b.rolname) ORDER BY a.rolname,b.rolname),'[]'::json) "
        "FROM pg_catalog.pg_auth_members m JOIN pg_catalog.pg_roles a ON a.oid=m.roleid JOIN pg_catalog.pg_roles b ON b.oid=m.member "
        "WHERE b.rolname IN ('partman_alpha','partman_beta','partman_maintenance') OR a.rolname IN ('partman_alpha','partman_beta','partman_maintenance')"))

def rls_state():
    return json.loads(q("postgres","SELECT json_build_object('enabled',c.relrowsecurity,'forced',c.relforcerowsecurity,"
        "'policies',COALESCE((SELECT json_object_agg(policyname,json_build_object('roles',roles,'cmd',cmd)) "
        "FROM pg_catalog.pg_policies WHERE schemaname='partman' AND tablename='part_config'),'{}'::json)) "
        "FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='partman' AND c.relname='part_config'"))

def verify_staged_roles():
    roles=fixed_role_snapshot();memberships=staged_memberships();state=rls_state()
    need(roles==PIN["roleContract"],"STAGED_REAL_ROLE_FLAGS")
    need(memberships==PIN["rlsContract"]["membership"],"STAGED_ROLE_MEMBERSHIP")
    need(state=={"enabled":True,"forced":False,"policies":PIN["rlsContract"]["enabledPolicies"]},"RLS_POLICY_NOT_ACTIVE")
    need(q("postgres","SELECT count(*) FROM pg_catalog.pg_namespace WHERE nspname='partman_test'")=="1","STAGED_TEST_SCHEMA")
    return {"roles":roles,"memberships":memberships,"rls":state}

def verify_rls_baseline():
    verify_empty()
    roles=fixed_role_snapshot();memberships=staged_memberships();state=rls_state()
    need(roles=={} and memberships==[] and state=={"enabled":False,"forced":False,"policies":{}},"RLS_BASELINE_OR_CLEANUP")
    return {"roles":roles,"memberships":memberships,"rls":state,"testSchemasAbsent":True,"partConfigEmpty":True}

def provision_local_passwords(pgpass):
    need(q("postgres","SHOW password_encryption")=="scram-sha-256","SCRAM_PASSWORD_ENCRYPTION")
    passwords={n:secrets.token_hex(30) for n in ("partman_alpha","partman_beta")}
    # Only authentication is added. Actual role attributes and grants are supplied exclusively by the unchanged upstream part1.
    command="".join("ALTER ROLE "+n+" PASSWORD '"+pw+"';\n" for n,pw in passwords.items())
    r=subprocess.run([str(BIN/"psql.exe"),*psql_args("postgres"),"-f","-"],input=command,
                     env=env,cwd=W,capture_output=True,text=True,encoding="utf-8",timeout=20)
    need(r.returncode==0,"LOCAL_PASSWORD_PROVISION")
    with pgpass.open("a",encoding="ascii") as f:
        for n,pw in passwords.items():f.write(f"127.0.0.1:{port}:*:{n}:{pw}\n")
    del command,passwords
    # No password hash or secret is returned, only format count.
    need(q("postgres","SELECT count(*) FROM pg_catalog.pg_authid WHERE rolname IN ('partman_alpha','partman_beta') "
         "AND rolpassword LIKE 'SCRAM-SHA-256$%'")=="2","SCRAM_STAGED_VERIFIERS")
    return {"onlyLocalRolePasswordsProvisioned":True,"scramVerifierCount":2,"secretExposed":False,"provisionedRoles":["partman_alpha","partman_beta"],"maintenanceRoleLoginTested":False}

def auth_identity_sql():
    return ("SELECT json_build_object('sessionUser',session_user,'currentUser',current_user,'login',rolcanlogin,'super',rolsuper,"
            "'createdb',rolcreatedb,'createrole',rolcreaterole,'replication',rolreplication,'bypassrls',rolbypassrls,"
            "'database',current_database(),'host',pg_catalog.host(pg_catalog.inet_server_addr()),"
            "'port',pg_catalog.inet_server_port(),'backendPid',pg_catalog.pg_backend_pid(),"
            "'pgStart',extract(epoch FROM pg_postmaster_start_time())::text) FROM pg_catalog.pg_roles WHERE rolname=session_user")

def identity_ok(i,user):
    common=(i["sessionUser"]==i["currentUser"]==user and i["login"] is True and i["database"]=="postgres"
            and i["host"]=="127.0.0.1" and i["port"]==port and i["backendPid"]>0 and i["pgStart"]==result["cluster"]["pgStart"])
    if user==SQL_USER:return common and i["super"] is True
    return common and all(i[k] is False for k in ("super","createdb","createrole","replication","bypassrls"))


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
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nmax_locks_per_transaction = 128\n")
    fixed_members();dependency_members()
    phase="UPSTREAM_SQL_SETUP"
    server=start_server("suite")
    result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="" and server["moduleSha256"] is None,"BGW_NOT_EXPECTED_IN_THIS_SUITE")
    need(q("postgres","SHOW max_locks_per_transaction")=="128","UPSTREAM_LOCKS_REQUIREMENT")
    need(q("postgres","SHOW TimeZone")=="UTC","UPSTREAM_TIMEZONE")
    result["sqlSetupStarted"]=True
    q("postgres","CREATE SCHEMA partman; CREATE EXTENSION pg_partman SCHEMA partman; CREATE EXTENSION pgtap")
    actual=json.loads(q("postgres","SELECT json_object_agg(e.extname,json_build_object('version',e.extversion,'schema',n.nspname)) "
         "FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname IN ('pg_partman','pgtap')"))
    need(actual=={"pg_partman":{"version":"5.5.1","schema":"partman"},"pgtap":{"version":"1.3.4","schema":"public"}},"UPSTREAM_EXTENSION_SETUP")
    result["setup"]={"extensions":actual,"maxLocksPerTransaction":128,"timezone":"UTC","noPreload":True,"testDependencyOnly":True}
    result["initialRlsBaseline"]=verify_rls_baseline()
    hba=json.loads(q("postgres","SELECT json_build_object('parsed',COALESCE(bool_and(error IS NULL),false),"
                   "'hostScram',COALESCE(bool_and(auth_method='scram-sha-256') FILTER (WHERE type LIKE 'host%'),false),"
                   "'loopbackScram',count(*) FILTER (WHERE type='host' AND address='127.0.0.1' AND auth_method='scram-sha-256')>0) "
                   "FROM pg_catalog.pg_hba_file_rules"))
    result["loopbackAuth"]=hba
    need(all(hba.values()),"SCRAM_HOST_AUTH_REQUIRED")
    calendar=json.loads(q("postgres","SELECT json_build_object('utcHour',date_trunc('hour',CURRENT_TIMESTAMP)::text,"
        "'remainingSeconds',floor(extract(epoch FROM date_trunc('hour',CURRENT_TIMESTAMP)+interval '1 hour'-CURRENT_TIMESTAMP))::int)"))
    result["calendarBoundary"]={**calendar,"sameUtcHourThroughout":True,"clockModified":False}
    need(calendar["remainingSeconds"]>=PIN["calendarBoundary"]["holdIfHourWindowUnderSuiteBudgetSeconds"],"UTC_HOUR_WINDOW_HOLD_NOT_RUN")
    def same_hour(affected=None):
        okay=q("postgres","SELECT date_trunc('hour',CURRENT_TIMESTAMP)::text")==calendar["utcHour"]
        if not okay:
            result["calendarBoundary"]["sameUtcHourThroughout"]=False
            if affected is not None:affected["status"]="INCONCLUSIVE_UTC_HOUR_CHANGED"
        need(okay,"UTC_HOUR_CHANGED_INCONCLUSIVE")
    phase="FIXED_UPSTREAM_RLS_SQL_TAP"
    suite=PIN["upstreamSelectedSuite"];root=B/"suite";parser=runpy.run_path(str(B/"tapcheck.py"))["verify_tap"]
    result["cases"]=[];result["topLevelCasesReran"]=False;result["roleSnapshots"]=[];result["maintenanceRoleLoginTested"]=False
    deadline=time.monotonic()+1080
    for no,n in enumerate(suite["order"]):
        same_hour()
        item=suite["files"][n];f=root/n;label=item["sessionRole"];user=SQL_USER if label=="admin" else label
        need(f.is_file() and f.stat().st_size==item["bytes"] and sha(f)==item["sha256"],"LIVE_FIXED_SUITE_SQL")
        remaining=int(deadline-time.monotonic())
        if remaining<1:raise ValueError("TOTAL_SUITE_BUDGET")
        # This is one actual psql connection: authenticated identity query immediately followed by the exact fixed source file.
        # -c and -f share the same PostgreSQL connection; pinned originals contain no reconnect or SET ROLE.
        stdout=W/(str(no)+".stdout");stderr=W/(str(no)+".stderr");rc=None
        with stdout.open("xb") as out,stderr.open("xb") as err:
            with subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres",user),"-v","VERBOSITY=verbose",
                                   "-c",auth_identity_sql(),"-f",str(f)],env=env,cwd=W,stdin=subprocess.DEVNULL,stdout=out,stderr=err) as x:
                suite_started=True;suite_started_count+=1
                try:rc=x.wait(timeout=min(180,remaining))
                except subprocess.TimeoutExpired:x.kill();x.wait(timeout=8)
        if rc is None:
            result["cases"].append({"file":n,"inputSha256":item["sha256"],"planned":item["plan"],"status":"TIMEOUT","stdoutSha256":sha(stdout),"stderrSha256":sha(stderr)})
            raise ValueError("PER_CASE_TIMEOUT")
        content=stdout.read_bytes();i=None;auth=False
        try:
            first=content.splitlines()[0];i=json.loads(first);auth=identity_ok(i,user)
        except (IndexError,ValueError,TypeError,KeyError,UnicodeError):auth=False
        try:tap=parser(content,item["plan"])
        except UnicodeError:tap={"pass":False,"complete":False,"encodingError":True}
        error=re.search(r"(?m)\b(?:ERROR|FATAL):\s+([0-9A-Z]{5}):",stderr.read_text(encoding="utf-8",errors="replace"))
        result["cases"].append({"file":n,"inputSha256":item["sha256"],"planned":item["plan"],
            "status":"PASS" if rc==0 and tap["pass"] and auth else "FAIL","psqlExit":rc,"tap":tap,
            "actualLoginRole":user,"sameSessionIdentity":i if auth else None,"actualAuthenticatedSession":auth,
            "firstSQLSTATE":error.group(1) if error else None,"stdoutSha256":sha(stdout),"stderrSha256":sha(stderr),
            "stdoutBytes":stdout.stat().st_size,"stderrBytes":stderr.stat().st_size})
        need(sha(f)==item["sha256"],"FIXTURE_MUTATION")
        same_hour(result["cases"][-1])
        if not result["cases"][-1]["status"]=="PASS":
            result["reasonCode"]="STAGED_SQL_OR_LOGIN_FAILED"
            break
        # All stages are committed originals. No impersonation or SET ROLE; the direct alpha/beta SCRAM sessions enforce real RLS.
        if no==0:
            result["roleSnapshots"].append({"after":n,**verify_staged_roles()})
            need(q("postgres","SELECT count(*) FROM partman.part_config")=="0","STAGED_PART_CONFIG_NOT_EMPTY")
            result["credentials"]=provision_local_passwords(pgpass)
        elif no<7:
            result["roleSnapshots"].append({"after":n,**verify_staged_roles()})
        else:
            result["roleSnapshots"].append({"after":n,**verify_rls_baseline()})
            result["upstreamRoleCleanup"]=True
            result["upstreamRlsCleanup"]=True
    result["plannedCases"]=8;result["plannedAssertions"]=122
    result["passedCases"]=sum(x["status"]=="PASS" for x in result["cases"])
    result["observedAssertions"]=sum(x.get("tap",{}).get("observedAssertions",0) for x in result["cases"])
    result["passedAssertions"]=sum(x["planned"] for x in result["cases"] if x["status"]=="PASS")
    result["passedAssertionsMeaning"]="assertions in fully passing fixed cases with verified actual session identity; no partial-case credit"
    fixed_members();dependency_members()
    result["fixedPartmanInstallMembers"]=len(PIN["install"]);result["fixedTestDependencyInstallMembers"]=len(PIN["testDependency"]["install"])
    suite_exit=0 if len(result["cases"])==result["passedCases"]==8 and result["passedAssertions"]==122 and len(result["roleSnapshots"])==8 and result.get("upstreamRoleCleanup") is True and result.get("upstreamRlsCleanup") is True and result["calendarBoundary"]["sameUtcHourThroughout"] else 1
    result["status"]="PASS_RLS_SQL_TAP_8_OF_8" if suite_exit==0 else "SUITE_FAILED"
    result["harness"]="PSQL_STRICT_FLAT_TAP_ON_UNCHANGED_UPSTREAM_INPUTS";result["pgProveExecutableRan"]=False
    result["subfoldersExecuted"]=suite_started_count;result["upstreamSuiteScope"]="RLS_MANUAL_ONLY"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
    if result.get("sqlSetupStarted") and not suite_started:result["selectedSubfolderCasesStarted"]=False;result["setupOnlyExecution"]=True
finally:
    result["phase"]=phase
    result["subfoldersExecuted"]=suite_started_count
    cred_ok=False
    try:
        for n in ("pgpass","initpass"):
            f=W/n
            if f.exists():f.unlink()
        cred_ok=all(not (W/n).exists() for n in ("pgpass","initpass"))
    except OSError:cred_ok=False
    result["credentialFilesRemoved"]=cred_ok
    try:
        if p is not None:stop_server()
        cleanup_ok=cred_ok and p is None and (not (data/"postmaster.pid").exists() if "data" in globals() else True)
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    result["passedCases"]=sum(x["status"]=="PASS" for x in result.get("cases",[]))
    result["observedAssertions"]=sum(x.get("tap",{}).get("observedAssertions",0) for x in result.get("cases",[]))
    result["passedAssertions"]=sum(x["planned"] for x in result.get("cases",[]) if x["status"]=="PASS")
    result["passedAssertionsMeaning"]="assertions in fully passing fixed cases; no partial-case credit"
    actual=[c["file"] for c in result.get("cases",[])]
    result["notExecuted"]=[n for n in PIN["upstreamSelectedSuite"]["order"] if n not in actual]
    wanted=[W/n for n in ("suite.stdout","suite.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
