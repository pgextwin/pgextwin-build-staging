#!/usr/bin/env python3
"""Pure PG test-port candidate screening for the future owned Windows route.

No netsh, socket, bind, process, network or file writes. A candidate is never
a reservation, successful startup, or an approval. The actual trusted host
must supply its independently observed local state immediately before use.
"""
import argparse
import json
from pathlib import Path

DEFAULT_DYNAMIC_EXCLUSION=(49152,65535)
EXISTING_FALLBACK=15432

def need(ok,reason):
    if not ok: raise ValueError(reason)

def port_number(x,minimum=1):
    need(type(x) is int and minimum<=x<=65535,"PORT_INTEGER_RANGE")
    return x

def intervals(xs):
    need(isinstance(xs,list),"INTERVAL_LIST_REQUIRED")
    out=[]
    for pair in xs:
        need(isinstance(pair,list) and len(pair)==2,"INTERVAL_PAIR")
        a,b=map(port_number,pair)
        need(a<=b,"INTERVAL_ORDER")
        out.append((a,b))
    return out

def end_port(start,count):
    """Convert observed dynamic start/count to inclusive interval."""
    start=port_number(start)
    need(type(count) is int and 1<=count and start+count-1<=65535,"DYNAMIC_INTERVAL_COUNT")
    return [start,start+count-1]

def in_ranges(port,ranges):
    return any(a<=port<=b for a,b in ranges)

def validate_snapshot(s):
    # Shape/number checks only: the trusted route independently establishes
    # actual Windows observation, host identity, current time and ownership.
    need(s["platform"]=="Windows" and s["family"]=="IPv4" and s["protocol"]=="TCP",
         "WINDOWS_IPV4_TCP_OBSERVATION_REQUIRED")
    d=intervals(s["dynamicIntervals"])
    need(len(d)==1,"OBSERVED_DYNAMIC_RANGE_REQUIRED")
    excluded=intervals(s["excludedIntervals"])
    used=s["localTcpPorts"]
    need(isinstance(used,list),"OBSERVED_LOCAL_TCP_PORTS_REQUIRED")
    used={port_number(x) for x in used}
    return d,excluded,used

def select(candidates,snapshot,other_owned_ports):
    need(isinstance(candidates,list) and len(candidates)>0,"DECLARED_CANDIDATES_REQUIRED")
    ports=[port_number(p,1024) for p in candidates]
    need(len(ports)==len(set(ports)),"DUPLICATE_CANDIDATES")
    need(isinstance(other_owned_ports,list),"OWNED_PORT_LIST_REQUIRED")
    owned={port_number(x,1024) for x in other_owned_ports}
    d,excluded,used=validate_snapshot(snapshot)
    checked=[];candidate=None
    for p in ports:
        reasons=[]
        if in_ranges(p,[DEFAULT_DYNAMIC_EXCLUSION]): reasons.append("DEFAULT_DYNAMIC_POLICY")
        if in_ranges(p,d): reasons.append("OBSERVED_DYNAMIC_TCP_RANGE")
        if in_ranges(p,excluded): reasons.append("OBSERVED_EXCLUDED_TCP_RANGE")
        if p in used: reasons.append("OBSERVED_LOCAL_TCP_IN_USE")
        if p in owned: reasons.append("OTHER_OWNED_PG_PORT")
        checked.append({"port":p,"reasons":reasons})
        if not reasons and candidate is None: candidate=p
    return {"status":"CANDIDATE_ONLY_NOT_RESERVED" if candidate is not None else "HOLD_PGPORT_NO_ELIGIBLE_DECLARED_CANDIDATE",
            "candidate":candidate,"checked":checked,"actualBindPerformed":False,
            "actualPortReservation":False,"actualPostgresStarted":False,"formalBindingCount":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot",type=Path,required=True)
    p.add_argument("--candidate",type=int,action="append",required=True)
    p.add_argument("--other-owned-port",type=int,action="append",default=[])
    a=p.parse_args()
    try:
        s=json.loads(a.snapshot.read_bytes())
        result=select(a.candidate,s,a.other_owned_port)
        print(json.dumps(result,sort_keys=True))
        return 0 if result["candidate"] is not None else 2
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        print(json.dumps({"status":"HOLD_PGPORT_OBSERVATION_OR_CANDIDATE_INVALID","candidate":None,
                          "actualBindPerformed":False,"actualPostgresStarted":False,"formalBindingCount":0}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
