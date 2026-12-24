"""Observe the exact loaded semver DLL in one live, owned psql session."""
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading

def need(x,reason):
    if not x:raise RuntimeError(reason)

def same_path(a,b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))

def save(work,name,obj):
    dst=work/name;t=dst.with_suffix(".tmp")
    t.write_text(json.dumps(obj,ensure_ascii=True),encoding="utf-8")
    os.replace(t,dst)

def run(base,port):
    w=base/"work";pg=base/"pgsql";bin=pg/"bin";dll=pg/"lib"/"semver.dll"
    need(not (w/"module.json").exists(),"MODULE_SCRATCH_NOT_FRESH")
    owner=json.loads((w/"server-ready.json").read_bytes())
    need(owner["ready"] is True and owner["port"]==port and
         same_path(owner["dataDirectory"],w/"db") and same_path(owner["image"],bin/"postgres.exe"),"WRONG_SERVER")
    pw=Path(json.loads((base/"ci"/"host.json").read_bytes())["pwsh"])
    need(pw.is_absolute() and pw.name.lower()=="pwsh.exe","FIXED_OBSERVER_HOST")
    expect_sha=hashlib.sha256(dll.read_bytes()).hexdigest()
    phase="PSQL_LAUNCH";progress={}
    env=dict(os.environ,PGCONNECT_TIMEOUT="4",PGCLIENTENCODING="UTF8")
    try:
        with (w/"module-psql.stderr").open("xb") as err:
            cp=subprocess.Popen([str(bin/"psql.exe"),"-X","-qAt","-w","-v","ON_ERROR_STOP=1",
                 "-h","127.0.0.1","-p",str(port),"-U","postgres","-d","postgres"],
                 cwd=w,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,
                 text=True,encoding="utf-8",shell=False,close_fds=True)
            try:
                lines=queue.Queue()
                def receive():
                    for line in cp.stdout:lines.put(line)
                    lines.put(None)
                threading.Thread(target=receive,daemon=True).start()
                def send(sql):
                    need(cp.poll() is None,"PSQL_EXIT_EARLY")
                    cp.stdin.write(sql+"\n");cp.stdin.flush()
                def fact():
                    s=lines.get(timeout=18)
                    need(s is not None,"SQL_RECEIPT_MISSING")
                    return json.loads(s)
                sql=("SELECT json_build_object('backend',pg_backend_pid(),'database',current_database(),"
                     "'dataDirectory',current_setting('data_directory'),'value','1.2.3'::semver::text);")
                def valid_sql(x):
                    return type(x.get("backend")) is int and x["backend"]>0 and x["backend"]!=owner["pid"] and \
                         x["database"]=="postgres" and same_path(x["dataDirectory"],w/"db") and x["value"]=="1.2.3"
                def observe(pid,label):
                    obs=subprocess.run([str(pw),"-NoLogo","-NoProfile","-NonInteractive","-File",str(base/"ci"/"observe.ps1"),
                        "-Base",str(base),"-OwnedPid",str(pid)],cwd=w,env=env,stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding="utf-8",errors="replace",timeout=25,shell=False)
                    (w/(label+".stdout")).write_text(obs.stdout[-4096:],encoding="utf-8")
                    (w/(label+".stderr")).write_text(obs.stderr[-4096:],encoding="utf-8")
                    need(obs.returncode==0,"OBSERVER_EXIT_"+str(obs.returncode))
                    m=json.loads(obs.stdout)
                    need(m["backendPid"]==pid and m["localServiceNonElevated"] is True and
                         same_path(m["module"],dll) and m["sha256"]==expect_sha,"LOADED_DLL_BINDING")
                    return m
                phase="FIRST_SQL";send(sql);first=fact();need(valid_sql(first),"FIRST_BACKEND_IDENTITY")
                progress["firstSQL"]=first;save(w,"module-progress.json",progress)
                phase="FIRST_MODULE";m=observe(first["backend"],"module-first");progress["firstModule"]=m;save(w,"module-progress.json",progress)
                phase="SECOND_SQL";send(sql);second=fact();need(second==first and valid_sql(second),"BACKEND_CHANGED")
                phase="SECOND_MODULE";m2=observe(second["backend"],"module-second")
                need(m2==m,"MODULE_OR_PROCESS_ID_CHANGED")
                progress.update(secondSQL=second,secondModule=m2);save(w,"module-progress.json",progress)
                phase="PSQL_EXIT";send("\\q");cp.stdin.close();cp.wait(timeout=12);need(cp.returncode==0,"PSQL_SESSION_EXIT")
                save(w,"module.json",{**m,"secondObservationMatches":True,"firstSql":first,"secondSql":second})
            finally:
                if cp.poll() is None:
                    cp.kill();cp.wait(timeout=8) # Exact owned psql child only, never postmaster
    except Exception as exc:
        save(w,"module-error.json",{"phase":phase,"type":type(exc).__name__,"message":str(exc)[:1024]})
        raise

if __name__=="__main__":
    need(os.name=="nt" and len(sys.argv)==3,"WINDOWS_OWNED_HELPER_ONLY")
    base=Path(sys.argv[1]).resolve(strict=True)
    need(same_path(base.parent,Path(os.environ["ProgramData"]).resolve(strict=True)) and
         re.fullmatch(r"pgextwin-semver-[0-9]{6,16}",base.name),"WRONG_OWNED_BASE")
    port=int(sys.argv[2]);need(1<=port<=65535,"BAD_PORT")
    run(base,port)
