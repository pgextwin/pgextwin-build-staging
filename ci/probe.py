"""Exercise only the exact current pg_partman package inside one LocalService cluster."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; suite_started=False; suite_started_count=0; suite_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","suiteStarted":False,"actualSuiteRan":False,"upstreamApproved":False,"productAcceptance":False,
        "plannedCases":3,"plannedAssertions":126,"harness":"PSQL_STRICT_FLAT_TAP_ON_UNCHANGED_UPSTREAM_INPUTS",
        "pgProveExecutableRan":False,"subfoldersExecuted":0,"upstreamSuiteScope":"BGW_NONSUPERUSER_ONLY","upstreamCIDeclaredPG19":False,"independentWindowsPG19Diagnosis":True}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="partman_bgwnonsuper19_admin"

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
    verify_empty()
    def roles_snapshot():
        return json.loads(q("postgres","SELECT COALESCE(json_object_agg(rolname,json_build_object('login',rolcanlogin,'super',rolsuper,'createdb',rolcreatedb,'createrole',rolcreaterole,'replication',rolreplication,'bypassrls',rolbypassrls)), '{}'::json) FROM pg_roles WHERE rolname IN ('partman_maintainer','partman_owner','partman_basic','partman_revoke')"))
    def membership():
        return json.loads(q("postgres","SELECT COALESCE(json_agg(json_build_object('role',r.rolname,'member',m.rolname)), '[]'::json) FROM pg_auth_members x JOIN pg_roles r ON r.oid=x.roleid JOIN pg_roles m ON m.oid=x.member WHERE m.rolname IN ('partman_maintainer','partman_owner','partman_basic','partman_revoke')"))
    need(roles_snapshot()=={} and membership()==[],"BGW_ROLE_BASELINE")
    role_contract=PIN["roleContract"];maintainer="partman_maintainer"
    # Exactly the single setup statement from the pinned upstream part1 header.
    setup_sql=PIN["bgwContract"]["setupMaintainerSql"]
    need(setup_sql=="CREATE ROLE partman_maintainer WITH LOGIN;","FIXED_MAINTAINER_SETUP")
    q("postgres",setup_sql)
    need(roles_snapshot()=={maintainer:role_contract[maintainer]} and membership()==[],"MAINTAINER_ROLE_BASELINE")
    result["maintainerSetup"]={"sourceHeaderMatched":True,"role":maintainer,"flags":role_contract[maintainer],"noClientPassword":True}
    result["cases"]=[];result["roleSnapshots"]=[];result["topLevelCasesReran"]=False;result["representativeBGWReran"]=False
    suite=PIN["upstreamSelectedSuite"];root=B/"suite";parser=runpy.run_path(str(B/"tapcheck.py"))["verify_tap"]
    def run_stage(no):
        global suite_started,suite_started_count
        n=suite["order"][no];item=suite["files"][n];f=root/n
        user=SQL_USER if item["sessionRole"]=="admin" else item["sessionRole"]
        need(f.is_file() and f.stat().st_size==item["bytes"] and sha(f)==item["sha256"],"LIVE_FIXED_SUITE_SQL")
        stdout=W/(str(no)+".stdout");stderr=W/(str(no)+".stderr");rc=None
        with stdout.open("xb") as out,stderr.open("xb") as err:
            with subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres",user),"-v","VERBOSITY=verbose","-c",auth_identity_sql(),"-f",str(f)],
                                    env=env,cwd=W,stdin=subprocess.DEVNULL,stdout=out,stderr=err) as x:
                suite_started=True;suite_started_count+=1
                try:rc=x.wait(timeout=240 if no==1 else 60)
                except subprocess.TimeoutExpired:x.kill();x.wait(timeout=8)
        if rc is None:
            result["cases"].append({"file":n,"inputSha256":item["sha256"],"planned":item["plan"],"status":"TIMEOUT","stdoutSha256":sha(stdout),"stderrSha256":sha(stderr)})
            raise ValueError("PER_CASE_TIMEOUT")
        raw=stdout.read_bytes();identity=None;auth=False
        try:identity=json.loads(raw.splitlines()[0]);auth=identity_ok(identity,user)
        except (IndexError,ValueError,TypeError,KeyError,UnicodeError):auth=False
        try:tap=parser(raw,item["plan"])
        except UnicodeError:tap={"pass":False,"complete":False,"encodingError":True}
        error=re.search(r"(?m)\b(?:ERROR|FATAL):\s+([0-9A-Z]{5}):",stderr.read_text(encoding="utf-8",errors="replace"))
        row={"file":n,"inputSha256":item["sha256"],"planned":item["plan"],"status":"PASS" if rc==0 and tap["pass"] and auth else "FAIL",
             "psqlExit":rc,"tap":tap,"actualLoginRole":user,"sameSessionIdentity":identity if auth else None,"actualAuthenticatedSession":auth,
             "firstSQLSTATE":error.group(1) if error else None,"stdoutSha256":sha(stdout),"stderrSha256":sha(stderr),"stdoutBytes":stdout.stat().st_size,"stderrBytes":stderr.stat().st_size}
        result["cases"].append(row)
        need(sha(f)==item["sha256"],"FIXTURE_MUTATION")
        if row["status"]!="PASS":
            result["status"]="SUITE_FAILED"
        return row["status"]=="PASS"
    def snapshot(label,want,member):
        actual=roles_snapshot();members=membership()
        result["roleSnapshots"].append({"after":label,"roles":actual,"memberships":members})
        need(actual==want and members==member,"STAGED_BGW_ROLE_OR_MEMBERSHIP")
    phase="FIXED_UPSTREAM_BGW_NONSUPERUSER_PART1"
    need(run_stage(0),"FIXED_PART1_FAILED")
    expected_member=[{"role":"partman_owner","member":maintainer}]
    snapshot(suite["order"][0],role_contract,expected_member)
    # Add only local authentication for the preferred genuine login identified by upstream.
    hba=json.loads(q("postgres","SELECT json_build_object('parsed',COALESCE(bool_and(error IS NULL),false),'hostScram',COALESCE(bool_and(auth_method='scram-sha-256') FILTER (WHERE type LIKE 'host%'),false),'loopbackScram',count(*) FILTER (WHERE type='host' AND address='127.0.0.1' AND auth_method='scram-sha-256')>0) FROM pg_hba_file_rules"))
    need(all(hba.values()) and q("postgres","SHOW password_encryption")=="scram-sha-256","SCRAM_HOST_AUTH_REQUIRED");result["loopbackAuth"]=hba
    pw=secrets.token_hex(30);command="ALTER ROLE partman_owner PASSWORD '"+pw+"';"
    rp=subprocess.run([str(BIN/"psql.exe"),*psql_args("postgres"),"-f","-"],input=command,env=env,cwd=W,capture_output=True,text=True,encoding="utf-8",timeout=20)
    need(rp.returncode==0,"ONLY_OWNER_PASSWORD_PROVISION")
    with pgpass.open("a",encoding="ascii") as f:f.write(f"127.0.0.1:{port}:*:partman_owner:{pw}\n")
    del command,pw,rp
    need(q("postgres","SELECT count(*) FROM pg_authid WHERE rolname='partman_owner' AND rolpassword LIKE 'SCRAM-SHA-256$%'")=="1","OWNER_SCRAM_VERIFIER")
    snapshot("afterOwnerAuth",role_contract,expected_member)
    result["credentials"]={"onlyOwnerLocalPasswordProvisioned":True,"scramVerifierCount":1,"secretExposed":False}
    stop_server();result["setupClusterStoppedNormally"]=True
    phase="BGW_PRELOAD_START"
    with (data/"postgresql.conf").open("a",encoding="ascii",newline="\n") as f:
        f.write("\nshared_preload_libraries = 'pg_partman_bgw'\npg_partman_bgw.dbname = 'postgres'\n"
                "pg_partman_bgw.role = 'partman_maintainer'\npg_partman_bgw.interval = 10\n"
                "pg_partman_bgw.maintenance_wait = 0\npg_partman_bgw.jobmon = off\n"
                "log_min_messages = debug1\nlog_line_prefix = '%m [%p] '\n")
    server=start_server("bgw")
    initial=result["cluster"];result["beforePreload"]=initial;result["cluster"]=read_cluster(server)
    need(result["cluster"]["preload"]=="pg_partman_bgw" and initial["data"]==result["cluster"]["data"] and initial["port"]==result["cluster"]["port"],"BGW_PRELOAD_OWNED_RESTART")
    dll=PIN["install"][0];expected=PIN["innerMembers"][dll]
    need(server["moduleSha256"]==expected["sha256"] and Path(server["modulePath"]).resolve()==PG/dll,"LIVE_BGW_MODULE_PIN")
    result["postmasterModule"]=server
    g=json.loads(q("postgres","SELECT json_build_object('dbname',current_setting('pg_partman_bgw.dbname'),'role',current_setting('pg_partman_bgw.role'),'interval',current_setting('pg_partman_bgw.interval'),'wait',current_setting('pg_partman_bgw.maintenance_wait'),'jobmon',current_setting('pg_partman_bgw.jobmon'))"))
    need(g=={"dbname":"postgres","role":maintainer,"interval":"10","wait":"0","jobmon":"off"},"BGW_GUC_READBACK")
    result["bgwGucs"]=g
    snapshot("afterPreloadRestart",role_contract,expected_member)
    phase="FIXED_UPSTREAM_BGW_NONSUPERUSER_PART2"
    workerlog=W/"bgw.stderr";before=workerlog.stat().st_size
    part2=run_stage(1)
    after=workerlog.read_bytes()[before:]
    pattern=r"\[(\d+)\]\s+DEBUG(?:1)?:\s+[^\r\n]*run_maintenance_proc[^\r\n]*called by role partman_maintainer on database postgres"
    matched=re.findall(pattern,after.decode("utf-8",errors="replace"))
    result["bgwMaintenanceDuringOwnerSuite"]={"livePostmasterSameDll":True,"matchedCompletedMaintenanceCount":len(matched),"workerPids":sorted({int(i) for i in matched}),"logStartByte":before,"logRangeBytes":len(after),"logRangeSha256":hashlib.sha256(after).hexdigest(),"manualMaintenanceInvoked":False,"fixedSqlNontransactional":True,"originalSleepSeconds":80,"maintenanceRole":maintainer,"actualTestLoginRole":"partman_owner"}
    need(part2,"FIXED_PART2_FAILED")
    need(matched,"BGW_MAINTAINER_COMPLETION_NOT_OBSERVED")
    snapshot(suite["order"][1],role_contract,expected_member)
    phase="FIXED_UPSTREAM_BGW_NONSUPERUSER_PART3"
    need(run_stage(2),"FIXED_PART3_FAILED")
    verify_empty()
    snapshot(suite["order"][2],{maintainer:role_contract[maintainer]},[])
    # Upstream removes its three roles and schemas; header-created maintainer remains
    # only inside this owned disposable cluster, destroyed by the outer cleanup.
    result["upstreamSchemaRoleCleanup"]=True
    result["harnessMaintainerRetainedOnlyUntilOwnedClusterRemoval"]=True
    end=own_postmaster();result["moduleAfterSuite"]=end
    need(end["pid"]==server["pid"] and end["moduleSha256"]==server["moduleSha256"] and end["processCreatedUtcTicks"]==server["processCreatedUtcTicks"],"BGW_MODULE_CHANGED")
    fixed_members();dependency_members()
    result["fixedPartmanInstallMembers"]=len(PIN["install"]);result["fixedTestDependencyInstallMembers"]=len(PIN["testDependency"]["install"])
    result["passedCases"]=sum(x["status"]=="PASS" for x in result["cases"])
    result["observedAssertions"]=sum(x.get("tap",{}).get("observedAssertions",0) for x in result["cases"])
    result["passedAssertions"]=sum(x["planned"] for x in result["cases"] if x["status"]=="PASS")
    suite_exit=0 if result["passedCases"]==3 and result["passedAssertions"]==126 and matched and result.get("upstreamSchemaRoleCleanup") is True else 1
    result["status"]="PASS_BGW_NONSUPERUSER_SQL_TAP_3_OF_3" if suite_exit==0 else "SUITE_FAILED"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    if result["status"]!="SUITE_FAILED":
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
    wanted=[W/n for n in ("suite.stdout","suite.stderr","bgw.stdout","bgw.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
