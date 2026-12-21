#!/usr/bin/env python3
"""No-login HTTPS availability probe only. Does not download or execute the EXE."""
import json,re,sys,urllib.error,urllib.request,time
USER_AGENT='pgextwin-F06-Publisher-Preflight/1.0 (official distribution readback)'
URL='https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64.exe'
SHA='26f260324a9e78330f8d7b2d5cac2e2aab32c6662cf38a9f11bb78f1e20315e2'
MIN_BYTES=100_000_000; MAX_BYTES=700_000_000
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def fetch(method,url,limit):
 opener=urllib.request.build_opener(NoRedirect)
 r=urllib.request.Request(url,headers={'User-Agent':USER_AGENT,'Accept-Encoding':'identity'},method=method)
 with opener.open(r,timeout=8) as response:
  if response.status!=200 or response.geturl()!=url:raise ValueError('not exact HTTPS 200')
  return (response.status,response.headers,response.read(limit+1) if method=='GET' else b'')
def proof(read=fetch):
 _,_,b=read('GET',URL+'.sha256',256)
 m=re.fullmatch(rb'([0-9A-Fa-f]{64})[ \t]+\*?postgresql-17\.12-4-windows-x64\.exe\r?\n?',b)
 if not m or m[1].decode().lower()!=SHA:raise ValueError('published EDB checksum or basename differs from audited PG17.12-4 pin')
 status,h,_=read('HEAD',URL,0)
 size=h.get('Content-Length',''); ct=h.get_content_type()
 if status!=200 or not re.fullmatch('[0-9]+',size) or not MIN_BYTES<=int(size)<=MAX_BYTES or ct not in {
  'application/octet-stream','application/x-msdownload','application/x-msdos-program','application/vnd.microsoft.portable-executable','binary/octet-stream'}:
  raise ValueError('EDB installer is not an observed 200 binary response with a plausible Content-Length')
 return dict(schema='pgextwin.f06-pg17-probe/v1',installerUrl=URL,sha256=SHA,http=status,contentLength=int(size),contentType=ct,installerDownloaded=False)
if __name__=='__main__':
 try:print(json.dumps(proof(),sort_keys=True))
 except (OSError,ValueError,urllib.error.URLError) as e:sys.exit('DENIED: EDB PG17 official endpoint not usable; no Windows jobs: '+str(e))
