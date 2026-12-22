"""Validate a single diagnostic receipt. Does not approve products or claim API equivalence."""
import argparse,json,re
from pathlib import Path

SHA=re.compile(r'[0-9a-f]{64}')
HEAD=re.compile(r'[0-9a-f]{40}')
RUN=re.compile(r'[1-9][0-9]{5,14}')
REF='refs/heads/rehearsal/verify-system-stats-os-api-only-v1'
BASE={'schema':'pgextwin.system-stats-windows-host-api-diagnostic/v1','scope':'WINDOWS_OS_API_ONLY',
      'repo':'pgextwin/pgextwin-build-staging','repoId':'1504524330','attempt':1,'arch':'x64',
      'taskRemoved':True,'scratchRemoved':True,'productAcceptance':False,'extensionLoaded':False,'noOtherProcessMonitoring':True}
INNER={'scope':'WINDOWS_OS_API_ONLY','localService':True,'nonElevated':True,'administratorMember':False,
       'nativeArchitecture':'AMD64','linuxInodes':None,'linuxSleepingProcessCount':None,'linuxZombieProcessCount':None,
       'linuxSwap':None,'processIo':None,'productAcceptance':False}
NUM={'nativePageSizeBytes','getNativeSystemInfoProcessorCount','allActiveLogicalProcessorCount','bootElapsedMilliseconds',
     'elapsedDeltaMilliseconds','physicalTotalBytes','physicalAvailableBytes'}
L1={'data','instruction','unified','other'}
EXTRA={'run','head','ref','sourceSha256','probeBinarySha256','selectedCompilerSha256','metrics'}

def require(ok, msg):
    if not ok: raise ValueError(msg)
def num(x,lo=0,hi=(1<<64)-1):
    return type(x) is int and lo<=x<=hi
def no_dupes(pairs):
    z={}
    for k,v in pairs:
        require(k not in z,'duplicate JSON key')
        z[k]=v
    return z
def exact(obj, expected):
    return all(k in obj and type(obj[k]) is type(v) and obj[k]==v for k,v in expected.items())
def verify(data,r,h,s):
    require(RUN.fullmatch(r) and HEAD.fullmatch(h) and SHA.fullmatch(s),'bad independent run/head/source anchors')
    require(isinstance(data,dict) and set(data)==set(BASE)|EXTRA and exact(data,BASE),'wrong receipt scope/identity/cleanup')
    require(data['run']==r and data['head']==h and data['ref']==REF and data['sourceSha256']==s,'run, ref or source differs')
    require(all(isinstance(data[x],str) and SHA.fullmatch(data[x]) for x in ('probeBinarySha256','selectedCompilerSha256')),'binary or compiler hash')
    m=data['metrics']
    require(isinstance(m,dict) and set(m)==set(INNER)|NUM|{'l1'} and exact(m,INNER),'sentinel, token, architecture or metrics changed')
    page=m['nativePageSizeBytes']; native=m['getNativeSystemInfoProcessorCount']; allc=m['allActiveLogicalProcessorCount']
    require(num(page,1024,65536) and page&(page-1)==0 and num(allc,1,65535) and num(native,1,allc),'page/cpu count')
    t=m['bootElapsedMilliseconds']; delta=m['elapsedDeltaMilliseconds']
    require(num(delta,70,10000) and num(t,delta),'boot elapsed monotonic sample')
    total=m['physicalTotalBytes']; avail=m['physicalAvailableBytes']
    require(num(total,page) and num(avail,0,total),'memory bytes impossible')
    l=m['l1']
    require(isinstance(l,dict) and set(l)==L1|{'status'} and l['status'] in (
            'OBSERVED_RECORDS','NO_L1_REPORTED','API_UNAVAILABLE','TOPOLOGY_CHANGED'),'invalid cache status')
    present=0
    for k in L1:
        seen=l[k]
        if seen is None: continue
        require(isinstance(seen,dict) and set(seen)=={'records','minBytes','maxBytes'} and
                num(seen['maxBytes'],1,32*1024*1024) and num(seen['minBytes'],1,seen['maxBytes']) and
                num(seen['records'],1,4096),'invalid cache record')
        present+=seen['records']
    require(present<=4096 and bool(present)==(l['status']=='OBSERVED_RECORDS'),'cache missing or fabricated sample')
    return {'diagnosticAcceptance':True,'l1Status':l['status'],'productAcceptance':False}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('receipt',type=Path)
    p.add_argument('--run',required=True);p.add_argument('--head',required=True);p.add_argument('--source-sha',required=True)
    a=p.parse_args()
    try:
        require(a.receipt.stat().st_size<32768,'receipt too long')
        d=json.loads(a.receipt.read_bytes(),object_pairs_hook=no_dupes)
        print(json.dumps(verify(d,a.run,a.head,a.source_sha),sort_keys=True))
    except (ValueError,TypeError,OSError) as e:raise SystemExit(f'DENIED: {e}')
