"""Same retained pglogical 2.4.8 owned dual-cluster scenario as historical PG18 v3; no network/source acquisition."""
import hashlib,json,os,re,runpy,secrets,socket,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parent;W=B/"work";PG=B/"pgsql";BIN=PG/"bin"
PIN=json.loads((B/"pin.json").read_bytes())
STAGE=B/"staged.json"
SQL_USER="scope_admin"; DB="central14_owned"
phase="RUNNER_TOKEN"; suite_started=False; suite_exit=None; cleanup_ok=False
result={"status":"HOLD_NOT_RUN","suiteStarted":False,"actualSuiteRan":False,"upstreamFullSuiteRan":False,"productAcceptance":False,"newBuildClosure":"HOLD_NOT_RUN"}
env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
env.update(TEMP=str(W),TMP=str(W),PATH=str(BIN)+os.pathsep+str(Path(env.get("SYSTEMROOT",r"C:\Windows"))/"System32"),
           PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",LC_ALL="C",PGTZ="UTC",PGSSLMODE="disable")
os.environ["TEMP"]=str(W);os.environ["TMP"]=str(W)
procs={};data={};ports=[];normal_stops={}
def need(ok,reason):
    if not ok:raise ValueError(reason)
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def exec_local(exe,args,timeout=20,allow=False,inp=None):
    r=subprocess.run([str(exe),*map(str,args)],env=env,cwd=W,input=inp,
        stdin=subprocess.DEVNULL if inp is None else None,capture_output=True,encoding="utf-8",errors="replace",timeout=timeout)
    if r.returncode and not allow:
        states=re.findall(r"(?m)^(?:ERROR|FATAL|PANIC):\s*([0-9A-Z]{5}):",r.stderr[:65536])
        raw=r.stderr.encode("utf-8")
        result["lastToolFailure"]={"tool":Path(exe).stem,"exitCode":r.returncode,"sqlstates":states[:8],"stderrBytes":len(raw),"stderrSha256":hashlib.sha256(raw).hexdigest()}
        raise ValueError("TOOL_EXIT_"+re.sub(r"[^A-Z0-9_]","_",Path(exe).stem.upper()))
    return r
def tool(n,args,timeout=20,allow=False,inp=None):
    return exec_local(BIN/(n+".exe"),args,timeout,allow,inp)
def attest(pid=0):
    s=(B/"pwsh.txt").read_text().strip()
    t=json.loads(exec_local(s,["-NoProfile","-NonInteractive","-File",B/"attest.ps1","-OwnedPid",pid],30).stdout)
    need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True and (pid==0 or t.get("pid")==pid),"TOKEN_OR_PID")
    return t
def modules(t,required):
    need(required in t["modules"] and set(t["modules"])<=set(PIN["nativeModules"]),"LOADED_PGLOGICAL_ROSTER")
    for n,x in t["modules"].items():
        need(Path(x["path"]).resolve()==PG/n and x["sha256"]==PIN["innerMembers"][n]["sha256"],"LOADED_PGLOGICAL_PIN")
    return t
def sql(i,q,db=DB,timeout=18):
    args=["-X","-qAt","-w","-v","ON_ERROR_STOP=1","-v","VERBOSITY=verbose","-U",SQL_USER,"-h","127.0.0.1","-p",str(ports[i]),"-d",db]
    return tool("psql",args,timeout,inp="SET statement_timeout = '%ds';\n"%(timeout-2)+q+";\n").stdout.strip()
def wait(f,test,limit=45):
    end=time.monotonic()+limit
    while time.monotonic()<end:
        x=f()
        if test(x):return x
        time.sleep(.42)
    raise ValueError("BOUNDED_POLL_TIMEOUT")
def own_postmaster(i):
    p=procs[i]; pf=data[i]/"postmaster.pid";r=pf.read_text().splitlines()
    need(len(r)>3 and int(r[0])==p.pid and int(r[3])==ports[i] and p.poll() is None,"OWNED_SERVER_PID")
    return attest(p.pid)
def start_cluster(i,role):
    d=W/role;data[i]=d
    tool("initdb",["-D",d,"-U",SQL_USER,"--pwfile="+str(W/"initpass"),"--auth=scram-sha-256","--encoding=UTF8","--locale=C"],70)
    args=["-D",str(d),"-h","127.0.0.1","-p",str(ports[i]),"-c","wal_level=logical","-c","max_worker_processes=20",
          "-c","max_replication_slots=12","-c","max_wal_senders=12","-c","shared_preload_libraries=pglogical","-c","autovacuum=off",
          "-c","ssl=off","-c","log_destination=stderr","-c","logging_collector=off","-c","log_line_prefix=[%p] %e ","-c","log_error_verbosity=verbose"]
    if i==0:args+=["-c","output_plugin_libraries=pglogical_output"]
    with (W/(role+".stdout")).open("xb") as o,(W/(role+".stderr")).open("xb") as err:
        procs[i]=subprocess.Popen([str(BIN/"postgres.exe"),*args],cwd=W,env=env,stdout=o,stderr=err)
    def ready():
        need(procs[i].poll() is None,"OWNED_POSTMASTER_EXIT")
        return tool("pg_isready",["-q","-h","127.0.0.1","-p",str(ports[i]),"-t",1],4,True).returncode
    wait(ready,lambda x:x==0,36)
    ps=modules(own_postmaster(i),"lib/pglogical.dll")
    info=json.loads(sql(i,"SELECT json_build_object('n',current_setting('server_version_num'),'version',current_setting('server_version'),"
        "'data',current_setting('data_directory'),'collate',d.datcollate,'ctype',d.datctype,'encoding',current_setting('server_encoding'),"
        "'listen',current_setting('listen_addresses'),'connected',pg_catalog.host(pg_catalog.inet_server_addr()),"
        "'wal',current_setting('wal_level'),'preload',current_setting('shared_preload_libraries'),'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'systemId',(SELECT system_identifier::text FROM pg_control_system())) FROM pg_catalog.pg_database d WHERE d.datname=current_database()",db="postgres"))
    checks={"serverVersionNum":info["n"]==PIN["serverVersionNum"],"serverVersion":info["version"].split()[0]==PIN["pgVersion"],
         "ownedDataDirectory":Path(info["data"]).resolve()==d,"collateC":info["collate"]=="C","ctypeC":info["ctype"]=="C",
         "encodingUTF8":info["encoding"]=="UTF8","listenLoopbackOnly":info["listen"]=="127.0.0.1","connectedLoopbackOnly":info["connected"]=="127.0.0.1",
         "walLogical":info["wal"]=="logical","preload":info["preload"]=="pglogical","systemId":bool(re.fullmatch(r"[0-9]+",info["systemId"]))}
    need(all(checks.values()),"CLUSTER_CONFIGURATION")
    if i==0:
        info["outputPluginLibraries"]=sql(i,"SHOW output_plugin_libraries",db="postgres")
        need(info["outputPluginLibraries"]=="pglogical_output","OWNED_PLUGIN_ALLOWLIST")
    return {**info,"checks":checks,"port":ports[i],"postmasterPid":procs[i].pid},ps
def fixed_members():
    observed={}
    for n in PIN["install"]:
        f=PG/n;x=PIN["innerMembers"][n];v={"bytes":f.stat().st_size,"sha256":sha(f)}
        need(f.is_file() and f.resolve()==f and x==v,"LIVE_MEMBER_PIN");observed[n]=v
    return observed
def dependency(staged):
    x=staged["localSdkLibpq"];f=BIN/"libpq.dll"
    v={"bytes":f.stat().st_size,"sha256":sha(f)}
    need(f.is_file() and f.resolve()==f and all(v[k]==x[k] for k in v),"LOCAL_SDK_LIBPQ_PIN")
    return v
def active_sender():
    act="SELECT slot_name||'|'||active_pid::text FROM pg_replication_slots WHERE database=current_database() AND slot_type='logical' AND plugin='pglogical_output' AND active AND active_pid IS NOT NULL"
    w=wait(lambda:sql(0,act),lambda x:bool(re.fullmatch(r"[a-z0-9_]+\|[1-9][0-9]*",x)),40)
    slot,pid=w.split("|");pid=int(pid)
    need(pid not in (procs[0].pid,procs[1].pid),"NOT_WALSENDER")
    proof=modules(attest(pid),"lib/pglogical_output.dll")
    need(sql(0,act)==w and sql(0,"SELECT count(*) FROM pg_stat_replication WHERE pid="+str(pid)+" AND client_addr=inet '127.0.0.1'")=="1","OWNED_LOOPBACK_SENDER")
    return slot,pid,proof
def stop_cluster(i):
    p=procs[i];pf=data[i]/"postmaster.pid"
    if p.poll() is not None:
        return False
    if not pf.exists():return False
    own_postmaster(i)
    tool("pg_ctl",["-D",data[i],"-m","fast","-w","-t","23","stop"],28)
    p.wait(timeout=10)
    need(p.returncode==0 and not pf.exists(),"NORMAL_STOP_FAILED")
    return True
def main():
    global phase,suite_started,suite_exit
    need(os.name=="nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",B.as_posix()),"WINDOWS_OWNED_ROOT")
    (W/"entered").write_text("1");result["runnerToken"]=attest()
    staged=json.loads(STAGE.read_bytes())
    phase="VERIFY_WINDOWS_TOOLS";result["toolVersions"]={}
    for n,x in staged["tools"].items():
        exe=PG/n
        need(exe.is_absolute() and exe.stat().st_size==x["bytes"] and sha(exe)==x["sha256"],"LIVE_TOOL_PIN")
        out=exec_local(exe,["--version"]).stdout.splitlines()
        need(out and re.search(r"(?<![0-9])"+re.escape(PIN["pgVersion"])+r"(?![.0-9])",out[0]),"LIVE_TOOL_VERSION")
        result["toolVersions"][n]={**x,"version":out[0],"launchExit":0}
    phase="LOCAL_CLUSTER_PREFLIGHT"
    e=json.loads((B/"egress.json").read_bytes());verifier=runpy.run_path(str(B/"verify-egress.py"))["verify_receipt"]
    need(verifier(e,[str(BIN/(n+".exe")) for n in ("postgres","psql","pg_ctl","initdb")]),"EGRESS_NOT_BOUND")
    result["runnerEgress"]=e
    held=[socket.socket(socket.AF_INET,socket.SOCK_STREAM) for _ in range(2)]
    try:
        for h in held:h.bind(("127.0.0.1",0))
        ports.extend(h.getsockname()[1] for h in held)
        need(ports[0]!=ports[1] and min(ports)>1023,"DISJOINT_LOOPBACK_PORTS")
    finally:
        for h in held:h.close()
    pw=secrets.token_hex(36);(W/"initpass").write_text(pw+"\n",encoding="ascii")
    (W/"owned.pgpass").write_text("".join(f"127.0.0.1:{p}:*:{SQL_USER}:{pw}\n" for p in ports),encoding="ascii")
    del pw;env["PGPASSFILE"]=str(W/"owned.pgpass")
    result["installedBefore"]=fixed_members();result["sdkLibpqBefore"]=dependency(staged)
    result["clusters"]={};result["moduleBefore"]={}
    for i,role in enumerate(("provider","subscriber")):
        phase="START_"+role.upper()
        result["clusters"][role],result["moduleBefore"][role]=start_cluster(i,role)
    sy={r:v["systemId"] for r,v in result["clusters"].items()}
    need(sy["provider"]!=sy["subscriber"],"DISTINCT_SYSTEM_IDENTITIES");result["systemIds"]=sy
    (W/"initpass").unlink()
    suite_started=True;phase="SETUP_PGLOGICAL_NODES"
    dsn=lambda i:"host=127.0.0.1 port="+str(ports[i])+" dbname="+DB+" user="+SQL_USER+" sslmode=disable connect_timeout=4"
    result["actualVersions"]={}
    for i,role in enumerate(("provider","subscriber")):
        sql(i,"CREATE DATABASE "+DB,db="postgres")
        sql(i,"CREATE EXTENSION pglogical")
        v=sql(i,"SELECT extversion FROM pg_extension WHERE extname='pglogical'")
        need(v==PIN["extensionSqlVersion"],"CURRENT_EXT_VERSION");result["actualVersions"][role]=v
        sql(i,"CREATE TABLE public.fx(id integer PRIMARY KEY, v text NOT NULL)")
    for i,role in enumerate(("provider","subscriber")):
        sql(i,"SELECT pglogical.create_node(node_name:='s14_"+role+"',dsn:='"+dsn(i)+"')")
    sql(0,"INSERT INTO public.fx VALUES(1,'seed'),(2,'remove')")
    sql(0,"SELECT pglogical.replication_set_add_table('default','public.fx'::regclass,true)")
    snapshot="SELECT coalesce(string_agg(id::text||':'||v,',' ORDER BY id),'') FROM public.fx"
    phase="REPL_IDENTITY"
    raw=tool("psql",["-X","-qAt","-w","-F","|","-v","ON_ERROR_STOP=1","-v","VERBOSITY=verbose","-d",dsn(0)+" replication=database","-c","IDENTIFY_SYSTEM"],10).stdout
    parts=raw.strip().split("|")
    need(len(parts)==4 and parts[0]==sy["provider"] and re.fullmatch(r"[1-9][0-9]*",parts[1]) and re.fullmatch(r"[0-9A-F]+/[0-9A-F]+",parts[2]) and parts[3]==DB,"PROVIDER_REPL_IDENTITY")
    result["providerReplicationIdentity"]=True
    phase="SUBSCRIBE"
    sql(1,"SELECT pglogical.create_subscription(subscription_name:='central14_sub',provider_dsn:='"+dsn(0)+"',replication_sets:=ARRAY['default']::text[],synchronize_structure:=false,synchronize_data:=true)",timeout=35)
    phase="SYNC"
    sql(1,"SELECT pglogical.wait_for_subscription_sync_complete('central14_sub')",timeout=75)
    seen={};seen["seed"]=wait(lambda:sql(1,snapshot),lambda x:x=="1:seed,2:remove")
    need(sql(0,snapshot)==seen["seed"],"SOURCE_SEED")
    slot,sender,proof=active_sender();result["slotName"]=slot;result["senderBefore"]={**proof,"loopback":True}
    phase="IUD"
    sql(0,"BEGIN; DELETE FROM public.fx WHERE id=2; UPDATE public.fx SET v='changed' WHERE id=1; INSERT INTO public.fx VALUES(3,'new'); COMMIT")
    seen["changed"]=wait(lambda:sql(1,snapshot),lambda x:x=="1:changed,3:new")
    need(sql(0,snapshot)==seen["changed"],"SOURCE_IUD")
    phase="PAUSE"
    sql(1,"SELECT pglogical.alter_subscription_disable('central14_sub',true)")
    wait(lambda:sql(0,"SELECT active FROM pg_replication_slots WHERE slot_name='"+slot+"'"),lambda x:x=="f")
    result["disabledSlotIdle"]=True
    sql(0,"INSERT INTO public.fx VALUES(4,'while_paused')")
    need(sql(0,snapshot)=="1:changed,3:new,4:while_paused","SOURCE_PAUSE_CHANGE")
    result["pauseChecks"]=[]
    for _ in range(3):
        seen["paused"]=sql(1,snapshot);need(seen["paused"]=="1:changed,3:new","APPLIED_WHILE_PAUSED")
        result["pauseChecks"].append(seen["paused"]);time.sleep(.4)
    phase="RESUME"
    sql(1,"SELECT pglogical.alter_subscription_enable('central14_sub',true)")
    seen["resumed"]=wait(lambda:sql(1,snapshot),lambda x:x=="1:changed,3:new,4:while_paused")
    final=sql(0,snapshot);need(final==seen["resumed"],"FINAL_SOURCE")
    slot2,sender2,proof2=active_sender();need(slot2==slot,"SLOT_IDENTITY_CHANGED")
    result["senderAfter"]={**proof2,"loopback":True};result["subscriberRows"]=seen;result["providerFinal"]=final
    result["moduleAfter"]={role:modules(own_postmaster(i),"lib/pglogical.dll") for i,role in enumerate(("provider","subscriber"))}
    need(result["moduleAfter"]==result["moduleBefore"],"POSTMASTER_MODULES_CHANGED")
    phase="DROP"
    sql(1,"SELECT pglogical.drop_subscription('central14_sub')",timeout=40)
    wait(lambda:sql(0,"SELECT count(*) FROM pg_replication_slots WHERE slot_name='"+slot+"'"),lambda x:x=="0")
    result["slotRemoved"]=True
    for i,role in ((1,"subscriber"),(0,"provider")):
        sql(i,"SELECT pglogical.drop_node('s14_"+role+"')")
        sql(i,"DROP TABLE public.fx; DROP EXTENSION pglogical")
        need(sql(i,"SELECT count(*) FROM pg_extension WHERE extname='pglogical'")=="0" and sql(i,"SELECT to_regclass('public.fx') IS NULL")=="t","SQL_CLEANUP")
    result["sqlObjectsRemoved"]=True;result["installedAfter"]=fixed_members();result["sdkLibpqAfter"]=dependency(staged)
    need(result["sdkLibpqBefore"]==result["sdkLibpqAfter"],"SDK_LIBPQ_CHANGED")
    result.update(initialCopy=True,singleTxIUD=True,resumed=True,cliExercised=False,physicalReconnectionFaultInjected=False)
    suite_exit=0;result["status"]="PASS_PGLOGICAL_OWNED_TWO_CLUSTER_REPLICATION_AND_LOADED_DLL"

try:
    main()
except (Exception,KeyboardInterrupt) as e:
    result["status"]=("SUITE_TIMEOUT" if isinstance(e,subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    msg=str(e);result["reasonCode"]=msg if re.fullmatch(r"[A-Z0-9_]{1,100}",msg) else type(e).__name__
finally:
    result["phase"]=phase
    cred_removed=False
    try:
        for f in (W/"initpass",W/"owned.pgpass"):f.unlink(missing_ok=True)
        cred_removed=not any(f.exists() for f in (W/"initpass",W/"owned.pgpass"))
    except Exception:pass
    for i in sorted(procs,reverse=True):
        try:normal_stops[("provider","subscriber")[i]]=stop_cluster(i)
        except Exception:normal_stops[("provider","subscriber")[i]]=False
    cleanup_ok=all(p.poll() is not None for p in procs.values()) and not any((d/"postmaster.pid").exists() for d in data.values()) and cred_removed
    result.update(suiteStarted=suite_started,actualSuiteRan=suite_started,launchCount=1 if suite_started else 0,suiteExit=suite_exit,
                  cleanStops=normal_stops,credentialFilesRemoved=cred_removed,cleanupSafe=cleanup_ok)
    if result["status"].startswith("PASS") and (not cleanup_ok or normal_stops!={"provider":True,"subscriber":True}):
        result["status"]="SUITE_INCOMPLETE"
    logfiles=[W/(role+"."+suffix) for role in ("provider","subscriber") for suffix in ("stdout","stderr")]
    result["logFileDigests"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in logfiles if p.is_file()}
    (W/"work-facts.json").write_text(json.dumps(result,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
