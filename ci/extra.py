"""PG18.7 private, one fresh, isolated pg_profile database. Not a collection tool for general servers."""
import argparse,hashlib,json,os,re,secrets,subprocess,time
from pathlib import Path
def need(b,m):
 if not b:raise ValueError(m)
class Interactive:
 """Owns a single psql client to our one disposable database; commands are source constants."""
 def __init__(self,cmd,env):
  import threading,queue
  self.out=queue.Queue();self.marker=None;self.proc=subprocess.Popen(cmd,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8',bufsize=1)
  def watch():
   for line in self.proc.stdout:self.out.put(line.rstrip('\r\n'))
   self.out.put(None)
  threading.Thread(target=watch,daemon=True).start()
 def submit(self,q):
  need(self.marker is None,'busy client');self.marker='scope14_end_'+secrets.token_hex(8);self.proc.stdin.write(q+';\n\\echo '+self.marker+'\n');self.proc.stdin.flush()
 def receive(self):
  lines=[];end=time.monotonic()+17
  while True:
   s=self.out.get(timeout=max(.01,end-time.monotonic()));need(s is not None and time.monotonic()<end,'debugger session ended before marker')
   if s==self.marker:break
   lines.append(s)
  self.marker=None;return '\n'.join(lines).strip()
 def ask(self,q):self.submit(q);return self.receive()
 def finish(self):
  if self.proc.poll() is None:
   try:self.proc.stdin.write('\\q\n');self.proc.stdin.flush();self.proc.wait(timeout=2)
   except (BrokenPipeError,subprocess.TimeoutExpired):self.proc.terminate();self.proc.wait(timeout=6)
def debug(a):
 need(a.mode=='pldebugger' and a.db=='scope14_pldebugger' and a.role=='scope_admin' and 1024<=a.port<=65535 and not Path(a.receipt).exists(),'isolated debugger only')
 env={k:v for k,v in os.environ.items() if not k.startswith('PG') and k!='SCOPE_EPHEMERAL_PASSWORD'};env.update(PGPASSWORD=os.environ['SCOPE_EPHEMERAL_PASSWORD'],PGCONNECT_TIMEOUT='3',PGCLIENTENCODING='UTF8',PGOPTIONS='-c statement_timeout=18000')
 cmd=[a.psql,'-X','-qAtw','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p',str(a.port),'-d',a.db,'-U',a.role]
 dbg=Interactive(cmd,env);worker=None
 try:
  worker=Interactive(cmd,env);ident=dbg.ask("SELECT current_database()||'|'||current_setting('server_version_num')||'|'||host(inet_server_addr())||'|'||(SELECT extversion FROM pg_extension WHERE extname='pldbgapi')");need(ident=='scope14_pldebugger|180007|127.0.0.1|1.2','wrong debugger backend')
  workerPid=int(worker.ask('SELECT pg_backend_pid()'));dbgPid=int(dbg.ask('SELECT pg_backend_pid()'));need(workerPid>0 and dbgPid>0 and workerPid!=dbgPid,'same client')
  dbg.ask("""CREATE FUNCTION public.scope14_debug_function() RETURNS integer LANGUAGE plpgsql AS $f$
DECLARE v_marker integer := 11;
BEGIN
  v_marker := v_marker + 7;
  v_marker := v_marker + 3;
  RETURN v_marker;
END;
$f$""")
  oid=int(dbg.ask("SELECT 'public.scope14_debug_function()'::regprocedure::oid"));sid=int(dbg.ask('SELECT pldbg_create_listener()'));need(oid>0 and sid>=0,'invalid target')
  need(dbg.ask(f'SELECT pldbg_set_global_breakpoint({sid},{oid}::oid,NULL,{workerPid})')=='t','breakpoint not set')
  dbg.submit(f'SELECT pldbg_wait_for_target({sid})');time.sleep(.25);worker.submit('SELECT public.scope14_debug_function()')
  need(int(dbg.receive())==workerPid,'wrong attached PID')
  start=dbg.ask(f'SELECT func::text||\'|\'||linenumber::text FROM pldbg_wait_for_breakpoint({sid})');f,line=start.split('|');need(int(f)==oid and int(line)>0,'unexpected function/line')
  seen=[];lines=[int(line)]
  for k in range(4):
   v=dbg.ask(f"SELECT value FROM pldbg_get_variables({sid}) WHERE name='v_marker'");seen.append(v)
   if '11' in seen and '18' in seen[seen.index('11')+1:]:break
   step=dbg.ask(f"SELECT func::text||'|'||linenumber::text FROM pldbg_step_over({sid})");f,n=step.split('|');need(int(f)==oid and int(n)>0,'stepped outside fixture');lines.append(int(n))
  need('11' in seen and '18' in seen[seen.index('11')+1:] and len(set(lines))>=2,'source and local variable not proven')
  # The resume client can get an expected end-of-target indication; do not use that alone as acceptance.
  dbg.submit(f'SELECT pldbg_continue({sid})');need(worker.receive()=='21','target failed to return 21')
  need(worker.ask('SELECT 8161')=='8161','target session unusable')
  result=dict(mode=a.mode,productAcceptance=False,targetPID=workerPid,debuggerPID=dbgPid,functionOID=oid,observedLines=lines,values=seen,result=21,targetSessionResumed=True)
 finally:
  if worker:worker.finish()
  dbg.finish()
 need(worker.proc.poll()==0 and dbg.proc.poll() is not None,'debug clients did not exit')
 Path(a.receipt).write_text(json.dumps(result)+'\n',encoding='utf-8')

def main(a):
 if a.mode=="pldebugger":return debug(a)
 need(a.mode=='pg_profile' and a.db=='scope14_pg_profile' and a.role=='scope_admin' and 1024<=a.port<=65535 and not Path(a.receipt).exists(),'disposable DB only')
 pp=Path(a.psql);need(pp.is_absolute() and pp.name.lower()=='psql.exe','client path')
 env={k:v for k,v in os.environ.items() if not k.startswith('PG') and k!='SCOPE_EPHEMERAL_PASSWORD'};pw=os.environ['SCOPE_EPHEMERAL_PASSWORD'];need(re.fullmatch('[a-f0-9]{64}',pw),'ephemeral entry')
 env.update(PGPASSWORD=pw,PGCONNECT_TIMEOUT='3',PGCLIENTENCODING='UTF8',PGOPTIONS='-c statement_timeout=35000')
 stages=[]
 def sql(phase,q):
  r=subprocess.run([str(pp),'-X','-qAtw','-v','ON_ERROR_STOP=1','-v','VERBOSITY=verbose','-h','127.0.0.1','-p',str(a.port),'-d',a.db,'-U',a.role],input=q+';\n',capture_output=True,encoding='utf-8',timeout=40,env=env)
  if r.returncode:
   m=re.search(r'^ERROR:\s+([A-Z0-9]{5}):',r.stderr,re.M);state=m.group(1) if m else 'UNKNOWN'
   # Do not echo SQL, connection strings, html, or arbitrary database messages.
   raise RuntimeError('SQL_STAGE='+phase+' SQLSTATE='+state+' STDERR_SHA='+hashlib.sha256(r.stderr.encode()).hexdigest())
  if not stages or stages[-1]!=phase:stages.append(phase)
  return r.stdout.strip()
 need(sql('IDENTITY',"SELECT current_setting('server_version_num')||'|'||current_database()||'|'||current_user||'|'||host(inet_server_addr())")=='180007|scope14_pg_profile|scope_admin|127.0.0.1','wrong server or version')
 need(sql('EXTVER',"SELECT extversion FROM pg_extension WHERE extname='pg_profile'")=='4.16','wrong SQL package')
 tag='scope14_measured_'+secrets.token_hex(4)
 # dblink authenticates only to this one loopback database; never save a connection string in the returned evidence.
 conn=f'host=127.0.0.1 port={a.port} dbname={a.db} user={a.role} connect_timeout=3'
 sql('REGISTER',f"SELECT create_server('scope14_owned','{conn}')")
 sql('TABLE','CREATE TABLE '+tag+' (i integer)')
 def sample(phase):
  sql(phase+'_TAKE',"SELECT take_sample('scope14_owned'::name)")
  s=sql(phase+'_MAX',"SELECT max(sample) FROM show_samples('scope14_owned'::name)")
  need(re.fullmatch(r'[1-9][0-9]*',s),'missing stored sample');return int(s)
 first=sample('FIRST')
 for j in range(4):sql('WORKLOAD','INSERT INTO '+tag+' SELECT i FROM generate_series(1,8000) g(i)')
 need(sql('COUNT','SELECT count(*) FROM '+tag)=='32000','fixture size')
 time.sleep(2);second=sample('SECOND');need(second==first+1,'two different samples required')
 html=sql('REPORT',f"SELECT get_report('scope14_owned',{first},{second})")
 need('<html' in html.lower() and tag in html and len(html)>1000,'report missing HTML or workload marker')
 need(pw not in html,'ephemeral credentials found in report')
 val=dict(mode=a.mode,version='4.16',db=a.db,port=a.port,firstSample=first,secondSample=second,workloadRows=32000,workloadMarker=tag,htmlSHA=hashlib.sha256(html.encode()).hexdigest(),htmlBytes=len(html.encode()),markerInHTML=True,sampleColumn='sample',completedSQLStages=stages,productAcceptance=False)
 Path(a.receipt).write_text(json.dumps(val)+'\n',encoding='utf-8')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode');p.add_argument('--psql',required=True);p.add_argument('--db',required=True);p.add_argument('--role',required=True);p.add_argument('--port',type=int,required=True);p.add_argument('--receipt',required=True);main(p.parse_args())
