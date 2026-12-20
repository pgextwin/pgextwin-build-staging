#!/usr/bin/env python3
"""Fail-closed plan verification and unsigned package inspection (stdlib, offline)."""
import argparse,hashlib,json,os,re,sys,zipfile
from pathlib import Path
REF='refs/heads/rehearsal/representative-windows-v1'
REPO='pgextwin/pgextwin-build-staging'
SCHEMA='pgextwin.representative-window-rehearsal/v1'
WF='.github/workflows/fleet-rehearsal.yml'
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE'
CAP={'index_advisor':([15,16,17,18,19],25,5),'pg_repack':([15,16,17,18,19],55,12),'timescaledb':([16,17,18],75,32)}
H=lambda b:hashlib.sha256(b).hexdigest()
def need(condition,why):
 if not condition:raise ValueError(why)
def js(path):return json.loads(path.read_bytes())
def exact_file(root,relative,expected,label):
 p=root/relative
 actual=H(p.read_bytes())
 need(actual==expected,f'{label}: {relative} expected={expected} actual={actual}')
 return p
def declaration(root,name):
 need(name in CAP,'Only one named, reviewed representative may run')
 d=js(root/'metadata/representative-window-rehearsal.json')
 need(d['schema']==SCHEMA and d['scope']==SCOPE and d['repo']==REPO and d['repoId']==1504524330 and d['branch']==REF.removeprefix('refs/heads/'),'private manifest identity')
 need(len(d['extensions'])==3 and {r['extension'] for r in d['extensions']}==set(CAP),'exact three representatives')
 r=next(r for r in d['extensions'] if r['extension']==name)
 need((r['major'],r['timeLimitMinutes'],r['artifactLimitMiB'])==CAP[name],'frozen exact limits')
 d=Path('extensions')/name
 p=exact_file(root,d/'extension.json',r['configSHA256'],'recipe SHA')
 c=js(p)
 exact_file(root,d/c['tests']['contract'],r['contractSHA256'],'contract SHA')
 need(c['upstream']==r['upstream'] and c['build']['distribution']==r['distribution'] and c['license']['files']==r['licenseFiles'] and c['license']['verifyAgainstUpstream'] is True,'recipe vs evidence policy')
 if c.get('adapter'):exact_file(root,d/c['adapter']['path'],r['adapterSHA256'],'adapter SHA')
 for x in r['notices'].values():exact_file(root,x['source'],x['sha256'],'reviewed notice source SHA')
 if name=='pg_repack':
  need(r['postgresSourceByExactVersion']==js(p.parent/'postgresql-sources.json'),'standalone PG source pin drift')
 return r
def plan(root,name,resolved):
 r=declaration(root,name);d={}
 for line in resolved.splitlines():
  k,eq,v=line.partition('=')
  need(bool(eq) and bool(re.fullmatch('[a-z_]+',k)) and k not in d,'ambiguous resolve-matrix output')
  d[k]=v
 need(d['extension_name']==name and d['upstream_host']=='github.com' and d['upstream_repository']==r['upstream']['repository'] and d['upstream_mode']=='uniform' and d['verify_upstream_license']=='true','fixed upstream identity')
 m=json.loads(d['matrix']);need(set(m)=={'include'} and [x['major'] for x in m['include']]==r['major'],'wrong, extra, missing or duplicate postgres major')
 for got,source in zip(m['include'],r['matrixCore'],strict=True):
  exact=dict(source,upstreamRef=r['upstream']['ref'],upstreamVersion=r['upstream']['version'],upstreamCommit=r['upstream']['commit'],licenseFiles=r['licenseFiles'])
  need(got==exact,'resolved row differs for PG'+str(source['major']))
  got['rehearsalTimeoutMinutes']=r['timeLimitMinutes']
 return dict(matrix=json.dumps(m,separators=(',',':')),extension_name=name,upstream_host='github.com',upstream_repository=r['upstream']['repository'])
def sql_payload(root,name,major,version):
 # Match the unchanged package resolver: use a direct base SQL file or the
 # full ordered install/update chain explicitly pinned by the recipe.
 base=js(root/'extensions'/name/'extension.json')['packaging']
 override=base.get('perPostgresql',{}).get(str(major),{})
 ext=override.get('sqlExtensionName',base.get('sqlExtensionName',name))
 expected=override.get('sqlVersion',base.get('sqlVersion',version))
 chain=override.get('sqlInstallPath',base.get('sqlInstallPath'))
 fmt=r'[A-Za-z0-9_.+]+(?:-[A-Za-z0-9_.+]+)*'
 need(bool(re.fullmatch(r'[A-Za-z0-9_]+',ext)) and bool(re.fullmatch(fmt,expected)),'unsafe SQL package declaration')
 control=f'share/extension/{ext}.control'
 pre=f'share/extension/{ext}--'
 if chain is None: return control,expected,{f'{pre}{expected}.sql'}
 need(isinstance(chain,list) and len(chain)>=2 and all(isinstance(x,str) and re.fullmatch(fmt,x) for x in chain) and len(set(chain))==len(chain) and chain[-1]==expected,'invalid declared SQL install chain')
 return control,expected,{f'{pre}{chain[0]}.sql'}|{f'{pre}{a}--{b}.sql' for a,b in zip(chain,chain[1:])}
def pkg(root,name,major,dist,env):
 r=declaration(root,name)
 need(major in r['major'] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_EVENT_NAME']=='workflow_dispatch' and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64','private Windows package context')
 sha=env['GITHUB_SHA'];need(re.fullmatch('[0-9a-f]{40}',sha) and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'run source')
 v=r['upstream']['version']
 asset_ref=r['upstream']['ref']
 need(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+-]*',asset_ref),'unsafe upstream asset ref')
 z=dist/('%s-%s-pg%d-windows-x64.zip'%(name,asset_ref,major))
 sb=list(dist.glob('*.spdx.json')); cs=dist/'SHA256SUMS.txt'
 need(set(dist.glob('*.zip'))=={z} and len(sb)==1 and cs.is_file(),'exact ZIP/SPDX/SHA set')
 targets=[z,sb[0],cs]
 need(all(p.is_file() and not p.is_symlink() and p.stat().st_size>0 for p in targets),'non-file, symlink, missing or empty payload')
 sizes=sum(p.stat().st_size for p in targets)
 need(sizes<=r['artifactLimitMiB']*(1024*1024),'artifact trio exceeds capped bytes')
 lines=cs.read_text(encoding='ascii').splitlines()
 hashes={p.name:H(p.read_bytes()) for p in (z,sb[0])}
 need(sorted(lines)==sorted(h+'  '+n for n,h in hashes.items()),'inner checksum differs')
 need(js(sb[0]).get('spdxVersion')=='SPDX-2.3','SPDX version')
 with zipfile.ZipFile(z) as pkgzip:
  i=pkgzip.infolist(); names=[v.filename for v in i]
  need(0<len(i)<=3500 and sum(v.file_size for v in i)<=256*1024*1024 and len(names)==len({q.casefold() for q in names}),'unsafe ZIP count, bytes, or duplicate paths')
  need(all(not re.search(r'(^/|\\|:|(^|/)\.\.(/|$))',x.filename) and (x.external_attr>>16)&0o170000!=0o120000 for x in i),'unsafe ZIP member')
  need(pkgzip.testzip() is None,'bad ZIP CRC')
  control,expected_sql,scripts=sql_payload(root,name,major,v)
  missing=({'PACKAGE-INFO.json','PACKAGE-INFO.txt',control}|scripts)-set(names)
  need(not missing,'metadata, control, or required SQL absent: '+', '.join(sorted(missing)))
  versions=re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",pkgzip.read(control).decode('utf-8'))
  need(versions==[expected_sql],'ZIP control default_version differs from recipe')
  need(not any('central-signed-main-intent' in n or n.endswith('.sigstore.json') for n in names),'not an unsigned private archive')
  need(all(H(pkgzip.read(p))==q['sha256'] for p,q in r['notices'].items()),'exact ZIP notice path/sha differs')
  pi=json.loads(pkgzip.read('PACKAGE-INFO.json'))
  wanted=next(s for s in r['matrixCore'] if s['major']==major)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':name,'platform':'windows','architecture':'x64'},'wrong package identity')
  need(pi['postgresql']['major']==major and pi['postgresql']['testedVersion']==wanted['minor'] and pi['postgresql']['installation']=={'packageManager':'chocolatey','package':wanted['chocolateyPackage'],'packageVersion':wanted['chocolateyVersion']},'wrong PG installation')
  need(pi['upstream']==r['upstream'],'wrong upstream')
  need(pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong build context')
  p=pi['workflowRun']
  need(p['id']==int(env['GITHUB_RUN_ID']) and p['attempt']==1 and p['event']=='workflow_dispatch' and p['ref']==REF,'wrong source run identity')
  native={n for n in names if n.lower().endswith(('.dll','.exe','.so'))}
  if name=='index_advisor':need(not native,'SQL-only ZIP contains native executables')
  if name=='pg_repack':need(native=={'bin/pg_repack.exe','lib/pg_repack.dll'},'pg_repack packaging map incomplete or extra native binaries')
  if name=='timescaledb':
   need(native=={'lib/timescaledb.dll','lib/timescaledb-2.32.2.dll'} and not any(re.search(r'(?i)(^|/)timescaledb[-_.]tsl|(^|/)tsl(/|[-_.])',n) for n in names),'TimescaleDB Apache-only payload differs')
 return dict(extension=name,major=major,zip=z.name,bytes=z.stat().st_size,sha256=hashes[z.name],sbomSHA256=hashes[sb[0].name],payloadBytes=sizes,members=len(names),noticeSHA256={n:rr['sha256'] for n,rr in r['notices'].items()},publishable=False)
def main():
 p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='op',required=True)
 for n in ('plan','package'):
  s=sub.add_parser(n);s.add_argument('--root',required=True,type=Path);s.add_argument('--extension',required=True,choices=CAP)
  if n=='plan':
   s.add_argument('--resolved',required=True,type=Path);s.add_argument('--output',required=True,type=Path)
  else:s.add_argument('--major',required=True,type=int);s.add_argument('--dist',required=True,type=Path)
 a=p.parse_args()
 if a.op=='plan':
  r=plan(a.root,a.extension,a.resolved.read_text(encoding='utf-8-sig'))
  with a.output.open('a',encoding='utf8',newline='\n') as o:
   for k,v in r.items():o.write(f'{k}={v}\n')
  print(json.dumps({'readOnlyPlan':True,'ext':a.extension,'lanes':[(x['major'],x['minor']) for x in json.loads(r['matrix'])['include']]}))
 else:print(json.dumps(pkg(a.root,a.extension,a.major,a.dist,os.environ),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,OSError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))

