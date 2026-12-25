#!/usr/bin/env python3
"""Fixed #592 seq11-28 planned private build input preparation.
Preflight is a planned fixed Git descriptor, never a retained-source archive
or actual checkout. Each fixed slot must have its own genuine approval.
No dispatch, formal operation, provider download, or consumer execution.
"""
import argparse,hashlib,importlib.util,json,pathlib,re,subprocess,sys,io,zipfile,os,struct
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
PINS={
 "pg_cron|16":{"sequence":11,"extension":"pg_cron","repository":"citusdata/pg_cron","ref":"v1.6.8","version":"1.6.8",
  "source_commit":"5cedfa472ccc83567aa23ec645925ed8489a7797","manifest":[4245,"cace83c37b8d0f1b54219776e9534c29786f4d5e2077bf32b90d76dfa17b3ae6"],
  "licenseFiles":{"licenses/LICENSE":[918,"fd950845858277c0bf4346d45e2e185238a0529fbd2a946c6dd847456e71a9c9"],
   "licenses/VIXIE-CRON-NOTICE.txt":[806,"a4d6f94b48118e33cb782973224db15031dc77b0c56fb3540e3b2093be5d8501"],
   "licenses/UC-BERKELEY-BITSTRING-NOTICE.txt":[952,"dab4a38f33fc1811c1821e80b69713adf2a2d2aad4feb4a46dfc8cbc612cb7a5"],
   "licenses/THIRD-PARTY-SOURCES.json":[1686,"d851a69691bd7d3e6215318c89694045df89c44ec4891740db8075dac659b235"]}},
 "pgfr_record|16":{"sequence":20,"extension":"pgfr_record","repository":"neptunestation-com/pg_flight_recorder","ref":"v2.32.1","version":"2.32.1",
  "source_commit":"9510407846835cf38152fc5abc93485c006aeb9d","manifest":[3263,"00a86bd40dcc2f0aef9335ac0a02e77d4f249d0d270dcf569c61b8df19d2cc43"],
  "licenseFiles":{"licenses/LICENSE":[11308,"ae699c0674b9fab11aee65fdd7a17884d582bf5540dc9dd3fa80914411b6d33e"],"licenses/NOTICE":[168,"7226a2f540b8b2b2fee46f5c696567e3e718ba4aeb32248de9889395a6504b84"]}}
}
CRON="pg_cron|16"; RECORD="pgfr_record|16"
BIGM_SLOTS=("pg_bigm|15",)
BIGM_ADAPTER=[3686,"55f764eba60702e473911a579202abed595d9be1d2d0081864b020d02f38c36f"]
BIGM_CMAKE=[1640,"dbe487aca46343e7164aed496c43df0147e79450bf3cebfc775eb17924261afa"]
BIGM_DEF=[284,"90207987f9078741827628d39243b81b62a3987c25a313ef866d7e438e2f788b"]
PINS[BIGM_SLOTS[0]]={"sequence":37,"extension":"pg_bigm","repository":"pgbigm/pg_bigm","ref":"v1.2-20261118","version":"1.2",
    "source_commit":"a372ba66e192bc2cdc9dfe6e482d167fecc9a1c2","manifest":[2950,"102488cab2f7daea16d0c928cfc6bc877cb2c9a9cd9327c9603c8fe8230e9888"],
    "licenseFiles":{"licenses/LICENSE":[1221,"024c2eeae559dd6976d3d2c07353d38ccaccefdca10c7453c151bba353bafbd1"]}}
HINT_SLOTS=("pg_hint_plan|17","pg_hint_plan|18","pg_hint_plan|19")
HINT_ADAPTER=[12709,"91384d67744e29be49d96a2dce24c5697818c07c5734f6e112d9dcc12a89d42c"]
HINT_UPSTREAM={
    17:("REL17_1_7_2","1.7.2","05d080bf80d7b97bf5401a865d9fefd15b7b4c16"),
    18:("REL18_1_8_1","1.8.1","9a3f851e1993d6728a9707956dabfcf22cc35b38"),
    19:("REL19_1_9_0","1.9.0","4d3e9164dc2dc1b10dfe0c5e7a3cfe7983a8688d")}
HINT_WINFLEX_ARCHIVE=[1042625,"39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505"]
HINT_WINFLEX_EXE=[569344,"d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46"]
for sequence,slot in enumerate(HINT_SLOTS,34):
    major=int(slot.split("|")[1]);ref,version,commit=HINT_UPSTREAM[major]
    license_path="licenses/pg19/COPYRIGHT.postgresql" if major==19 else "licenses/pg17_18/COPYRIGHT.postgresql"
    license_fact=[1103,"2f143afce841d45d35f68b97c3dae0acb1c3bedd2d47c2cb8797f35eb0236f95"] if major==19 else [1299,"6c536676501743ccbeaa5a1a592f02e207fd4c66941b21998603ca7b2c9f3322"]
    PINS[slot]={"sequence":sequence,"extension":"pg_hint_plan","repository":"ossc-db/pg_hint_plan","ref":ref,"version":version,
      "source_commit":commit,"manifest":[11316,"befec09f7f16715a5464b97d5823c6e01137d5d5a8faf36afd00439e77096a89"],
      "licenseFiles":{"licenses/COPYRIGHT":[1593,"38a7a9f16b904754336aa9d9b10d1cd317f9392c84b185b4b393ef7afcc2ebc9"],
        license_path:license_fact,"licenses/FLEX-COPYING":[1855,"97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273"]}}
HTTP_SLOTS=("http|16","http|15","http|17","http|18","http|19")
HTTP_ADAPTER=[30785,"19d69601fe5e21cc818624cdc54da814432a96de01db24192dce38c0b92bc691"]
HTTP_PATCH=[5934,"045896246a23c7786c30b42fd6034ebee57f5554867390d1182d268cb4940bd4"]
CURL_URL="https://github.com/curl/curl/releases/download/curl-8_24_0/curl-8.24.0.tar.gz"
CURL_SHA="879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4"
CURL_BYTES=4534211
CURL_COPYING_SHA="82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681"
for sequence,slot in enumerate(HTTP_SLOTS,29):
    PINS[slot]={"sequence":sequence,"extension":"http","repository":"pramsey/pgsql-http","ref":"v1.7.2","version":"1.7.2",
      "source_commit":"ee52345b5929f63a3871685f85974f34b5fa8508","manifest":[4350,"d1415507ca6106642f5b320857555ae29f07b12dd212b057c93198e1ffc4904c"],
      "licenseFiles":{"licenses/LICENSE":[1083,"7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7"],
        "licenses/LICENSE-curl":[1088,CURL_COPYING_SHA],
        "licenses/CURL-8.24.0-ISC-INET-NTOP":[868,"6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf"],
        "licenses/CURL-8.24.0-ISC-INET-PTON":[854,"ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57"]}}
ROARING_SLOTS=("roaringbitmap|16","roaringbitmap|15","roaringbitmap|17","roaringbitmap|18","roaringbitmap|19")
ROARING_ADAPTER=[7526,"8e874c16efe1e2d1bf8c5d656958d797cd7cd051224145444e85a56a8ebb817e"]
ROARING_PATCH=[2388,"3911cb0edc59ed7b7fa04f235198da8113699d8cec7ba148bf33c2bcbb453923"]
ROARING_SOURCES=("roaring_buffer_reader.c","roaringbitmap.c","roaring_group_by_source.c","roaring64_buffer_reader.c","roaringbitmap64.c","roaring64_group_by_source.c")
ROARING_TRACKED=ROARING_SOURCES+("roaring.c","roaring.h")
# Exactly the selected #584 Windows recipe, not the entire proposal-only #528.
for sequence,slot in enumerate(ROARING_SLOTS,24):
    PINS[slot]={"sequence":sequence,"extension":"roaringbitmap","repository":"ChenHuajun/pg_roaringbitmap","ref":"v1.3.0","version":"1.3.0",
      "source_commit":"9183dc7eb8a15c06541f10ec8a9039c94b282167","manifest":[4227,"ad9fbf65f2a70e50b4b4837eff72d44518f1384289057fa58298993dcd14df07"],
      "licenseFiles":{"licenses/LICENSE":[11357,"b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"],
        "licenses/CROARING-5.2.2-LICENSE":[12609,"f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411"],
        "licenses/CROARING-ISADETECTION-BSD-NOTICE":[2317,"204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a"]}}
RECORD_SLOTS=(RECORD,"pgfr_record|15","pgfr_record|17","pgfr_record|18")
for sequence,slot in enumerate(RECORD_SLOTS[1:],21):
    PINS[slot]={**PINS[RECORD],"sequence":sequence}
ANALYZE_SLOTS=("pgfr_analyze|16","pgfr_analyze|15","pgfr_analyze|17","pgfr_analyze|18")
ANALYZE_ADAPTER=[4453,"d5129c77140c466eb9bcaa4ab2ef8b08906e0fe66dcc2289a93d9cb064712367"]
for sequence,slot in enumerate(ANALYZE_SLOTS,38):
    PINS[slot]={**PINS[RECORD],"extension":"pgfr_analyze","manifest":[3308,"1a347ff41a3d0879e0f97ee60a77937f527b5243b7fb74dd6e09af6b26854b29"],"sequence":sequence}
PARTMAN="pg_partman|16"
PARTMAN_SLOTS=(PARTMAN,"pg_partman|15","pg_partman|17","pg_partman|18","pg_partman|19")
PARTMAN_ADAPTER=[6420,"0b9bbd0c3f87f5c9a6201e0a3632392cf9fa25a52a50b8f31dae6b022dd0bdea"]
# Five exact selected build recipes share the fixed source and selected adapter.
# PG19 is a generation-comparison slot, not a consumer bridge provider.
for sequence,slot in enumerate(PARTMAN_SLOTS,15):
    PINS[slot]={"sequence":sequence,"extension":"pg_partman","repository":"pgpartman/pg_partman","ref":"v5.5.1","version":"5.5.1",
      "source_commit":"e0a6c384a6c77846d2560f9251089339c9637814","manifest":[3073,"e4a3f001d4ad102a96c5a31d478e2f6bf3e249cf8d7e6a62c6dab300a6833f5c"],
      "licenseFiles":{"licenses/LICENSE":[1201,"657cd7bde17fc758e47824280a7ccb9bc7d44067e3f3790c2ef4b07e8a04223a"]}}
# Same fixed upstream release and exact candidate notice input bytes in all
# four #592 build-compare provider slots. Record16 artifact authority remains
# bound to CRON above; these additions do not authorize any artifact read.
CRON_SLOTS=(CRON,"pg_cron|15","pg_cron|17","pg_cron|18")
for sequence,slot in enumerate(CRON_SLOTS[1:],12):
    PINS[slot]={**PINS[CRON],"sequence":sequence}
SDK_SHA="0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96"
SDK_URL="https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip"
PROVIDER_SDK_PINS={
  15:("https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip","7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911"),
  16:(SDK_URL,SDK_SHA),
  17:("https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip","a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"),
  18:("https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip","c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347"),
  19:("https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip","f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80")}
SELECTED_SDK={"count":14,"rosterSha256":"cb4811181c46eb2f100397784761e8ce4786b8f33d552bf2fdb36687a1e02de6"}
RECORD_SDK_SELECTIONS={
  15:{"count":14,"rosterSha256":"44a54eec2f68449a55d91c2075f6c13abd008bccb147b52253a808917ef419c1"},
  16:SELECTED_SDK,
  17:{"count":15,"rosterSha256":"4f21991a0729ac24d43bfa8d24f6bedac8a96100d862621ac039d04afd4ce95e"},
  18:{"count":16,"rosterSha256":"949b472dd42bd2eccc9995ee26d29b7c0abd2c88568c9438a39097a17f69492e"}}
CRON_SCOPES={15:"build-final-pg-cron-pg15-20-private-compare-v1",16:"build-final-pg-cron-pg16-16-private-compare-v1",17:"build-final-pg-cron-pg17-12-private-compare-v1",18:"build-final-pg-cron-pg18-7-private-compare-v1"}
def record_contract(slot):
    need(slot in RECORD_SLOTS,"EXACT_RECORD_BUILD_SLOT")
    major=int(slot.split("|")[1])
    return major,"pg_cron|"+str(major),PROVIDER_SDK_PINS[major][1],RECORD_SDK_SELECTIONS[major]
def need(ok,code):
    if not ok:raise ValueError(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def fact(raw):return {"bytes":len(raw),"sha256":sha(raw)}
def pair(raw):return [len(raw),sha(raw)]
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def parse(raw):
    def pairs(items):
        result={}
        for k,v in items:
            need(k not in result,"DUPLICATE_BRIDGE_INPUT");result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=pairs)
def local(p):
    need(p.is_file() and not p.is_symlink() and not getattr(p.lstat(),"st_file_attributes",0)&0x400,"BRIDGE_REGULAR_FILE")
    return p.read_bytes()
def mod(p):
    spec=importlib.util.spec_from_file_location(p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def route(slot):
    need(slot in PINS,"BRIDGE_FIRST_FIXED_SLOT")
    p=PINS[slot];major=int(slot.split("|")[1]);url,sdksha=PROVIDER_SDK_PINS[major]
    mode=("SAME_RUN_PINNED_CRON"+str(major)+"_SOURCE" if slot in CRON_SLOTS else
          "SAME_RUN_PINNED_PARTMAN"+str(major)+"_SOURCE" if slot in PARTMAN_SLOTS else
          "SAME_RUN_PINNED_ROARING"+str(major)+"_SOURCE" if slot in ROARING_SLOTS else
          "SAME_RUN_PINNED_HTTP"+str(major)+"_SOURCE_AND_CURL" if slot in HTTP_SLOTS else
          "SAME_RUN_PINNED_BIGM15_SOURCE" if slot in BIGM_SLOTS else
          "SAME_RUN_PINNED_HINT"+str(major)+"_SOURCE_AND_WINFLEX" if slot in HINT_SLOTS else
          "SAME_RUN_PINNED_ANALYZE"+str(major)+"_SOURCE_AND_CRON_RECORD_ARTIFACTS_RUNTIME" if slot in ANALYZE_SLOTS else
          "SAME_RUN_PINNED_PGFR_RECORD"+str(major)+"_SOURCE_AND_CRON_PROVIDER")
    return {"slot":slot,"sequence":p["sequence"],"extension":p["extension"],"major":major,"mode":mode,
            "source_url":"https://github.com/"+p["repository"]+".git","source_commit":p["source_commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":sdksha,"needsWinflex":slot in HINT_SLOTS}
def planned_reference(root,slot):
    need(slot in PINS,"EXACT_BRIDGE_FIRST_SOURCE_SLOT")
    p=PINS[slot];ext=root/"build/extensions"/p["extension"]
    raw=local(ext/"extension.json");need(pair(raw)==p["manifest"],"EXACT_BRIDGE_CANDIDATE_MANIFEST")
    m=parse(raw)
    expected_upstream={"ref":p["ref"],"version":p["version"],"commit":p["source_commit"]}
    if slot in HINT_SLOTS:
        major=slot.split("|")[1]
        need(m["upstream"]["repository"]==p["repository"] and m["upstream"]["perPostgresql"][major]==expected_upstream,"EXACT_HINT_PER_MAJOR_SOURCE_MANIFEST")
        license_rows=m["license"]["perPostgresql"][major]
    else:
        need(m["upstream"]=={"repository":p["repository"],**expected_upstream},"EXACT_BRIDGE_SOURCE_MANIFEST")
        license_rows=m["license"]["files"]
    need(m["name"]==p["extension"] and m["license"]["verifyAgainstUpstream"] is True,"EXACT_BRIDGE_SOURCE_MANIFEST")
    obs={}
    for v in license_rows:
        name=v["repositoryPath"];b=local(ext/name)
        need(name in p["licenseFiles"] and pair(b)==p["licenseFiles"][name],"EXACT_BRIDGE_NOTICE_INPUT_BYTES")
        obs[name]={"origin":v.get("origin","upstream"),**fact(b)}
    if slot in HINT_SLOTS:
        name="licenses/FLEX-COPYING";raw_license=local(ext/name)
        need(pair(raw_license)==p["licenseFiles"][name] and any(x["source"]=="packaging" and x["path"]==name and x["destination"]=="LICENSES/FLEX-COPYING" for x in m["packaging"]["perPostgresql"][slot.split("|")[1]]["files"]),"EXACT_HINT_FLEX_NOTICE")
        obs[name]={"origin":"packaging",**fact(raw_license)}
    need(set(obs)==set(p["licenseFiles"]),"EXACT_BRIDGE_NOTICE_INPUT_SET")
    ref={"schema":"pgextwin.bridge-first.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
      "slot":slot,"sourceGitUrl":"https://github.com/"+p["repository"]+".git","sourceCommit":p["source_commit"],
      "candidateManifest":fact(raw),"noticeInputRoster":obs,"actualGitCheckoutVerified":False,
      "sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
    if slot in ANALYZE_SLOTS:
        adapter=local(ext/"adapter.ps1")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==ANALYZE_ADAPTER and m["build"]["distribution"]=="sql-only","EXACT_SELECTED_ANALYZE_SQL_ADAPTER")
        ref["candidateAdapter"]=fact(adapter)
    elif slot in PARTMAN_SLOTS:
        adapter=local(ext/"adapter.ps1")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==PARTMAN_ADAPTER,"EXACT_SELECTED_PARTMAN_ADAPTER_BYTES")
        ref["candidateAdapter"]=fact(adapter)
    elif slot in ROARING_SLOTS:
        adapter=local(ext/"adapter.ps1");patch=local(ext/"patches/win32-msvc-compat.patch")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==ROARING_ADAPTER and pair(patch)==ROARING_PATCH,"EXACT_SELECTED_ROARING_ADAPTER_PATCH_BYTES")
        ref["candidateAdapter"]=fact(adapter);ref["candidatePatch"]=fact(patch)
    elif slot in HTTP_SLOTS:
        adapter=local(ext/"adapter.ps1");patch=local(ext/"patches/win32-msvc-compat.patch")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==HTTP_ADAPTER and pair(patch)==HTTP_PATCH and
             m["build"]["toolchain"]=={"kind":"http-curl-local-original","version":"8.24.0"},"EXACT_HTTP_LOCAL_ADAPTER_PATCH")
        ref["candidateAdapter"]=fact(adapter);ref["candidatePatch"]=fact(patch)
    elif slot in HINT_SLOTS:
        adapter=local(ext/"adapter.ps1")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==HINT_ADAPTER and
             m["build"]["toolchain"]=={"kind":"pg-hint-plan-local-original","winFlexVersion":"2.5.24","coreSourceMode":"pinned-exact-pg-config"},"EXACT_HINT_LOCAL_ADAPTER")
        ref["candidateAdapter"]=fact(adapter)
    elif slot in BIGM_SLOTS:
        adapter=local(ext/"adapter.ps1");cmake=local(ext/"packaging/CMakeLists.txt");definition=local(ext/"packaging/pg_bigm.def")
        need(m["adapter"]["path"]=="adapter.ps1" and pair(adapter)==BIGM_ADAPTER and pair(cmake)==BIGM_CMAKE and pair(definition)==BIGM_DEF,"EXACT_SELECTED_BIGM_RECIPE")
        ref["candidateAdapter"]=fact(adapter);ref["candidateCMake"]=fact(cmake);ref["candidateExportDefinition"]=fact(definition)
    return ref
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"PLANNED_BRIDGE_SOURCE_REFERENCE_MISMATCH")
    return obj
def notice_reference(root,source,notice,slot):
    obs=source_reference(root,source,slot)["noticeInputRoster"]
    need(notice["members"]==obs and notice["slot"]==slot and notice["sourceCommit"]==PINS[slot]["source_commit"] and notice["actualFinalZipClosure"] is False,"EXACT_BRIDGE_NOTICE_INPUT_ROSTER")
    return obs
def verify_git_tree(up,commit,git,*,timeseries_readme_pointer=False):
    # Only v0.2.1 timeseries has this observed Git README symlink. The
    # checkout is deliberately configured to materialize its target text,
    # not a filesystem link; the packaging input remains doc/timeseries.md.
    need(not timeseries_readme_pointer or commit=="b2ea4cf7289b39df1874cc13a671eb7e0c7e4f1b","EXACT_TIMESERIES_README_POINTER_COMMIT")
    need(git(up,"rev-parse","HEAD").strip().decode()==commit and git(up,"cat-file","-t",commit).strip()==b"commit" and git(up,"status","--porcelain","--untracked-files=all")==b"","ACTUAL_BRIDGE_FIXED_GIT_HEAD")
    tree=git(up,"rev-parse",commit+"^{tree}").strip().decode()
    need(re.fullmatch("[a-f0-9]{40}",tree) is not None,"ACTUAL_BRIDGE_GIT_TREE")
    roster={};fold=set();pointer_seen=False;target_seen=False
    for row in git(up,"ls-tree","-r","-z","--full-tree",commit).split(b"\0"):
        if not row:continue
        header,name=row.split(b"\t",1);mode,kind,blob=header.split()
        n=name.decode("utf-8");parts=n.split("/")
        pointer=(timeseries_readme_pointer and n=="README.md" and mode==b"120000" and blob==b"94745576ed6f58603e6d25092e66d6faf915fa4d")
        need((mode in (b"100644",b"100755") or pointer) and kind==b"blob" and re.fullmatch(b"[a-f0-9]{40}",blob) is not None and all(v and v not in (".","..") for v in parts) and not any(c in n for c in '\\:*?"<>|\0') and n.casefold() not in fold,"BRIDGE_GIT_REGULAR_MEMBER_REQUIRED")
        fold.add(n.casefold());f=up/n
        need(f.resolve().is_relative_to(up.resolve()),"BRIDGE_GIT_MEMBER_PATH")
        raw=local(f)
        expected=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest().encode()
        need(blob==expected and git(up,"cat-file","blob",blob.decode())==raw,"ACTUAL_BRIDGE_GIT_BLOB_BYTES")
        roster[n]={"gitBlob":blob.decode(),**fact(raw)}
        if pointer:
            need(raw==b"doc/timeseries.md","EXACT_TIMESERIES_README_POINTER_BYTES")
            roster[n].update(gitMode="120000",checkoutRepresentation="PLAIN_GIT_LINK_TARGET_TEXT")
            pointer_seen=True
        if timeseries_readme_pointer and n=="doc/timeseries.md":
            target_seen=mode==b"100644" and blob==b"bea920fe514c7cbaa907af39b807064b44d8224f"
    need(not timeseries_readme_pointer or (pointer_seen and target_seen),"EXACT_TIMESERIES_REGULAR_README_TARGET")
    need(roster,"BRIDGE_NONEMPTY_GIT_TREE")
    return tree,roster
def acquire_source(root,work,prior,slot,git):
    r=route(slot);source_reference(root,prior,slot)
    up=work/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet")
    git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",r["source_url"],r["source_commit"],timeout=180)
    git(up,"checkout","--quiet","--detach",r["source_commit"])
    tree,roster=verify_git_tree(up,r["source_commit"],git)
    ext=root/"build/extensions"/r["extension"];m=parse(local(ext/"extension.json"))
    for v in (m["license"]["perPostgresql"][slot.split("|")[1]] if slot in HINT_SLOTS else m["license"]["files"]):
        if "upstreamPath" in v:
            n=v["upstreamPath"];need(n in roster and local(up/n)==local(ext/v["repositoryPath"]),"ACTUAL_BRIDGE_UPSTREAM_LICENSE_BYTES")
    # Existing adapter/packager inputs must come from observed checkout; no
    # prior binary ZIP or retained-package README substitutes for source.
    required=({"README.md","Makefile.win","pg_cron.control","LICENSE"} if slot in CRON_SLOTS else
              {"README.md","LICENSE.txt","pg_partman.control","src/pg_partman_bgw.c"} if slot in PARTMAN_SLOTS else
              set(ROARING_TRACKED)|{"README.md","LICENSE","roaringbitmap.control"} if slot in ROARING_SLOTS else
              {"README.md","LICENSE.md","http.c","http.control"} if slot in HTTP_SLOTS else
              {"README.md","LICENSE","bigm_op.c","bigm_gin.c","pg_bigm.control","pg_bigm--1.0--1.1.sql","pg_bigm--1.1--1.2.sql","pg_bigm--1.2.sql"} if slot in BIGM_SLOTS else
              {"README.md","COPYRIGHT","COPYRIGHT.postgresql","pg_hint_plan.c","pg_hint_plan.control","query_scan.l"} if slot in HINT_SLOTS else
              {"README.md","LICENSE","NOTICE","pgfr_analyze/extension.control","pgfr_analyze/install.sql"} if slot in ANALYZE_SLOTS else
              {"README.md","LICENSE","NOTICE","pgfr_record/extension.control","pgfr_record/install.sql"})
    need(required<=set(roster),"ACTUAL_BRIDGE_SOURCE_INPUTS")
    observed={"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","gitOrigin":r["source_url"],"actualCommit":r["source_commit"],
      "actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(canon(roster)),
      "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"retainedSourceArchiveSha256":None,
      "actualGitCheckoutVerified":True,"actualUpstreamReadme":roster["README.md"],"formalBindingCount":0}
    if slot in ROARING_SLOTS:
        observed["roaringTrackedPreimages"]={name:roster[name] for name in ROARING_TRACKED}
    if slot in HINT_SLOTS:observed["hintQueryScanInput"]=fact(local(up/"query_scan.l"))
    return up,observed
def bridge_comparator(root):
    # Reuse the exact already-reviewed #590 compare_final and locked provider
    # baseline. No new finality decision or package mutation.
    helper=root/"scripts/final-private-prep/reviewed/compare-final-dependency-inputs.py"
    lock=root/"metadata/final-private-prep/provider-sdk-lock.json"
    need(pair(local(helper))==[8978,"c798781ba02a7eba62eb416cd48bfc0d4e7ea512a3b554ac7bdb14b655832453"] and pair(local(lock))==[130166,"4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b"],"REVIEWED_PROVIDER_COMPARATOR_AND_LOCK")
    return mod(helper),parse(local(lock))
def compare_provider(root,slot,inner):
    p,data=bridge_comparator(root);spec=next(x for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==slot)
    return p.compare_final(inner,spec,data["actualRetainedProviderInstallMembers"][slot])
def compare_cron(root,inner,slot=CRON):
    need(slot in CRON_SLOTS,"EXACT_CRON_PROVIDER_COMPARISON_SLOT")
    return compare_provider(root,slot,inner)
def generation_comparator(root):
    # Exact unchanged reviewed #660 helper and its public retained-only lock.
    helper=root/"scripts/final-private-prep/reviewed/compare-final-install-roster.py"
    lock=root/"metadata/final-private-prep/retained-install-lock.json"
    need(pair(local(helper))==[7321,"68f192c4cd26e0652d3bf08cfc96317c1c37c4309ceb50cd8392fa8b97595c94"],"EXACT_REVIEWED_GENERATION_COMPARATOR")
    c=mod(helper);return c,c.reviewed_root(lock)
def compare_partman(root,slot,inner):
    need(slot in PARTMAN_SLOTS,"EXACT_PARTMAN_GENERATION_SLOT")
    c,data=generation_comparator(root)
    row=next(x for x in data["slots"] if x["slot_key"]==slot)
    generated=c.compare(inner,row)
    # #590 has actual retained provider rows for PG15-18 only; PG19 is
    # an ordinary generation comparison, not a new dependency edge.
    provider=None
    if slot!="pg_partman|19":
        provider=compare_provider(root,slot,inner)
        need(provider["actualInstallRosterSha256"]==generated["candidate_install_roster_sha256"] and
             provider["sameProviderInstallBytesOnly"]==(generated["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY"),"SAME_SLOT_INSTALL_COMPARISON_PARITY")
    return generated,provider
def compare_roaring(root,slot,inner):
    need(slot in ROARING_SLOTS,"EXACT_ROARING_GENERATION_SLOT")
    c,data=generation_comparator(root);row=next(x for x in data["slots"] if x["slot_key"]==slot)
    return c.compare(inner,row)
def bigm_named_exports(raw):
    # Read the actual packaged x64 DLL's PE export name/ordinal table. No
    # Windows process, tool rediscovery, old DLL, or inferred .def witness.
    need(len(raw)>=64 and raw[:2]==b"MZ","BIGM_DLL_PE_HEADER")
    def u16(o):return struct.unpack_from("<H",raw,o)[0]
    def u32(o):return struct.unpack_from("<I",raw,o)[0]
    pe=u32(60);need(pe+24<=len(raw) and raw[pe:pe+4]==b"PE\0\0" and u16(pe+4)==0x8664,"BIGM_DLL_PE_X64")
    opt=pe+24;size=u16(pe+20);sections=u16(pe+6)
    need(size>=120 and opt+size+40*sections<=len(raw) and u16(opt)==0x20b and u32(opt+108)>0,"BIGM_DLL_PE_OPTIONAL")
    def offset(rva,n):
        found=[]
        for i in range(sections):
            o=opt+size+40*i;va=u32(o+12);length=u32(o+16);pos=u32(o+20)
            if va<=rva and rva-va+n<=length and pos+rva-va+n<=len(raw):
                found.append(pos+rva-va)
        need(len(found)==1,"BIGM_DLL_EXPORT_RVA")
        return found[0]
    directory=u32(opt+112);extent=u32(opt+116)
    need(directory>0 and extent>=40,"BIGM_DLL_EXPORT_DIRECTORY")
    e=offset(directory,40);functions=u32(e+20);count=u32(e+24)
    need(0<count<=functions<=len(raw)//4 and count<=len(raw)//4,"BIGM_DLL_EXPORT_COUNT")
    addr=offset(u32(e+28),functions*4);names=offset(u32(e+32),count*4);ordinals=offset(u32(e+36),count*2)
    found={}
    for i in range(count):
        rva=u32(names+4*i);n=offset(rva,1)
        end=raw.find(b"\0",n,min(n+1024,len(raw)))
        need(end>n and offset(rva,end-n+1)==n,"BIGM_DLL_EXPORT_NAME")
        name=raw[n:end].decode("ascii");ordinal=u16(ordinals+2*i)
        need(ordinal<functions and name not in found,"BIGM_DLL_EXPORT_ORDINAL")
        target=u32(addr+4*ordinal)
        found[name]=target>0 and not directory<=target<directory+extent
    return found
def compare_bigm(root,slot,inner,source):
    need(slot in BIGM_SLOTS,"EXACT_BIGM_GENERATION_SLOT")
    ref=planned_reference(root,slot);r=route(slot)
    need(source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],"ACTUAL_BIGM_SOURCE_IDENTITY")
    c,data=generation_comparator(root);row=next(x for x in data["slots"] if x["slot_key"]==slot);generated=c.compare(inner,row)
    actual=c.inspect_bytes(inner)
    with zipfile.ZipFile(io.BytesIO(inner)) as z:raw=z.read("lib/pg_bigm.dll")
    need(pair(raw)==actual["install_members"]["lib/pg_bigm.dll"],"ACTUAL_BIGM_PACKAGED_DLL_JOIN")
    definition=local(root/"build/extensions/pg_bigm/packaging/pg_bigm.def").decode("ascii")
    required={"Pg_magic_func"}|set(definition.split("EXPORTS",1)[1].split())
    exports=bigm_named_exports(raw)
    need("_PG_init" in required and all(exports.get(name) is True for name in required),"ACTUAL_BIGM_REQUIRED_NATIVE_EXPORTS")
    obs={"schema":"pgextwin.bigm-private-build-observation/v1","extension":"pg_bigm","pgMajor":r["major"],"actualSourceCommit":source["actualCommit"],
         "candidateAdapter":ref["candidateAdapter"],"candidateCMake":ref["candidateCMake"],"candidateExportDefinition":ref["candidateExportDefinition"],
         "actualDll":fact(raw),"requiredExports":sorted(required),"actualNamedExportCount":len(exports),"actualExportTableIndependentlyRead":True,
         "samePackageLoadedModuleWitness":False,"runtimeExecuted":False,"formalBindingCount":0}
    return generated,obs
def compare_hint(root,slot,inner,source,report):
    need(slot in HINT_SLOTS,"EXACT_HINT_GENERATION_SLOT")
    c,data=generation_comparator(root);row=next(x for x in data["slots"] if x["slot_key"]==slot)
    generated=c.compare(inner,row);r=route(slot)
    need(source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"] and
         report["schema"]=="pgextwin.hint-private-build-observation/v1" and report["extension"]=="pg_hint_plan" and
         report["pgMajor"]==r["major"] and report["winFlexVersion"]=="2.6.4" and
         [report["winFlexArchive"]["bytes"],report["winFlexArchive"]["sha256"]]==HINT_WINFLEX_ARCHIVE and
         [report["winFlexExe"]["bytes"],report["winFlexExe"]["sha256"]]==HINT_WINFLEX_EXE and
         report["queryScanInput"]==source["hintQueryScanInput"] and
         report["c11"] is (r["major"]==19) and report["runtimeExecuted"] is False and report["formalBindingCount"]==0,"ACTUAL_HINT_SCANNER_BUILD_SCOPE")
    scan=report["generatedQueryScan"];need(type(scan["bytes"]) is int and scan["bytes"]>0 and re.fullmatch("[a-f0-9]{64}",scan["sha256"]) is not None,"ACTUAL_HINT_GENERATED_SCANNER_FACT")
    actual=c.inspect_bytes(inner);need([report["dll"]["bytes"],report["dll"]["sha256"]]==actual["install_members"]["lib/pg_hint_plan.dll"],"ACTUAL_HINT_BUILD_DLL_JOIN")
    exports=report["requiredExports"]
    need(set(exports) in ({"Pg_magic_func","_PG_init"},{"Pg_magic_func","_PG_init","_PG_fini"}) and len(exports)==len(set(exports)),"ACTUAL_HINT_REQUIRED_EXPORT_OBSERVATION")
    return generated
def compare_http(root,slot,inner,report):
    need(slot in HTTP_SLOTS,"EXACT_HTTP_GENERATION_SLOT")
    c,data=generation_comparator(root);row=next(x for x in data["slots"] if x["slot_key"]==slot)
    generated=c.compare(inner,row)
    r=route(slot)
    need(report["schema"]=="pgextwin.http-private-build-observation/v1" and report["extension"]=="http" and
      report["pgMajor"]==r["major"] and report["upstreamCommit"]==r["source_commit"] and report["curlVersion"]=="8.24.0" and
      report["curlArchiveSha256"]==CURL_SHA and report["curlCopyingSha256"]==CURL_COPYING_SHA and
      report["schannelBuildProfileVerified"] is True and report["runtimeExecuted"] is False and report["formalBindingCount"]==0,
      "ACTUAL_HTTP_BUILD_REPORT_SCOPE")
    need(report["cmakeGenerator"] in ("Ninja","NMake Makefiles") and
         set(report["cmakeTools"])=={"CMAKE_C_COMPILER","CMAKE_MAKE_PROGRAM"} and
         set(report["msvcTools"])=={"cl.exe","link.exe","dumpbin.exe"},"ACTUAL_HTTP_TOOL_OBSERVATION")
    for tool in [report["cmake"],report["curlStaticLibrary"],*report["cmakeTools"].values(),*report["msvcTools"].values()]:
        need(type(tool["bytes"]) is int and tool["bytes"]>0 and re.fullmatch("[a-f0-9]{64}",tool["sha256"]) is not None and
             isinstance(tool["name"],str) and pathlib.PureWindowsPath(tool["name"]).name==tool["name"],"ACTUAL_HTTP_TOOL_MEMBER_FACT")
    actual=c.inspect_bytes(inner);dll=actual["install_members"]["lib/http.dll"]
    need([report["httpDll"]["bytes"],report["httpDll"]["sha256"]]==dll and report["httpDll"]["name"]=="http.dll","ACTUAL_HTTP_BUILD_DLL_JOIN")
    # The selected adapter already verified all required names with dumpbin.
    exported=("http_reset_curlopt","http_list_curlopt","http_set_curlopt","http_request","urlencode","urlencode_jsonb","bytea_to_text","text_to_bytea")
    required={"Pg_magic_func","_PG_init","_PG_fini"}|set(exported)|{"pg_finfo_"+n for n in exported}
    need(len(report["requiredExports"])==19 and set(report["requiredExports"])==required,"ACTUAL_HTTP_REQUIRED_EXPORT_OBSERVATION")
    return generated
def roaring_build_observation(root,slot,upstream,source,inner,git):
    # Called only after the exact selected adapter's actual BUILD_COMPARE exit
    # and private unsigned ZIP/readback validation. Record observed postimages
    # and required export-name roster; the selected adapter's successful
    # dumpbin checks are not an independent PE export-table read or runtime.
    need(slot in ROARING_SLOTS and source["actualGitCheckoutVerified"] is True and
         source["actualCommit"]==PINS[slot]["source_commit"],"ACTUAL_ROARING_SOURCE_IDENTITY")
    ref=planned_reference(root,slot);major=int(slot.split("|")[1])
    pre=source["roaringTrackedPreimages"];need(set(pre)==set(ROARING_TRACKED),"ACTUAL_ROARING_PREIMAGE_ROSTER")
    post={name:fact(local(upstream/name)) for name in ROARING_TRACKED}
    changed={name for name in ROARING_TRACKED if post[name]!={"bytes":pre[name]["bytes"],"sha256":pre[name]["sha256"]}}
    tracked={n.decode("utf-8") for n in git(upstream,"diff","--name-only","-z","--").split(b"\0") if n}
    expected={"roaringbitmap.c"} if major==15 else {"roaringbitmap.c","roaringbitmap64.c"}
    need(changed==tracked==expected,"ACTUAL_SELECTED_ROARING_SOURCE_POSTIMAGES")
    # Mirrors the already selected adapter's PG_FUNCTION_INFO_V1 declaration
    # count and name roster; no extra export equality gate or source rewrite.
    names=set()
    for name in ROARING_SOURCES:
        raw=local(upstream/name).decode("utf-8-sig")
        names.update(re.findall(r"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",raw))
    need(len(names)==135,"ACTUAL_ROARING_REQUIRED_EXPORT_SOURCE_COUNT")
    required=sorted({"Pg_magic_func","_PG_init"}|names|{"pg_finfo_"+n for n in names})
    c,_=generation_comparator(root);actual=c.inspect_bytes(inner)
    dll="lib/roaringbitmap.dll";need(dll in actual["install_members"],"ACTUAL_ROARING_DLL_MEMBER")
    return {"status":"ACTUAL_SELECTED_ROARING_BUILD_OBSERVATION_NOT_RUNTIME","candidateAdapter":ref["candidateAdapter"],
      "candidatePatch":ref["candidatePatch"],"actualTrackedPreimages":pre,"actualTrackedPostimages":post,
      "actualChangedTrackedPaths":sorted(changed),"requiredExportCount":len(required),"requiredExportNamesSha256":sha(canon(required)),
      "selectedAdapterExportCheck":"SUCCESSFUL_PINNED_ADAPTER_DUMPBIN_REQUIRED_NAMES_CHECK",
      "actualExportTableIndependentlyRead":False,"actualDll":{"path":dll,"bytes":actual["install_members"][dll][0],"sha256":actual["install_members"][dll][1]},
      "samePackageLoadedModuleWitness":False,"runtimeExecuted":False,"formalBindingCount":0}
def provider_reference(root,outer,locator,frame_raw,approval_raw,true_sha,record_slot=RECORD):
    """Create a fixed record slot's same-major actual producer-input descriptor from an actual private
    archive, independent locator, raw original frame, and true approval.
    A retained old ZIP never satisfies this current private producer identity.
    """
    major,cron_slot,sdksha,_=record_contract(record_slot)
    need(locator["repository"]=="pgextwin/private-prep" and locator["slot"]==cron_slot
      and locator["ref"]=="refs/heads/candidate/final-296-v1" and type(locator["attempt"]) is int and locator["attempt"]==1
      and locator["status"]=="completed" and locator["conclusion"]=="success"
      and re.fullmatch("[a-f0-9]{40}",locator["head"]) is not None
      and type(locator["run"]) is int and locator["run"]>0 and type(locator["artifactId"]) is int and locator["artifactId"]>0
      and type(locator["outerBytes"]) is int and locator["outerBytes"]==len(outer) and locator["outerSha256"]==sha(outer),
      "ACTUAL_CRON_PRIVATE_PRODUCER_LOCATOR")
    need(0<len(outer)<=16*1024*1024,"BOUNDED_CRON_OUTER")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        p=z.infolist()
        need(len(p)==2 and {x.filename for x in p}=={"unsigned-inner.zip","readback.json"} and all(not x.is_dir() and not x.flag_bits&1 for x in p)
          and sum(x.file_size for x in p)<=16*1024*1024 and z.testzip() is None,"EXACT_CRON_PRODUCER_OUTER")
        inner=z.read("unsigned-inner.zip");rb=z.read("readback.json")
    need(sha(rb)==locator["readbackSha256"],"ACTUAL_CRON_READBACK_SHA")
    d=parse(rb);f=parse(frame_raw);a=parse(approval_raw);r=d["result"];stage=d["stage"];pre=stage["preflight"]
    need(d["repo"]==locator["repository"] and d["ref"]==locator["ref"] and d["commit"]==locator["head"] and d["run"]==str(locator["run"])
      and type(d["attempt"]) is int and d["attempt"]==1 and d["slot"]==cron_slot and d["mode"]=="BUILD_COMPARE"
      and d["schema"]=="pgextwin.final-private-build-readback/v1" and d["scope"]==CRON_SCOPES[major]
      and type(d["formalBindingCount"]) is int and d["formalBindingCount"]==0
      and r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and r["runtimeExecuted"] is False
      and type(r["buildExit"]) is int and r["buildExit"]==0 and r["normalServerStopOrNotStarted"] is True and r["cleanupSafe"] is True
      and all(d[k] is True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved")),"ACTUAL_CRON_PRODUCER_SUCCESS_CLEANUP")
    need(f["slot_key"]==a["slot_key"]==cron_slot and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["scope"]==a["scope"]==d["scope"]
      and f["workflow"]["head"]==a["workflow_head"]==locator["head"] and f["workflow"]["ref"]==a["workflow_ref"]==locator["ref"]
      and f["candidate_source_head"]==locator["head"] and f["workflow"]["repository"]==locator["repository"]
      and f["extension_upstream_commit"]==PINS[cron_slot]["source_commit"] and f["sdk"]["sha256"]==sdksha
      and stage["candidateInputManifestSha256"]==a["candidate_input_manifest_sha256"]==sha(frame_raw)
      and stage["effectiveRecipeSha256"]==f["effective_recipe_sha256"] and stage["sdkSha256"]==sdksha
      and a["schema"]=="pgextwin.final-candidate-private-approval/v1" and a["approved"] is True
      and type(a["attempt"]) is int and a["attempt"]==1 and a["no_formal_actions"] is True
      and type(a["recorded_epoch"]) is int and pre["issuedEpoch"]==a["recorded_epoch"]
      and pre["approvalRecordSha256"]==sha(approval_raw)==true_sha,"ACTUAL_CRON_PRODUCER_FRAME_TRUE_APPROVAL")
    need(stage["packageSha256"]==sha(inner) and type(stage["packageBytes"]) is int and stage["packageBytes"]==len(inner),"ACTUAL_CRON_INNER_IDENTITY")
    comp=compare_cron(root,inner,cron_slot);need(comp==d["providerBuildComparison"] and comp["actualInstallMemberCount"]==10
      and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[]
      and stage["installedMemberRosterSha256"]==comp["actualInstallRosterSha256"],"EXACT_CRON_PROVIDER_MEMBER_COMPARISON")
    obs=d["sameRunInputs"]["actualSourceCheckoutReceipt"]
    need(obs["actualGitCheckoutVerified"] is True and obs["actualCommit"]==PINS[cron_slot]["source_commit"]
      and obs["plannedSourceReferenceSha256"]==f["planned_source_descriptor_sha256"],"ACTUAL_CRON_PRODUCER_SOURCE")
    return {"schema":"pgextwin.bridge-first.private-provider-input/v1","status":"ACTUAL_BUILD_PROVIDER_INPUT_NOT_RUNTIME_CERTIFIED",
      "provider_slot_key":cron_slot,"consumer_slot_key":record_slot,"provider_repository":locator["repository"],"provider_head":locator["head"],
      "provider_run":locator["run"],"provider_attempt":1,"provider_artifact_id":locator["artifactId"],
      "provider_outer_bytes":len(outer),"provider_outer_sha256":sha(outer),
      "actual_final_inner_bytes":len(inner),"actual_final_inner_sha256":sha(inner),
      "actual_final_install_roster_sha256":comp["actualInstallRosterSha256"],
      "provider_install_member_count":10,"producer_readback_sha256":sha(rb),
      "producer_frame_sha256":sha(frame_raw),"true_producer_approval_rehash":true_sha,
      "privately_preserved":True,"producer_normal_cleanup":True,
      "provider_runtime_certified":False,"actualFinalBridgeBinding":False,"formalBindingCount":0}
def verify_provider_descriptor_inputs(descriptor,producer_frame_raw,producer_approval_raw,record_slot=RECORD):
    _,cron_slot,_,_=record_contract(record_slot)
    need(descriptor["schema"]=="pgextwin.bridge-first.private-provider-input/v1" and descriptor["status"]=="ACTUAL_BUILD_PROVIDER_INPUT_NOT_RUNTIME_CERTIFIED"
      and descriptor["provider_slot_key"]==cron_slot and descriptor["consumer_slot_key"]==record_slot and descriptor["provider_repository"]=="pgextwin/private-prep"
      and descriptor["producer_frame_sha256"]==sha(producer_frame_raw) and descriptor["true_producer_approval_rehash"]==sha(producer_approval_raw)
      and descriptor["privately_preserved"] is True and descriptor["producer_normal_cleanup"] is True
      and descriptor["provider_runtime_certified"] is False and descriptor["actualFinalBridgeBinding"] is False
      and type(descriptor["formalBindingCount"]) is int and descriptor["formalBindingCount"]==0
      and type(descriptor["provider_install_member_count"]) is int and descriptor["provider_install_member_count"]==10,"ACTUAL_CRON_PROVIDER_DESCRIPTOR_INPUT")
    f=parse(producer_frame_raw);a=parse(producer_approval_raw)
    need(f["slot_key"]==a["slot_key"]==cron_slot and f["mode"]==a["mode"]=="BUILD_COMPARE"
      and f["candidate_source_head"]==a["workflow_head"]==descriptor["provider_head"]
      and f["workflow"]["repository"]==descriptor["provider_repository"]
      and f["workflow"]["head"]==descriptor["provider_head"] and a["candidate_input_manifest_sha256"]==sha(producer_frame_raw)
      and a["approved"] is True and a["no_formal_actions"] is True,
      "ACTUAL_CRON_PRODUCER_ORIGINAL_RECEIPTS")
    provider_api_paths(descriptor,record_slot)
    for k in ("provider_outer_sha256","actual_final_inner_sha256","actual_final_install_roster_sha256","producer_readback_sha256","producer_frame_sha256","true_producer_approval_rehash"):
        need(isinstance(descriptor[k],str) and re.fullmatch("[a-f0-9]{64}",descriptor[k]) is not None,"EXACT_PROVIDER_DIGEST_INPUT")
    return descriptor
def selected_sdk_map(root,pg,record_slot=RECORD):
    major,_,sdksha,selection=record_contract(record_slot)
    p,data=bridge_comparator(root);spec=next(s for s in data["retainedBridgeLock"]["sdk"] if s["pg_major"]==major)
    need(spec["archive_sha256"]==sdksha and len(spec["member_specs"])==selection["count"],"EXISTING_SELECTED_SDK_LOCK")
    got={}
    for path,expected in spec["member_specs"].items():
        n=path.removeprefix("pgsql/");value=pair(local(pg/n))
        need(value==expected,"ACTUAL_SELECTED_SDK_MEMBER_BYTES")
        got[n]=value
    need(p.canon(got)==spec["member_roster_sha256"]==selection["rosterSha256"],"ACTUAL_SELECTED_SDK_ROSTER")
    return got
def install_cron_owned(root,pg,inner,descriptor,record_slot=RECORD):
    _,cron_slot,_,_=record_contract(record_slot);provider_api_paths(descriptor,record_slot)
    p,data=bridge_comparator(root);comp=compare_cron(root,inner,cron_slot)
    need(comp["actualInnerSha256"]==descriptor["actual_final_inner_sha256"] and comp["actualInnerBytes"]==descriptor["actual_final_inner_bytes"]
      and comp["actualInstallRosterSha256"]==descriptor["actual_final_install_roster_sha256"] and comp["actualInstallMemberCount"]==10
      and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[],"ACTUAL_PROVIDER_PACKAGE_MEMBER_JOIN")
    expected=next(x for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==cron_slot)["install_paths"]
    allfacts=p.closed_roster(inner,allow_dirs=True);facts={n:allfacts[n] for n in expected}
    need(p.canon(facts)==descriptor["actual_final_install_roster_sha256"],"ACTUAL_PROVIDER_INSTALL_ROSTER")
    # Owned and fresh SDK: no replacement of SDK files, no other installed
    # PostgreSQL, no native launch; exactly the observed ten provider paths.
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        for name in sorted(expected):
            target=pg/name
            need(not target.exists() and target.parent.resolve().is_relative_to(pg.resolve()),"OWNED_FRESH_CRON_INSTALL_PATH")
            raw=z.read(name);need(pair(raw)==facts[name],"ACTUAL_PROVIDER_MEMBER_READ")
            with target.open("xb") as out:out.write(raw)
    need(current_install_map(pg,facts)==facts,"ACTUAL_CRON_INSTALL_READBACK")
    return facts
def current_install_map(pg,expected):
    out={n:pair(local(pg/n)) for n in expected}
    need(out==expected,"ACTUAL_INSTALLED_MEMBER_ROSTER_CHANGED")
    return out
def actual_record_build_observation(root,pg,inner,provider_before,sdk_before,record_slot=RECORD):
    # Actual new record output plus unchanged provider and SDK staging. This
    # remains BUILD_COMPARE, not a loaded-module or runtime witness.
    record_contract(record_slot)
    p,data=bridge_comparator(root);comp=compare_provider(root,record_slot,inner)
    need(comp["actualInstallMemberCount"]==2 and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[],"ACTUAL_RECORD_PACKAGE_ROSTER")
    names=next(x for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==record_slot)["install_paths"]
    allfacts=p.closed_roster(inner,allow_dirs=True);record={n:allfacts[n] for n in names}
    need(current_install_map(pg,record)==record and current_install_map(pg,provider_before)==provider_before and selected_sdk_map(root,pg,record_slot)==sdk_before,"ACTUAL_RECORD_PROVIDER_SDK_BEFORE_AFTER")
    return comp,{"status":"ACTUAL_RECORD_BUILD_AND_DEPENDENCY_MEMBER_BYTES_NOT_RUNTIME","providerInstalledBefore":provider_before,"providerInstalledAfter":provider_before,
      "sdkSelectedBefore":sdk_before,"sdkSelectedAfter":sdk_before,"recordInstalled":record,"actualRuntimeCertified":False,"formalBindingCount":0}
def approval_record_slot(a):
    """Select original record build provenance; the new analyze approval remains analyze-scoped."""
    slot=a["slot_key"];mode=a.get("mode")
    if slot in RECORD_SLOTS and mode in (None,"BUILD_COMPARE","BOUNDED_RUNTIME_WITNESS"):return slot
    if slot in ANALYZE_SLOTS and mode=="BRIDGE_WITNESS":
        major=int(slot.split("|")[1]);version={15:"15-20",16:"16-16",17:"17-12",18:"18-7"}[major]
        if a.get("scope")=="witness-final-pgfr-analyze-pg"+version+"-dependency-bridge-v1":return "pgfr_record|"+str(major)
    return None
def approved_provider_get(a,descriptor):
    """Explicit per-consumer grant for one actual new private artifact only."""
    record_slot=approval_record_slot(a)
    if record_slot not in RECORD_SLOTS:return False
    _,cron_slot,_,_=record_contract(record_slot)
    return (descriptor["consumer_slot_key"]==record_slot and descriptor["provider_slot_key"]==cron_slot and a["allow_pinned_provider_artifact_get"] is True and
        a["provider_repository"]==descriptor["provider_repository"]=="pgextwin/private-prep" and
        type(a["provider_run"]) is int and a["provider_run"]==descriptor["provider_run"] and
        type(a["provider_artifact_id"]) is int and a["provider_artifact_id"]==descriptor["provider_artifact_id"] and
        a["provider_head"]==descriptor["provider_head"] and
        type(a["provider_outer_bytes"]) is int and a["provider_outer_bytes"]==descriptor["provider_outer_bytes"] and
        a["provider_outer_sha256"]==descriptor["provider_outer_sha256"] and
        a["provider_input_sha256"]==sha(canon(descriptor)+b"\n") and
        a["private_diagnostic_output_only"] is True and a["no_formal_actions"] is True)
def provider_api_paths(descriptor,record_slot=RECORD):
    _,cron_slot,_,_=record_contract(record_slot)
    need(descriptor["provider_repository"]=="pgextwin/private-prep" and
         descriptor["consumer_slot_key"]==record_slot and descriptor["provider_slot_key"]==cron_slot and
         type(descriptor["provider_artifact_id"]) is int and descriptor["provider_artifact_id"]>0 and
         type(descriptor["provider_run"]) is int and descriptor["provider_run"]>0,"EXACT_PRIVATE_PROVIDER_ARTIFACT_ROUTE")
    path="/repos/pgextwin/private-prep/actions/artifacts/"+str(descriptor["provider_artifact_id"])
    return path,path+"/zip"
def fetch_provider_after_consumer_admission(root,work,descriptor,consumer_approval,producer_frame_raw,producer_approval_raw,token):
    """Future seq20 runtime input adapter: call only after genuine current-frame
    admission in the exact private workflow. No other artifact lookup, fallback,
    publication, or credential forwarding to the build/LocalService worker.
    Used only by exact seq20-23 build-compare or separately approved exact record15–18
    runtime witness route. No other consumer is admitted. It is not a CLI command.
    """
    record_slot=approval_record_slot(consumer_approval);_,cron_slot,_,_=record_contract(record_slot)
    need(consumer_approval["mode"] in ("BUILD_COMPARE","BOUNDED_RUNTIME_WITNESS") or (consumer_approval["slot_key"] in ANALYZE_SLOTS and consumer_approval["mode"]=="BRIDGE_WITNESS"),"EXACT_RECORD_BUILD_OR_PRIOR_RUNTIME_SCOPE")
    verify_provider_descriptor_inputs(descriptor,producer_frame_raw,producer_approval_raw,record_slot)
    need(os.environ.get("GITHUB_REPOSITORY")=="pgextwin/private-prep" and os.environ.get("GITHUB_REF")=="refs/heads/candidate/final-296-v1"
         and os.environ.get("GITHUB_RUN_ATTEMPT")=="1" and approved_provider_get(consumer_approval,descriptor),"EXACT_CONSUMER_PROVIDER_GET_APPROVAL")
    need(isinstance(token,str) and bool(token.strip()),"PROVIDER_ARTIFACT_READ_TOKEN_REQUIRED")
    metadata_path,archive_path=provider_api_paths(descriptor,record_slot)
    ghdir=work/"private-provider-gh-config";ghdir.mkdir(exist_ok=False)
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","GH_","GITHUB_","ACTIONS_"))}
    e.update({"GH_TOKEN":token,"GH_HOST":"github.com","GH_CONFIG_DIR":str(ghdir),"GH_PROMPT_DISABLED":"1","GH_NO_UPDATE_NOTIFIER":"1","GH_NO_EXTENSION_UPDATE_NOTIFIER":"1"})
    def get(path):
        r=subprocess.run(["gh","api","--hostname","github.com","--method","GET",path],capture_output=True,env=e,timeout=120)
        need(r.returncode==0,"PINNED_PRIVATE_PROVIDER_ARTIFACT_GET_FAILED")
        return r.stdout
    meta=parse(get(metadata_path));run=meta["workflow_run"]
    need(type(meta["id"]) is int and meta["id"]==descriptor["provider_artifact_id"] and meta["expired"] is False
      and type(run["id"]) is int and run["id"]==descriptor["provider_run"] and run["head_sha"]==descriptor["provider_head"]
      and meta["name"]==f"single-slot-final-{descriptor['provider_run']}-a1"
      and type(meta["size_in_bytes"]) is int and meta["size_in_bytes"]==descriptor["provider_outer_bytes"],"PINNED_PRIVATE_PROVIDER_ARTIFACT_METADATA")
    outer=get(archive_path)
    need(pair(outer)==[descriptor["provider_outer_bytes"],descriptor["provider_outer_sha256"]],"PINNED_PRIVATE_PROVIDER_ARTIFACT_BYTES")
    loc={"repository":descriptor["provider_repository"],"slot":cron_slot,"ref":"refs/heads/candidate/final-296-v1",
      "attempt":1,"status":"completed","conclusion":"success","head":descriptor["provider_head"],"run":descriptor["provider_run"],
      "artifactId":descriptor["provider_artifact_id"],"outerBytes":len(outer),"outerSha256":sha(outer),"readbackSha256":descriptor["producer_readback_sha256"]}
    again=provider_reference(root,outer,loc,producer_frame_raw,producer_approval_raw,descriptor["true_producer_approval_rehash"],record_slot)
    need(again==descriptor,"EXACT_ACTUAL_PROVIDER_SOURCE_JOIN")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:inner=z.read("unsigned-inner.zip")
    out=work/"actual-cron-provider-inner.zip"
    with out.open("xb") as stream:stream.write(inner)
    # Outer archive was never written to disk. Owned inner is for this Run
    # only, must be removed by the eventual existing owned cleanup boundary.
    return out,{"status":"ACTUAL_PINNED_PROVIDER_INPUT_BYTES","outerInMemoryOnly":True,"innerOwnedByCurrentRun":True,
      "actualProviderOuterSha256":sha(outer),"actualProviderInnerSha256":sha(inner),"providerInputDescriptorSha256":sha(canon(descriptor)+b"\n"),
      "providerRuntimeCertified":False,"formalBindingCount":0}
def record_output_reference(root,outer,locator,frame_raw,approval_raw,true_sha,provider,record_slot=RECORD):
    """Read-only descriptor from already held actual build originals, not runtime admission."""
    major,_,sdksha,selection=record_contract(record_slot)
    need(locator["repository"]=="pgextwin/private-prep" and locator["slot"]==record_slot
      and locator["ref"]=="refs/heads/candidate/final-296-v1" and type(locator["attempt"]) is int and locator["attempt"]==1 and locator["status"]=="completed" and locator["conclusion"]=="success"
      and re.fullmatch("[a-f0-9]{40}",locator["head"]) is not None and type(locator["run"]) is int and locator["run"]>0 and type(locator["artifactId"]) is int and locator["artifactId"]>0
      and type(locator["outerBytes"]) is int and locator["outerBytes"]==len(outer) and locator["outerSha256"]==sha(outer) and 0<len(outer)<=16*1024*1024,"ACTUAL_RECORD_PRIVATE_PRODUCER_LOCATOR")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        entries=z.infolist()
        need(len(entries)==2 and {x.filename for x in entries}=={"unsigned-inner.zip","readback.json"} and all(not x.is_dir() and not x.flag_bits&1 for x in entries)
          and sum(x.file_size for x in entries)<=16*1024*1024 and z.testzip() is None,"EXACT_RECORD_PRODUCER_OUTER")
        inner=z.read("unsigned-inner.zip");rb=z.read("readback.json")
    need(sha(rb)==locator["readbackSha256"],"ACTUAL_RECORD_READBACK_SHA")
    d=parse(rb);f=parse(frame_raw);a=parse(approval_raw);s=d["stage"];r=d["result"];pre=s["preflight"]
    scope=CRON_SCOPES[major].replace("pg-cron","pgfr-record",1)
    need(d["repo"]==locator["repository"] and d["ref"]==locator["ref"] and d["commit"]==locator["head"] and d["run"]==str(locator["run"])
      and type(d["attempt"]) is int and d["attempt"]==1 and d["slot"]==record_slot and d["mode"]=="BUILD_COMPARE" and d["scope"]==scope
      and d["schema"]=="pgextwin.final-private-build-readback/v1" and type(d["formalBindingCount"]) is int and d["formalBindingCount"]==0
      and r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and type(r["buildExit"]) is int and r["buildExit"]==0 and r["runtimeExecuted"] is False
      and r["normalServerStopOrNotStarted"] is True and r["cleanupSafe"] is True and all(d[k] is True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved")),"ACTUAL_RECORD_PRODUCER_SUCCESS_CLEANUP")
    need(f["slot_key"]==a["slot_key"]==record_slot and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["scope"]==a["scope"]==scope
      and f["candidate_source_head"]==f["workflow"]["head"]==a["workflow_head"]==locator["head"]
      and f["workflow"]["ref"]==a["workflow_ref"]==locator["ref"] and f["workflow"]["repository"]==locator["repository"]
      and f["extension_upstream_commit"]==PINS[record_slot]["source_commit"] and s["sdkSha256"]==f["sdk"]["sha256"]==sdksha
      and s["candidateInputManifestSha256"]==a["candidate_input_manifest_sha256"]==sha(frame_raw) and s["effectiveRecipeSha256"]==f["effective_recipe_sha256"]
      and a["schema"]=="pgextwin.final-candidate-private-approval/v1" and a["approved"] is True and a["attempt"]==1 and a["no_formal_actions"] is True
      and type(a["recorded_epoch"]) is int and pre["issuedEpoch"]==a["recorded_epoch"] and pre["approvalRecordSha256"]==sha(approval_raw)==true_sha
      and f["provider_inputs"]==[provider] and f["actual_provider_descriptor_sha256"]==sha(canon(provider)+b"\n") and approved_provider_get(a,provider),"ACTUAL_RECORD_PRODUCER_FRAME_TRUE_APPROVAL")
    comp=compare_provider(root,record_slot,inner)
    need(comp==d["providerBuildComparison"] and comp["actualInstallMemberCount"]==2 and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[]
      and s["packageSha256"]==sha(inner) and s["packageBytes"]==len(inner) and s["installedMemberRosterSha256"]==comp["actualInstallRosterSha256"],"EXACT_ACTUAL_RECORD_PACKAGE_COMPARISON")
    j=d["actualBridgeBuildInputs"];src=d["sameRunInputs"]["actualSourceCheckoutReceipt"]
    need(j["status"]=="ACTUAL_RECORD_BUILD_AND_DEPENDENCY_MEMBER_BYTES_NOT_RUNTIME" and j["actualRuntimeCertified"] is False
      and j["providerInstalledBefore"]==j["providerInstalledAfter"] and j["sdkSelectedBefore"]==j["sdkSelectedAfter"]
      and j["actualProviderReceipt"]["actualProviderOuterSha256"]==provider["provider_outer_sha256"]
      and j["actualProviderReceipt"]["actualProviderInnerSha256"]==provider["actual_final_inner_sha256"]
      and src["actualGitCheckoutVerified"] is True and src["actualCommit"]==PINS[record_slot]["source_commit"]
      and src["plannedSourceReferenceSha256"]==f["planned_source_descriptor_sha256"],"ACTUAL_RECORD_PRODUCER_SOURCE_AND_DEPENDENCY_INPUTS")
    pc,_=bridge_comparator(root)
    need(pc.canon(j["providerInstalledAfter"])==provider["actual_final_install_roster_sha256"] and pc.canon(j["sdkSelectedAfter"])==selection["rosterSha256"] and pc.canon(j["recordInstalled"])==comp["actualInstallRosterSha256"],"ACTUAL_RECORD_PRODUCER_MEMBER_ROSTERS")
    return {"schema":"pgextwin.bridge-first.private-record-output/v1","status":"ACTUAL_RECORD_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED",
      "slot_key":record_slot,"producer_repository":locator["repository"],"producer_head":locator["head"],"producer_run":locator["run"],"producer_attempt":1,"producer_artifact_id":locator["artifactId"],
      "producer_outer_bytes":len(outer),"producer_outer_sha256":sha(outer),"actual_inner_bytes":len(inner),"actual_inner_sha256":sha(inner),"actual_install_roster_sha256":comp["actualInstallRosterSha256"],
      "actual_producer_readback_sha256":sha(rb),"producer_frame_sha256":sha(frame_raw),"true_producer_approval_rehash":true_sha,
      "producer_effective_recipe_sha256":f["effective_recipe_sha256"],"prior_source_checkout_receipt":src,"prior_source_checkout_receipt_sha256":sha(canon(src)+b"\n"),
      "notice_input_roster_sha256":f["actual_notice_input_roster_sha256"],"provider_input_sha256":sha(canon(provider)+b"\n"),
      "privately_preserved":True,"producer_normal_cleanup":True,"actualRuntimeCertified":False,"formalBindingCount":0}
def analyze_record_provider_projection(record,slot):
    need(slot in ANALYZE_SLOTS and record["slot_key"]=="pgfr_record|"+slot.split("|")[1],"EXACT_ANALYZE_RECORD_PROVIDER_SLOT")
    return {"provider_slot_key":record["slot_key"],"consumer_slot_key":slot,"actual_final_inner_sha256":record["actual_inner_sha256"],
      "actual_final_install_roster_sha256":record["actual_install_roster_sha256"],"producer_readback_sha256":record["actual_producer_readback_sha256"],
      "true_producer_approval_rehash":record["true_producer_approval_rehash"],"privately_preserved":record["privately_preserved"],"producer_normal_cleanup":record["producer_normal_cleanup"]}
def verify_record_descriptor_inputs(descriptor,producer_frame_raw,producer_approval_raw,provider,record_slot=RECORD):
    _,cron_slot,_,_=record_contract(record_slot)
    need(provider["provider_slot_key"]==cron_slot and provider["consumer_slot_key"]==record_slot,"EXACT_RUNTIME_RECORD_PROVIDER_SLOT")
    need(descriptor["schema"]=="pgextwin.bridge-first.private-record-output/v1" and descriptor["slot_key"]==record_slot and descriptor["status"]=="ACTUAL_RECORD_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED"
      and descriptor["producer_repository"]=="pgextwin/private-prep" and descriptor["privately_preserved"] is True and descriptor["producer_normal_cleanup"] is True
      and descriptor["actualRuntimeCertified"] is False and descriptor["formalBindingCount"]==0
      and descriptor["producer_frame_sha256"]==sha(producer_frame_raw) and descriptor["true_producer_approval_rehash"]==sha(producer_approval_raw)
      and descriptor["provider_input_sha256"]==sha(canon(provider)+b"\n") and descriptor["prior_source_checkout_receipt_sha256"]==sha(canon(descriptor["prior_source_checkout_receipt"])+b"\n"),"ACTUAL_RECORD_OUTPUT_DESCRIPTOR_INPUT")
    f=parse(producer_frame_raw);a=parse(producer_approval_raw)
    need(f["slot_key"]==a["slot_key"]==record_slot and f["mode"]==a["mode"]=="BUILD_COMPARE"
      and f["workflow"]["head"]==a["workflow_head"]==descriptor["producer_head"] and f["workflow"]["repository"]==descriptor["producer_repository"]
      and a["candidate_input_manifest_sha256"]==sha(producer_frame_raw) and a["approved"] is True and a["no_formal_actions"] is True
      and f["provider_inputs"]==[provider] and f["actual_notice_input_roster_sha256"]==descriptor["notice_input_roster_sha256"],"ACTUAL_RECORD_PRODUCER_ORIGINAL_RECEIPTS")
    return descriptor
def approved_record_get(a,d):
    return (approval_record_slot(a) in RECORD_SLOTS and d["slot_key"]==approval_record_slot(a) and a["mode"] in ("BOUNDED_RUNTIME_WITNESS","BRIDGE_WITNESS") and a.get("allow_pinned_record_artifact_get") is True
      and a["record_repository"]==d["producer_repository"]=="pgextwin/private-prep" and a["record_run"]==d["producer_run"]
      and a["record_artifact_id"]==d["producer_artifact_id"] and a["record_head"]==d["producer_head"]
      and a["record_outer_bytes"]==d["producer_outer_bytes"] and a["record_outer_sha256"]==d["producer_outer_sha256"]
      and a["record_output_descriptor_sha256"]==sha(canon(d)+b"\n") and a["private_diagnostic_output_only"] is True and a["no_formal_actions"] is True)
def fetch_record_after_runtime_admission(root,work,d,approval,fr,ar,provider,token):
    record_slot=approval_record_slot(approval);record_contract(record_slot)
    verify_record_descriptor_inputs(d,fr,ar,provider,record_slot)
    need(os.environ.get("GITHUB_REPOSITORY")=="pgextwin/private-prep" and os.environ.get("GITHUB_REF")=="refs/heads/candidate/final-296-v1"
      and os.environ.get("GITHUB_RUN_ATTEMPT")=="1" and approved_record_get(approval,d) and approved_provider_get(approval,provider)
      and isinstance(token,str) and bool(token.strip()),"EXACT_RECORD_RUNTIME_ARTIFACT_APPROVAL")
    need(type(d["producer_artifact_id"]) is int and d["producer_artifact_id"]>0 and type(d["producer_run"]) is int and d["producer_run"]>0,"EXACT_RECORD_PRIVATE_ARTIFACT_ROUTE")
    path="/repos/pgextwin/private-prep/actions/artifacts/"+str(d["producer_artifact_id"])
    ghdir=work/"private-record-gh-config";ghdir.mkdir(exist_ok=False)
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","GH_","GITHUB_","ACTIONS_"))}
    e.update({"GH_TOKEN":token,"GH_HOST":"github.com","GH_CONFIG_DIR":str(ghdir),"GH_PROMPT_DISABLED":"1","GH_NO_UPDATE_NOTIFIER":"1","GH_NO_EXTENSION_UPDATE_NOTIFIER":"1"})
    def get(endpoint):
        r=subprocess.run(["gh","api","--hostname","github.com","--method","GET",endpoint],capture_output=True,env=e,timeout=120)
        need(r.returncode==0,"PINNED_PRIVATE_RECORD_ARTIFACT_GET_FAILED")
        return r.stdout
    meta=parse(get(path));run=meta["workflow_run"]
    need(type(meta["id"]) is int and meta["id"]==d["producer_artifact_id"] and meta["expired"] is False and run["id"]==d["producer_run"] and run["head_sha"]==d["producer_head"]
      and meta["name"]==f"single-slot-final-{d['producer_run']}-a1" and meta["size_in_bytes"]==d["producer_outer_bytes"],"PINNED_PRIVATE_RECORD_ARTIFACT_METADATA")
    outer=get(path+"/zip");need(pair(outer)==[d["producer_outer_bytes"],d["producer_outer_sha256"]],"PINNED_PRIVATE_RECORD_ARTIFACT_BYTES")
    loc={"repository":d["producer_repository"],"slot":record_slot,"ref":"refs/heads/candidate/final-296-v1","attempt":1,"status":"completed","conclusion":"success","head":d["producer_head"],"run":d["producer_run"],"artifactId":d["producer_artifact_id"],"outerBytes":len(outer),"outerSha256":sha(outer),"readbackSha256":d["actual_producer_readback_sha256"]}
    need(record_output_reference(root,outer,loc,fr,ar,d["true_producer_approval_rehash"],provider,record_slot)==d,"ACTUAL_RECORD_PRODUCER_OUTPUT_JOIN")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:inner=z.read("unsigned-inner.zip")
    return inner,{"status":"ACTUAL_PINNED_RECORD_INPUT_BYTES","actualOuterSha256":sha(outer),"actualInnerSha256":sha(inner),"outerInMemoryOnly":True,"formalBindingCount":0}
def install_record_owned(root,pg,inner,d,record_slot=RECORD):
    record_contract(record_slot);need(d["slot_key"]==record_slot,"RECORD_RUNTIME_OWN_SLOT")
    p,data=bridge_comparator(root);comp=compare_provider(root,record_slot,inner)
    need(comp["actualInnerSha256"]==d["actual_inner_sha256"] and comp["actualInnerBytes"]==d["actual_inner_bytes"]
      and comp["actualInstallRosterSha256"]==d["actual_install_roster_sha256"] and comp["actualInstallMemberCount"]==2 and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[],"ACTUAL_RECORD_PACKAGE_MEMBER_JOIN")
    expected=next(x for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==record_slot)["install_paths"]
    af=p.closed_roster(inner,allow_dirs=True);facts={n:af[n] for n in expected}
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        for name in sorted(expected):
            target=pg/name
            need(not target.exists() and target.parent.resolve().is_relative_to(pg.resolve()),"OWNED_FRESH_RECORD_INSTALL_PATH")
            raw=z.read(name);need(pair(raw)==facts[name],"ACTUAL_RECORD_MEMBER_READ")
            with target.open("xb") as out:out.write(raw)
    return current_install_map(pg,facts)
def main():
    a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="op",required=True)
    n=s.add_parser("source-reference");n.add_argument("--slot",choices=list(PINS),required=True);n.add_argument("--out",type=pathlib.Path,required=True)
    n=s.add_parser("compare-cron");n.add_argument("--inner",type=pathlib.Path,required=True);n.add_argument("--slot",choices=CRON_SLOTS,default=CRON)
    n=s.add_parser("provider-reference");n.add_argument("--slot",choices=RECORD_SLOTS,default=RECORD)
    for flag in ("outer","locator","frame","approval","out"):n.add_argument("--"+flag,type=pathlib.Path,required=True)
    n.add_argument("--true-approval-rehash",required=True)
    n=s.add_parser("record-output-reference");n.add_argument("--slot",choices=RECORD_SLOTS,default=RECORD)
    for flag in ("outer","locator","frame","approval","provider-reference","out"):n.add_argument("--"+flag,type=pathlib.Path,required=True)
    n.add_argument("--true-approval-rehash",required=True)
    n=s.add_parser("record-required-inputs")
    p=a.parse_args()
    if p.op=="source-reference":
        raw=canon(planned_reference(ROOT,p.slot))+b"\n"
        with p.out.open("xb") as f:f.write(raw)
        try:p.out.chmod(0o600)
        except OSError:pass
        print(json.dumps({"slot":p.slot,"bytes":len(raw),"sha256":sha(raw),"status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED","formalBindingCount":0}))
    elif p.op=="provider-reference":
        obj=provider_reference(ROOT,local(p.outer),parse(local(p.locator)),local(p.frame),local(p.approval),p.true_approval_rehash,p.slot)
        raw=canon(obj)+b"\n"
        with p.out.open("xb") as f:f.write(raw)
        try:p.out.chmod(0o600)
        except OSError:pass
        print(json.dumps({"status":obj["status"],"bytes":len(raw),"sha256":sha(raw),"actualFinalBridgeBinding":False,"formalBindingCount":0}))
    elif p.op=="record-output-reference":
        obj=record_output_reference(ROOT,local(p.outer),parse(local(p.locator)),local(p.frame),local(p.approval),p.true_approval_rehash,parse(local(p.provider_reference)),p.slot)
        raw=canon(obj)+b"\n"
        with p.out.open("xb") as f:f.write(raw)
        try:p.out.chmod(0o600)
        except OSError:pass
        print(json.dumps({"status":obj["status"],"bytes":len(raw),"sha256":sha(raw),"formalBindingCount":0}))
    elif p.op=="compare-cron":
        print(json.dumps(compare_cron(ROOT,local(p.inner),p.slot),sort_keys=True))
    else:
        print(json.dumps({"slot":RECORD,"sequence":20,"status":"HOLD_ACTUAL_PROVIDER_AND_RUNTIME_ROUTE",
          "providerSlot":CRON,"providerInputs":["actual unsigned inner ZIP","independent successful Run/artifact identity","original readback.json","original producer frame","original producer approval JSON and true independent rehash","actual ten-member install roster","actual runtime evidence as required"],
          "sdkSha256":SDK_SHA,"selectedSdk":SELECTED_SDK,"sourceCommit":PINS[RECORD]["source_commit"],
          "providerRawTransport":"OWNER_APPROVED_PINNED_SAME_PRIVATE_REPO_ARTIFACT_GET_BUILD_ONLY_RUNTIME_STILL_HOLD","formalBindingCount":0},sort_keys=True))
if __name__=="__main__":main()
