"""Offline receipt checks; no CI, no network, no database execution."""
import json,re,sys
from pathlib import Path
P=json.loads(Path(__file__).with_name('pins.json').read_bytes())
H=lambda v:isinstance(v,str) and bool(re.fullmatch('[0-9a-f]{64}',v))
def check(v,m):
 if not v:raise ValueError(m)
def validate(o,run,head,ref):
 p=P['row'];s=o['sdk']
 check(isinstance(run,str) and re.fullmatch('[1-9][0-9]*',run) and re.fullmatch('[0-9a-f]{40}',head),'run or commit')
 check(ref==P['ref'] and o['repo']==P['repository'] and o['repoId']==P['repoId'] and o['ref']==ref and o['sha']==head and o['run']==run and o['attempt']==1 and type(o['attempt']) is int,'identity')
 check(o['scope']==P['scope'] and all(o[k] is False for k in ('productAcceptance','pljavaBuilt','dbStarted','jvmLoaded','signed','published')),'scope')
 check(s['archiveSHA256']==p['archiveSha256'] and s['major']==18 and s['versionNum']==180007 and s['memberCount']==17 and set(s['members'])==set(P['requiredMembers']),'sdk')
 check(all(isinstance(x,dict) and type(x['bytes'])==int and x['bytes']>0 and H(x['sha256']) for x in s['members'].values()),'member fingerprints')
 check(all(s['members'][k]==v for k,v in p['preservedMemberDigests'].items()),'eight prior pins')
 check(s['features']['domainPrototype'].startswith('Oid') and ',' not in s['features']['domainPrototype'] and H(s['features']['normalizedGenericAtomicsSHA256']),'PG18 type')
 check(o['archiveBytes']==p['bytes'] and o['officialURL']==p['officialSourceLocator'],'source locator')
 check(o['extractedHeaderCount']>17 and H(o['extractedHeaderInventorySHA256']),'header inventory')
 check(set(o['modes'])=={'c11','default'} and o['modes']['c11']['exit']==0 and o['modes']['c11']['hasObject'] is True and o['modes']['c11']['c11'] is True,'C11 object')
 for k in ('default','c11'):
  d=o['modes'][k];check(type(d['exit'])==int and type(d['hasObject']) is bool and H(d['logSHA256']),'mode observation')
 trace={'postgres.h','utils/typcache.h','utils/array.h','fmgr.h','port/atomics.h','port/atomics/generic.h','port/atomics/generic-msvc.h'}
 check(set(o['modes']['c11']['trace'])==trace,'headers actually seen')
 check(o['negativePG19DomainArity']['object'] is False and o['negativePG19DomainArity']['exit']!=0 and o['negativePG19DomainArity']['diagFamily']=='DOMAIN_ARITY' and H(o['negativePG19DomainArity']['logSHA256']),'negative control')
 check(o['link']['importsPostgres'] is True and o['link']['amd64'] is True and o['link']['releaseCRT'] is True and o['link']['pe32Plus'] is True and set(o['link']['expectedExports'])=={'probe_domain','probe_bitmap','probe_atomic','probe_assert'} and H(o['link']['dllSha256']) and H(o['link']['objectSHA256']),'PE and link')
 check(set(o['toolSHA256'])=={'cl','link','dumpbin'} and all(H(x) for x in o['toolSHA256'].values()),'tool provenance')
 check(o['containsRawSdk'] is False and o['producer19EvidenceArchiveSHA256']==P['producer19']['artifactSHA'],'no predecessor substitution')
if __name__=='__main__':
 try:
  if len(sys.argv)!=5:raise ValueError('usage: check.py readback.json RUN HEAD FULL_REF')
  validate(json.loads(Path(sys.argv[1]).read_bytes()),*sys.argv[2:]);print('PASS: PG18.7 SDK + standalone MSVC ABI/link only; no PL/Java DLL, SQL or JVM claim.')
 except (KeyError,ValueError,TypeError,OSError,IndexError) as e:sys.exit('DENIED: '+str(e))
