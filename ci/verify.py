"""Offline acceptance for a single readback; not a product verifier."""
import argparse,hashlib,io,json,ntpath,re,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rules import validate
PIN=json.loads(Path(__file__).with_name('pin.json').read_text())
def must(x,m):
    if not x:raise ValueError(m)
def accept(r,run,art,commit):
    must((r.get('scope'),r.get('repo'),r.get('ref'),r.get('commit'),int(r.get('run')),r.get('attempt'),r.get('productAcceptance'))==
         ('PG_FAILOVER_SLOTS_PG17_12_LOCALSERVICE_ONLY',PIN['repo'],'refs/heads/'+PIN['diagnosticRef'],commit,run,1,False),'wrong diagnostic request identity')
    s=r['stage']; local=r['local']
    must(all((s['artifactId']==PIN['artifactId'],s['run']==PIN['run'],s['job']==PIN['job'],s['head']==PIN['head'],
             s['verbatimOuterSHA256']==PIN['digest'][7:],s['archiveCRCOk'] is True,
             s['spdxAndZipDigests'][PIN['packageName']]==PIN['knownPackageSHA256'],s['spdxAndZipDigests'][PIN['spdxName']]==PIN['knownSpdxSHA256'],
             s['sdkArchiveSHA256']==PIN['sdkMetadata']['expectedSHA256'],s['sdkReadbackCoveredByThisScript'] is True,
             s['productAcceptance'] is False,local['taskRemoved'] is True,local['workspaceRemoved'] is True)),'original/SDK/cleanup binding')
    md=s['packageMemberSHA256AndSizes'];sdk=s['sdkRuntimeBinarySHA256']
    must(set(md)==set(PIN['requiredMembers']),'wrong pinned ZIP roster')
    must(all(md[n]['sha256'] in hashes for n,hashes in PIN['fixedMemberSHA256Options'].items()),'DLL/notice member mismatch')
    must(all(sdk[n]==x['sha256'] for n,x in PIN['sdkMetadata']['oldTrustedRuntimeAtoms'].items()) and
         sdk['bin/pg_basebackup.exe']==s['sdkReceipt']['basebackupSHA256'],'executable member identity')
    observed=s['sdkRuntimeDetails']; versions=local['runtimeToolVersions']
    must(set(observed)==set(versions)==set(PIN['sdkMetadata']['fullRuntimeAtoms']) and
         all(observed[n]['machine']=='AMD64' and observed[n]['bytes']>0 and
             observed[n]['sha256']==sdk[n] and re.fullmatch('[0-9a-f]{64}',sdk[n]) and
             re.search(r'(?<![0-9])17\.12(?![.0-9])',versions[n]) for n in observed),'all exact runtime SDK tools started and observed')
    pq=s['sdkLibpqDetails']
    must(pq['machine']=='AMD64' and pq['bytes']>0 and re.fullmatch('[0-9a-f]{64}',pq['sha256']) and
         all(local['nodes'][n]['libpqSha']==pq['sha256'] and ntpath.normcase(local['nodes'][n]['libpqPath'])==ntpath.normcase(pq['path']) for n in ('primary','standby')),'pinned archive runtime libpq module identity')
    c=s['sdkReceipt']; t=s['receiptChecksUTC']; bb=PIN['sdkMetadata']['basebackupPin']
    must(s['basebackupPE']=='AMD64' and (c['basebackupSHA256'],c['basebackupBytes'])==(bb['sha256'],bb['bytes']) and
         all(type(v) is int for v in (c['preflightEpoch'],c['basebackupBytes'],t['first'],t['second'])) and
         c['preflightEpoch']-60<=t['first']<=t['second']<=c['preflightEpoch']+900 and
         s['sdkToolsEvidence']==PIN['sdkMetadata']['sdkToolsReadback'],'basebackup / receipt times / source evidence')
    return validate(local,PIN['museKnownPhysicalOriginalMemberSHA256'])
def main():
    a=argparse.ArgumentParser();a.add_argument('--run',type=Path,required=True);a.add_argument('--artifacts',type=Path,required=True);a.add_argument('--commit',required=True);a.add_argument('--zip',type=Path,required=True);x=a.parse_args()
    rr=json.loads(x.run.read_bytes());aa=json.loads(x.artifacts.read_bytes())['artifacts']
    must((rr['status'],rr['conclusion'],rr['event'],rr['run_attempt'],rr['head_branch'],rr['head_sha'],rr['repository']['id'],rr['repository']['private'])==
         ('completed','success','workflow_dispatch',1,PIN['diagnosticRef'],x.commit,1504524330,False) and len(aa)==1,'unexpected GitHub run or roster')
    raw=x.zip.read_bytes();a=aa[0]
    must(not a['expired'] and a['name']=='scope14-pg-failover-slots-pg17-v1-a1' and a['size_in_bytes']==len(raw)<=128<<10 and a['digest']=='sha256:'+hashlib.sha256(raw).hexdigest() and a['workflow_run']['id']==rr['id'] and a['workflow_run']['head_sha']==x.commit,'artifact digest mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        must(z.namelist()==['readback.json'] and z.getinfo('readback.json').file_size<=96<<10 and z.testzip() is None,'unexpected output archive')
        accept(json.loads(z.read('readback.json')),rr['id'],a['id'],x.commit)
    print('PG_FAILOVER_SLOTS_PG17_WINDOWS_DIAGNOSTIC_OK productAcceptance=false')
if __name__=='__main__':main()
