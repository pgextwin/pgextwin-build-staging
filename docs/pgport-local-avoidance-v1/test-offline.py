#!/usr/bin/env python3
"""Offline numeric fixtures only; no Windows commands or sockets."""
import runpy
from pathlib import Path
m=runpy.run_path(str(Path(__file__).resolve().parents[2]/"scripts/check-pgport-policy.py"))
snap={"platform":"Windows","family":"IPv4","protocol":"TCP","dynamicIntervals":[[49152,65535]],"excludedIntervals":[],"localTcpPorts":[]}
cases=[]
def choose(name,ports,expected,changes=None,owned=None):
 s={**snap,**(changes or {})}
 r=m["select"](ports,s,owned or [])
 assert r["candidate"]==expected and not r["actualBindPerformed"] and not r["actualPortReservation"]
 cases.append({"name":name,"candidate":r["candidate"],"status":r["status"]})
choose("existing_local_fallback_candidate",[15432],15432)
choose("legacy_shared_55432",[55432],None)
choose("lower_dynamic_boundary",[49152],None)
choose("upper_dynamic_boundary",[65535],None)
choose("just_below_default_boundary",[49151],49151)
choose("host_shifted_dynamic_range",[15432],None,{"dynamicIntervals":[[15000,16000]]})
choose("default_policy_retained_if_host_shifted",[55432],None,{"dynamicIntervals":[[15000,16000]]})
choose("actual_exclusion_below_default",[15432],None,{"excludedIntervals":[[15420,15440]]})
choose("actual_occupied_listener_or_connection",[15432],None,{"localTcpPorts":[15432]})
choose("another_owned_cluster",[15432],None,owned=[15432])
choose("distinct_declared_secondary_candidate",[15432,15433],15433,owned=[15432])
choose("all_declared_candidates_excluded",[15432,15433],None,{"excludedIntervals":[[15432,15433]]})
assert m["end_port"](49152,16384)==[49152,65535]
cases.append({"name":"observed_start_count_inclusive","status":"PASS"})
neg=[]
for name,fn in [("port_zero",lambda:m["select"]([0],snap,[])),
 ("port_below_existing_minimum",lambda:m["select"]([1023],snap,[])),
 ("port_above_maximum",lambda:m["select"]([65536],snap,[])),
 ("bool_not_port",lambda:m["select"]([True],snap,[])),
 ("duplicate_declared",lambda:m["select"]([15432,15432],snap,[])),
 ("no_actual_dynamic_row",lambda:m["select"]([15432],{**snap,"dynamicIntervals":[]},[])),
 ("unobserved_exclusions",lambda:m["select"]([15432],{**snap,"excludedIntervals":None},[])),
 ("invalid_interval",lambda:m["select"]([15432],{**snap,"excludedIntervals":[[15000,14999]]},[])),
 ("ipv6_not_this_route",lambda:m["select"]([15432],{**snap,"family":"IPv6"},[])),
 ("overflow_start_count",lambda:m["end_port"](65535,2))]:
 try:fn()
 except ValueError as e:neg.append({"name":name,"reason":str(e)})
 else:raise AssertionError(name)

print("PGPORT_OFFLINE_CASES",len(cases),len(neg))
