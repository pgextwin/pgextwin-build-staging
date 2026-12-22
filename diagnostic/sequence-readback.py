"""Generator input: bounded original GitHub Actions REST readback (no mutation)."""
import argparse,json,re,urllib.request
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'
REPO_ID=1504524330
API=f'https://api.github.com/repos/{REPO}/actions/runs/'
OLD={50850289086,50982438973,50985628794,50988889356}
def need(b,desc):
    if not b: raise ValueError(desc)
def prefix(major):
    return f'verify-pg-stat-kcache-localservice-pg{major}-v7'
def check(expected,runid,run,jobs,assets):
    mid=expected['major']; head=expected['head']; ref=expected['ref']
    need(re.fullmatch('[0-9]{7,14}',runid) is not None and int(runid) not in OLD,'new predecessor Run ID required')
    rid=int(runid)
    need((run['id'],run['head_sha'],run['head_branch'],run['run_attempt'],run['event'],run['path'].split('@',1)[0],run['status'],run['conclusion']) ==
         (rid,head,ref.removeprefix('refs/heads/'),1,'workflow_dispatch','.github/workflows/fleet-rehearsal.yml','completed','success'),'predecessor run identity/success')
    need((run['repository']['id'],run['repository']['full_name'],run['repository']['private'],run['actor']['login'],run['triggering_actor']['login'])==
         (REPO_ID,REPO,False,'ShutenOishi','ShutenOishi'),'predecessor repository/actor')
    jj=jobs['jobs']; names={'plan',f'Windows LocalService PG{mid}'}
    need(len(jj)==jobs['total_count']==2 and {j['name'] for j in jj}==names,'predecessor job scope')
    need(all((j['run_id'],j['run_attempt'],j['head_sha'],j['status'],j['conclusion'])==(rid,1,head,'completed','success') for j in jj),'predecessor jobs not successful')
    aa=assets['artifacts']; p=prefix(mid)
    need(len(aa)==assets['total_count']==2 and {a['name'] for a in aa}=={p+'-a1',p+'-diagnostic-a1'} and len({a['id'] for a in aa})==2,'predecessor artifact scope')
    for a in aa:
        w=a['workflow_run']
        need((w['id'],w['head_sha'],w['repository_id'])==(rid,head,REPO_ID) and a['expired'] is False and
             type(a['size_in_bytes']) is int and 0<a['size_in_bytes']<=8192 and re.fullmatch('sha256:[0-9a-f]{64}',a['digest']) is not None,'predecessor artifact origin/digest')
    return dict(runId=rid,commit=head,major=mid,artifactDigests={a['name']:a['digest'] for a in aa})
def get(part):
    req=urllib.request.Request(API+part,headers={'Accept':'application/vnd.github+json','User-Agent':'pgextwin-kcache-ordered-diagnostic','X-GitHub-Api-Version':'2022-11-28'})
    with urllib.request.urlopen(req,timeout=25) as r:
        need(r.geturl()==API+part,'unexpected predecessor response URL')
        b=r.read(1_000_001)
        need(len(b)<=1_000_000,'predecessor response too large')
    return json.loads(b)
def online(expected,runid):
    if expected is None:
        need(runid=='none','PG18 is first and must not specify a predecessor')
        return {'first':True}
    need(re.fullmatch('[0-9]{7,14}',runid) is not None and int(runid) not in OLD,'missing/synthetic/old predecessor')
    return check(expected,runid,get(runid),get(runid+'/attempts/1/jobs'),get(runid+'/artifacts'))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--pin',type=Path,required=True);a.add_argument('--prior-run',required=True)
    p=a.parse_args()
    try:
        d=json.loads(p.pin.read_text())['prior']
        print(json.dumps(online(d,p.prior_run),sort_keys=True))
    except (ValueError,OSError,KeyError,TypeError) as e:a.exit(1,'DENIED predecessor: '+str(e)+'\n')
