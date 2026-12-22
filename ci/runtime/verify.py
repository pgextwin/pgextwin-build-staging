"""Strict evaluator for an independently collected local receipt, never a signature or a run trigger."""
import json,hashlib,re,sys
from pathlib import Path,PureWindowsPath
P=json.loads(Path(__file__).with_name('pins.json').read_bytes())
def ok(x,m):
 if not x:raise ValueError(m)
def h(x):return isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x))
def relative(p,root):
 p,root=PureWindowsPath(p),PureWindowsPath(root)
 return p.is_absolute() and root.is_absolute() and '..' not in p.parts and p.is_relative_to(root) and p!=root
def chk(r,pin,producer,consumer):
 for a in (producer,consumer):
  ok(re.fullmatch('[1-9][0-9]*',a[0]) and re.fullmatch('[0-9a-f]{40}',a[1]) and a[2].startswith('refs/heads/rehearsal/'),'untrusted execution context')
 ok(producer[1]==P['nativeHead'],'expected v5 producer')
 ok(r['nativeContext']==producer and r['sqlContext']==consumer and producer!=consumer,'run/head/ref tuple')
 ok(producer[2]=='refs/heads/rehearsal/verify-pljava-1610-pg19-msvc-link-v5','native ref')
 for k in ('repo','repoID','attempt'):
  ok(r[k]=={'repo':'pgextwin/pgextwin-build-staging','repoID':'1504524330','attempt':1}[k],k)
 ok(type(r['attempt'])==int and r['productAcceptance'] is False,'scope')
 ok(r['mode']=='SAME_JOB_BUILD_AND_TEST' and h(pin) and r['v5ReadbackSHA']==pin,'receipt anchoring')
 for k in ('jdk','jvm','pgsdk','postgres','notice','smokeSHA','v5WorkflowSHA'):ok(r[k]==P[k],k)
 ok(r['jars']==P['jars'] and r['scripts']==P['scripts'],'jars/scripts')
 ok(r['nativeChecks']=={'pass':True,'objects':54,'headerPins':32,'notice':P['notice']},'native checks')
 dll=r['dll']; ok(h(dll['built']) and dll['built']==dll['staged']==dll['loaded'],'runtime DLL identity')
 ok(r['v5NativeDLL']==r['v5NativeDLLInReadback'] and h(r['v5NativeDLL']),'v5 reference identity')
 # Rebuild may have different PE timestamps. Do not falsely claim v5 bytes were tested.
 ok(r['sameAsV5Bytes'] is (dll['built']==r['v5NativeDLL']),'v5-vs-rebuild attestation')
 for node in ('shell','postmaster','backend'):
  t=r['identities'][node]
  ok(t['sid']=='S-1-5-19' and t['elevated'] is False and type(t['pid']) is int and t['pid']>0,node)
  ok(bool(re.fullmatch('[0-9]+',t['creationFileTime'])),node+' filetime')
 ok(len({v['pid'] for k,v in r['identities'].items() if k in ('shell','backend','postmaster')})==3,'separate processes')
 b=r['identities']['backend'];ok(r['sqlPid']==r['modulePid']==b['pid'] and r['moduleStartTime']==b['creationFileTime'],'backend PID/time')
 ok(r['backendParent']==r['identities']['postmaster']['pid'],'parent')
 for key,root,suffix,sha in [('native','pgroot','pljava-so-1.6.10.dll',dll['built']),('jvm','javahome','jvm.dll',P['jvm']),('postgres','pgroot','postgres.exe',P['postgres'])]:
  a=r['loaded'][key];ok(relative(a['path'],r[root]) and PureWindowsPath(a['path']).name.lower()==suffix and a['sha256']==sha and a['count']==1,key+' loaded')
  exp={'native':('lib',suffix),'jvm':('bin','server',suffix),'postgres':('bin',suffix)}[key]
  ok(PureWindowsPath(a['path'])==PureWindowsPath(r[root]).joinpath(*exp),key+' loaded path')
 ok(r['sql']=={'extversion':'1.6.10','serverVersionNum':190000,'javaSpec':'21','role':'pj_diag_reader','superuser':False,'javaTrusted':True,'javauTrusted':False,'nullStrict':True,'vmoptions':'-Djava.security.manager=allow'},'SQL evidence')
 ok(r['officialPolicy'] is True and r['cleanup']=={'backendExited':True,'postmasterExited':True,'normalStop':True,'noTrackedProcess':True,'workspaceRemoved':True,'taskRemoved':True},'cleanup')
if __name__=='__main__':
 try:
  if len(sys.argv)!=10:raise ValueError('usage: verify.py result.json v5-readback.json expectedReadbackSHA producerRun producerRef consumerRun consumerHead consumerRef expectedV5DLL')
  p,n=Path(sys.argv[1]),Path(sys.argv[2]);raw=n.read_bytes();pin=hashlib.sha256(raw).hexdigest();ok(pin==sys.argv[3],'v5 raw receipt SHA')
  v=json.loads(raw); r=json.loads(p.read_bytes());a=[sys.argv[4],P['nativeHead'],sys.argv[5]];b=[sys.argv[6],sys.argv[7],sys.argv[8]]
  ok([str(v['run']),v['sha'],v['ref']]==a and str(v['attempt'])=='1' and v['repo']=='pgextwin/pgextwin-build-staging','native evidence provenance')
  ok(v['scope']=='WINDOWS_PG19_REAL_PLJAVA_MSVC_LINK_NOT_DB_LOAD' and v['productAcceptance'] is False and v['databaseStarted'] is False and v['jvmLoadedInPostgres'] is False,'native evidence scope')
  ok(v['nativeDllSha']==sys.argv[9]==r['v5NativeDLLInReadback'] and v['coffObjectCount']==v['nativeSourceCount']==54 and v['noticeRawSHA']==P['notice'] and v['noticeArchiveSHA']==P['notice'] and v['sdkArchiveSHA']==P['pgsdk'] and v['jvmSha']==P['jvm'] and v['jdkSha']==P['jdk'] and v['v3InputsMatched']==34,'native evidence fields')
  chk(r,pin,a,b);print('RECEIPT_CONSISTENT; verify source logs, artifact digest and OS observations independently; NOT product acceptance')
 except (TypeError,KeyError,ValueError,OSError) as e:sys.exit('REJECTED: '+str(e))
