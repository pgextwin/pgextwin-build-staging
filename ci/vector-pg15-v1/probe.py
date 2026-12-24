"""Exercise only the exact current vector package inside one LocalService cluster."""
import hashlib,json,os,queue,re,runpy,secrets,socket,subprocess,sys,threading,time
from pathlib import Path
B=Path(__file__).resolve().parent; W=B/"work"; PG=B/"pgsql"; BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
phase="RUNNER_TOKEN"; representative_started=False; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","representativeStarted":False,"actualUpstreamSuiteRan":False,"upstreamApproved":False,"productAcceptance":False}
p=None
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
SQL_USER="vector15_admin"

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

def module_and_api():
    global representative_started
    core=B/"representative-core.sql";spec=PIN["representativeCore"]
    need(core.stat().st_size==spec["bytes"] and sha(core)==spec["sha256"],"CORE_SCRIPT_PIN")
    args=[str(BIN/"psql.exe"),*psql_args("vector15_api")]
    with (W/"api.stderr").open("xb") as err:
        cp=subprocess.Popen(args,cwd=W,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf-8")
        try:
            lines=queue.Queue()
            def receive():
                for l in cp.stdout:lines.put(l)
            threading.Thread(target=receive,daemon=True).start()
            def send(t):
                cp.stdin.write(t.rstrip()+"\n");cp.stdin.flush()
            def line_json(timeout=30):
                deadline=time.monotonic()+timeout; buf=""
                while time.monotonic()<deadline:
                    line=lines.get(timeout=max(.1,deadline-time.monotonic()))
                    if not line.strip() and not buf:continue
                    buf+=line
                    need(len(buf)<65536,"RECEIPT_OUTPUT_BOUNDS")
                    try:return json.loads(buf)
                    except json.JSONDecodeError:continue
                raise ValueError("API_RECEIPT_MISSING")
            representative_started=True
            send("\\i "+core.as_posix())
            send("SELECT json_build_object('backend',pg_backend_pid(),'database',current_database(),"
                 "'installed',extversion,'relocatable',extrelocatable,'dims',vector_dims('[1,2,3]'::vector),"
                 "'l2','[0,0,0]'::vector <-> '[3,4,0]'::vector,'cos','[1,0,0]'::vector <=> '[0,1,0]'::vector,"
                 "'hnswEf',current_setting('hnsw.ef_search'),'ivfProbes',current_setting('ivfflat.probes')) "
                 "FROM pg_extension WHERE extname='vector';")
            first=line_json()
            need(first["database"]=="vector15_api" and first["installed"]=="1.0.0" and first["relocatable"] is True
                 and first["dims"]==3 and first["l2"]==5 and first["cos"]==1
                 and first["hnswEf"]=="40" and first["ivfProbes"]=="-1","CURRENT_PUBLIC_API")
            firstAttest=attest(first["backend"])
            expected=PIN["innerMembers"]["lib/vector.dll"]["sha256"]
            need(firstAttest["moduleSha256"]==expected and Path(firstAttest["modulePath"]).resolve()==PG/"lib/vector.dll","BACKEND_DLL_BINDING")
            result["coreResult"]={"reusedPriorCoreAssertionsPassed":True,"sql":first,"module":firstAttest}
            send("SET max_parallel_workers_per_gather=0; SET max_parallel_maintenance_workers=0;")
            send("CREATE TABLE items (\n    id int PRIMARY KEY,\n    v vector(3),\n    hv halfvec(3),\n    sv sparsevec(3),\n    b bit(3)\n);\n\nINSERT INTO items (id, v, hv, sv, b)\nSELECT\n    g,\n    format('[%s,%s,%s]', g, g * 2, g * 3)::vector(3),\n    format('[%s,%s,%s]', g, g * 2, g * 3)::halfvec(3),\n    format('{1:%s,2:%s,3:%s}/3', g, g * 2, g * 3)::sparsevec(3),\n    (g % 8)::bit(3)\nFROM generate_series(1, 100) AS g;\n\nCREATE INDEX items_v_hnsw_idx ON items USING hnsw (v vector_l2_ops);\nCREATE INDEX items_hv_hnsw_idx ON items USING hnsw (hv halfvec_cosine_ops);\nCREATE INDEX items_sv_hnsw_idx ON items USING hnsw (sv sparsevec_l2_ops);\nCREATE INDEX items_b_hnsw_idx ON items USING hnsw (b bit_hamming_ops);\n")
            send("ANALYZE items; SET enable_seqscan=off; SET hnsw.ef_search=64;")
            observations=[]
            def require_index(label,idx,expression,accept):
                query="SELECT id FROM items ORDER BY "+expression+" LIMIT 1"
                send("EXPLAIN (ANALYZE,FORMAT JSON,COSTS OFF,TIMING OFF,SUMMARY OFF) "+query+";")
                plan=line_json()
                def walk(node):
                    yield node
                    for child in node.get("Plans",[]):yield from walk(child)
                nodes=[n for n in walk(plan[0]["Plan"]) if n.get("Index Name")==idx and n.get("Node Type")=="Index Scan"]
                need(len(nodes)==1 and nodes[0]["Actual Rows"]>=1 and nodes[0]["Actual Loops"]>=1,"EXPECTED_INDEX_SCAN_NOT_USED")
                send("SELECT json_build_object('backend',pg_backend_pid(),'id',("+query+"));")
                row=line_json()
                need(row["backend"]==first["backend"] and isinstance(row["id"],int) and accept(row["id"]),"INDEX_RESULT_OR_PID")
                observations.append({"case":label,"indexName":idx,"nodeType":nodes[0]["Node Type"],"actualRows":nodes[0]["Actual Rows"],
                                     "actualLoops":nodes[0]["Actual Loops"],"nearestId":row["id"],"backend":row["backend"]})
                result["indexObservations"]=observations
            require_index("HNSW_VECTOR","items_v_hnsw_idx","v <-> '[42,84,126]'::vector(3)",lambda i:i==42)
            require_index("HNSW_HALFVEC","items_hv_hnsw_idx","hv <=> '[1,2,3]'::halfvec(3)",lambda i:1<=i<=100)
            require_index("HNSW_SPARSEVEC","items_sv_hnsw_idx","sv <-> '{1:42,2:84,3:126}/3'::sparsevec(3)",lambda i:i==42)
            require_index("HNSW_BIT","items_b_hnsw_idx","b <~> B'101'",lambda i:i%8==5)
            # Only IVFFlat remains on v, and probes<lists makes a genuine index scan possible.
            send("DROP INDEX items_v_hnsw_idx; CREATE INDEX items_v_ivf_idx ON items USING ivfflat (v vector_l2_ops) WITH (lists=4); ANALYZE items; SET ivfflat.probes=1;")
            require_index("IVFFLAT_VECTOR","items_v_ivf_idx","v <-> '[42,84,126]'::vector(3)",lambda i:i==42)
            second=attest(first["backend"])
            need(second["processCreatedUtcTicks"]==firstAttest["processCreatedUtcTicks"] and second["moduleSha256"]==expected
                 and Path(second["modulePath"]).resolve()==PG/"lib/vector.dll","BACKEND_ID_CHANGED")
            result["secondObservationMatches"]=True
            send("DROP TABLE items; DROP EXTENSION vector; SELECT json_build_object('backend',pg_backend_pid(),'remaining',(SELECT count(*) FROM pg_extension WHERE extname='vector'));")
            clean=line_json()
            need(clean=={"backend":first["backend"],"remaining":0},"CURRENT_EXTENSION_CLEANUP")
            send("\\q")
            cp.wait(timeout=12)
            need(cp.returncode==0,"MODULE_SESSION_EXIT")
            result["moduleSessionExit"]=0
            result["dropExtensionObserved"]=True
        finally:
            if cp.poll() is None:cp.kill();cp.wait(timeout=8)

def useful_failure(e):
    msg=str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__

def main():
    global p,port,data,phase,cleanup_ok
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()) is not None,"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1")
    result["runnerToken"]=attest()
    phase="VERIFY_WINDOWS_TOOLS"
    staged=json.loads(STAGE.read_bytes())
    version_tools={"psql":BIN/"psql.exe","postgres":BIN/"postgres.exe","pg_config":BIN/"pg_config.exe"}
    result["toolVersions"]={}
    for name,exe in version_tools.items():
        staged_name="bin/"+exe.name
        expected=staged["tools"][staged_name]
        need(exe.is_absolute() and exe.stat().st_size==expected["bytes"] and sha(exe)==expected["sha256"],"LIVE_TOOL_PIN")
        out=invoke(exe,["--version"]).stdout.splitlines()
        need(out and re.search(r"(?<![0-9])15\.20(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
        result["toolVersions"][name]={**expected,"version":out[0],"launchExit":0}
    phase="LOCAL_CLUSTER_PREFLIGHT"
    need((B/"egress.json").is_file(),"EGRESS_READBACK_REQUIRED")
    e=json.loads((B/"egress.json").read_bytes())
    verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    expected_programs=[str(BIN/"postgres.exe"),str(BIN/"psql.exe"),str(BIN/"initdb.exe"),str(BIN/"pg_ctl.exe")]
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
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'moscowTimezone',exists(select 1 from pg_timezone_names where name='Europe/Moscow')) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
    # host(inet) returns the actual address, whereas an explicit text cast
    # retains the /32 prefix. Never broaden the exact 127.0.0.1 comparison.
    db_checks={
        "serverVersionNum":info["n"]=="150020",
        "serverVersion":info["version"].split()[0]=="15.20",
        "ownedDataDirectory":Path(info["data"]).resolve()==data,
        "collateC":info["collate"]=="C",
        "ctypeC":info["ctype"]=="C",
        "encodingUTF8":info["encoding"]=="UTF8",
        "listenLoopbackOnly":info["listen"]=="127.0.0.1",
        "connectedLoopbackOnly":info["connected"]=="127.0.0.1",
        "moscowTimezone":info["moscowTimezone"] is True,
    }
    result["loopbackDbChecks"]=db_checks
    result["loopbackDbFailedChecks"]=[k for k,v in db_checks.items() if not v]
    result["legacyInetTextHadExpectedSlash32"]=info["connectedText"]=="127.0.0.1/32"
    # Do not return arbitrary unexpected addresses in the failure receipt.
    need(all(db_checks.values()),"SERVER_VERSION_SETTINGS")
    result["cluster"]={**{k:v for k,v in info.items() if k!="connectedText"},"port":port,"postmasterPid":server["pid"],"localServiceNonElevated":True}
    q("postgres","CREATE DATABASE vector15_api")
    phase="REPRESENTATIVE_API_AND_LOADED_DLL"
    module_and_api()
    result["diagnosticPinSha256"]=sha(B/"pin.json")
    result["status"]="PASS_REPRESENTATIVE_API_AND_LOADED_DLL"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]="REPRESENTATIVE_FAILED" if representative_started else "HOLD_NOT_RUN"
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
    result.update(representativeStarted=representative_started,actualUpstreamSuiteRan=False,
                  normalServerStopOrNotStarted=cleanup_ok,cleanupSafe=cleanup_ok)
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"]="REPRESENTATIVE_INCOMPLETE"
    logs=[W/"api.stderr"]
    result["logFileDigests"]={n.relative_to(W).as_posix():{"bytes":n.stat().st_size,"sha256":sha(n)} for n in logs if n.is_file()}
    (W/"work-facts.json").write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
