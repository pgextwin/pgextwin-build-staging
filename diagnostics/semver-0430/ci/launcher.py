import json, os, sys, subprocess
from pathlib import Path
base=Path(sys.argv[1]);work=base/'work'
def save(name,data):
 p=work/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(data),encoding='utf8');os.replace(t,p)
save('launcher-entered.json',{'pid':os.getpid()})
r={'childStarted':False,'exitCode':None}
try:
 pw=Path(json.loads((base/'ci/host.json').read_text(encoding='utf-8-sig'))['pwsh'])
 if not pw.is_absolute() or pw.name.lower()!='pwsh.exe':raise RuntimeError('wrong host')
 with (work/'launcher.stdout').open('wb') as o,(work/'launcher.stderr').open('wb') as e:
  p=subprocess.Popen([str(pw),'-NoLogo','-NoProfile','-NonInteractive','-File',str(base/'ci/worker.ps1'),'-Base',str(base)],shell=False,cwd=work,stdout=o,stderr=e)
  r.update(childStarted=True,childPid=p.pid);save('launcher-child.json',r);r['exitCode']=p.wait()
except Exception as e:r.update(errorType=type(e).__name__,error=str(e)[:2048])
finally:save('launcher-exit.json',r)
sys.exit(0 if r['exitCode']==0 else 1)
