"""Exercise only the exact current pg_partman package inside one LocalService cluster."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; suite_started=False; suite_started_count=0; suite_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","suiteStarted":False,"actualSuiteRan":False,"upstreamApproved":False,"productAcceptance":False,
        "plannedCases":1,"plannedAssertions":77,"harness":"PSQL_STRICT_FLAT_TAP_ON_UNCHANGED_UPSTREAM_INPUTS",
        "pgProveExecutableRan":False,"subfoldersExecuted":0,"upstreamSuiteScope":"TABLESPACE_ONLY","upstreamCIDeclaredPG19":False,"independentWindowsPG19Diagnosis":True}
p=None
tablespace_path=None
tablespace_dropped=False
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="partman_tablespace19_admin"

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

def owned_tablespace_record():
    return json.loads(q("postgres","SELECT COALESCE((SELECT json_build_object('name',spcname,'location',pg_tablespace_location(oid),'oid',oid::bigint) FROM pg_tablespace WHERE spcname='mytablespace'),'null'::json)"))

def create_owned_tablespace():
    global tablespace_path
    own_postmaster()
    need(owned_tablespace_record() is None,"TABLESPACE_ALREADY_PRESENT")
    candidate=W/"tablespace"
    need(not candidate.exists() and not candidate.is_symlink() and candidate.resolve()==candidate and candidate.parent.resolve()==W,"TABLESPACE_OWNED_DIRECTORY")
    candidate.mkdir()
    tablespace_path=candidate
    need(not any(candidate.iterdir()) and not candidate.is_symlink() and candidate.resolve()==candidate,"TABLESPACE_EMPTY_OWNED_DIRECTORY")
    loc=candidate.as_posix()
    need(re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",loc) is not None,"TABLESPACE_LITERAL_SAFE")
    # This is a separate autocommit psql invocation, as required by the unmodified upstream header.
    q("postgres","CREATE TABLESPACE mytablespace LOCATION '"+loc+"'")
    actual=owned_tablespace_record()
    need(actual is not None and actual["name"]=="mytablespace" and Path(actual["location"]).resolve()==candidate and type(actual["oid"]) is int and 0<actual["oid"]<=4294967295,"TABLESPACE_LOCATION_MISMATCH")
    result["tablespace"]={"name":"mytablespace","createdInOwnedLocalDirectory":True,"location":actual["location"],"oid":actual["oid"],"emptyBeforeCreate":True,"createOutsideTransaction":True,"dropOutsideTransaction":False,"catalogAbsentAfterDrop":False,"directoryRemoved":False,"childPlacementAssertedByUpstream":False}

def drop_owned_tablespace():
    global tablespace_dropped
    if tablespace_path is None or tablespace_dropped:return
    own_postmaster()
    actual=owned_tablespace_record()
    if actual is not None:
        need(actual["name"]=="mytablespace" and Path(actual["location"]).resolve()==tablespace_path,"TABLESPACE_DROP_FOREIGN_LOCATION")
        q("postgres","DROP TABLESPACE mytablespace")
    need(owned_tablespace_record() is None,"TABLESPACE_DROP_NOT_CONFIRMED")
    # Only remove the exact originally created empty leaf; never recurse here.
    need(tablespace_path.parent.resolve()==W and not tablespace_path.is_symlink() and tablespace_path.resolve()==tablespace_path,"TABLESPACE_CLEANUP_OWNED")
    tablespace_path.rmdir()
    tablespace_dropped=True
    state=result.setdefault("tablespace",{})
    state.update(dropOutsideTransaction=actual is not None,catalogAbsentAfterDrop=True,directoryRemoved=True)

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
    phase="FIXED_UPSTREAM_TABLESPACE_SQL_TAP"
    suite=PIN["upstreamSelectedSuite"];root=B/"suite";parser=runpy.run_path(str(B/"tapcheck.py"))["verify_tap"]
    result["cases"]=[];result["heldCases"]=[];result["topLevelCasesReran"]=False
    phase="TABLESPACE_SETUP"
    create_owned_tablespace()
    phase="FIXED_UPSTREAM_TABLESPACE_SQL_TAP"
    deadline=time.monotonic()+1080
    for no,n in enumerate(suite["order"]):
        item=suite["files"][n];f=root/n
        need(f.is_file() and f.stat().st_size==item["bytes"] and sha(f)==item["sha256"],"LIVE_FIXED_SUITE_SQL")
        remaining=int(deadline-time.monotonic())
        if remaining<1:raise ValueError("TOTAL_SUITE_BUDGET")
        stdout=W/(str(no)+".stdout");stderr=W/(str(no)+".stderr")
        rc=None
        with stdout.open("xb") as out,stderr.open("xb") as err:
            with subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres"),"-v","VERBOSITY=verbose","-f",str(f)],
                    env=env,cwd=W,stdin=subprocess.DEVNULL,stdout=out,stderr=err) as x:
                suite_started=True;suite_started_count+=1
                try:rc=x.wait(timeout=min(180,remaining))
                except subprocess.TimeoutExpired:
                    x.kill();x.wait(timeout=8)
        if rc is None:
            result["cases"].append({"file":n,"inputSha256":item["sha256"],"planned":item["plan"],"status":"TIMEOUT","stdoutSha256":sha(stdout),"stderrSha256":sha(stderr)})
            raise ValueError("PER_CASE_TIMEOUT")
        try:tap=parser(stdout.read_bytes(),item["plan"])
        except UnicodeError:tap={"pass":False,"complete":False,"encodingError":True}
        error=re.search(r"(?m)\b(?:ERROR|FATAL):\s+([0-9A-Z]{5}):",stderr.read_text(encoding="utf-8",errors="replace"))
        result["cases"].append({"file":n,"inputSha256":item["sha256"],"planned":item["plan"],
            "status":"PASS" if rc==0 and tap["pass"] else "FAIL","psqlExit":rc,"tap":tap,
            "firstSQLSTATE":error.group(1) if error else None,"stdoutSha256":sha(stdout),"stderrSha256":sha(stderr),
            "stdoutBytes":stdout.stat().st_size,"stderrBytes":stderr.stat().st_size})
        need(sha(f)==item["sha256"],"FIXTURE_MUTATION")
        # Every source file contains its own BEGIN/ROLLBACK. Ensure a failed or
        # passed case leaves the baseline clean before the next fixed case.
        verify_empty()
    phase="TABLESPACE_CLEANUP"
    drop_owned_tablespace()
    need(tablespace_dropped and result["tablespace"]["dropOutsideTransaction"],"TABLESPACE_CLEANUP_NOT_PROVEN")
    result["plannedCases"]=1;result["plannedAssertions"]=77
    result["passedCases"]=sum(x["status"]=="PASS" for x in result["cases"])
    result["observedAssertions"]=sum(x.get("tap",{}).get("observedAssertions",0) for x in result["cases"])
    result["passedAssertions"]=sum(x["planned"] for x in result["cases"] if x["status"]=="PASS")
    result["passedAssertionsMeaning"]="assertions in fully passing fixed cases; no partial-case credit"
    fixed_members();dependency_members()
    result["fixedPartmanInstallMembers"]=len(PIN["install"]);result["fixedTestDependencyInstallMembers"]=len(PIN["testDependency"]["install"])
    suite_exit=0 if len(result["cases"])==result["passedCases"]==1 and result["passedAssertions"]==77 else 1
    result["status"]="PASS_TABLESPACE_SQL_TAP_1_OF_1" if suite_exit==0 else "SUITE_FAILED"
    result["harness"]="PSQL_STRICT_FLAT_TAP_ON_UNCHANGED_UPSTREAM_INPUTS";result["pgProveExecutableRan"]=False
    result["subfoldersExecuted"]=suite_started_count;result["upstreamSuiteScope"]="TABLESPACE_ONLY"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
    if result.get("sqlSetupStarted") and not suite_started:result["selectedSubfolderCasesStarted"]=False;result["setupOnlyExecution"]=True
finally:
    result["phase"]=phase
    result["subfoldersExecuted"]=suite_started_count
    try:
        drop_ok=True
        if p is not None and tablespace_path is not None and not tablespace_dropped:
            try:drop_owned_tablespace()
            except Exception:drop_ok=False
        if p is not None:stop_server()
        cleanup_ok=drop_ok and (tablespace_path is None or tablespace_dropped) and p is None and (not (data/"postmaster.pid").exists() if "data" in globals() else True)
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
