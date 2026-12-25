#!/usr/bin/env python3
"""Actual PGPORT LocalService worker using the accepted Python task bootstrap.

One existing PG16 SDK, exact declared port, existing SID/non-elevated and
owned listener gates. No fetch, external network, formal operation or upload.
Only bounded metadata is returned; private tool logs remain owned scratch.
"""
import argparse, json, os, pathlib, re, subprocess, sys

class Hold(ValueError):pass
def need(ok,code):
    if not ok:raise Hold(code)
def failure_code(e):
    s=str(e)
    return s if re.fullmatch("[A-Z0-9_]{1,100}",s) is not None else type(e).__name__
def write_json(path,obj):
    tmp=path.with_name(path.name+".tmp")
    with tmp.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,sort_keys=True);f.write("\n")
    os.replace(tmp,path)

class Native:
    """The already tested diagnostic's restricted environment and bounded tools."""
    def __init__(self,base,work):
        self.base=base;self.work=work;self.bin=base/"pgsql/bin"
        self.env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
        system=pathlib.Path(self.env.get("SYSTEMROOT",r"C:\Windows"))/"System32"
        self.env.update(TEMP=str(work),TMP=str(work),PATH=str(self.bin)+os.pathsep+str(system),
                        PGCLIENTENCODING="UTF8",PGCONNECT_TIMEOUT="4",PGTZ="UTC",PGSSLMODE="disable")
        os.environ["TEMP"]=str(work);os.environ["TMP"]=str(work)
        self.pwsh=pathlib.Path((base/"pwsh.txt").read_text(encoding="utf-8").strip())
        need(self.pwsh.is_absolute() and self.pwsh.is_file(),"HOST_PWSH_REQUIRED")
    def call(self,exe,args,timeout,log=None):
        argv=[str(exe),*map(str,args)]
        if log is None:
            r=subprocess.run(argv,cwd=self.work,env=self.env,stdin=subprocess.DEVNULL,
                  capture_output=True,timeout=timeout)
            need(r.returncode==0,"TOOL_EXIT_"+re.sub("[^A-Z0-9_]","_",pathlib.Path(exe).stem.upper()))
            return r.stdout.decode("utf-8",errors="strict").strip()
        # A child postmaster must not inherit a capture pipe. The log is never
        # uploaded; timeouts target only this explicitly launched utility.
        with (self.work/log).open("xb") as out:
            r=subprocess.run(argv,cwd=self.work,env=self.env,stdin=subprocess.DEVNULL,
                  stdout=out,stderr=subprocess.STDOUT,timeout=timeout)
        need(r.returncode==0,"TOOL_EXIT_"+re.sub("[^A-Z0-9_]","_",pathlib.Path(exe).stem.upper()))
    def pg(self,name,args,timeout,log=None):
        return self.call(self.bin/(name+".exe"),args,timeout,log)
    def attest(self,pid=0):
        # Exact already-used #555 token.cs/attest.ps1, not a new privilege route.
        data=json.loads(self.call(self.pwsh,["-NoProfile","-NonInteractive","-File",self.base/"attest.ps1","-OwnedPid",pid],25))
        need(data["sid"]=="S-1-5-19" and data["localServiceNonElevated"] is True and
             (pid==0 or (type(data.get("pid")) is int and data["pid"]==pid)),"LOCAL_SERVICE_TOKEN")
        return data
    def listener(self,pid,port,token):
        o=json.loads(self.call(self.pwsh,["-NoProfile","-NonInteractive","-File",self.base/"pgport-listener-attest.ps1",
                     "-OwnedPid",pid,"-Port",port],20))
        need(type(o["pid"]) is int and o["pid"]==pid and type(o["port"]) is int and o["port"]==port and
             o["address"]=="127.0.0.1" and o["processCreatedUtcTicks"]==token["processCreatedUtcTicks"],
             "OWNED_LOOPBACK_PROCESS")
        return o
def pidfile_pid(db,port):
    p=db/"postmaster.pid"
    lines=p.read_text(encoding="utf-8").splitlines()
    need(len(lines)>3 and re.fullmatch("[1-9][0-9]*",lines[0]) is not None and
         pathlib.Path(lines[1]).resolve()==db.resolve() and int(lines[3])==port,
         "OWNED_POSTMASTER_PID_FILE")
    return int(lines[0])

def probe(base,port,native_factory=Native):
    work=base/"work";db=work/"db";phase="WORKER_ENTRY";started=False;native=None
    r={"status":"HOLD_PG_PROBE","phase":phase,"failure":None,"stopFailure":None,"localService":False,
       "nonElevated":False,"actualPgStarted":False,"actualPgStopped":False,
       "ownedLoopbackObserved":False,"port":port,"formalBindingCount":0}
    def mark(p):
        nonlocal phase
        phase=p
        # Actual worker entry/progress, never a PG or cleanup pass.
        write_json(work/"worker-progress.json",{"phase":phase,"port":port,"entered":True})
    try:
        mark("WORKER_ENTRY")
        write_json(work/"worker-entered.json",{"entered":True,"port":port,"actualPgStarted":False})
        need(type(port) is int and 1024<=port<49152 and not db.exists(),"OWNED_LOCAL_ONLY_REQUIRED")
        native=native_factory(base,work)
        mark("LOCAL_SERVICE_TOKEN")
        t=native.attest()
        need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True,"OWNED_LOCAL_ONLY_REQUIRED")
        r["localService"]=True;r["nonElevated"]=True
        mark("INITDB")
        native.pg("initdb",["-D",db,"-U","postgres","--auth-host=trust","--auth-local=trust",
                            "--no-locale","--encoding=UTF8"],90,"initdb.log")
        mark("PG_CONFIGURATION")
        with (db/"postgresql.conf").open("a",encoding="ascii",newline="\n") as conf:
            conf.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nunix_socket_directories = ''\nshared_buffers = '32MB'\n")
        mark("PG_CTL_START")
        native.pg("pg_ctl",["-D",db,"-l",work/"postgres.log","-w","-t",30,"start"],45,"start.log")
        started=True;r["actualPgStarted"]=True
        mark("OWNED_POSTMASTER")
        own=pidfile_pid(db,port);tok=native.attest(own)
        mark("OWNED_LOOPBACK_LISTENER")
        native.listener(own,port,tok);r["ownedLoopbackObserved"]=True
        mark("LOCAL_QUERY")
        got=native.pg("psql",["-X","-At","--no-password","-h","127.0.0.1","-p",port,
             "-U","postgres","-d","postgres","-v","ON_ERROR_STOP=1",
             "-c","select current_setting('port') || '|' || inet_server_addr()::text"],20)
        need(got in (f"{port}|127.0.0.1",f"{port}|127.0.0.1/32"),"PG_LOOPBACK_QUERY")
        r["status"]="PG_OWNED_LOOPBACK_OBSERVED"
    except Exception as e:
        r["failure"]={"phase":phase,"reason":failure_code(e),"type":type(e).__name__}
    finally:
        # A failing stop must never suppress the worker receipt. Never claim
        # observed normal stop unless pg_ctl actually succeeds and PID file is gone.
        try:
            if started or (db/"postmaster.pid").exists():
                mark("PG_CTL_STOP")
                need(native is not None,"STOP_TOOL_NOT_AVAILABLE")
                # Do not act on a different PID or another cluster.
                own=pidfile_pid(db,port);native.attest(own)
                native.pg("pg_ctl",["-D",db,"-w","-t",30,"-m","fast","stop"],45,"stop.log")
                r["actualPgStopped"]=not (db/"postmaster.pid").exists()
                need(r["actualPgStopped"],"PG_PIDFILE_REMAINS")
        except Exception as e:
            r["stopFailure"]={"phase":phase,"reason":failure_code(e),"type":type(e).__name__}
            r["actualPgStopped"]=False
        finally:
            if (r["failure"] is not None or r["stopFailure"] is not None or
                    not all(r[k] for k in ("actualPgStarted","actualPgStopped","ownedLoopbackObserved"))):
                r["status"]="HOLD_PG_PROBE"
            r["phase"]=phase
            # Final atomic receipt may still fail for actual ACL/host fault;
            # the parent independently retains task and entry/progress evidence.
            write_json(work/"worker-receipt.json",r)
    return r

def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,required=True);a=p.parse_args()
    base=pathlib.Path(__file__).resolve().parent
    if os.name!="nt" or not re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+",base.as_posix()):
        return 2
    r=probe(base,a.port)
    return 0 if r["status"]=="PG_OWNED_LOOPBACK_OBSERVED" else 2
if __name__=="__main__":sys.exit(main())
