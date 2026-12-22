"""Manual, local-only probes against an already-approved disposable Windows PG18.7.
Does not install packages, edit PG configuration or dispatch CI. Evidence of
actual installed/loaded package identity is the caller's separate obligation.
"""
import argparse,os,re,secrets,subprocess,time,json,hashlib,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['orafce','pg_show_plans']);ap.add_argument('--psql',required=True);ap.add_argument('--port',type=int,required=True);ap.add_argument('--db',required=True);ap.add_argument('--role',required=True);ap.add_argument('--receipt',required=True)
def md(d):return hashlib.sha256(d).hexdigest()
def verify_input(a):
 if not re.fullmatch('scope14_[a-z0-9_]{1,42}',a.db) or not re.fullmatch('[a-zA-Z_][a-zA-Z0-9_]{0,61}',a.role) or not (1024<=a.port<=65535): raise ValueError('dedicated DB / role / loopback port')
 pp=Path(a.psql);rr=Path(a.receipt)
 if not pp.is_absolute() or not pp.is_file() or pp.name.lower()!='psql.exe' or rr.exists(): raise ValueError('absolute psql.exe, fresh output file')
 return pp,rr
def main(a):
 pp,rr=verify_input(a); tag='scope14_'+secrets.token_hex(12); env={k:v for k,v in os.environ.items() if not k.startswith('PG')};env.update({'PGAPPNAME':tag+'_observer','PGCONNECT_TIMEOUT':'5','PGCLIENTENCODING':'UTF8','PGOPTIONS':'-c statement_timeout=18000 -c default_transaction_read_only=on -c timezone=UTC'})
 env['PGPASSWORD']=os.environ['SCOPE_EPHEMERAL_PASSWORD']; cmd=[str(pp),'-X','-w','-v','ON_ERROR_STOP=1','-qAt','-h','127.0.0.1','-p',str(a.port),'-d',a.db,'-U',a.role]
 def run(q,tm=14):
  r=subprocess.run(cmd+['-c',q],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=tm)
  if r.returncode: raise RuntimeError('psql exit='+str(r.returncode)+' stderr sha256='+md(r.stderr))
  return r.stdout.decode('utf-8').strip()
 ident=run("SELECT current_database()||'|'||current_user||'|'||current_setting('server_version_num')||'|'||host(inet_server_addr())")
 if ident!=f'{a.db}|{a.role}|180007|127.0.0.1': raise RuntimeError('wrong local server')
 rec={'mode':a.mode,'dbIdentity':ident,'psqlSHA':md(pp.read_bytes()),'candidatePackageIdentityBound':False,'productAcceptance':False,'nonce':tag}
 if a.mode=='orafce':
  ext=run("SELECT extversion FROM pg_extension WHERE extname='orafce'")
  if not ext:raise RuntimeError('orafce not installed')
  # extversion is SQL/control version; it is not the pinned distribution tag.
  q="""SELECT json_build_array(
    oracle.add_months(date '2024-01-31',1)::date = date '2024-02-29',
    oracle.last_day(date '2024-02-12')::date = date '2024-02-29',
    plvstr.instr('abcabc','bc',1,2) = 5,
    plvstr.instr('abc','x') = 0,
    oracle.bitand(7::bigint,5::bigint) = 5,
    oracle.bitand(NULL::bigint,5::bigint) IS NULL,
    plvsubst.string('My name is %s %s.', ARRAY['Pavel','Stěhule']) = 'My name is Pavel Stěhule.')"""
  got=json.loads(run(q))
  if len(got)!=7 or not all(x is True for x in got):raise RuntimeError('SQL expectation failed (NULL fails)')
  rec.update(sqlExtensionVersion=ext,assertions=['month-end','leap-year','second-match','not-found','numeric-bitand','strict-null','package-substitution'],values=got,sqlSHA=md(q.encode()))
 else:
  ext=run("SELECT extversion FROM pg_extension WHERE extname='pg_show_plans'")
  if not ext:raise RuntimeError('pg_show_plans not installed')
  ns=run("SELECT n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='pg_show_plans'")
  if not re.fullmatch('[a-z_][a-z0-9_]{0,62}',ns):raise RuntimeError('unexpected schema')
  join=f" FROM {ns}.pg_show_plans p JOIN pg_stat_activity a ON a.pid=p.pid WHERE a.application_name='{tag}_target' AND a.datname=current_database() AND a.query LIKE '%{tag}_stamped%' AND p.level=0 AND p.pid<>pg_backend_pid() AND NULLIF(trim(p.plan::text),'') IS NOT NULL"
  if run('SELECT count(*)'+join)!='0':raise RuntimeError('nonzero baseline')
  w=subprocess.Popen(cmd+['-c',"SELECT pg_sleep(10), '"+tag+"_stamped'"],env={**env,'PGAPPNAME':tag+'_target'},stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  evidence=None
  try:
   end=time.monotonic()+8
   while time.monotonic()<end:
    s=run("SELECT json_build_object('pid',a.pid,'backendStart',a.backend_start,'planLength',length(p.plan::text))"+join+" LIMIT 1",4)
    if s:evidence=json.loads(s);break
    time.sleep(.3)
   out,err=w.communicate(timeout=15)
   if w.returncode or (tag+'_stamped').encode() not in out or not evidence:raise RuntimeError('matching target not proven')
   if run('SELECT count(*)'+join)!='0':raise RuntimeError('target still visible')
  finally:
   if w.poll() is None:w.terminate();w.wait(timeout=5)
  rec.update(sqlExtensionVersion=ext,qualifiedView=ns+'.pg_show_plans',baseline=0,matched=evidence,afterDisconnect=0,observerDistinct=True)
 rr.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__': main(ap.parse_args())

