"""Private in-memory retained-fixture regression; not an executable build or release route."""
import argparse,json,pathlib,copy
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--candidate-root",type=pathlib.Path,required=True)
p.add_argument("--retained-root",type=pathlib.Path,required=True)
p.add_argument("--pr600-scripts",type=pathlib.Path,required=True)
p.add_argument("--pr600-lock",type=pathlib.Path,required=True)
p.add_argument("--pr600-notice",type=pathlib.Path,required=True)
p.add_argument("--join-helper",type=pathlib.Path,required=True)
a=p.parse_args()
payload={
    "rehearsal":(a.pr600_scripts/"q3c-source-delivery-layout-rehearsal.py").read_text(),
    "helper":(a.pr600_scripts/"q3c-corresponding-source-v3.py").read_text(),
    "join":a.join_helper.read_text(),
    "lock":json.loads(a.pr600_lock.read_bytes()),
    "notice":a.pr600_notice.read_text(),
}
root=a.retained_root
ns={};exec(compile(payload["rehearsal"],"q3c-rehearsal","exec"),ns)
h={};exec(compile(payload["helper"],"q3c-helper","exec"),h)
j={};exec(compile(payload["join"],"q3c-join","exec"),j)
lock=payload["lock"]
b=a.candidate_root/"build"
notice=payload["notice"].encode()
old_controls={p.removeprefix(ns["ROOT"]+"windows-build/") for p in lock["archive"]["oldSourceMembers"] if p.startswith(ns["ROOT"]+"windows-build/")}
excluded=set(lock["historicalControlsExcluded"])
actual={p:(b/p).read_bytes() for p in old_controls-excluded-{"scripts/q3c-corresponding-source.py"}}
edits,_=ns["prospective_control_edits"](b,lock,notice)
actual.update(edits)
actual["scripts/q3c-corresponding-source-v3.py"]=payload["helper"].encode()
actual["scripts/q3c-source-byte-join.py"]=payload["join"].encode()
actual[".gitattributes"]+=b"scripts/q3c-source-byte-join.py -text\n"
manifest={"schema":"pgextwin.q3c-corresponding-source/v3","upstreamCommit":lock["upstream"]["commit"],
 "upstreamFilesSHA256":{k.removeprefix(ns["ROOT"]+"upstream/"):v["sha256"] for k,v in lock["archive"]["oldSourceMembers"].items() if k.startswith(ns["ROOT"]+"upstream/")},
 "dumpRawLfSHA256":lock["dumpRawLfSHA256"],"correspondingBuildFiles":sorted(set(actual)|set(lock["productionStandardRoutesRequired"])|{"extensions/q3c/corresponding-source.json"})}
actual["extensions/q3c/corresponding-source.json"]=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
routes={p:(b/p).is_file() for p in lock["productionStandardRoutesRequired"]}
assert not any(routes.values())
exports=json.loads(actual["extensions/q3c/exports.json"])["functions"]
results=[];neg=[];demonstrations=[]
for row in lock["retainedPackages"]:
 pg=row["pg"]; path=root/f"q3c-pg{pg}-samebyte-diagnostic-private"/"retained-old.zip"
 binary,src,install=ns["verify_old"](path,row,lock)
 upstream={k.removeprefix(ns["ROOT"]+"upstream/"):v for k,v in src.items() if k.startswith(ns["ROOT"]+"upstream/")}
 oldg={k.removeprefix(ns["ROOT"]+"generated/"):v for k,v in src.items() if k.startswith(ns["ROOT"]+"generated/")}
 # In-memory v3 candidate inputs only; old DLL is never claimed to be compiled from new C/H.
 g={"q3c.c":h["prepare_c"](upstream,exports,"2026-12-25"),
    "dump.c":h["normalize"](oldg["dump.c"].replace(b"),\nQ3C_CONST(",b"),Q3C_CONST("),manifest,"2026-12-25"),
    "q3c-version.h":ns["VERSION"]}
 assert g["q3c.c"].removeprefix(h["header"]("q3c.c","2026-12-25"))==oldg["q3c.c"]
 assert g["dump.c"].removeprefix(h["header"]("dump.c","2026-12-25"))==oldg["dump.c"]
 source=h["zip_bytes"](h["package"](manifest,actual,"2026-12-25",upstream,g))
 m=dict(binary); m[ns["SOURCE"]]=source;m["NOTICE"]=notice
 m["PACKAGE-INFO.txt"]=b"PRIVATE LAYOUT REHEARSAL - NOT A PRODUCT OR CORRESPONDING SOURCE CLAIM\r\n"+binary["PACKAGE-INFO.txt"]
 pack=ns["make_zip"](m)
 dll=binary["lib/q3c.dll"]
 # Private in-memory test labels; these are NOT an actual trusted #592 frame.
 context={"testOnly":True,"slotKey":f"q3c|{pg}"}
 fr=j["sha"](f"TEST_ONLY_FRAME_{pg}".encode());lk=j["sha"](b"TEST_ONLY_LOCK")
 ck=j["make_checkpoint"](g,upstream,context,fr,lk)
 # Simulate before/after memory comparison only, not compiler execution.
 result=j["join"](h,manifest,actual,"2026-12-25",upstream,g,ck,context,fr,lk,source,pack,dll,bytes(dll))
 assert result["status"]=="Q3C_SOURCE_AND_DLL_BYTE_JOIN_ONLY_NOT_FORMAL" and result["fixedSqlCount"]==20 and not result["actualCompileProvenByThisCheck"]
 results.append({"pg":pg,"oldArtifactId":row["artifact"]["id"],"generatedByteComparison":3,"originalUpstreamComparison":69,"oldDllJoinLayoutOnly":True,"finalActualCompileProven":False})
 if pg==15:
  changed=bytearray(dll);changed[-1]^=1
  changed_pack=ns["make_zip"]({**m,"lib/q3c.dll":bytes(changed)})
  # Show the missing comparison in #600 v3 pure source checker.
  assert h["inspect_final"](changed_pack,source,manifest,actual,"2026-12-25",upstream,g)["status"]=="SOURCE_PACKAGE_MATCH_ONLY_NOT_FORMAL"
  demonstrations.append("v3_source_check_only_accepts_dll_byte_change")
  wrong_g={**g,"q3c.c":g["q3c.c"]+b"\n"}
  wrong_up={**upstream,"q3c.c":upstream["q3c.c"]+b"\n"}
  wrong_ck=copy.deepcopy(ck);wrong_ck["context"]={"testOnly":True,"slotKey":"q3c|19"}
  def run_join(aa=g,uu=upstream,cc=ck,rr=source,pp=pack,dd=dll,ii=dll,ff=fr,ll=lk):
   return j["join"](h,manifest,actual,"2026-12-25",uu,aa,cc,context,ff,ll,rr,pp,dd,ii)
  def reject_join(name,fn):
   try:fn()
   except (ValueError,KeyError) as e:neg.append({"test":name,"reason":str(e).strip("'")})
   else:raise AssertionError("NEGATIVE_ACCEPTED "+name)
  reject_join("changed_generated_compile_input", lambda:run_join(aa=wrong_g))
  reject_join("changed_upstream_compile_input", lambda:run_join(uu=wrong_up))
  reject_join("other_slot_checkpoint",lambda:run_join(cc=wrong_ck))
  reject_join("different_frame",lambda:run_join(ff=j["sha"](b"different")))
  reject_join("different_control_lock",lambda:run_join(ll=j["sha"](b"different")))
  reject_join("changed_final_dll",lambda:run_join(pp=changed_pack))
  reject_join("changed_installed_dll",lambda:run_join(ii=bytes(changed)))
  reject_join("changed_build_dll",lambda:run_join(dd=bytes(changed)))
  reject_join("wrong_nested_source",lambda:run_join(rr=binary[ns["SOURCE"]]))
  reject_join("source_absent_in_final",lambda:run_join(pp=ns["make_zip"]({k:v for k,v in m.items() if k!=ns["SOURCE"]})))
  reject_join("historical_control_route_rejected",lambda:h["profile"](b,b/"metadata/q3c-rehearsal.json",b/"metadata/q3c-rehearsal.json",""))
print(json.dumps({"status":"FIVE_PRIVATE_BYTE_JOIN_FIXTURES_ONLY","runs":results,"negatives":neg,"priorGapDemonstrated":demonstrations,"actualStandardRouteExists":routes,"actualTrustedFrame":False,"actualWindowsCompileOrSourceCorrespondence":0,"formalBindingCount":0},sort_keys=True))
