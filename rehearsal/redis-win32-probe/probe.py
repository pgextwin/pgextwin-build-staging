"""Wired native socket probe, never a PostgreSQL/Valkey test."""
import hashlib,json,os,pathlib,platform,re,shutil,subprocess,tempfile
P=pathlib.Path
R=P(__file__).resolve().parent
LABELS=['64-bit invalid handle', 'ephemeral loopback listener', 'local TCP client', 'reuses idle socket', 'pending data makes socket unfit', 'probe leaves data unread and reuses drained socket', 'peer orderly shutdown']
def require(ok,why):
    if not ok: raise SystemExit('DENIED: '+why)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args,cwd=None,env=None):
    r=subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True,errors='replace',timeout=120)
    if r.returncode:
        print(r.stdout);print(r.stderr)
        raise SystemExit('FAILED: '+P(args[0]).name+' exit='+str(r.returncode))
    return r.stdout.strip()
def audit(s):
    good=[x[len('PASS REAL WINSOCK '):] for x in s.splitlines() if x.startswith('PASS REAL WINSOCK ')]
    require(good==LABELS and 'FAIL REAL WINSOCK' not in s,'seven original cases in order')
def stage(n,pin,d):
    known={'redis_fdw':'https://github.com/pg-redis-fdw/redis_fdw',
           'hiredis':'https://github.com/redis/hiredis'}
    require(known[n]==pin['repository'] and all(re.fullmatch('[0-9a-f]{40}',pin[x]) for x in ('commit','tree')),'official upstream identity')
    d.mkdir()
    run('git','init','-q',cwd=d)
    run('git','config','--local','core.autocrlf','false',cwd=d)
    run('git','-c','credential.helper=','-c','protocol.file.allow=never','-c','http.followRedirects=false','fetch','--quiet','--no-tags','--depth=1',pin['repository']+'.git',pin['commit'],cwd=d,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))
    run('git','-c','core.hooksPath=NUL','checkout','--quiet','--detach','FETCH_HEAD',cwd=d)
    require(run('git','rev-parse','HEAD',cwd=d)==pin['commit'] and run('git','rev-parse','HEAD^{tree}',cwd=d)==pin['tree'],'source exact commit/tree')
    s=pin['notice']
    require(s['path'] in ('COPYING','License') and digest(d/s['path'])==s['sha256'] and run('git','rev-parse','HEAD:'+s['path'],cwd=d)==s['gitBlob'],'notice bytes and blob')
def main():
    e=os.environ
    require(os.name=='nt' and platform.machine().upper() in ('AMD64','X86_64') and e.get('RUNNER_ARCH')=='X64','Windows x64')
    require(e.get('GITHUB_REPOSITORY')=='pgextwin/pgextwin-build-staging' and e.get('GITHUB_REF')=='refs/heads/rehearsal/redis-fdw-win32-socket-probe-v1' and e.get('GITHUB_RUN_ATTEMPT')=='1' and e.get('GITHUB_EVENT_NAME')=='workflow_dispatch','manual scope')
    require(re.fullmatch('[0-9a-f]{40}',e.get('GITHUB_SHA','')) and run('git','rev-parse','HEAD',cwd=R)==e.get('GITHUB_SHA'),'candidate checkout')
    p=json.loads((R/'inputs.json').read_text(encoding='utf-8'))
    require(digest(R/'win32.patch')==p['patchSHA256'] and digest(R/'test-winsock-native.c')==p['fixtureSHA256'],'input file hash')
    require(set(p['upstream'])=={'redis_fdw','hiredis'},'two official roots')
    cl=shutil.which('cl.exe')
    require(cl is not None and shutil.which('link.exe') is not None,'MSVC environment')
    with tempfile.TemporaryDirectory(prefix='pgextwin-redis-win32-') as t:
        D=P(t)
        for n in p['upstream']: stage(n,p['upstream'][n],D/n)
        rd=D/'redis_fdw'
        run('git','apply','--check',str(R/'win32.patch'),cwd=rd)
        run('git','apply',str(R/'win32.patch'),cwd=rd)
        exe=D/'winsock-probe.exe'
        print(run(cl,'/nologo','/std:c11','/MD','/W4','/D_WIN32_WINNT=0x0A00','/I'+str(rd),'/I'+str(D),str(R/'test-winsock-native.c'),'/Fe:'+str(exe),'/link','Ws2_32.lib',cwd=D))
        raw=run(str(exe),cwd=D)
        print(raw,flush=True)
        audit(raw)
    result={'schema':'pgextwin.redis-winsock-ci-receipt/v1','sourceCommit':e['GITHUB_SHA'],'checks':7,'officialInputsVerified':2,'noticeOriginalsVerified':2,
            'postgresqlLoaded':False,'valkeyUsed':False,'binaryRetained':False,'redisFdSocketWidthVerified':True,
            'runnerImage':e.get('ImageVersion','unavailable'),'msvc':e.get('VCToolsVersion','unavailable'),'sdk':e.get('WindowsSDKVersion','unavailable')}
    print('PGEXTWIN_REDIS_WINSOCK_RECEIPT '+json.dumps(result,sort_keys=True,separators=(',',':')),flush=True)
if __name__=='__main__': main()
