"""Rehearsal-only integration hook for the owned roaringbitmap probe.

No entry point, server startup, external connection or generic process discovery.
Insert only into an admitted final-package worker which already owns its isolated
LocalService cluster and verified SDK/install roster. Do not use this hook in an
unverified or arbitrary live PostgreSQL environment.
"""
import hashlib,json,queue,re,subprocess,threading
from pathlib import Path

def capture_roaring_loaded_witness(db, pg_start, create_here, pg_root, work_dir,
                                    postgres_process, psql_args, child_env, attest,
                                    own_postmaster, expected_module):
    def need(ok, code):
        if not ok: raise RuntimeError(code)
    need(type(create_here) is bool,"OWNED_DIAGNOSTIC_MODE")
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
    expected_sha=expected_module["sha256"]
    expected_bytes=expected_module["bytes"]
    need(type(expected_sha) is str and re.fullmatch(r"[0-9a-f]{64}",expected_sha) is not None and
         type(expected_bytes) is int and expected_bytes>0,"EXPECTED_FINAL_PACKAGE_DLL")
    def measure_module_file():
        # The worker has already verified the complete package roster. Bind this
        # particular observation to the same fixed installed module, not merely
        # a reported digest, matching file length or mutable caller object.
        digest=hashlib.sha256();size=0
        with expected_path.open("rb") as f:
            for chunk in iter(lambda:f.read(1024*1024),b""):
                size+=len(chunk)
                need(size<=expected_bytes,"EXPECTED_FINAL_PACKAGE_DLL")
                digest.update(chunk)
        sha=digest.hexdigest()
        need(size==expected_bytes and sha==expected_sha,"EXPECTED_FINAL_PACKAGE_DLL")
        return {"moduleSha256":sha,"moduleBytes":size}
    measure_module_file()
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
    def unique_object(pairs):
        obj={}
        for k,v in pairs:
            need(k not in obj,"FIXED_NATIVE_WITNESS_JSON")
            obj[k]=v
        return obj
    def nonfinite(_):
        raise RuntimeError("FIXED_NATIVE_WITNESS_JSON")
    def api_probe():
        send(sql);x=json.loads(one(),object_pairs_hook=unique_object,parse_constant=nonfinite)
        need(type(x) is dict and set(x)=={"pid","postmasterStart","database","loopback","installed",
             "rb32Type","rb64Type","rb32Card","rb64Card"},"FIXED_NATIVE_WITNESS_JSON")
        need(type(x["pid"]) is int and x["pid"]>0 and x["pid"]!=post_pid
             and x["postmasterStart"]==pg_start and x["database"]==db and x["loopback"]=="127.0.0.1"
             and x["installed"]=="1.3" and x["rb32Type"] is True and x["rb64Type"] is True
             and type(x["rb32Card"]) is int and x["rb32Card"]==3
             and type(x["rb64Card"]) is int and x["rb64Card"]==3,"FIXED_NATIVE_WITNESS_API")
        return x
    def module(pid):
        ob=attest(pid)
        need(ob["sid"]=="S-1-5-19" and ob["localServiceNonElevated"] is True
            and type(ob["pid"]) is int and ob["pid"]==pid
            and type(ob.get("processCreatedUtcTicks")) is int and ob["processCreatedUtcTicks"]>0
            and ob["moduleSha256"]==expected_sha
            and type(ob["modulePath"]) is str and ob["modulePath"]
            and Path(ob["modulePath"]).resolve(strict=True)==expected_path,"ACTUAL_OWNED_LOADED_DLL")
        measured=measure_module_file()
        need(measured["moduleSha256"]==ob["moduleSha256"],"ACTUAL_OWNED_LOADED_DLL")
        # Publish only observed role/size/hash and process identity, not an absolute path.
        return {"sid":ob["sid"],"localServiceNonElevated":True,"pid":pid,
                "processCreatedUtcTicks":ob["processCreatedUtcTicks"],"moduleRelativePath":"lib/roaringbitmap.dll",
                **measured}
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
