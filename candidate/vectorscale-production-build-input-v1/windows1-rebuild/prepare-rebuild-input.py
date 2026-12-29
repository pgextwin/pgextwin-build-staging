#!/usr/bin/env python3
"""Create four single-slot dispatch inputs from the approved existing Build definition.
Read-only. No tag, GitHub dispatch, signing or publication operations.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
INPUT=json.loads((HERE/'rebuild-input.json').read_bytes())

def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()

def blob(root,head,path):
    return subprocess.check_output(['git','-C',str(root),'show',head+':'+path])

def need(v,msg):
    if not v:
        raise ValueError(msg)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read_refs(text):
    refs={}
    for line in text.strip().splitlines():
        head,ref=line.split('\t')
        need(ref not in refs,'duplicate ref in observed readback')
        refs[ref]=head
    return refs

def prepare(build,refs):
    p=INPUT
    head=git(build,'rev-parse','HEAD')
    need(head==p['candidateBuildCommit'] and git(build,'rev-parse','HEAD^{tree}')==p['candidateBuildTree'],'candidate Build commit/tree differs')
    for file,want in p['buildInterfaceBlobs'].items():
        need(git(build,'rev-parse','HEAD:'+file)==want,'existing Build interface differs: '+file)
    root='extensions/vectorscale'
    need(git(build,'rev-parse','HEAD:'+root)==p['vectorscaleTree'],'vectorscale definition tree differs')
    config=json.loads(blob(build,head,root+'/extension.json'))
    need(config['name']=='vectorscale' and config['upstream']['commit']==p['sourceCommit'] and
         config['upstream']['version']==p['version'] and config['postgresql']['majors']==p['approvedPgMajors']==[15,16,17,18],
         'existing approved scope or source differs')
    need(config['build']['toolchain']=={'kind':'pgrx','pgrxVersion':'0.16.1','rustToolchain':'1.96.0'},'existing toolchain differs')
    actual=[]
    for row in config['license']['files']:
        path=row['repositoryPath']
        b=blob(build,head,root+'/'+path)
        h=sha(b)
        need(row.get('sha256',h)==h,'declared license bytes differ: '+path)
        actual.append({'path':path,'origin':row.get('origin','upstream'),'bytes':len(b),'sha256':h,
                       'blob':git(build,'rev-parse','HEAD:'+root+'/'+path)})
    need(actual==p['licenseReferences'],'existing 23 K4 references differ')
    need(sum(x['origin']=='build' for x in actual)==19 and next(x['sha256'] for x in actual if x['path']=='licenses/THIRD_PARTY_NOTICES.txt')==p['persistentNoticeSha256'],
         'named NOTICE or persistent aggregate differs')
    patch=HERE/p['pgrxEnvironmentPatch']['path']
    need(sha(patch.read_bytes())==p['pgrxEnvironmentPatch']['sha256'],'environment fix patch bytes differ')
    need(git(build,'rev-parse','HEAD:scripts/pgrx-build.ps1')==p['pgrxEnvironmentPatch']['postBlob'],'pgrx fix is not present')
    metadata=json.loads(blob(build,head,'metadata/postgresql.json'))
    rows=[x for x in metadata['postgresql'] if x['major'] in p['approvedPgMajors']]
    need(rows==p['pgResolverInputs'],'existing maintained PostgreSQL metadata differs')
    target=p['publicationTagRef']
    observed=refs.get(target)
    # This records ref state, never changes it or asserts owner approval.
    # Every single-slot input uses the first-publication tag only; .2/.3 stay
    # historical correction runs and are not counted as the release.
    tag=target.removeprefix('refs/tags/')
    return {'candidateBuildCommit':head,'candidateCommitFinalized':p['candidateCommitFinalized'],
            'observedPublicationTagCommit':observed,'publicationTagMatchesCandidate':observed==head,
            'ownerExplicitTagMutationApprovalSupplied':False,'tagOperationsPerformed':False,
            'intermediateRefReadback':{r:refs.get(r) for r in p['intermediateTagsForCorrectionOnly']},
            'correctionRun':p['correctionHistory'][-1], 'signedOrPublishedByThisTool':False,
            'dispatchPerformed':False,'dispatchInputs':[{'repository':p['productionRepository'],
                'workflow':p['productionWorkflow'],'ref':tag,'expectedCheckoutCommit':head,
                'inputs':{'extension':'vectorscale','pg_majors':str(row['major']),
                          'notice_producer_observation':False,'bridge_providers':''}}
                 for row in rows]}

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--build-root',type=Path,required=True)
    args=a.parse_args()
    paths=[INPUT['publicationTagRef'],*INPUT['intermediateTagsForCorrectionOnly'],'refs/heads/main']
    result=subprocess.check_output(['git','ls-remote','https://github.com/pgextwin/build',*paths],text=True)
    print(json.dumps(prepare(args.build_root.resolve(),read_refs(result)),indent=2))
if __name__=='__main__':
    main()
