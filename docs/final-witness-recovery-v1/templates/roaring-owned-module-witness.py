"""Rehearsal-only integration hook for the owned roaringbitmap probe.

No entry point, server startup, external connection or generic process discovery.
Insert only into an admitted final-package worker which already owns its isolated
LocalService cluster and verified SDK/install roster. Do not use this hook in an
unverified or arbitrary live PostgreSQL environment.
"""
import json,queue,re,subprocess,threading
from pathlib import Path

def capture_roaring_loaded_witness(db, pg_start, create_here, pg_root, work_dir,
                                    postgres_process, psql_args, child_env, attest,
                                    own_postmaster, expected_module):
    def need(ok, code):
        if not ok: raise RuntimeError(code)
    # The registered caller provides its own established local cluster handles,
    # not an arbitrary PID or external user database.
    prefix="pgextwin_witness_" if create_here else "pgextwin_regress_"
    need(re.fullmatch(prefix+r"[0-9a-f]{16}",db) is not None,"OWNED_DIAGNOSTIC_DB")
    own_postmaster()
    post_pid=postgres_process.pid
    need(type(post_pid) is int and post_pid>0 and postgres_process.poll() is None,"OWNED_POSTMASTER")
    pg_root=Path(pg_root).resolve(strict=True)
    work_dir=Path(work_dir).resolve(strict=True)
    args=list(psql_args(db))
    need(args.count("-h")==1 and args[args.index("-h")+1]=="127.0.0.1","WITNESS_LOOPBACK")
    need(("-X" in args and "-w" in args and "ON_ERROR_STOP=1" in args and args.count("-d")==1
        and args[args.index("-d")+1]==db),"OWNED_PSQL_SESSION_ARGS")
    expected_path=(pg_root/"lib/roaringbitmap.dll").resolve(strict=True)
    need(re.fullmatch(r"[0-9a-f]{64}",expected_module["sha256"]) is not None and
         type(expected_module["bytes"]) is int and expected_module["bytes"]>0 and
         expected_path.stat().st_size==expected_module["bytes"],"EXPECTED_FINAL_PACKAGE_DLL")
    cp=subprocess.Popen([str(pg_root/"bin/psql.exe"),*args],cwd=work_dir,env=child_env,
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                        text=True,encoding="utf-8")
    q=queue.Queue(maxsize=16)
    def receive():
        try:
            for line in cp.stdout:
                q.put(line.rstrip("\r\n"),timeout=2)
            q.put(None,timeout=2)
        except (queue.Full,OSError,ValueError):
            # No raw output to the receipt; caller times out/fails closed.
            return
    timer=threading.Thread(target=receive,daemon=True)
    timer.start()
    def send(s):
        need(cp.poll() is None,"WITNESS_SESSION_ENDED")
        cp.stdin.write(s.rstrip()+"\n");cp.stdin.flush()
    def one(timeout=30):
        try: line=q.get(timeout=timeout)
        except queue.Empty: raise RuntimeError("WITNESS_SESSION_TIMEOUT") from None
        need(line is not None and len(line)<=4096,"WITNESS_BOUNDED_RESULT")
        return line
    sql=("SELECT json_build_object('pid',pg_backend_pid(),"
         "'postmasterStart',extract(epoch FROM pg_postmaster_start_time())::text,"
         "'database',current_database(),'loopback',pg_catalog.host(pg_catalog.inet_server_addr()),"
         "'installed',e.extversion,'rb32Type',to_regtype('roaringbitmap') IS NOT NULL,"
         "'rb64Type',to_regtype('roaringbitmap64') IS NOT NULL,"
         "'rb32Card',rb_cardinality(rb_build(ARRAY[1,2,3])),"
         "'rb64Card',rb64_cardinality(rb64_build(ARRAY[1::bigint,2::bigint,3::bigint])))"
         " FROM pg_extension e WHERE e.extname='roaringbitmap';")
    def api_probe():
        send(sql);x=json.loads(one())
        need(type(x["pid"]) is int and x["pid"]>0 and x["pid"]!=post_pid
             and x["postmasterStart"]==pg_start and x["database"]==db and x["loopback"]=="127.0.0.1"
             and x["installed"]=="1.3" and x["rb32Type"] is True and x["rb64Type"] is True
             and x["rb32Card"]==3 and x["rb64Card"]==3,"FIXED_NATIVE_WITNESS_API")
        return x
    def module(pid):
        ob=attest(pid)
        need(ob["sid"]=="S-1-5-19" and ob["localServiceNonElevated"] is True and ob["pid"]==pid
            and type(ob.get("processCreatedUtcTicks")) is int and ob["processCreatedUtcTicks"]>0
            and ob["moduleSha256"]==expected_module["sha256"]
            and ob["modulePath"] and Path(ob["modulePath"]).resolve(strict=True)==expected_path
            and expected_path.stat().st_size==expected_module["bytes"],"ACTUAL_OWNED_LOADED_DLL")
        # Publish only role/size/hash and process identity, not an absolute path.
        return {"sid":ob["sid"],"localServiceNonElevated":True,"pid":pid,
                "processCreatedUtcTicks":ob["processCreatedUtcTicks"],"moduleRelativePath":"lib/roaringbitmap.dll",
                "moduleSha256":ob["moduleSha256"],"moduleBytes":expected_module["bytes"]}
    try:
        if create_here:
            send("SELECT count(*) FROM pg_extension WHERE extname='roaringbitmap';")
            need(one()=="0","WITNESS_DB_NOT_EMPTY")
            send("CREATE EXTENSION roaringbitmap VERSION '1.3';")
        api=api_probe();before=module(api["pid"])
        again=api_probe();after=module(again["pid"])
        need(again==api and before==after,"SAME_BACKEND_AND_NATIVE_WITNESS")
        own_postmaster()
        if create_here:
            send("DROP EXTENSION roaringbitmap;")
            send("SELECT count(*) FROM pg_extension WHERE extname='roaringbitmap';")
            need(one()=="0","WITNESS_EXTENSION_CLEANUP")
        send("\\q");cp.wait(timeout=10)
        need(cp.returncode==0,"WITNESS_SESSION_EXIT")
        return {"status":"PASS_BOUNDED_OWNED_LOADED_MODULE_WITNESS_ONLY",
                "postmasterPid":post_pid,"postmasterStartEpoch":pg_start,
                "backendModuleBefore":before,"backendModuleAfter":after,
                "sameBackend":True,"rb32Card":api["rb32Card"],"rb64Card":api["rb64Card"],
                "extensionRemovedIfCreated":create_here,"normalSessionExit":True,
                "upstreamFullSuiteRanByHook":False,"formalBindingCount":0}
    finally:
        if cp.poll() is None:
            try: cp.stdin.close()
            except OSError: pass
            try:cp.wait(timeout=8)
            except subprocess.TimeoutExpired:cp.kill();cp.wait(timeout=8)
        if cp.stdout:cp.stdout.close()
        timer.join(timeout=5)
        # The enclosing launcher still owns DB drop, full package after-check,
        # normal postmaster stop, firewall/task/workspace cleanup, true approval.
