"""Offline acceptance for a single readback; not a product verifier."""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rules import validate
PIN=json.loads(Path(__file__).with_name('pin.json').read_text())
def must(x,m):
    if not x:raise ValueError(m)
def accept(r,run,art,commit):
    must((r.get('scope'),r.get('repo'),r.get('ref'),r.get('commit'),int(r.get('run')),r.get('attempt'),r.get('productAcceptance'))==
         ('PG_FAILOVER_SLOTS_PG18_7_LOCALSERVICE_ONLY',PIN['repo'],'refs/heads/'+PIN['diagnosticRef'],commit,run,1,False),'wrong diagnostic request identity')
    s=r['stage']; local=r['local']
    must(all((s['artifactId']==PIN['artifactId'],s['run']==PIN['run'],s['job']==PIN['job'],s['head']==PIN['head'],
             s['verbatimOuterSHA256']==PIN['digest'][7:],s['archiveCRCOk'] is True,
             s['spdxAndZipDigests'][PIN['packageName']]==PIN['knownPackageSHA256'],s['spdxAndZipDigests'][PIN['spdxName']]==PIN['knownSpdxSHA256'],
             s['sdkArchiveSHA256']==PIN['sdkMetadata']['expectedSHA256'],s['sdkReadbackCoveredByThisScript'] is True,
             s['productAcceptance'] is False,local['taskRemoved'] is True,local['workspaceRemoved'] is True)),'original/SDK/cleanup binding')
    md=s['packageMemberSHA256AndSizes'];sdk=s['sdkRuntimeBinarySHA256']
    must(set(md)==set(PIN['requiredMembers']),'wrong pinned ZIP roster')
    must(all(md[n]['sha256'] in hashes for n,hashes in PIN['fixedMemberSHA256Options'].items()),'DLL/notice member mismatch')
    sm=PIN['sdkMetadata']; atoms=dict(sm['oldTrustedRuntimeAtoms']); atoms['bin/pg_basebackup.exe']=sm['basebackupPin']
    actual=s['sdkRuntimeAtoms']; derived=set(sm['exactArchiveDerivedRuntimeAtoms'])
    must(set(actual)==set(sdk)==set(atoms)|derived,'wrong SDK executable roster')
    must(all(v['pe']=='AMD64' and v['sha256']==sdk[n] and len(v['sha256'])==64 and
             all(c in '0123456789abcdef' for c in v['sha256']) and type(v['bytes']) is int and v['bytes']>0 for n,v in actual.items()),'runtime atom shape and machine')
    must(all(actual[n]['sha256']==x['sha256'] and actual[n]['bytes']==x['bytes'] and actual[n]['origin']=='PINNED_MEMBER' for n,x in atoms.items()) and
         all(actual[n]['origin']=='EXACT_ARCHIVE_FIRST_OBSERVATION' for n in derived) and
         sdk['bin/pg_basebackup.exe']==s['sdkReceipt']['basebackupSHA256'],'executable member identity')
    must(s['sha256sumsFileSHA256']==PIN['knownSha256SumsSHA256'] and all(md[k]['bytes']==v for k,v in PIN['knownMemberSizes'].items()),'member sizes and sums')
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
    must(not a['expired'] and a['name']=='scope14-pg-failover-slots-pg18-v3-a1' and a['size_in_bytes']==len(raw)<=128<<10 and a['digest']=='sha256:'+hashlib.sha256(raw).hexdigest() and a['workflow_run']['id']==rr['id'] and a['workflow_run']['head_sha']==x.commit,'artifact digest mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        must(z.namelist()==['readback.json'] and z.getinfo('readback.json').file_size<=96<<10 and z.testzip() is None,'unexpected output archive')
        accept(json.loads(z.read('readback.json')),rr['id'],a['id'],x.commit)
    print('PG_FAILOVER_SLOTS_PG18_WINDOWS_DIAGNOSTIC_OK productAcceptance=false')
if __name__=='__main__':main()
