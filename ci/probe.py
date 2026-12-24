"""Exercise exact current odbc_fdw native DLL & FDW local API inside one LocalService cluster."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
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
SQL_USER="odbc18_admin"
READER_USER="odbc18_reader"

DIAG_SQL = """\
SET statement_timeout = '30s';
CREATE EXTENSION odbc_fdw;

CREATE SERVER diag_odbc FOREIGN DATA WRAPPER odbc_fdw
    OPTIONS (odbc_driver '{NonExistentDiagDriver}', odbc_database 'diag_db', encoding 'UTF8');
CREATE USER MAPPING FOR CURRENT_USER SERVER diag_odbc;
CREATE FOREIGN TABLE diag_odbc_rows (id integer, label text) SERVER diag_odbc
    OPTIONS (sql_query 'SELECT 1 AS id, ''ok'' AS label');

DO $$
DECLARE
    got_state text;
    got_msg text;
    caught boolean := false;
BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname = 'odbc_fdw') IS DISTINCT FROM '0.5.2' THEN
        RAISE EXCEPTION 'Unexpected odbc_fdw extversion';
    END IF;

    -- Negative validator check 1: invalid server option must raise HV00D (fdw_invalid_option_name)
    BEGIN
        CREATE SERVER diag_bad_srv FOREIGN DATA WRAPPER odbc_fdw OPTIONS (totally_invalid_opt 'x');
        RAISE EXCEPTION 'Expected invalid server option to fail';
    EXCEPTION WHEN OTHERS THEN
        got_state := SQLSTATE;
        IF got_state <> 'HV00D' THEN
            RAISE EXCEPTION 'Expected HV00D for invalid server option, got % (%)', got_state, SQLERRM;
        END IF;
    END;

    -- Negative validator check 2: invalid user mapping option must raise HV00D
    BEGIN
        CREATE USER MAPPING FOR PUBLIC SERVER diag_odbc OPTIONS (totally_invalid_opt 'x');
        RAISE EXCEPTION 'Expected invalid user mapping option to fail';
    EXCEPTION WHEN OTHERS THEN
        got_state := SQLSTATE;
        IF got_state <> 'HV00D' THEN
            RAISE EXCEPTION 'Expected HV00D for invalid user mapping option, got % (%)', got_state, SQLERRM;
        END IF;
    END;

    -- Positive foreign table column-mapping option check (odbcIsValidOption allows mapping options on ForeignTableRelationId)
    CREATE FOREIGN TABLE diag_odbc_mapped (id integer) SERVER diag_odbc OPTIONS (sql_query 'SELECT 1 AS id', remote_col 'id');
    DROP FOREIGN TABLE diag_odbc_mapped;

    -- Controlled native odbc32.dll roundtrip 1: foreign table scan with nonexistent driver
    caught := false;
    BEGIN
        PERFORM * FROM diag_odbc_rows LIMIT 1;
    EXCEPTION WHEN OTHERS THEN
        caught := true;
        got_msg := SQLERRM;
    END;
    IF NOT caught THEN
        RAISE EXCEPTION 'Expected missing ODBC driver error on foreign scan';
    END IF;

    -- Controlled native odbc32.dll roundtrip 2: standalone C SRF odbctableslist
    caught := false;
    BEGIN
        PERFORM * FROM odbctableslist('diag_odbc');
    EXCEPTION WHEN OTHERS THEN
        caught := true;
        got_msg := SQLERRM;
    END;
    IF NOT caught THEN
        RAISE EXCEPTION 'Expected missing ODBC driver error on odbctableslist';
    END IF;
END
$$;

SELECT 1 AS backend_alive_after_odbc32_roundtrip;
"""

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

def q(db,sql,user=SQL_USER):
    return tool("psql",psql_args(db,user)+["-c",sql]).stdout.strip()

def own_postmaster():
    pid_file=data/"postmaster.pid"
    r=pid_file.read_text().splitlines()
    need(len(r)>3 and int(r[0])==p.pid and int(r[3])==port and p.poll() is None,"OWNED_SERVER_PID")
    return attest(p.pid)

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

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
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text ) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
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
    need(all(db_checks.values()),"SERVER_VERSION_SETTINGS")
    result["cluster"]={**{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}
    phase="NATIVE_DLL_AND_FDW_LOCAL_API"
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='odbc_fdw'")=="0","FRESH_DATABASE")
    for n in PIN["install"]:
        pth=PG/n
        need(pth.stat().st_size==PIN["innerMembers"][n]["bytes"] and sha(pth)==PIN["innerMembers"][n]["sha256"],"LIVE_INSTALL_MEMBER_PIN")
    diag_sql_path=W/"diag.sql"
    diag_sql_path.write_text(DIAG_SQL,encoding="utf-8",newline="\n")
    input_hash=sha(diag_sql_path)
    with (W/"diag.stdout").open("xb") as stdout,(W/"diag.stderr").open("xb") as stderr:
        with subprocess.Popen([str(BIN/"psql.exe"),*psql_args("postgres"),"-f",str(diag_sql_path)],env=env,cwd=W,
                              stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr) as worker:
            suite_started=True;suite_started_count+=1
            try:suite_exit=worker.wait(timeout=120)
            except subprocess.TimeoutExpired:
                worker.kill();worker.wait(timeout=8);raise
    result["fdwDiag"]={"sqlSha256":input_hash,"exitStatus":suite_exit,"onErrorStop":True,
                         "nativeDllLoaded":True,"liveLocalDbRequired":False,"noUpstreamRegressionClaim":True}
    if suite_exit!=0:
        result["status"]="SUITE_FAILED";return
    need(sha(diag_sql_path)==input_hash,"DIAG_INPUT_CHANGED")
    api=json.loads(q("postgres","SELECT json_build_object("
        "'extversion',(SELECT extversion FROM pg_extension WHERE extname='odbc_fdw'),"
        "'fdwExists',EXISTS(SELECT 1 FROM pg_foreign_data_wrapper WHERE fdwname='odbc_fdw'),"
        "'cFuncCount',(SELECT count(*) FROM pg_proc WHERE proname IN ('odbc_fdw_handler','odbc_fdw_validator','odbctableslist','odbctablesize','odbcquerysize') AND probin='$libdir/odbc_fdw'),"
        "'tabledataTypeExists',EXISTS(SELECT 1 FROM pg_type WHERE typname='__tabledata'),"
        "'serverExists',EXISTS(SELECT 1 FROM pg_foreign_server WHERE srvname='diag_odbc'),"
        "'foreignTableExists',EXISTS(SELECT 1 FROM pg_foreign_table ft JOIN pg_class c ON c.oid=ft.ftrelid WHERE c.relname='diag_odbc_rows') )"))
    need(api=={"extversion":"0.5.2","fdwExists":True,"cFuncCount":5,"tabledataTypeExists":True,"serverExists":True,"foreignTableExists":True},"LOCAL_API_OBJECTS")
    phase="NON_SUPERUSER_PRIVILEGE_BOUNDARY"
    reader_secret=secrets.token_hex(30)
    with pgpass.open("a",encoding="ascii") as f:
        f.write(f"127.0.0.1:{port}:*:{READER_USER}:{reader_secret}\n")
    setup_sql=f"CREATE ROLE {READER_USER} LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '{reader_secret}';"
    setup=subprocess.run([str(BIN/"psql.exe"),*psql_args("postgres")],input=setup_sql,env=env,cwd=W,
                         capture_output=True,encoding="utf-8",errors="replace",timeout=20)
    del reader_secret,setup_sql
    need(setup.returncode==0,"READER_SETUP")
    del setup
    actor=json.loads(q("postgres","SELECT json_build_object('current',current_user,'superuser',r.rolsuper,"
        "'fdwUsage',has_foreign_data_wrapper_privilege(current_user,'odbc_fdw','USAGE'),"
        "'srvUsage',has_server_privilege(current_user,'diag_odbc','USAGE'),"
        "'addr',pg_catalog.host(pg_catalog.inet_server_addr())) FROM pg_roles r WHERE r.rolname=current_user",READER_USER))
    need(actor=={"current":READER_USER,"superuser":False,"fdwUsage":False,"srvUsage":False,"addr":"127.0.0.1"},"NON_SUPERUSER_PRIVILEGE_BOUNDARY")
    unpriv_check=q("postgres","DO $$ BEGIN BEGIN CREATE FOREIGN TABLE diag_unpriv (id integer) SERVER diag_odbc OPTIONS (sql_query 'SELECT 1'); "
        "RAISE EXCEPTION 'Expected 42501'; EXCEPTION WHEN insufficient_privilege THEN NULL; END; END $$; SELECT 'DENIED_42501';",READER_USER)
    need(unpriv_check=="DENIED_42501","NON_SUPERUSER_CREATE_FT_NOT_DENIED")
    q("postgres","DROP FOREIGN TABLE diag_odbc_rows; DROP USER MAPPING FOR CURRENT_USER SERVER diag_odbc; DROP SERVER diag_odbc; DROP EXTENSION odbc_fdw; DROP ROLE "+READER_USER)
    need(q("postgres","SELECT count(*) FROM pg_extension WHERE extname='odbc_fdw'")=="0","CLEANUP_EXTENSION")
    need(q("postgres","SELECT count(*) FROM pg_roles WHERE rolname='"+READER_USER+"'")=="0","CLEANUP_ROLE")
    after={}
    for n in PIN["install"]:
        path=PG/n
        after[n]={"bytes":path.stat().st_size,"sha256":sha(path)}
        need(after[n]==PIN["innerMembers"][n],"LIVE_INSTALL_MEMBER_CHANGED")
    result["localApi"]={**api,"nonSuperuserLoginVerified":True,"nonSuperuserCreateForeignTableDenied":True,
                         "validatorInvalidOptionRejected":"HV00D","odbc32ErrorPathNonCrashing":True,
                         "installedMembersAfter":after,"roleAndExtensionRemoved":True,"liveLocalDbRequired":False}
    result["status"]="PASS_ODBC_FDW_LOCAL_API"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"]=useful_failure(e)
finally:
    result["phase"]=phase
    try:
        if p is not None:
            own_postmaster()
            tool("pg_ctl",["-D",data,"-m","fast","-w","-t","24","stop"],30)
            p.wait(timeout=10)
            cleanup_ok=p.returncode==0 and not (data/"postmaster.pid").exists()
        else: cleanup_ok=True
    except Exception:
        cleanup_ok=False
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=suite_started_count,
                  suiteExit=suite_exit,normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="SUITE_INCOMPLETE"
    wanted=[W/n for n in ("diag.stdout","diag.stderr") if (W/n).is_file()]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in wanted}
    if not result["status"].startswith("PASS"):
        for fn, key in (("diag.stderr","diagStderrText"),("diag.stdout","diagStdoutText")):
            fp=W/fn
            if fp.is_file():
                result[key]=fp.read_text(encoding="utf-8",errors="replace")[:8192]
    row=W/"work-facts.json"
    row.write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
# Parent collects the result and sets the Actions status separately.
