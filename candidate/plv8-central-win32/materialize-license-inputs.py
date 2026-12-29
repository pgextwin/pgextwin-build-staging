import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent

def read_blob(repo, path):
    return subprocess.check_output(["git","-C",str(repo),"cat-file","blob","HEAD:"+path])

def materialize(upstream, packaging, generated):
    pins=json.loads((HERE/"license-pins.json").read_bytes())
    if len(pins)!=25 or len({x["repositoryPath"] for x in pins})!=25:
        raise ValueError("Pinned source license roster differs")
    v8=upstream/"deps/v8-cmake"
    for r in pins:
        root=upstream if r["path"]=="COPYRIGHT" else v8
        body=read_blob(root,r["path"])
        blob=hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()
        if (blob,len(body),hashlib.sha256(body).hexdigest())!=(r["gitBlob"],r["bytes"],r["sha256"]):
            raise ValueError("Fixed source reference differs: "+r["path"])
        if r["path"]=="COPYRIGHT" and body!=(HERE/r["repositoryPath"]).read_bytes():
            raise ValueError("Static upstream COPYRIGHT differs")
        for target in (packaging,generated) if root==v8 else (packaging,):
            out=target/r["repositoryPath"]
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(body)
    return len(pins)

if __name__=="__main__":
    print("Source reference bytes verified:", materialize(*map(Path,sys.argv[1:])))
