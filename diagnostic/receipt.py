"""Allowlisted fixed-scope records only. No path, username, raw stderr or environment leakage."""
import json, re, sys
from pathlib import Path
from guard import strict_json, REPO, REF, HEX40, HEX64, STAMP
CASES = ("idle", "cpu-only", "warm-file-read", "buffered-file-write", "flush",
         "unbuffered-file-read", "unbuffered-file-write", "tcp-loopback")
FIELDS = ("readOps","writeOps","otherOps","readTransferBytes","writeTransferBytes","otherTransferBytes")
LIMIT = 64000
MAX, SQLMAX = (1<<64)-1, (1<<63)-1
PAYLOAD = dict.fromkeys(CASES,0)
for c in (2,3,5,6): PAYLOAD[CASES[c]]=65536*32
PAYLOAD["tcp-loopback"]=4096*32
EXACT_META=dict(schema="pgextwin.kcache-io-self/v2",repo=REPO,repoId="1504524330",attempt="1",ref=REF,
                runner="windows-2022",machine="AMD64/PE32+",
                linkImports=["GetProcessIoCounters","GetProcessTimes","QueryProcessCycleTime","GetTokenInformation"],
                lifecycle=dict(taskRemoved=True,processExited=True,workspaceRemoved=True),
                exeMediumLabelVerifiedBefore=True,exeMediumLabelVerifiedAfter=True,stageDaclPreserved=True,productAcceptance=False,legacySqlUnchanged=True,etwExecuted=False,postgresExecuted=False,
                additionalChargeVerified=False)
META_RULES=dict(run=r"[1-9][0-9]{5,14}",commit=HEX40.pattern,tree=HEX40.pattern,sourceSha256=HEX64.pattern,exeSha256=HEX64.pattern,
                runnerImageVersion=r"[0-9a-zA-Z._-]{1,60}",msvc=r"14\.[0-9]{2}\.[0-9]{4,6}",sdk=r"10\.0\.[0-9]{4,6}\.0")
LOCAL_TOKEN=dict(localService=True,notElevated=True,primaryToken=True,administratorsGroupAbsent=True)
ROW=("case","pid","observerPid","integrityRid","qpcFrequency","fixtureErrorDomain","fixtureError","fixtureBytes","before","after")
SAMPLE=("ioWinError","cycleWinError","created100ns","qpcBegin","qpcEnd","cycles","io")

def n(v,l=0,h=MAX): return type(v) is int and l<=v<=h
def same(a,b):
    if type(a) is not type(b): return False
    if type(b) is dict: return set(a)==set(b) and all(same(a[k],v) for k,v in b.items())
    if type(b) is list: return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b

def verify(meta,rows):
    if set(meta)!=set(EXACT_META)|set(META_RULES)|{"preflight"} or any(not same(meta[k],v) for k,v in EXACT_META.items()):
        raise ValueError("metadata field or scope")
    if any(type(meta[k]) is not str or not re.fullmatch(p,meta[k]) for k,p in META_RULES.items()):
        raise ValueError("metadata identity")
    f=meta["preflight"]
    if type(f) is not dict or set(f)!={"checkedUtc","preflightSha256"} or not STAMP.fullmatch(f["checkedUtc"]) or not HEX64.fullmatch(f["preflightSha256"]):
        raise ValueError("preflight metadata")
    if len(rows)!=8: raise ValueError("fixture count")
    out={}; identity=set()
    for wanted,r in zip(CASES,rows):
        if type(r) is not dict or set(r)!=set(ROW)|set(LOCAL_TOKEN) or r["case"]!=wanted or not same({k:r[k] for k in LOCAL_TOKEN},LOCAL_TOKEN):
            raise ValueError("fixture shape/token")
        if not n(r["pid"],1,(1<<32)-1) or not same(r["observerPid"],r["pid"]) or not n(r["integrityRid"],0x2000,0x2fff) or not n(r["qpcFrequency"],1) or not n(r["fixtureError"],0,(1<<32)-1) or not n(r["fixtureBytes"],0,PAYLOAD[wanted]):
            raise ValueError("fixture scalar")
        if r["fixtureErrorDomain"]!=("WSA" if wanted=="tcp-loopback" else "Win32"):
            raise ValueError("fixture status domain")
        a,b=r["before"],r["after"]
        for s in (a,b):
            if type(s) is not dict or set(s)!=set(SAMPLE) or not all(n(s[k]) for k in SAMPLE[:-1]) or type(s["io"]) is not list or len(s["io"])!=6 or not all(n(x) for x in s["io"]):
                raise ValueError("counter shape")
            if s["created100ns"]: identity.add((r["pid"],s["created100ns"],r["qpcFrequency"]))
        delta=[v-u for u,v in zip(a["io"],b["io"])]
        result={"state":"LOGICAL_ONLY","io":None,"cycles":None}
        if r["fixtureError"]: result["state"]="FIXTURE_UNAVAILABLE"
        elif r["fixtureBytes"]!=PAYLOAD[wanted]: result["state"]="SHORT_FIXTURE"
        elif a["ioWinError"] or b["ioWinError"]: result["state"]="PROCESS_QUERY_ERROR"
        elif a["created100ns"]!=b["created100ns"] or not a["created100ns"]: result["state"]="CREATION_UNAVAILABLE"
        elif not 0<a["qpcBegin"]<=a["qpcEnd"]<=b["qpcBegin"]<=b["qpcEnd"]: result["state"]="QPC_NOT_ORDERED"
        elif any(x<0 for x in delta): result["state"]="COUNTER_DECREASE"
        elif any(x>SQLMAX for x in delta): result["state"]="COUNTER_RANGE"
        else:
            result["io"]=dict(zip(FIELDS,delta))
            cycle=b["cycles"]-a["cycles"]
            if not (a["cycleWinError"] or b["cycleWinError"]) and 0<=cycle<=SQLMAX: result["cycles"]=cycle
        out[wanted]=result
    if len(identity)!=1: raise ValueError("fixture process identity")
    def grew(case,field):
        a,b=out[case]["io"],out["idle"]["io"]
        return None if None in (a,b) else a[field]>b[field]
    metrics=dict(warmReadGrew=grew("warm-file-read","readTransferBytes"),
                 writeGrew=grew("buffered-file-write","writeTransferBytes"),
                 loopbackByField={f:grew("tcp-loopback",f) for f in FIELDS})
    complete=(all(x["state"]=="LOGICAL_ONLY" for x in out.values()) and metrics["warmReadGrew"] is True and metrics["writeGrew"] is True)
    return dict(meta=meta,observations=rows,results=out,metrics=metrics,
                decision="OBSERVED_LOGICAL_DIAGNOSTIC" if complete else "PARTIAL_SAFE_OBSERVATIONS",
                oldIoSqlCols={"plan_reads":None,"plan_writes":None,"exec_reads":None,"exec_writes":None},
                physicalIoProven=False)

def main():
    meta=strict_json(Path(sys.argv[1]).read_bytes())
    raw=sys.stdin.read(LIMIT+1)
    if len(raw)>LIMIT: raise ValueError("bounded")
    out=verify(meta,[strict_json(line) for line in raw.splitlines() if line])
    with Path(sys.argv[2]).open("x",encoding="utf-8",newline="\n") as f:
        f.write(json.dumps(out,separators=(",",":"),ensure_ascii=True)+"\n")
    print("IO_OBSERVATIONS_ACCEPTABLE_FORMAT_ONLY",out["decision"])
if __name__=="__main__":
    try: main()
    except Exception: sys.exit("IO_OBSERVATIONS_DENIED")
