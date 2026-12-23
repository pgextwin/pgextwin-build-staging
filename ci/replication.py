"""Run only under the prepared Windows LocalService task. No source or SDK fetching."""
from pathlib import Path
import sys,os,subprocess as sp,json,time,secrets,socket,hashlib,re,shutil
# -I intentionally does not put this directory on sys.path.
import runpy
diag=runpy.run_path(str(Path(__file__).with_name('diag.py')))
def need(b,m):
 if not b:raise ValueError(m)
def shape(rows,stage):
 exp={'seed':'1:seed,2:remove','changed':'1:changed,3:new','paused':'1:changed,3:new','resumed':'1:changed,3:new,4:while_paused'}
 return rows==exp[stage]
def main(base):
 need(os.name=='nt','not Windows');base=base.resolve();work=base/'work';pg=base/'pgsql/bin'
 need(work.is_dir() and not (work/'evidence.json').exists(),'not fresh')
 stage='SETUP';offsets={};failure_context=None;replication_identity=False;env=os.environ.copy()
 for k in list(env):
  if k.upper().startswith('PG') or k in ('GH_TOKEN','GITHUB_TOKEN'):env.pop(k,None)
 env.update(PGCONNECT_TIMEOUT='4',PGSSLMODE='disable',PGCLIENTENCODING='UTF8')
 password=secrets.token_hex(36);pwfile=work/'pw.tmp';pwfile.write_text(password,encoding='ascii')
 ps=shutil.which('pwsh',path=env.get('PATH'));need(ps,'pwsh absent')
 held=[socket.socket(socket.AF_INET,socket.SOCK_STREAM)for _ in range(2)]
 try:
  for s in held:s.bind(('127.0.0.1',0))
  ports=[s.getsockname()[1] for s in held];need(ports[0]!=ports[1] and min(ports)>1023,'ports not disjoint')
 finally:
  for s in held:s.close()
 passfile=work/'owned.pgpass';passfile.write_text(''.join('127.0.0.1:%d:*:scope_admin:%s\n'%(p,password) for p in ports),encoding='ascii');env['PGPASSFILE']=str(passfile); del password
 proc={};data={};logs=[];proofs={};closed={};seen={};sy={};name='central14_owned';receipt=None;err=None;pending=None
 snapshot="SELECT coalesce(string_agg(id::text||':'||v,',' ORDER BY id),'') FROM public.fx"
 def mark(phase):
  nonlocal stage,offsets
  stage=phase;offsets={r:((work/(r+'.err')).stat().st_size if (work/(r+'.err')).exists() else 0) for r in ('provider','subscriber')}
 def freeze(raw,rc):
  nonlocal failure_context
  if failure_context is not None:return
  if stage in ('REPL_IDENTITY','SUBSCRIBE','SYNC'):time.sleep(.35) # allow log delivery before own stop
  failure_context={'phase':stage,'clientExit':rc,'client':diag['report_bytes'](raw),
   'provider':diag['section'](work/'provider.err',offsets.get('provider',0)),
   'subscriber':diag['section'](work/'subscriber.err',offsets.get('subscriber',0)),
   'postmasterState':{r:('NOT_STARTED' if i not in proc else ('RUNNING' if proc[i].poll() is None else 'EXITED')) for i,r in enumerate(('provider','subscriber'))}}
 def ex(argv,timeout=18,inp=None,allow=False):
  a=sp.run([str(x)for x in argv],cwd=str(work),env=env,input=inp,stdout=sp.PIPE,stderr=sp.PIPE,timeout=timeout)
  if a.returncode and not allow:
   freeze(a.stderr,a.returncode)
   mt=re.search(rb'(?:ERROR|FATAL):\s+([0-9A-Z]{5}):',a.stderr); msg='exit='+str(a.returncode)+' sqlstate='+(mt[1].decode() if mt else 'none')+' stderrSHA='+hashlib.sha256(a.stderr).hexdigest()
   raise RuntimeError(msg)
  return a
 def sql(i,q,db=name,timeout=18):
  return ex([pg/'psql.exe','-X','-qAt','-w','-v','ON_ERROR_STOP=1','-v','VERBOSITY=verbose','-U','scope_admin','-h','127.0.0.1','-p',str(ports[i]),'-d',db],timeout,("SET statement_timeout = '%ds';\n"%(timeout-2)+q+';\n').encode()).stdout.decode('utf8').strip()
 def wait(f,test,limit=45):
  end=time.monotonic()+limit
  while time.monotonic()<end:
   x=f()
   if test(x):return x
   time.sleep(.42)
  raise ValueError('bounded_poll_timeout')
 def proof(pid,role):
  x=json.loads(ex([ps,'-NoProfile','-NonInteractive','-File',base/'process-proof.ps1','-OwnPid',str(pid),'-Role',role],35).stdout.decode('utf-8-sig'));need(x['pid']==pid and x['limited'] is True and x['sid']=='S-1-5-19' and x['role']==role,'token_or_module');return x
 def dofail(ex0,phase):
  msg=str(ex0) if isinstance(ex0,RuntimeError) and re.fullmatch(r'exit=-?[0-9]+ sqlstate=(none|[0-9A-Z]{5}) stderrSHA=[a-f0-9]{64}',str(ex0)) else type(ex0).__name__
  return 'phase='+phase+' reason='+msg
 try:
  for i,role in enumerate(['provider','subscriber']):
   stage='INIT_'+role;d=work/role;data[i]=d;need(not d.exists(),'data exists')
   ex([pg/'initdb.exe','-D',d,'-U','scope_admin','--pwfile='+str(pwfile),'--auth=scram-sha-256','--encoding=UTF8','--no-locale'],70)
   stage='START_'+role
   o=(work/(role+'.out')).open('xb');ee=(work/(role+'.err')).open('xb');logs.extend([o,ee])
   args=[str(pg/'postgres.exe'),'-D',str(d),'-h','127.0.0.1','-p',str(ports[i]),'-c','wal_level=logical','-c','max_worker_processes=20','-c','max_replication_slots=12','-c','max_wal_senders=12','-c','shared_preload_libraries=pglogical','-c','autovacuum=off','-c','log_destination=stderr','-c','logging_collector=off','-c','log_line_prefix=[%p] %e ','-c','log_error_verbosity=verbose']
   if i==0:args+=['-c','output_plugin_libraries=pglogical_output']
   proc[i]=sp.Popen(args,cwd=work,env=env,stdout=o,stderr=ee)
   def ready():
    need(proc[i].poll() is None,'owned postmaster exited')
    return ex([pg/'pg_isready.exe','-q','-h','127.0.0.1','-p',str(ports[i]),'-t','1'],3,allow=True).returncode
   wait(ready,lambda y:y==0,36)
   need(int((d/'postmaster.pid').read_text().splitlines()[0])==proc[i].pid and os.path.normcase(os.path.abspath(sql(i,'SHOW data_directory','postgres')))==os.path.normcase(str(d)),'data/PID identity')
   need(sql(i,'SHOW server_version_num','postgres')=='180007' and sql(i,'SHOW listen_addresses','postgres')=='127.0.0.1' and sql(i,'SHOW wal_level','postgres')=='logical','configuration')
   if not i:need(sql(i,'SHOW output_plugin_libraries','postgres')=='pglogical_output','output plugin not pinned')
   sy[role]=sql(i,'SELECT system_identifier FROM pg_control_system()','postgres');need(sy[role].isdigit(),'no sysid')
   proofs[role]=proof(proc[i].pid,role)
   sql(i,'CREATE DATABASE '+name,'postgres');sql(i,'CREATE EXTENSION pglogical');need(sql(i,"SELECT extversion FROM pg_extension WHERE extname='pglogical'")=='2.4.8','wrong extver')
   sql(i,'CREATE TABLE public.fx(id integer PRIMARY KEY, v text NOT NULL)')
  need(sy['provider']!=sy['subscriber'],'not separate clusters');pwfile.unlink()
  dsn=lambda i:'host=127.0.0.1 port='+str(ports[i])+' dbname='+name+' user=scope_admin sslmode=disable connect_timeout=4'
  stage='NODES'
  for i,r in enumerate(['provider','subscriber']):sql(i,"SELECT pglogical.create_node(node_name:='s14_"+r+"',dsn:='"+dsn(i)+"')")
  sql(0,"INSERT INTO public.fx VALUES(1,'seed'),(2,'remove')");sql(0,"SELECT pglogical.replication_set_add_table('default','public.fx'::regclass,true)")
  # Same LocalService account, SCRAM, inherited PGPASSFILE, same host/role/database.
  # No mutation: a replication-mode libpq connection runs IDENTIFY_SYSTEM, not subscription DDL.
  mark('REPL_IDENTITY')
  z=ex([pg/'psql.exe','-X','-qAt','-w','-F','|','-v','ON_ERROR_STOP=1','-v','VERBOSITY=verbose','-d',dsn(0)+' replication=database','-c','IDENTIFY_SYSTEM'],10)
  replication_identity=diag['check_identity'](z.stdout.decode('utf8'),sy['provider'],name)
  need(replication_identity,'wrong replication database/system identity')
  mark('SUBSCRIBE');sql(1,"SELECT pglogical.create_subscription(subscription_name:='central14_sub',provider_dsn:='"+dsn(0)+"',replication_sets:=ARRAY['default']::text[],synchronize_structure:=false,synchronize_data:=true)",timeout=35)
  mark('SYNC');sql(1,"SELECT pglogical.wait_for_subscription_sync_complete('central14_sub')",timeout=75);seen['seed']=wait(lambda:sql(1,snapshot),lambda x:shape(x,'seed'));need(sql(0,snapshot)==seen['seed'],'source seed')
  act="SELECT slot_name||'|'||active_pid::text FROM pg_replication_slots WHERE database=current_database() AND slot_type='logical' AND plugin='pglogical_output' AND active AND active_pid IS NOT NULL"
  slot,sender=wait(lambda:sql(0,act),lambda x:bool(re.fullmatch(r'[a-z0-9_]+\|[1-9][0-9]*',x)),40).split('|');sender=int(sender);proofs['sender']=proof(sender,'sender');need(sql(0,act)==slot+'|'+str(sender),'unstable walsender')
  need(sql(0,"SELECT count(*) FROM pg_stat_replication WHERE pid="+str(sender)+" AND client_addr=inet '127.0.0.1'")=='1','not owned loopback replication')
  stage='IUD';sql(0,"BEGIN; DELETE FROM public.fx WHERE id=2; UPDATE public.fx SET v='changed' WHERE id=1; INSERT INTO public.fx VALUES(3,'new'); COMMIT")
  seen['changed']=wait(lambda:sql(1,snapshot),lambda x:shape(x,'changed'))
  stage='PAUSE';sql(1,"SELECT pglogical.alter_subscription_disable('central14_sub',true)")
  wait(lambda:sql(0,"SELECT active FROM pg_replication_slots WHERE slot_name='"+slot+"'"),lambda x:x=='f')
  sql(0,"INSERT INTO public.fx VALUES(4,'while_paused')");need(shape(sql(0,snapshot),'resumed'),'provider change missing')
  for _ in range(3):
   seen['paused']=sql(1,snapshot);need(shape(seen['paused'],'paused'),'applied while paused');time.sleep(.4)
  stage='RESUME';sql(1,"SELECT pglogical.alter_subscription_enable('central14_sub',true)");seen['resumed']=wait(lambda:sql(1,snapshot),lambda x:shape(x,'resumed'));providerFinal=sql(0,snapshot);need(providerFinal==seen['resumed'],'wrong final source')
  stage='DROP';sql(1,"SELECT pglogical.drop_subscription('central14_sub')",timeout=40)
  wait(lambda:sql(0,"SELECT count(*) FROM pg_replication_slots WHERE slot_name='"+slot+"'"),lambda x:x=='0')
  for i,r in [(1,'subscriber'),(0,'provider')]:sql(i,"SELECT pglogical.drop_node('s14_"+r+"')")
  receipt={'providerReplicationIdentity':replication_identity,'mode':'pglogical','version':'2.4.8','minor':'18.7','systemIds':sy,'ports':ports,'moduleProof':proofs,'subscriberRows':seen,'providerFinal':providerFinal,'initialCopy':True,'singleTxIUD':True,'disabledSlotIdle':True,'pauseChecks':3,'resumed':True,'slotRemoved':True,'slotName':slot,'senderPID':sender,'cliExercised':False,'productAcceptance':False}
 except Exception as x:
  err=dofail(x,stage)
  if failure_context is None:freeze(b'',None)
  # Snapshot before stop; keep original even if teardown later fails.
  (work/'diagnostic.json').write_text(json.dumps(failure_context,ensure_ascii=True),encoding='ascii')
 finally:
  for i in sorted(proc,reverse=True):
   q=proc[i];d=data[i]
   try:
    pf=d/'postmaster.pid'
    if q.poll() is None and pf.exists() and int(pf.read_text().splitlines()[0])==q.pid:
     ex([pg/'pg_ctl.exe','-D',d,'stop','-m','fast','-w','-t','23'],28);q.wait(7);closed[i]=not pf.exists() and q.returncode==0
    else:closed[i]=False
   except Exception as x:closed[i]=False;err=err or dofail(x,'STOP')
  for log in logs:log.close()
  passfile.unlink(missing_ok=True);pwfile.unlink(missing_ok=True)
 if err or closed!={0:True,1:True} or receipt is None:
  (work/'failure.txt').write_text(err or 'phase=STOP reason=clean_exit_failed',encoding='utf8');return 2
 receipt['cleanStops']={'provider':True,'subscriber':True}
 (work/'evidence.json').write_text(json.dumps({'normalStop':True,'processExited':True,'tokenOK':True,'pgTokenOK':True,'shellSid':'S-1-5-19','probe':receipt}),encoding='utf8');return 0
if __name__=='__main__':raise SystemExit(main(Path(sys.argv[1])))

