#!/usr/bin/env python3
"""Owner-authorized fixed first-ten same-Run acquisition, private dispatch receipt transport only.
Never emits raw inputs, gets a different source/tool, creates an approval, or dispatches.
"""
import base64, hashlib, importlib.util, json, os, pathlib, re, subprocess
SOURCE="https://github.com/aws/pg_tle.git"
COMMIT="6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b"
SOURCE_SHA="186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a"
WIN_URL="https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip"
WIN_SHA="39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505"
SDK_URL="https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip"
SDK_SHA="a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"
MODE="SAME_RUN_PINNED_PG_TLE17_SOURCE_AND_WINFLEX"
FIELDS={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json",
        "receipts/isolation.json","receipts/winflex.json","receipts/sdk.json"}
ENVELOPE_LIMIT=48000
# Exact #592 sequence 1..10 only. Different slot requires its own genuine
# approval; the seq1 approval never grants any later acquisition.
RUM_SOURCE="https://github.com/postgrespro/rum.git"
RUM_COMMIT="d66640112d88572d21dc93ff873cafe3b11c9521"
RUM_TAR_SHA="2f8d691ae675c8caaaefe20b67c14a0c3976b45b7b3b32f1e1f450050094041b"
SDK_PINS={
    15:("https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip","7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911"),
    16:("https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip","0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96"),
    17:(SDK_URL,SDK_SHA),
    18:("https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip","c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347"),
    19:("https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip","f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80"),
}
FIRST_SLOTS=("pg_tle|17","rum|16","pg_tle|19","rum|19","pg_tle|15")
NEXT_SLOTS=("pg_tle|16","pg_tle|18","rum|15","rum|17","rum|18")
FIXED_SLOTS=FIRST_SLOTS+NEXT_SLOTS
CRON_SLOT="pg_cron|16"
RECORD_SLOT="pgfr_record|16"
CRON_SLOTS=(CRON_SLOT,"pg_cron|15","pg_cron|17","pg_cron|18")
PARTMAN_SLOTS=("pg_partman|16","pg_partman|15","pg_partman|17","pg_partman|18","pg_partman|19")
RECORD_SLOTS=(RECORD_SLOT,"pgfr_record|15","pgfr_record|17","pgfr_record|18")
ROARING_SLOTS=("roaringbitmap|16","roaringbitmap|15","roaringbitmap|17","roaringbitmap|18","roaringbitmap|19")
HTTP_SLOTS=("http|16","http|15","http|17","http|18","http|19")
HINT_SLOTS=("pg_hint_plan|17","pg_hint_plan|18","pg_hint_plan|19")
BIGM_SLOTS=("pg_bigm|15",)
PLPGSQL_CHECK_SLOTS=tuple("plpgsql_check|"+str(n) for n in (15,16,17,18,19))
NOTICE_61_SLOTS=(
    "h3|15","h3|16","h3|17","h3|18","h3|19",
    "hypopg|15","hypopg|16","hypopg|17","hypopg|18","hypopg|19",
    "odbc_fdw|15","odbc_fdw|16","odbc_fdw|17","odbc_fdw|18","odbc_fdw|19",
    "orafce|15","orafce|16","orafce|17","orafce|18","orafce|19",
    "pg_cron|19",
    "pg_show_plans|15","pg_show_plans|16","pg_show_plans|17","pg_show_plans|18","pg_show_plans|19",
    "pg_squeeze|15","pg_squeeze|16","pg_squeeze|17","pg_squeeze|18","pg_squeeze|19",
    "pg_stat_monitor|15","pg_stat_monitor|16","pg_stat_monitor|17","pg_stat_monitor|18","pg_stat_monitor|19",
    "pglogical|15","pglogical|16","pglogical|17","pglogical|18","pglogical|19",
    "pgmq|15","pgmq|16","pgmq|17","pgmq|18","pgmq|19",
    "pgq|15","pgq|16","pgq|17","pgq|18","pgq|19",
    "pldebugger|15","pldebugger|16","pldebugger|17","pldebugger|18","pldebugger|19",
    "set_user|15","set_user|16","set_user|17","set_user|18","set_user|19",
)
STATVIZ_SLOTS=tuple("pg_statviz|"+str(n) for n in (15,16,17,18,19))
DBMS_METADATA_SLOTS=tuple("pg_dbms_metadata|"+str(n) for n in (15,16,17,18,19))
PERMISSIONS_SLOTS=tuple("pg_permissions|"+str(n) for n in (15,16,17,18,19))
TRACK_SETTINGS_SLOTS=tuple("pg_track_settings|"+str(n) for n in (15,16,17,18,19))
FACETING_SLOTS=tuple("pgfaceting|"+str(n) for n in (15,16,17,18,19))
INDEX_ADVISOR_SLOTS=tuple("index_advisor|"+str(n) for n in (15,16,17,18,19))
JOBMON_SLOTS=tuple("pg_jobmon|"+str(n) for n in (15,16,17,18,19))
PLAN_FILTER_SLOTS=tuple("plan_filter|"+str(n) for n in (15,16,17,18))
FAILOVER_SLOTS=tuple("pg_failover_slots|"+str(n) for n in (15,16,17,18))
BIGM_ORDINARY_SLOTS=tuple("pg_bigm|"+str(n) for n in (16,17,18,19))
VARIABLES_SLOTS=tuple("pg_variables|"+str(n) for n in (15,16,17,18))
TEXTSEARCH_SLOTS=tuple("pg_textsearch|"+str(n) for n in (17,18,19))
STORE_PLANS_SLOTS=tuple("pg_store_plans|"+str(n) for n in (15,16,17,18))
SAFEUPDATE_SLOTS=tuple("safeupdate|"+str(n) for n in (15,16,17,18,19))
WAL2JSON_SLOTS=tuple("wal2json|"+str(n) for n in (15,16,17,18,19))
TDIGEST_SLOTS=tuple("tdigest|"+str(n) for n in (15,16,17,18,19))
PG_BACKGROUND_SLOTS=tuple("pg_background|"+str(n) for n in (15,16,17,18,19))
PGTT_SLOTS=tuple("pgtt|"+str(n) for n in (15,16,17,18,19))
PG_WAIT_SAMPLING_SLOTS=tuple("pg_wait_sampling|"+str(n) for n in (15,16,17,18,19))
PGBOUNCER_FDW_SLOTS=tuple("pgbouncer_fdw|"+str(n) for n in (15,16,17,18,19))
PGTAP_SLOTS=tuple("pgtap|"+str(n) for n in (15,16,17,18,19))
PGAUDIT_SLOTS=tuple("pgaudit|"+str(n) for n in (15,16,17,18,19))
VECTOR_SLOTS=tuple("vector|"+str(n) for n in (15,16,17,18,19))
PG_QUALSTATS_SLOTS=tuple("pg_qualstats|"+str(n) for n in (15,16,17,18,19))
IP4R_SLOTS=tuple("ip4r|"+str(n) for n in (15,16,17,18,19))
PG_INCREMENTAL_SLOTS=tuple("pg_incremental|"+str(n) for n in (15,16,17,18,19))
CREDCHECK_SLOTS=tuple("credcheck|"+str(n) for n in (15,16,17,18,19))
SYSTEM_STATS_SLOTS=tuple("system_stats|"+str(n) for n in (15,16,17,18,19))
PGSENTINEL_SLOTS=tuple("pgsentinel|"+str(n) for n in (16,17,18,19))
PGUINT_SLOTS=tuple("pguint|"+str(n) for n in (15,16,17,18,19))
PGSENTINEL_PG15_SLOTS=("pgsentinel|15",)
BRIDGE_SOURCE_SLOTS=CRON_SLOTS+PARTMAN_SLOTS+RECORD_SLOTS+ROARING_SLOTS+HTTP_SLOTS+HINT_SLOTS+BIGM_SLOTS+PLPGSQL_CHECK_SLOTS+NOTICE_61_SLOTS+STATVIZ_SLOTS+DBMS_METADATA_SLOTS+PERMISSIONS_SLOTS+TRACK_SETTINGS_SLOTS+FACETING_SLOTS+INDEX_ADVISOR_SLOTS+JOBMON_SLOTS+PLAN_FILTER_SLOTS+FAILOVER_SLOTS+BIGM_ORDINARY_SLOTS+VARIABLES_SLOTS+TEXTSEARCH_SLOTS+STORE_PLANS_SLOTS+SAFEUPDATE_SLOTS+WAL2JSON_SLOTS+TDIGEST_SLOTS+PG_BACKGROUND_SLOTS+PGTT_SLOTS+PG_WAIT_SAMPLING_SLOTS+PGBOUNCER_FDW_SLOTS+PGTAP_SLOTS+PGAUDIT_SLOTS+VECTOR_SLOTS+PG_QUALSTATS_SLOTS+IP4R_SLOTS+PG_INCREMENTAL_SLOTS+CREDCHECK_SLOTS+SYSTEM_STATS_SLOTS+PGSENTINEL_SLOTS+PGUINT_SLOTS+PGSENTINEL_PG15_SLOTS
HINT_EARLY_SLOTS=("pg_hint_plan|15","pg_hint_plan|16")
PLLUA_SLOTS=("pllua|16",)
BRIDGE_SOURCE_SLOTS+=HINT_EARLY_SLOTS+PLLUA_SLOTS
SAME_RUN_SLOTS=FIXED_SLOTS+BRIDGE_SOURCE_SLOTS
def bridge_helper():
    p=pathlib.Path(__file__).resolve().parent/"bridge-first-inputs.py"
    s=importlib.util.spec_from_file_location("bridge_first_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def plpgsql_helper():
    p=pathlib.Path(__file__).resolve().parent/"plpgsql-check-inputs.py"
    s=importlib.util.spec_from_file_location("plpgsql_check_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def notice61_helper():
    p=pathlib.Path(__file__).resolve().parent/"notice-61-inputs.py"
    s=importlib.util.spec_from_file_location("notice_61_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def statviz_helper():
    p=pathlib.Path(__file__).resolve().parent/"statviz-build-inputs.py"
    s=importlib.util.spec_from_file_location("statviz_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def dbms_metadata_helper():
    p=pathlib.Path(__file__).resolve().parent/"dbms-metadata-build-inputs.py"
    s=importlib.util.spec_from_file_location("dbms_metadata_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def permissions_helper():
    p=pathlib.Path(__file__).resolve().parent/"permissions-build-inputs.py"
    s=importlib.util.spec_from_file_location("permissions_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def track_settings_helper():
    p=pathlib.Path(__file__).resolve().parent/"track-settings-build-inputs.py"
    s=importlib.util.spec_from_file_location("track_settings_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def faceting_helper():
    p=pathlib.Path(__file__).resolve().parent/"faceting-build-inputs.py"
    s=importlib.util.spec_from_file_location("faceting_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def index_advisor_helper():
    p=pathlib.Path(__file__).resolve().parent/"index-advisor-build-inputs.py"
    s=importlib.util.spec_from_file_location("index_advisor_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def jobmon_helper():
    p=pathlib.Path(__file__).resolve().parent/"jobmon-build-inputs.py"
    s=importlib.util.spec_from_file_location("jobmon_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def plan_filter_helper():
    p=pathlib.Path(__file__).resolve().parent/"plan-filter-build-inputs.py"
    s=importlib.util.spec_from_file_location("plan_filter_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def failover_slots_helper():
    p=pathlib.Path(__file__).resolve().parent/"failover-slots-build-inputs.py"
    s=importlib.util.spec_from_file_location("failover_slots_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def bigm_ordinary_helper():
    p=pathlib.Path(__file__).resolve().parent/"bigm-ordinary-build-inputs.py"
    s=importlib.util.spec_from_file_location("bigm_ordinary_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def variables_helper():
    p=pathlib.Path(__file__).resolve().parent/"variables-build-inputs.py"
    s=importlib.util.spec_from_file_location("variables_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def textsearch_helper():
    p=pathlib.Path(__file__).resolve().parent/"textsearch-build-inputs.py"
    s=importlib.util.spec_from_file_location("textsearch_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def store_plans_helper():
    p=pathlib.Path(__file__).resolve().parent/"store-plans-build-inputs.py"
    s=importlib.util.spec_from_file_location("store_plans_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def safeupdate_helper():
    p=pathlib.Path(__file__).resolve().parent/"safeupdate-build-inputs.py"
    s=importlib.util.spec_from_file_location("safeupdate_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def wal2json_helper():
    p=pathlib.Path(__file__).resolve().parent/"wal2json-build-inputs.py"
    s=importlib.util.spec_from_file_location("wal2json_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def tdigest_helper():
    p=pathlib.Path(__file__).resolve().parent/"tdigest-build-inputs.py"
    s=importlib.util.spec_from_file_location("tdigest_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pg_background_helper():
    p=pathlib.Path(__file__).resolve().parent/"background-build-inputs.py"
    s=importlib.util.spec_from_file_location("pg_background_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgtt_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgtt-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgtt_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pg_wait_sampling_helper():
    p=pathlib.Path(__file__).resolve().parent/"wait-sampling-build-inputs.py"
    s=importlib.util.spec_from_file_location("pg_wait_sampling_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def vector_helper():
    p=pathlib.Path(__file__).resolve().parent/"vector-build-inputs.py"
    s=importlib.util.spec_from_file_location("vector_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pg_qualstats_helper():
    p=pathlib.Path(__file__).resolve().parent/"pg-qualstats-build-inputs.py"
    s=importlib.util.spec_from_file_location("pg_qualstats_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def ip4r_helper():
    p=pathlib.Path(__file__).resolve().parent/"ip4r-build-inputs.py"
    s=importlib.util.spec_from_file_location("ip4r_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pg_incremental_helper():
    p=pathlib.Path(__file__).resolve().parent/"incremental-build-inputs.py"
    s=importlib.util.spec_from_file_location("pg_incremental_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def credcheck_helper():
    p=pathlib.Path(__file__).resolve().parent/"credcheck-build-inputs.py"
    s=importlib.util.spec_from_file_location("credcheck_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def system_stats_helper():
    p=pathlib.Path(__file__).resolve().parent/"system-stats-build-inputs.py"
    s=importlib.util.spec_from_file_location("system_stats_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgsentinel_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgsentinel-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgsentinel_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pllua_helper():
    p=pathlib.Path(__file__).resolve().parent/"pllua-build-inputs.py"
    s=importlib.util.spec_from_file_location("pllua_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def hint_early_helper():
    p=pathlib.Path(__file__).resolve().parent/"hint-early-build-inputs.py"
    s=importlib.util.spec_from_file_location("hint_early_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgsentinel15_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgsentinel-pg15-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgsentinel15_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pguint_helper():
    p=pathlib.Path(__file__).resolve().parent/"pguint-build-inputs.py"
    s=importlib.util.spec_from_file_location("pguint_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgbouncer_fdw_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgbouncer-fdw-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgbouncer_fdw_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgtap_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgtap-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgtap_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pgaudit_helper():
    p=pathlib.Path(__file__).resolve().parent/"pgaudit-build-inputs.py"
    s=importlib.util.spec_from_file_location("pgaudit_build_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def route(slot="pg_tle|17"):
    if slot in STATVIZ_SLOTS:return statviz_helper().route(slot)
    if slot in DBMS_METADATA_SLOTS:return dbms_metadata_helper().route(slot)
    if slot in PERMISSIONS_SLOTS:return permissions_helper().route(slot)
    if slot in TRACK_SETTINGS_SLOTS:return track_settings_helper().route(slot)
    if slot in FACETING_SLOTS:return faceting_helper().route(slot)
    if slot in INDEX_ADVISOR_SLOTS:return index_advisor_helper().route(slot)
    if slot in JOBMON_SLOTS:return jobmon_helper().route(slot)
    if slot in PLAN_FILTER_SLOTS:return plan_filter_helper().route(slot)
    if slot in FAILOVER_SLOTS:return failover_slots_helper().route(slot)
    if slot in BIGM_ORDINARY_SLOTS:return bigm_ordinary_helper().route(slot)
    if slot in VARIABLES_SLOTS:return variables_helper().route(slot)
    if slot in TEXTSEARCH_SLOTS:return textsearch_helper().route(slot)
    if slot in STORE_PLANS_SLOTS:return store_plans_helper().route(slot)
    if slot in SAFEUPDATE_SLOTS:return safeupdate_helper().route(slot)
    if slot in WAL2JSON_SLOTS:return wal2json_helper().route(slot)
    if slot in TDIGEST_SLOTS:return tdigest_helper().route(slot)
    if slot in PG_BACKGROUND_SLOTS:return pg_background_helper().route(slot)
    if slot in PGTT_SLOTS:return pgtt_helper().route(slot)
    if slot in PG_WAIT_SAMPLING_SLOTS:return pg_wait_sampling_helper().route(slot)
    if slot in VECTOR_SLOTS:return vector_helper().route(slot)
    if slot in PG_QUALSTATS_SLOTS:return pg_qualstats_helper().route(slot)
    if slot in IP4R_SLOTS:return ip4r_helper().route(slot)
    if slot in PG_INCREMENTAL_SLOTS:return pg_incremental_helper().route(slot)
    if slot in CREDCHECK_SLOTS:return credcheck_helper().route(slot)
    if slot in SYSTEM_STATS_SLOTS:return system_stats_helper().route(slot)
    if slot in PGSENTINEL_SLOTS:return pgsentinel_helper().route(slot)
    if slot in PLLUA_SLOTS:return pllua_helper().route(slot)
    if slot in HINT_EARLY_SLOTS:return hint_early_helper().route(slot)
    if slot in PGSENTINEL_PG15_SLOTS:return pgsentinel15_helper().route(slot)
    if slot in PGUINT_SLOTS:return pguint_helper().route(slot)
    if slot in PGBOUNCER_FDW_SLOTS:return pgbouncer_fdw_helper().route(slot)
    if slot in PGTAP_SLOTS:return pgtap_helper().route(slot)
    if slot in PGAUDIT_SLOTS:return pgaudit_helper().route(slot)
    if slot in PLPGSQL_CHECK_SLOTS:return plpgsql_helper().route(slot)
    if slot in NOTICE_61_SLOTS:return notice61_helper().route(slot)
    if slot in BRIDGE_SOURCE_SLOTS:return bridge_helper().route(slot)
    need(slot in FIXED_SLOTS,"FIXED_FIRST_TEN_SLOT")
    name,major=slot.split("|");major=int(major);win=name=="pg_tle"
    url,sdksha=SDK_PINS[major]
    return {"slot":slot,"sequence":FIXED_SLOTS.index(slot)+1,"extension":name,"major":major,
            "mode":("SAME_RUN_PINNED_PG_TLE"+str(major)+"_SOURCE_AND_WINFLEX") if win else ("SAME_RUN_PINNED_RUM"+str(major)+"_SOURCE"),
            "source_url":SOURCE if win else RUM_SOURCE,"source_commit":COMMIT if win else RUM_COMMIT,
            "source_tar_sha256":SOURCE_SHA if win else RUM_TAR_SHA,"sdk_url":url,"sdk_sha256":sdksha,"needsWinflex":win}
def fields_for(slot="pg_tle|17"):
    fields=FIELDS if route(slot)["needsWinflex"] else FIELDS-{"receipts/winflex.json"}
    if slot in RECORD_SLOTS:fields=fields|{"receipts/provider.json","receipts/producer-frame.json","receipts/producer-approval.json"}
    if slot in HTTP_SLOTS:fields=fields|{"receipts/curl.json"}
    if slot in HINT_EARLY_SLOTS:fields=fields|{"receipts/pg-core.json"}
    return fields
def rum_helper():
    p=pathlib.Path(__file__).resolve().parent/"seq4-5-inputs.py"
    s=importlib.util.spec_from_file_location("rum_fixed_inputs",p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def need(ok,code):
    if not ok:raise ValueError(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def fact(raw):return {"bytes":len(raw),"sha256":sha(raw)}
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def parse(raw):
    def pairs(p):
        out={}
        for k,v in p:
            need(k not in out,"DUPLICATE_INPUT_FIELD");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs)
def read_files(envelope,slot="pg_tle|17"):
    need(isinstance(envelope,str) and envelope.isascii() and 0<len(envelope)<=ENVELOPE_LIMIT,"PRIVATE_EVENT_ENVELOPE_SIZE")
    obj=parse(envelope)
    need(type(obj) is dict and set(obj)==fields_for(slot),"EXACT_PRIVATE_EVENT_RECEIPT_NAMES")
    result={}
    for n,s in obj.items():
        need(isinstance(s,str) and s.isascii(),"PRIVATE_EVENT_ENCODING")
        raw=base64.b64decode(s,validate=True);need(0<len(raw)<=36000 and base64.b64encode(raw).decode()==s,"PRIVATE_EVENT_FILE_BYTES")
        need(type(parse(raw)) is dict,"PRIVATE_EVENT_JSON_OBJECT")
        result[n]=raw
    return result
def extract_event(event_path,root,slot="pg_tle|17"):
    # Do not copy the dispatch payload through environment or command arguments.
    with pathlib.Path(event_path).open("rb") as f:event=parse(f.read(2*1024*1024+1))
    envelope=event["inputs"]["private_input_envelope"]
    files=read_files(envelope,slot)
    root.mkdir(exist_ok=False)
    for n,raw in sorted(files.items()):
        p=root/n;p.parent.mkdir(exist_ok=True,parents=True)
        with p.open("xb") as f:f.write(raw)
    return {"mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","actual_envelope_sha256":sha(envelope.encode("ascii")),
            "actual_receipt_bytes_by_file":{n:fact(b) for n,b in sorted(files.items())},"rawOriginalsInEnvelope":False}
def approved(a,slot="pg_tle|17"):
    # Explicit scope only, in addition to existing exact slot/capsule/auth checks.
    r=route(slot)
    win=(a.get("allow_pinned_winflex_get") is True and a.get("winflex_url")==WIN_URL and a.get("winflex_sha256")==WIN_SHA) if r["needsWinflex"] else (a.get("allow_pinned_winflex_get") is False and a.get("winflex_url") is None and a.get("winflex_sha256") is None)
    curl=(a.get("allow_pinned_curl_get") is True and a.get("curl_url")==bridge_helper().CURL_URL and a.get("curl_sha256")==bridge_helper().CURL_SHA) if slot in HTTP_SLOTS else (a.get("allow_pinned_curl_get") in (None,False) and a.get("curl_url") is None and a.get("curl_sha256") is None)
    wheel=(plpgsql_helper().wheel_approved(a,slot) if slot in PLPGSQL_CHECK_SLOTS else a.get("allow_pinned_plpgsql_tool_wheels_get") in (None,False) and a.get("plpgsql_tool_wheels") is None)
    notice61_extra=(notice61_helper().extra_approved(a,slot) if slot in NOTICE_61_SLOTS else a.get("allow_pinned_meson_ninja_get") in (None,False) and a.get("meson_ninja_pins") is None and a.get("allow_pinned_h3_core_fetch_get") in (None,False) and a.get("h3_core_pin") is None)
    statviz_extra=statviz_helper().extra_approved(a) if slot in STATVIZ_SLOTS else True
    dbms_metadata_extra=dbms_metadata_helper().extra_approved(a) if slot in DBMS_METADATA_SLOTS else True
    permissions_extra=permissions_helper().extra_approved(a) if slot in PERMISSIONS_SLOTS else True
    track_settings_extra=track_settings_helper().extra_approved(a) if slot in TRACK_SETTINGS_SLOTS else True
    faceting_extra=faceting_helper().extra_approved(a) if slot in FACETING_SLOTS else True
    index_advisor_extra=index_advisor_helper().extra_approved(a) if slot in INDEX_ADVISOR_SLOTS else True
    jobmon_extra=jobmon_helper().extra_approved(a) if slot in JOBMON_SLOTS else True
    plan_filter_extra=plan_filter_helper().extra_approved(a) if slot in PLAN_FILTER_SLOTS else True
    failover_extra=failover_slots_helper().extra_approved(a) if slot in FAILOVER_SLOTS else True
    bigm_ordinary_extra=bigm_ordinary_helper().extra_approved(a) if slot in BIGM_ORDINARY_SLOTS else True
    variables_extra=variables_helper().extra_approved(a) if slot in VARIABLES_SLOTS else True
    textsearch_extra=textsearch_helper().extra_approved(a) if slot in TEXTSEARCH_SLOTS else True
    store_plans_extra=store_plans_helper().extra_approved(a) if slot in STORE_PLANS_SLOTS else True
    safeupdate_extra=safeupdate_helper().extra_approved(a) if slot in SAFEUPDATE_SLOTS else True
    wal2json_extra=wal2json_helper().extra_approved(a) if slot in WAL2JSON_SLOTS else True
    tdigest_extra=tdigest_helper().extra_approved(a) if slot in TDIGEST_SLOTS else True
    pg_background_extra=pg_background_helper().extra_approved(a) if slot in PG_BACKGROUND_SLOTS else True
    pgtt_extra=pgtt_helper().extra_approved(a) if slot in PGTT_SLOTS else True
    pg_wait_sampling_extra=pg_wait_sampling_helper().extra_approved(a) if slot in PG_WAIT_SAMPLING_SLOTS else True
    vector_extra=vector_helper().extra_approved(a) if slot in VECTOR_SLOTS else True
    pg_qualstats_extra=pg_qualstats_helper().extra_approved(a) if slot in PG_QUALSTATS_SLOTS else True
    ip4r_extra=ip4r_helper().extra_approved(a) if slot in IP4R_SLOTS else True
    pg_incremental_extra=pg_incremental_helper().extra_approved(a) if slot in PG_INCREMENTAL_SLOTS else True
    credcheck_extra=credcheck_helper().extra_approved(a) if slot in CREDCHECK_SLOTS else True
    system_stats_extra=system_stats_helper().extra_approved(a) if slot in SYSTEM_STATS_SLOTS else True
    pgsentinel_extra=pgsentinel_helper().extra_approved(a) if slot in PGSENTINEL_SLOTS else True
    pgsentinel15_extra=pgsentinel15_helper().extra_approved(a) if slot in PGSENTINEL_PG15_SLOTS else True
    pguint_extra=pguint_helper().extra_approved(a) if slot in PGUINT_SLOTS else True
    pgbouncer_fdw_extra=pgbouncer_fdw_helper().extra_approved(a) if slot in PGBOUNCER_FDW_SLOTS else True
    pgtap_extra=pgtap_helper().extra_approved(a) if slot in PGTAP_SLOTS else True
    pgaudit_extra=pgaudit_helper().extra_approved(a) if slot in PGAUDIT_SLOTS else True
    core=hint_early_helper().extra_approved(a,slot) if slot in HINT_EARLY_SLOTS else (a.get("allow_pinned_pg_core_get") in (None,False) and all(a.get(k) is None for k in ("pg_core_url","pg_core_sha256","pg_core_bytes")))
    lua=pllua_helper().extra_approved(a,slot) if slot in PLLUA_SLOTS else (a.get("allow_pinned_pllua_lua_get") in (None,False) and a.get("pllua_lua_pin") is None)
    return (lua and core and pgsentinel15_extra and pguint_extra and pgsentinel_extra and system_stats_extra and credcheck_extra and pg_incremental_extra and ip4r_extra and pg_qualstats_extra and vector_extra and pgbouncer_fdw_extra and pgtap_extra and pgaudit_extra and pg_wait_sampling_extra and pgtt_extra and pg_background_extra and tdigest_extra and wal2json_extra and safeupdate_extra and store_plans_extra and textsearch_extra and variables_extra and bigm_ordinary_extra and failover_extra and plan_filter_extra and jobmon_extra and index_advisor_extra and faceting_extra and track_settings_extra and permissions_extra and dbms_metadata_extra and statviz_extra and notice61_extra and wheel and curl and a.get("source_intake_mode")==r["mode"] and a.get("allow_pinned_source_get") is True
        and a.get("source_git_url")==r["source_url"] and a.get("source_commit")==r["source_commit"]
        and win and a.get("allow_pinned_get") is True and a.get("sdk_url")==r["sdk_url"] and a.get("sdk_sha256")==r["sdk_sha256"]
        and a.get("private_dispatch_inputs_only") is True and a.get("no_other_external_get_or_public_output") is True)
def source_lock(root):
    d=root/"build/extensions/pg_tle/final-ten-input-lock.json"
    lock=parse(d.read_bytes());need(lock["sourceCommit"]==COMMIT and len(lock["sourceFiles"])==104,"PG_TLE_FIXED_SOURCE_LOCK")
    return lock
def source_reference(root,obj,slot="pg_tle|17"):
    if slot in STATVIZ_SLOTS:return statviz_helper().source_reference(root,obj,slot)
    if slot in DBMS_METADATA_SLOTS:return dbms_metadata_helper().source_reference(root,obj,slot)
    if slot in PERMISSIONS_SLOTS:return permissions_helper().source_reference(root,obj,slot)
    if slot in TRACK_SETTINGS_SLOTS:return track_settings_helper().source_reference(root,obj,slot)
    if slot in FACETING_SLOTS:return faceting_helper().source_reference(root,obj,slot)
    if slot in INDEX_ADVISOR_SLOTS:return index_advisor_helper().source_reference(root,obj,slot)
    if slot in JOBMON_SLOTS:return jobmon_helper().source_reference(root,obj,slot)
    if slot in PLAN_FILTER_SLOTS:return plan_filter_helper().source_reference(root,obj,slot)
    if slot in FAILOVER_SLOTS:return failover_slots_helper().source_reference(root,obj,slot)
    if slot in BIGM_ORDINARY_SLOTS:return bigm_ordinary_helper().source_reference(root,obj,slot)
    if slot in VARIABLES_SLOTS:return variables_helper().source_reference(root,obj,slot)
    if slot in TEXTSEARCH_SLOTS:return textsearch_helper().source_reference(root,obj,slot)
    if slot in STORE_PLANS_SLOTS:return store_plans_helper().source_reference(root,obj,slot)
    if slot in SAFEUPDATE_SLOTS:return safeupdate_helper().source_reference(root,obj,slot)
    if slot in WAL2JSON_SLOTS:return wal2json_helper().source_reference(root,obj,slot)
    if slot in TDIGEST_SLOTS:return tdigest_helper().source_reference(root,obj,slot)
    if slot in PG_BACKGROUND_SLOTS:return pg_background_helper().source_reference(root,obj,slot)
    if slot in PGTT_SLOTS:return pgtt_helper().source_reference(root,obj,slot)
    if slot in PG_WAIT_SAMPLING_SLOTS:return pg_wait_sampling_helper().source_reference(root,obj,slot)
    if slot in VECTOR_SLOTS:return vector_helper().source_reference(root,obj,slot)
    if slot in PG_QUALSTATS_SLOTS:return pg_qualstats_helper().source_reference(root,obj,slot)
    if slot in IP4R_SLOTS:return ip4r_helper().source_reference(root,obj,slot)
    if slot in PG_INCREMENTAL_SLOTS:return pg_incremental_helper().source_reference(root,obj,slot)
    if slot in CREDCHECK_SLOTS:return credcheck_helper().source_reference(root,obj,slot)
    if slot in SYSTEM_STATS_SLOTS:return system_stats_helper().source_reference(root,obj,slot)
    if slot in PGSENTINEL_SLOTS:return pgsentinel_helper().source_reference(root,obj,slot)
    if slot in PLLUA_SLOTS:return pllua_helper().source_reference(root,obj,slot)
    if slot in HINT_EARLY_SLOTS:return hint_early_helper().source_reference(root,obj,slot)
    if slot in PGSENTINEL_PG15_SLOTS:return pgsentinel15_helper().source_reference(root,obj,slot)
    if slot in PGUINT_SLOTS:return pguint_helper().source_reference(root,obj,slot)
    if slot in PGBOUNCER_FDW_SLOTS:return pgbouncer_fdw_helper().source_reference(root,obj,slot)
    if slot in PGTAP_SLOTS:return pgtap_helper().source_reference(root,obj,slot)
    if slot in PGAUDIT_SLOTS:return pgaudit_helper().source_reference(root,obj,slot)
    if slot in PLPGSQL_CHECK_SLOTS:return plpgsql_helper().source_reference(root,obj,slot)
    if slot in NOTICE_61_SLOTS:return notice61_helper().source_reference(root,obj,slot)
    if slot in BRIDGE_SOURCE_SLOTS:return bridge_helper().source_reference(root,obj,slot)
    if not route(slot)["needsWinflex"]:return rum_helper().source_reference(root,obj)
    lock=source_lock(root)
    need(obj["schema"]=="pgextwin.seq1.retained-source-reference/v1" and obj["sourceCommit"]==COMMIT
         and obj["sourceArchive"]=={"bytes":161369,"sha256":SOURCE_SHA}
         and obj["sourceRoster"]==lock["sourceFiles"] and obj["actualGitCheckoutVerified"] is False,
         "EXACT_RETAINED_SOURCE_REFERENCE")
    return lock
def notice_reference(root,source,notice,slot="pg_tle|17"):
    if slot in STATVIZ_SLOTS:return statviz_helper().notice_reference(root,source,notice,slot)
    if slot in DBMS_METADATA_SLOTS:return dbms_metadata_helper().notice_reference(root,source,notice,slot)
    if slot in PERMISSIONS_SLOTS:return permissions_helper().notice_reference(root,source,notice,slot)
    if slot in TRACK_SETTINGS_SLOTS:return track_settings_helper().notice_reference(root,source,notice,slot)
    if slot in FACETING_SLOTS:return faceting_helper().notice_reference(root,source,notice,slot)
    if slot in INDEX_ADVISOR_SLOTS:return index_advisor_helper().notice_reference(root,source,notice,slot)
    if slot in JOBMON_SLOTS:return jobmon_helper().notice_reference(root,source,notice,slot)
    if slot in PLAN_FILTER_SLOTS:return plan_filter_helper().notice_reference(root,source,notice,slot)
    if slot in FAILOVER_SLOTS:return failover_slots_helper().notice_reference(root,source,notice,slot)
    if slot in BIGM_ORDINARY_SLOTS:return bigm_ordinary_helper().notice_reference(root,source,notice,slot)
    if slot in VARIABLES_SLOTS:return variables_helper().notice_reference(root,source,notice,slot)
    if slot in TEXTSEARCH_SLOTS:return textsearch_helper().notice_reference(root,source,notice,slot)
    if slot in STORE_PLANS_SLOTS:return store_plans_helper().notice_reference(root,source,notice,slot)
    if slot in SAFEUPDATE_SLOTS:return safeupdate_helper().notice_reference(root,source,notice,slot)
    if slot in WAL2JSON_SLOTS:return wal2json_helper().notice_reference(root,source,notice,slot)
    if slot in TDIGEST_SLOTS:return tdigest_helper().notice_reference(root,source,notice,slot)
    if slot in PG_BACKGROUND_SLOTS:return pg_background_helper().notice_reference(root,source,notice,slot)
    if slot in PGTT_SLOTS:return pgtt_helper().notice_reference(root,source,notice,slot)
    if slot in PG_WAIT_SAMPLING_SLOTS:return pg_wait_sampling_helper().notice_reference(root,source,notice,slot)
    if slot in VECTOR_SLOTS:return vector_helper().notice_reference(root,source,notice,slot)
    if slot in PG_QUALSTATS_SLOTS:return pg_qualstats_helper().notice_reference(root,source,notice,slot)
    if slot in IP4R_SLOTS:return ip4r_helper().notice_reference(root,source,notice,slot)
    if slot in PG_INCREMENTAL_SLOTS:return pg_incremental_helper().notice_reference(root,source,notice,slot)
    if slot in CREDCHECK_SLOTS:return credcheck_helper().notice_reference(root,source,notice,slot)
    if slot in SYSTEM_STATS_SLOTS:return system_stats_helper().notice_reference(root,source,notice,slot)
    if slot in PGSENTINEL_SLOTS:return pgsentinel_helper().notice_reference(root,source,notice,slot)
    if slot in PLLUA_SLOTS:return pllua_helper().notice_reference(root,source,notice,slot)
    if slot in HINT_EARLY_SLOTS:return hint_early_helper().notice_reference(root,source,notice,slot)
    if slot in PGSENTINEL_PG15_SLOTS:return pgsentinel15_helper().notice_reference(root,source,notice,slot)
    if slot in PGUINT_SLOTS:return pguint_helper().notice_reference(root,source,notice,slot)
    if slot in PGBOUNCER_FDW_SLOTS:return pgbouncer_fdw_helper().notice_reference(root,source,notice,slot)
    if slot in PGTAP_SLOTS:return pgtap_helper().notice_reference(root,source,notice,slot)
    if slot in PGAUDIT_SLOTS:return pgaudit_helper().notice_reference(root,source,notice,slot)
    if slot in PLPGSQL_CHECK_SLOTS:return plpgsql_helper().notice_reference(root,source,notice,slot)
    if slot in NOTICE_61_SLOTS:return notice61_helper().notice_reference(root,source,notice,slot)
    if slot in BRIDGE_SOURCE_SLOTS:return bridge_helper().notice_reference(root,source,notice,slot)
    if not route(slot)["needsWinflex"]:return rum_helper().notice_reference(root,source,notice)
    # Six actual input identities from the retained source and actual candidate
    # bytes; no claim about a not-yet-built final package.
    lock=source_reference(root,source,slot)
    ext=root/"build/extensions/pg_tle";d=parse((ext/"extension.json").read_bytes());obs={}
    for v in d["license"]["files"]:
        p=v["repositoryPath"];b=(ext/p).read_bytes()
        if "upstreamPath" in v:need(fact(b)==lock["sourceFiles"][v["upstreamPath"]],"PRESERVED_SOURCE_NOTICE_BYTES")
        else:need(sha(b)==v["sha256"],"PACKAGING_NOTICE_BYTES")
        obs[p]={"origin":v.get("origin","upstream"),**fact(b)}
    need(len(obs)==6 and notice["members"]==obs and notice["actualFinalZipClosure"] is False,"ACTUAL_NOTICE_INPUT_ROSTER")
    return obs
def prior_host_receipt(obj,key):
    need(obj["schema"]=="pgextwin.static-local-original-receipt/v1" and obj["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and obj["key"]==key
         and obj["platformObserved"]=="Windows" and obj["originalDeleted"] is True and obj["bytesUploaded"] is False
         and obj["formalBindingCount"]==0,"GENUINE_HOST_STATIC_RECEIPT")
    return obj
def observed_isolation(obj):
    need(obj["schema"]=="pgextwin.private-pgport-live/v1" and obj["status"]=="PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL"
         and obj["repo"]=="pgextwin/private-prep" and obj["port"]==15432 and obj["formalBindingCount"]==0
         and all(obj[k] is True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")),
         "POSITIVE_PRIOR_PGPORT_OBSERVATION_REQUIRED")
def git_env():
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","ASKPASS","GIT_CONFIG","GITHUB_","ACTIONS_"))}
    e.update({"GIT_TERMINAL_PROMPT":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":os.devnull,"GIT_LFS_SKIP_SMUDGE":"1"})
    return e
def git(where,*args,timeout=60):
    p=subprocess.run(["git","--no-replace-objects","-c","credential.helper=","-c","http.followRedirects=false",
         "-c","core.autocrlf=false","-c","core.eol=lf","-C",str(where),*args],env=git_env(),capture_output=True,timeout=timeout)
    need(p.returncode==0,"PINNED_GIT_OPERATION_FAILED")
    return p.stdout
def acquire_source(root,work,prior,slot="pg_tle|17"):
    if slot in STATVIZ_SLOTS:return statviz_helper().acquire_source(root,work,prior,slot,git)
    if slot in DBMS_METADATA_SLOTS:return dbms_metadata_helper().acquire_source(root,work,prior,slot,git)
    if slot in PERMISSIONS_SLOTS:return permissions_helper().acquire_source(root,work,prior,slot,git)
    if slot in TRACK_SETTINGS_SLOTS:return track_settings_helper().acquire_source(root,work,prior,slot,git)
    if slot in FACETING_SLOTS:return faceting_helper().acquire_source(root,work,prior,slot,git)
    if slot in INDEX_ADVISOR_SLOTS:return index_advisor_helper().acquire_source(root,work,prior,slot,git)
    if slot in JOBMON_SLOTS:return jobmon_helper().acquire_source(root,work,prior,slot,git)
    if slot in PLAN_FILTER_SLOTS:return plan_filter_helper().acquire_source(root,work,prior,slot,git)
    if slot in FAILOVER_SLOTS:return failover_slots_helper().acquire_source(root,work,prior,slot,git)
    if slot in BIGM_ORDINARY_SLOTS:return bigm_ordinary_helper().acquire_source(root,work,prior,slot,git)
    if slot in VARIABLES_SLOTS:return variables_helper().acquire_source(root,work,prior,slot,git)
    if slot in TEXTSEARCH_SLOTS:return textsearch_helper().acquire_source(root,work,prior,slot,git)
    if slot in STORE_PLANS_SLOTS:return store_plans_helper().acquire_source(root,work,prior,slot,git)
    if slot in SAFEUPDATE_SLOTS:return safeupdate_helper().acquire_source(root,work,prior,slot,git)
    if slot in WAL2JSON_SLOTS:return wal2json_helper().acquire_source(root,work,prior,slot,git)
    if slot in TDIGEST_SLOTS:return tdigest_helper().acquire_source(root,work,prior,slot,git)
    if slot in PG_BACKGROUND_SLOTS:return pg_background_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGTT_SLOTS:return pgtt_helper().acquire_source(root,work,prior,slot,git)
    if slot in PG_WAIT_SAMPLING_SLOTS:return pg_wait_sampling_helper().acquire_source(root,work,prior,slot,git)
    if slot in VECTOR_SLOTS:return vector_helper().acquire_source(root,work,prior,slot,git)
    if slot in PG_QUALSTATS_SLOTS:return pg_qualstats_helper().acquire_source(root,work,prior,slot,git)
    if slot in IP4R_SLOTS:return ip4r_helper().acquire_source(root,work,prior,slot,git)
    if slot in PG_INCREMENTAL_SLOTS:return pg_incremental_helper().acquire_source(root,work,prior,slot,git)
    if slot in CREDCHECK_SLOTS:return credcheck_helper().acquire_source(root,work,prior,slot,git)
    if slot in SYSTEM_STATS_SLOTS:return system_stats_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGSENTINEL_SLOTS:return pgsentinel_helper().acquire_source(root,work,prior,slot,git)
    if slot in PLLUA_SLOTS:return pllua_helper().acquire_source(root,work,prior,slot,git)
    if slot in HINT_EARLY_SLOTS:return hint_early_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGSENTINEL_PG15_SLOTS:return pgsentinel15_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGUINT_SLOTS:return pguint_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGBOUNCER_FDW_SLOTS:return pgbouncer_fdw_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGTAP_SLOTS:return pgtap_helper().acquire_source(root,work,prior,slot,git)
    if slot in PGAUDIT_SLOTS:return pgaudit_helper().acquire_source(root,work,prior,slot,git)
    if slot in PLPGSQL_CHECK_SLOTS:return plpgsql_helper().acquire_source(root,work,prior,slot,git)
    if slot in NOTICE_61_SLOTS:return notice61_helper().acquire_source(root,work,prior,slot,git)
    if slot in BRIDGE_SOURCE_SLOTS:return bridge_helper().acquire_source(root,work,prior,slot,git)
    r=route(slot);lock=source_reference(root,prior,slot)
    up=work/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet")
    # The only authorized Git URL and hash. Never use a tag, branch, alternate
    # endpoint, credential, submodule or fallback source.
    git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",r["source_url"],r["source_commit"],timeout=180)
    need(git(up,"cat-file","-t",r["source_commit"]).strip()==b"commit","ACTUAL_UPSTREAM_COMMIT_OBJECT")
    git(up,"checkout","--quiet","--detach",r["source_commit"])
    need(git(up,"rev-parse","HEAD").strip().decode()==r["source_commit"],"ACTUAL_PINNED_GIT_HEAD")
    need(git(up,"status","--porcelain","--untracked-files=all")==b"","ACTUAL_CLEAN_SOURCE_CHECKOUT")
    verified={}
    for n,expected in sorted(lock["sourceFiles"].items()):
        p=up/n
        need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(up.resolve()),"ACTUAL_SOURCE_REGULAR_MEMBER")
        raw=p.read_bytes()
        need(fact(raw)==expected and git(up,"cat-file","blob",r["source_commit"]+":"+n)==raw,"ACTUAL_GIT_SOURCE_BYTES")
        verified[n]=fact(raw)
    return up,{"status":"ACTUAL_PINNED_GIT_CHECKOUT_MATCH","gitOrigin":r["source_url"],"actualCommit":r["source_commit"],
               "matchedSourceFiles":len(verified),"sourceRosterSha256":sha(canonical(verified)),
               "retainedSourceArchiveSha256":r["source_tar_sha256"],"actualGitCheckoutVerified":True,"formalBindingCount":0}
def acquire_winflex(host,work,prior,slot="pg_tle|17"):
    need(route(slot)["needsWinflex"],"WINFLEX_NOT_DECLARED_FOR_SLOT")
    prior_host_receipt(prior,"winflex")
    composer,bridge,mods,specs=host.contract();spec=specs["winflex"]
    need(spec["officialOrigin"]==WIN_URL and spec["sha256"]==WIN_SHA,"FIXED_WINFLEX_ORIGIN")
    p=work/spec["filename"]
    info=host.download(spec,p)
    rec=composer.host_intake(spec,p,bridge,*mods)
    need(rec["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and rec["actual"]==prior["actual"]
         and rec["platformObserved"]==prior["platformObserved"]=="Windows","SAME_RUN_WINFLEX_STATIC_IDENTITY")
    return p,{"download":info,"actualStaticReceipt":rec,"rawFileOwnedByCurrentRun":True}
def curl_receipt(prior):
    b=bridge_helper();prior_host_receipt(prior,"curl")
    download=prior["download"];actual=prior["actual"]
    need(download["origin"]==b.CURL_URL and download["sha256"]==b.CURL_SHA and download["bytes"]==b.CURL_BYTES and
         actual["archive"]["sha256"]==b.CURL_SHA and actual["archive"]["bytes"]==b.CURL_BYTES and
         actual["requiredMembers"]["COPYING"]["sha256"]==b.CURL_COPYING_SHA and "CMakeLists.txt" in actual["requiredMembers"] and prior["executedOriginal"] is False,
         "ACTUAL_PRIOR_CURL_ORIGINAL_IDENTITY")
    return prior
def acquire_curl(host,work,prior,slot):
    need(slot in HTTP_SLOTS,"CURL_NOT_DECLARED_FOR_SLOT")
    b=bridge_helper();curl_receipt(prior)
    composer,bridge,mods,specs=host.contract();spec=specs["curl"]
    need(spec["officialOrigin"]==b.CURL_URL and spec["sha256"]==b.CURL_SHA and spec["bytes"]==b.CURL_BYTES and
         spec["requiredMembers"]["COPYING"]["sha256"]==b.CURL_COPYING_SHA,"FIXED_CURL_ORIGIN_AND_LICENSE")
    p=work/spec["filename"];info=host.download(spec,p)
    rec=composer.host_intake(spec,p,bridge,*mods)
    need(rec["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and rec["actual"]==prior["actual"] and rec["platformObserved"]=="Windows","SAME_RUN_CURL_STATIC_IDENTITY")
    return p,{"download":info,"actualStaticReceipt":rec,"rawFileOwnedByCurrentRun":True}
