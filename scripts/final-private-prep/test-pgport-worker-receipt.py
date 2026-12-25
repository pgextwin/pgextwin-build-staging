#!/usr/bin/env python3
"""Only synthetic PGPORT worker state tests; no Windows, tools, GET, bind or PG."""
import argparse,copy,importlib.util,io,json,pathlib,types

class Mem:
    def __init__(self,p,fs):self.p=pathlib.Path(p);self.fs=fs
    def __truediv__(self,n):return Mem(self.p/n,self.fs)
    def exists(self):return str(self.p) in self.fs
    def resolve(self):return self.p
    def read_text(self,**kwargs):return self.fs[str(self.p)]
    def open(self,mode,**kwargs):
        path=str(self.p);fs=self.fs
        class F(io.StringIO):
            def __enter__(self):return self
            def __exit__(self,*exc):fs[path]=self.getvalue();self.close()
        x=F(fs.get(path,""))
        if "a" in mode:x.seek(0,2)
        return x

def run(worker):
    if isinstance(worker,types.ModuleType):m=worker
    else:
        spec=importlib.util.spec_from_file_location("worker_test",worker);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    def fixture(which):
        files={};receipts={};calls=[];base=Mem("/fixture/pgextwin-pgport-123",files);work=base/"work";db=work/"db"
        def receipt(path,obj):receipts[path.p.name]=copy.deepcopy(obj)
        original=m.write_json;m.write_json=receipt
        pidfile=str((db/"postmaster.pid").p)
        class Native:
            def __init__(self,base,work):
                if which=="launch_error":raise RuntimeError("SYNTHETIC_LAUNCH_ERROR")
            def attest(self,pid=0):
                if which=="token_error":return {"sid":"not-localservice","localServiceNonElevated":False}
                return {"sid":"S-1-5-19","localServiceNonElevated":True,"pid":pid,"processCreatedUtcTicks":123}
            def listener(self,pid,port,token):
                if which=="listener_error":raise RuntimeError("SYNTHETIC_LISTENER_ERROR")
            def pg(self,name,args,timeout,log=None):
                calls.append((name,tuple(str(x) for x in args),timeout))
                if name=="initdb":
                    if which=="init_error":raise RuntimeError("SYNTHETIC_INIT_ERROR")
                    files[str(db.p)]="directory";files[str((db/"postgresql.conf").p)]="base\n"
                elif name=="pg_ctl" and "start" in args:
                    files[pidfile]="1234\n"+("/fixture/other" if which=="wrong_pidfile" else str(db.p))+"\nt\n15432\n"
                    if which=="start_error_after_pid":raise RuntimeError("SYNTHETIC_START_ERROR")
                elif name=="pg_ctl" and "stop" in args:
                    if which=="stop_error":raise RuntimeError("SYNTHETIC_STOP_ERROR")
                    files.pop(pidfile,None)
                elif name=="psql":
                    if which=="query_error":raise RuntimeError("SYNTHETIC_QUERY_ERROR")
                    return "15432|127.0.0.1"
        try:r=m.probe(base,15432,Native)
        finally:m.write_json=original
        assert receipts["worker-receipt.json"]==r and receipts["worker-entered.json"]["entered"] is True
        return r,calls
    cases={}
    def check(name,cond):
        assert cond,name;cases[name]="PASS"
    def stopped(c):return any(n=="pg_ctl" and "stop" in a for n,a,_ in c)
    r,c=fixture("ok");check("synthetic_complete_scope",r["status"]=="PG_OWNED_LOOPBACK_OBSERVED" and r["actualPgStarted"] and r["actualPgStopped"] and r["ownedLoopbackObserved"] and stopped(c))
    r,c=fixture("launch_error");check("launch_failure_final_receipt",r["status"]=="HOLD_PG_PROBE" and r["failure"]["phase"]=="WORKER_ENTRY" and not r["actualPgStarted"] and not stopped(c))
    r,c=fixture("token_error");check("wrong_token_no_pg",r["status"]=="HOLD_PG_PROBE" and r["failure"]["phase"]=="LOCAL_SERVICE_TOKEN" and not c)
    r,c=fixture("init_error");check("init_failure_terminal_hold",r["failure"]["phase"]=="INITDB" and r["status"]=="HOLD_PG_PROBE" and not stopped(c))
    r,c=fixture("start_error_after_pid");check("start_error_owned_pid_still_stopped",r["failure"]["phase"]=="PG_CTL_START" and not r["actualPgStarted"] and r["actualPgStopped"] and stopped(c) and r["status"]=="HOLD_PG_PROBE")
    r,c=fixture("listener_error");check("listener_failure_normal_stop",r["failure"]["phase"]=="OWNED_LOOPBACK_LISTENER" and r["actualPgStopped"] and stopped(c) and not r["ownedLoopbackObserved"] and r["status"]=="HOLD_PG_PROBE")
    r,c=fixture("query_error");check("query_failure_normal_stop",r["failure"]["phase"]=="LOCAL_QUERY" and r["actualPgStopped"] and stopped(c) and r["status"]=="HOLD_PG_PROBE")
    r,c=fixture("stop_error");check("stop_exception_does_not_erase_receipt",r["stopFailure"]["phase"]=="PG_CTL_STOP" and not r["actualPgStopped"] and stopped(c) and r["status"]=="HOLD_PG_PROBE")
    r,c=fixture("wrong_pidfile");check("different_pidfile_never_stopped",r["failure"]["phase"]=="OWNED_POSTMASTER" and r["stopFailure"]["phase"]=="PG_CTL_STOP" and not stopped(c) and r["status"]=="HOLD_PG_PROBE")
    return {"passed":len(cases),"cases":cases,"fixtureOnly":True,"actualWindowsRuns":0,"actualPgStarted":0,"formalBindingCount":0}
def main():
    q=argparse.ArgumentParser();q.add_argument("--worker",type=pathlib.Path,required=True);a=q.parse_args()
    print(json.dumps(run(a.worker),sort_keys=True,indent=2))
if __name__=="__main__":main()
