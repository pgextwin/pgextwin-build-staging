"""Read-only Q3C byte-join regression against the pinned retained fixture set.
All comparisons and intentionally altered logical package layouts are in memory;
the output records verdicts only, never archive contents or actual build claims.
"""
import argparse,json,pathlib,copy,hashlib,io,zipfile,sys
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--candidate-root",type=pathlib.Path,required=True)
p.add_argument("--retained-root",type=pathlib.Path,required=True)
p.add_argument("--pr600-scripts",type=pathlib.Path,required=True)
p.add_argument("--pr600-lock",type=pathlib.Path,required=True)
p.add_argument("--pr600-notice",type=pathlib.Path,required=True)
p.add_argument("--join-helper",type=pathlib.Path,required=True)
a=p.parse_args()
paths={
 "q3c-source-delivery-layout-rehearsal.py":a.pr600_scripts/"q3c-source-delivery-layout-rehearsal.py",
 "q3c-corresponding-source-v3.py":a.pr600_scripts/"q3c-corresponding-source-v3.py",
 "rehearsal-lock.json":a.pr600_lock,"NOTICE.proposed.txt":a.pr600_notice,
 "q3c-source-byte-join.py":a.join_helper,
}
F={k:p.read_bytes().decode("utf-8") for k,p in paths.items()}
for name,expected in [["NOTICE.proposed.txt","0656ec886ebbf578267873dc52417d77d3c987e3"],["rehearsal-lock.json","d232853b9cf3e296294adca7402aeb65a9f24383"],["q3c-corresponding-source-v3.py","cb91b973d8c36be031dffc67fb2063ef1597d603"],["q3c-source-delivery-layout-rehearsal.py","4fd66ad59af5a6c9f86fd868a9aeb8f23388ab81"]]:
 raw=F[name].encode()
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==expected,"PR600_GIT_BLOB_DRIFT"
ns={};exec(compile(F["q3c-source-delivery-layout-rehearsal.py"],"q3c-rehearsal","exec"),ns)
h={};exec(compile(F["q3c-corresponding-source-v3.py"],"q3c-helper","exec"),h)
j={};exec(compile(F["q3c-source-byte-join.py"],"q3c-join","exec"),j)
lock=json.loads(F["rehearsal-lock.json"])
root=a.retained_root
b=a.candidate_root/"build"
notice=F["NOTICE.proposed.txt"].encode()
old_controls={p.removeprefix(ns["ROOT"]+"windows-build/") for p in lock["archive"]["oldSourceMembers"] if p.startswith(ns["ROOT"]+"windows-build/")}
excluded=set(lock["historicalControlsExcluded"])
actual={p:(b/p).read_bytes() for p in old_controls-excluded-{"scripts/q3c-corresponding-source.py"}}
edits,_=ns["prospective_control_edits"](b,lock,notice)
actual.update(edits)
actual["scripts/q3c-corresponding-source-v3.py"]=F["q3c-corresponding-source-v3.py"].encode()
actual["scripts/q3c-source-byte-join.py"]=F["q3c-source-byte-join.py"].encode()
actual[".gitattributes"]+=b"scripts/q3c-source-byte-join.py -text\n"
manifest={"schema":"pgextwin.q3c-corresponding-source/v3","upstreamCommit":lock["upstream"]["commit"],"upstreamFilesSHA256":{k.removeprefix(ns["ROOT"]+"upstream/"):v["sha256"] for k,v in lock["archive"]["oldSourceMembers"].items() if k.startswith(ns["ROOT"]+"upstream/")},"dumpRawLfSHA256":lock["dumpRawLfSHA256"],"correspondingBuildFiles":sorted(set(actual)|set(lock["productionStandardRoutesRequired"])|{"extensions/q3c/corresponding-source.json"})}
actual["extensions/q3c/corresponding-source.json"]=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
routes={p:(b/p).is_file() for p in lock["productionStandardRoutesRequired"]}
assert not any(routes.values())
exports=json.loads(actual["extensions/q3c/exports.json"])["functions"]
B={}
date="2026-12-25"
for row in lock["retainedPackages"]:
 pg=row["pg"];path=root/f"q3c-pg{pg}-samebyte-diagnostic-private"/"retained-old.zip"
 binary,src,install=ns["verify_old"](path,row,lock)
 up={k.removeprefix(ns["ROOT"]+"upstream/"):v for k,v in src.items() if k.startswith(ns["ROOT"]+"upstream/")}
 oldg={k.removeprefix(ns["ROOT"]+"generated/"):v for k,v in src.items() if k.startswith(ns["ROOT"]+"generated/")}
 g={"q3c.c":h["prepare_c"](up,exports,date),"dump.c":h["normalize"](oldg["dump.c"].replace(b"),\nQ3C_CONST(",b"),Q3C_CONST("),manifest,date),"q3c-version.h":ns["VERSION"]}
 assert g["q3c.c"].removeprefix(h["header"]("q3c.c",date))==oldg["q3c.c"];assert g["dump.c"].removeprefix(h["header"]("dump.c",date))==oldg["dump.c"]
 source=h["zip_bytes"](h["package"](manifest,actual,date,up,g))
 m=dict(binary);m[ns["SOURCE"]]=source;m["NOTICE"]=notice
 m["PACKAGE-INFO.txt"]=b"PRIVATE LAYOUT REHEARSAL - NOT A PRODUCT OR CORRESPONDING SOURCE CLAIM\r\n"+binary["PACKAGE-INFO.txt"]
 dll=binary["lib/q3c.dll"];ctx={"testOnly":True,"slotKey":f"q3c|{pg}"};fr=j["sha"](f"TEST_ONLY_FRAME_{pg}".encode());lk=j["sha"](b"TEST_ONLY_LOCK")
 ck=j["make_checkpoint"](g,up,ctx,fr,lk)
 pack=ns["make_zip"](m)
 B[pg]={"source":source,"m":m,"pack":pack,"g":g,"up":up,"dll":dll,"ctx":ctx,"fr":fr,"lk":lk,"ck":ck,"binary":binary,"oldg":oldg,"originSHA":hashlib.sha256(path.read_bytes()).hexdigest()}
print(json.dumps({"setup":len(B),"byteOrigins":[{"pg":pg,"dllSHA":j["sha"](x["dll"])} for pg,x in B.items()],"routes":routes}),flush=True)

import sys
def run(pg,**kw):
 x=B[pg]
 a={"generated":x["g"],"upstream":x["up"],"checkpoint":x["ck"],"context":x["ctx"],"frame_sha":x["fr"],"lock_sha":x["lk"],"raw_source":x["source"],"raw_package":x["pack"],"actual_dll":x["dll"],"installed_dll":x["dll"]}
 a.update(kw)
 return j["join"](h,manifest,actual,date,**a)
def variant(pg,updates=None,remove=()):
 m=dict(B[pg]["m"]);m.update(updates or {})
 for k in remove:m.pop(k)
 return ns["make_zip"](m)
def cases():
 for pg,x in B.items():
  yield (f"positive_pg{pg}",pg,{},False)
 x=B[15];q=B[16]
 for k,kw in [
 ("different_pg_final_dll",{"raw_package":variant(15,{"lib/q3c.dll":q["dll"]})}),
 ("different_pg_built_dll",{"actual_dll":q["dll"]}),
 ("different_pg_installed_dll",{"installed_dll":q["dll"]}),
 ("other_pg_whole_package",{"raw_package":q["pack"]}),
 ("coherent_other_pg_package_and_dll_roles",{"raw_package":q["pack"],"actual_dll":q["dll"],"installed_dll":q["dll"]}),
 ("package_info_from_other_pg",{"raw_package":variant(15,{"PACKAGE-INFO.json":q["m"]["PACKAGE-INFO.json"]})}),
 ("other_pg_compiler_checkpoint",{"checkpoint":q["ck"]}),
 ("generated_input_mutation",{"generated":{**x["g"],"q3c.c":x["g"]["q3c.c"]+b"\n"}}),
 ("upstream_input_mutation",{"upstream":{**x["up"],"q3c.c":x["up"]["q3c.c"]+b"\n"}}),
 ("different_frame_digest",{"frame_sha":j["sha"](b"different-test-frame")}),
 ("different_control_lock_digest",{"lock_sha":j["sha"](b"different-test-lock")}),
 ("old_source_pack",{"raw_source":x["binary"][ns["SOURCE"]]}),
 ("outer_source_swap",{"raw_package":variant(15,{ns["SOURCE"]:x["binary"][ns["SOURCE"]]})}),
 ("source_member_swap",{"raw_source":ns["make_zip"]({**h["unzip"](x["source"],8*1024**2),ns["ROOT"]+"generated/q3c.c":x["g"]["dump.c"]})}),
 ("different_generation_date",{"raw_source":h["zip_bytes"](h["package"](manifest,actual,"2026-12-24",x["up"],{"q3c.c":h["prepare_c"](x["up"],exports,"2026-12-24"),"dump.c":h["normalize"](x["oldg"]["dump.c"].replace(b"),\nQ3C_CONST(",b"),Q3C_CONST("),manifest,"2026-12-24"),"q3c-version.h":ns["VERSION"]}))}),
 ("sql_members_swapped",{"raw_package":variant(15,{"share/extension/q3c--1.6.0.sql":x["m"]["share/extension/q3c--1.7.0.sql"],"share/extension/q3c--1.7.0.sql":x["m"]["share/extension/q3c--1.6.0.sql"]})}),
 ("control_member_changed",{"raw_package":variant(15,{"share/extension/q3c.control":x["m"]["share/extension/q3c.control"]+b"\n"})}),
 ("notice_wrong",{"raw_package":variant(15,{"NOTICE":x["m"]["NOTICE"]+b"\n"})}),
 ("copying_wrong",{"raw_package":variant(15,{"LICENSE":x["m"]["LICENSE"]+b"\n"})}),
 ("extra_native_install_member",{"raw_package":variant(15,{"lib/q3c-other.dll":q["dll"]})}),
 ("extra_control_install_member",{"raw_package":variant(15,{"share/extension/q3c-other.control":x["m"]["share/extension/q3c.control"]})}),
 ("extra_uppercase_sql_install_member",{"raw_package":variant(15,{"share/extension/Q3C-OTHER.SQL":x["m"]["share/extension/q3c--2.0.6.sql"]})}),
 ("extra_uppercase_lib_directory",{"raw_package":variant(15,{"LIB/q3c-other.dll":q["dll"]})}),
 ("upstream_readme_member_changed",{"raw_package":variant(15,{"UPSTREAM-README.md":x["m"]["UPSTREAM-README.md"]+b"\n"})}),
 ("required_source_missing",{"raw_package":variant(15,remove=[ns["SOURCE"]])})
 ]:yield (k,15,kw,True)
res=[]
for name,pg,kw,negative in cases():
 try:
  result=run(pg,**kw);ok=result["status"]=="Q3C_SOURCE_AND_DLL_BYTE_JOIN_ONLY_NOT_FORMAL";reason=result["status"]
 except (ValueError,KeyError,zipfile.BadZipFile) as e:ok=False;reason=str(e)
 rec={"case":name,"pg":pg,"expectedReject":negative,"accepted":ok,"reason":reason};res.append(rec);print(json.dumps(rec),flush=True)
try:
 h["profile"](b,b/"metadata/q3c-rehearsal.json",b/"metadata/q3c-rehearsal.json","")
except (ValueError,KeyError) as e:
 res.append({"case":"historical_control_route_rejected","pg":15,"expectedReject":True,"accepted":False,"reason":str(e)});print(json.dumps(res[-1]),flush=True)
else:
 res.append({"case":"historical_control_route_rejected","pg":15,"expectedReject":True,"accepted":True,"reason":"UNEXPECTED"});print(json.dumps(res[-1]),flush=True)
print(json.dumps({"summary":{"cases":len(res),"positivesPassed":sum(not r["expectedReject"] and r["accepted"] for r in res),"negativesRejected":sum(r["expectedReject"] and not r["accepted"] for r in res),"falseAccepts":[r["case"] for r in res if r["expectedReject"] and r["accepted"]],"falseRejects":[r["case"] for r in res if not r["expectedReject"] and not r["accepted"]]}}),flush=True)
if any(r['accepted']==r['expectedReject'] for r in res):sys.exit(1)
