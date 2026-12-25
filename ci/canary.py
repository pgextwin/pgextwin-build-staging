"""Bounded local-only actual RUM canary for new final-ten DLL. No raw rows/logs.
Caller owns Windows LocalService cluster, firewall and exact pinned DLL ACL.
"""
import ctypes,ctypes.wintypes as wt,hashlib,json,os,re,queue,subprocess,threading,time
from pathlib import Path
import rank_contract as rank
import ordered_pairs as reviewed
B=Path(__file__).resolve().parent
PIN=json.loads((B/"pin.json").read_bytes())
PREFIX="__RUM_CANARY_"
SETUP_SQL = r"""
SET client_min_messages = warning;
CREATE EXTENSION rum;
CREATE SCHEMA canary;
SET search_path = canary, public;

-- Exact PGPRO-1175 operator class shape from original sql/rum_validate.sql:35-50
-- (unmodified upstream fixture itself stays untouched in fixtures/sql/).
CREATE OPERATOR CLASS canary.rum_tsvector_norm_ops
FOR TYPE tsvector USING rum
AS
    OPERATOR        1       @@ (tsvector, tsquery),
    OPERATOR        2       <=> (tsvector, rum_distance_query) FOR ORDER BY pg_catalog.float_ops,
    FUNCTION        1       gin_cmp_tslexeme(text, text),
    FUNCTION        2       rum_extract_tsvector(tsvector,internal,internal,internal,internal),
    FUNCTION        3       rum_extract_tsquery(tsquery,internal,smallint,internal,internal,internal,internal),
    FUNCTION        4       rum_tsquery_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
    FUNCTION        5       gin_cmp_prefix(text,text,smallint,internal),
    FUNCTION        6       rum_tsvector_config(internal),
    FUNCTION        7       rum_tsquery_pre_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
    FUNCTION        8       rum_tsquery_distance(internal,smallint,tsvector,int,internal,internal,internal,internal,internal),
    FUNCTION        10      rum_ts_join_pos(internal, internal),
    STORAGE         text;

-- 1. Main deterministic multi-row table (best-ranked rows deliberately at higher id/TID;
--    diverse document lengths, repeated lexemes, weights, ties, empty & NULL vectors).
CREATE TABLE canary.docs (
    id int NOT NULL,
    tag text NOT NULL,
    score_f8 float8 NOT NULL,
    a tsvector
);

-- Rows inserted in deliberate anti-rank TID order so TID order != rank order,
-- and with short vs very long filler documents so methods 0,1,2,4,8,16,32 re-rank rows.
INSERT INTO canary.docs (id, tag, score_f8, a) VALUES
    (1,  'drop', 99.0,  NULL),
    (2,  'keep', 88.0,  ''::tsvector),
    (3,  'keep', 77.0,  to_tsvector('pg_catalog.english', 'unrelated zebra yak walrus')),
    (4,  'drop', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('fillerword ', 120) || 'delta')),
    (5,  'keep', 25.0,  to_tsvector('pg_catalog.english', 'alpha beta ' || repeat('noise ', 80) || 'omega')),
    (6,  'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('unique1 unique2 unique3 unique4 unique5 ', 25))),
    (7,  'drop', 15.0,  to_tsvector('pg_catalog.english', 'beta gamma delta')),
    (8,  'keep', 5.0,   to_tsvector('pg_catalog.english', 'alpha alpha beta ' || repeat('pad ', 40))),
    (9,  'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha alpha alpha ' || repeat('filler ', 90))),
    (10, 'keep', 20.0,  setweight(to_tsvector('pg_catalog.english', 'alpha'), 'D') || setweight(to_tsvector('pg_catalog.english', 'beta gamma'), 'C')),
    (11, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha beta gamma')),
    (12, 'drop', 12.0,  to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('longtail ', 60))),
    -- Deliberate exact tie group (ids 13, 14, 15, 16 have identical tsvector, different tag & score_f8)
    (13, 'tie_c', 30.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (14, 'tie_a', 10.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (15, 'tie_b', 10.0, to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    (16, 'tie_a', 2.0,  to_tsvector('pg_catalog.english', 'alpha beta delta tiegroup')),
    -- Diverse unique-word counts vs total-word counts (separates method 2 vs 8 vs 16 vs 32)
    (17, 'keep', 14.0,  to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha ' || repeat('same ', 50))),
    (18, 'keep', 11.0,  to_tsvector('pg_catalog.english', 'alpha ' || (SELECT string_agg('u' || g::text, ' ') FROM generate_series(1, 55) g))),
    (19, 'keep', 9.0,   to_tsvector('pg_catalog.english', 'alpha beta alpha beta')),
    (20, 'drop', 8.0,   to_tsvector('pg_catalog.english', 'alpine alpha omega beta')),
    (21, 'keep', 10.5,  setweight(to_tsvector('pg_catalog.english', 'alpha beta'), 'A') || setweight(to_tsvector('pg_catalog.english', 'gamma'), 'B')),
    (22, 'keep', 10.2,  to_tsvector('pg_catalog.english', 'alpha beta alpha beta alpha beta')),
    (23, 'keep', 1.0,   setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha beta'), 'A')),
    (24, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha beta')),
    (25, 'keep', 50.0,  to_tsvector('pg_catalog.english', 'gamma gamma gamma')),
    (26, 'keep', 40.0,  to_tsvector('pg_catalog.english', 'alpine alps alpha')),
    (27, 'drop', 35.0,  to_tsvector('pg_catalog.english', 'alpha beta omega')),
    (28, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'alpha ' || repeat('x ', 15) || 'beta')),
    (29, 'keep', 10.0,  to_tsvector('pg_catalog.english', 'beta alpha')),
    (30, 'keep', 10.0,  setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha alpha'), 'A'));

-- Additional synthetic rows (ids 31..60) with varied lengths and positions
INSERT INTO canary.docs (id, tag, score_f8, a)
SELECT
    30 + g,
    CASE WHEN g % 3 = 0 THEN 'drop' ELSE 'keep' END,
    ((g * 7) % 23)::float8,
    CASE
        WHEN g % 10 = 0 THEN ''::tsvector
        WHEN g % 10 = 5 THEN NULL
        WHEN g % 4 = 0 THEN to_tsvector('pg_catalog.english', 'alpha ' || repeat('w' || g::text || ' ', 1 + (g % 25)) || 'beta')
        WHEN g % 4 = 1 THEN to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('dup ', g * 2))
        WHEN g % 4 = 2 THEN to_tsvector('pg_catalog.english', 'beta delta ' || repeat('z ', g))
        ELSE to_tsvector('pg_catalog.english', repeat('alpha ', 1 + (g % 5)) || 'beta gamma')
    END
FROM generate_series(1, 30) g;

CREATE INDEX rum_norm_idx ON canary.docs USING rum (a canary.rum_tsvector_norm_ops);

-- 2. Multi-column plain index where target tsvector column is attno = 2 (NOT attno = 1!),
--    mixing float8 (rum_float8_ops <=>) and float4 (rum_tsvector_norm_ops <=>).
CREATE TABLE canary.docs_multi AS SELECT id, tag, score_f8, a FROM canary.docs;
CREATE INDEX rum_multi_idx ON canary.docs_multi USING rum (score_f8 rum_float8_ops, a canary.rum_tsvector_norm_ops);

-- 3. Scale table (2,000 rows) for posting-tree coverage, nonzero rum_fuzzy_search_limit,
--    and bounded LIMIT 1 resource/queue observation.
CREATE TABLE canary.docs_scale (
    id int NOT NULL,
    tag text NOT NULL,
    a tsvector
);
INSERT INTO canary.docs_scale (id, tag, a)
SELECT
    g,
    CASE WHEN g % 5 = 0 THEN 'keep' ELSE 'other' END,
    CASE
        WHEN g = 1997 THEN setweight(to_tsvector('pg_catalog.english', 'alpha alpha alpha alpha alpha alpha'), 'A')
        WHEN g = 1998 THEN to_tsvector('pg_catalog.english', 'alpha beta')
        WHEN g % 50 = 0 THEN NULL
        WHEN g % 50 = 25 THEN ''::tsvector
        WHEN g % 3 = 0 THEN to_tsvector('pg_catalog.english', 'alpha ' || repeat('filler ', 5 + (g % 30)) || 'beta')
        WHEN g % 3 = 1 THEN to_tsvector('pg_catalog.english', 'alpha gamma ' || repeat('term' || (g % 17)::text || ' ', 3 + (g % 12)))
        ELSE to_tsvector('pg_catalog.english', 'unrelated ' || repeat('noise ', 1 + (g % 10)))
    END
FROM generate_series(1, 2000) g;
CREATE INDEX rum_scale_norm_idx ON canary.docs_scale USING rum (a canary.rum_tsvector_norm_ops);

-- 4. MVCC / HOT table with fillfactor=70 to encourage HOT updates on payload.
CREATE TABLE canary.docs_mvcc (
    id int NOT NULL,
    payload text NOT NULL,
    a tsvector
) WITH (fillfactor = 70);
INSERT INTO canary.docs_mvcc (id, payload, a)
SELECT id, tag || '_v0', a FROM canary.docs WHERE id <= 30;
CREATE INDEX rum_mvcc_norm_idx ON canary.docs_mvcc USING rum (a canary.rum_tsvector_norm_ops);

-- 5. Unaffected stock opclasses table (tsvector, tsvector_hash, timestamp, timestamptz,
--    inet, cidr, text, varchar, anyarray).
CREATE TABLE canary.stock_tbl (
    id int NOT NULL,
    tsv tsvector,
    ts timestamp,
    tstz timestamptz,
    ip inet,
    net cidr,
    txt text,
    vch varchar(64),
    arr int4[]
);
INSERT INTO canary.stock_tbl (id, tsv, ts, tstz, ip, net, txt, vch, arr) VALUES
    (1, to_tsvector('pg_catalog.english', 'alpha beta gamma'), '2026-01-01 00:00:00', '2026-01-01 00:00:00+00', '10.0.0.1', '10.0.0.0/24', 'apple', 'apple', ARRAY[1,2,3]),
    (2, to_tsvector('pg_catalog.english', 'alpha alpha delta'), '2026-01-05 12:00:00', '2026-01-05 12:00:00+00', '10.0.1.5', '10.0.1.0/24', 'apricot', 'apricot', ARRAY[2,3,4]),
    (3, to_tsvector('pg_catalog.english', 'beta gamma epsilon'), '2026-01-02 06:00:00', '2026-01-02 06:00:00+00', '192.168.1.9', '192.168.1.0/24', 'banana', 'banana', ARRAY[5,6]),
    (4, to_tsvector('pg_catalog.english', 'alpha beta alpha'), '2026-01-03 03:00:00', '2026-01-03 03:00:00+00', '10.0.0.2', '10.0.0.0/24', 'cherry', 'cherry', ARRAY[1,3,5]),
    (5, ''::tsvector, '2026-01-10 00:00:00', '2026-01-10 00:00:00+00', '172.16.0.1', '172.16.0.0/16', 'date', 'date', ARRAY[]::int4[]),
    (6, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL);

CREATE INDEX stock_tsv_idx ON canary.stock_tbl USING rum (tsv rum_tsvector_ops);
-- Hash index is created only after the stock_tsv index case, so they never compete.
CREATE INDEX stock_ts_idx ON canary.stock_tbl USING rum (ts rum_timestamp_ops);
CREATE INDEX stock_tstz_idx ON canary.stock_tbl USING rum (tstz rum_timestamptz_ops);
CREATE INDEX stock_inet_idx ON canary.stock_tbl USING rum (ip rum_inet_ops);
CREATE INDEX stock_cidr_idx ON canary.stock_tbl USING rum (net rum_cidr_ops);
CREATE INDEX stock_text_idx ON canary.stock_tbl USING rum (txt rum_text_ops);
CREATE INDEX stock_vch_idx ON canary.stock_tbl USING rum (vch rum_varchar_ops);
CREATE INDEX stock_arr_idx ON canary.stock_tbl USING rum (arr rum_anyarray_ops);

ANALYZE canary.docs;
ANALYZE canary.docs_multi;
ANALYZE canary.docs_scale;
ANALYZE canary.docs_mvcc;
ANALYZE canary.stock_tbl;
"""


def need(ok,code):
    if not ok:raise ValueError(code)
def sha_file(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(path):return os.path.normcase(os.path.realpath(str(path)))
def code(e):
    t=str(e);return t if re.fullmatch(r"[A-Z0-9_]{1,100}",t) else type(e).__name__

def proc_facts(pid,pgexe,dll):
    """Query only the backend PID returned by this owned local session."""
    need(os.name=="nt" and type(pid) is int and pid>0,"BACKEND_PID")
    k=ctypes.WinDLL("kernel32",use_last_error=True);p=ctypes.WinDLL("psapi",use_last_error=True)
    H=wt.HANDLE;D=wt.DWORD;BBOOL=wt.BOOL
    k.OpenProcess.argtypes=[D,BBOOL,D];k.OpenProcess.restype=H
    k.CloseHandle.argtypes=[H];k.CloseHandle.restype=BBOOL
    p.EnumProcessModulesEx.argtypes=[H,ctypes.POINTER(H),D,ctypes.POINTER(D),D];p.EnumProcessModulesEx.restype=BBOOL
    p.GetModuleFileNameExW.argtypes=[H,H,wt.LPWSTR,D];p.GetModuleFileNameExW.restype=D
    class PMC(ctypes.Structure):
        _fields_=[("cb",D),("faults",D),("peak",ctypes.c_size_t),("working",ctypes.c_size_t),
                  ("quotaPeakPaged",ctypes.c_size_t),("quotaPaged",ctypes.c_size_t),
                  ("quotaPeakNonPaged",ctypes.c_size_t),("quotaNonPaged",ctypes.c_size_t),
                  ("pagefile",ctypes.c_size_t),("peakPagefile",ctypes.c_size_t)]
    p.GetProcessMemoryInfo.argtypes=[H,ctypes.POINTER(PMC),D];p.GetProcessMemoryInfo.restype=BBOOL
    h=k.OpenProcess(0x0400|0x0010,False,pid);need(bool(h),"BACKEND_PROCESS_QUERY")
    try:
        a=(H*4096)();n=D()
        need(p.EnumProcessModulesEx(h,a,ctypes.sizeof(a),ctypes.byref(n),3) and 0<n.value<=ctypes.sizeof(a),"BACKEND_MODULE_ENUM")
        paths=[]
        for m in a[:n.value//ctypes.sizeof(H)]:
            buf=ctypes.create_unicode_buffer(32768);got=p.GetModuleFileNameExW(h,m,buf,len(buf))
            need(0<got<len(buf)-1,"BACKEND_MODULE_PATH");paths.append(buf.value)
        need(paths and canonical(paths[0])==canonical(pgexe),"BACKEND_EXE_IDENTITY")
        rum=[x for x in paths if Path(x).name.lower()=="rum.dll"]
        need(len(rum)==1 and canonical(rum[0])==canonical(dll),"BACKEND_RUM_MODULE_PATH")
        f=Path(rum[0]);expected=PIN["innerMembers"]["lib/rum.dll"]
        need(f.stat().st_size==expected["bytes"] and sha_file(f)==expected["sha256"],"ACTUAL_LOADED_RUM_SHA")
        pmc=PMC();pmc.cb=ctypes.sizeof(PMC)
        need(p.GetProcessMemoryInfo(h,ctypes.byref(pmc),pmc.cb),"BACKEND_MEMORY_QUERY")
        need(pmc.peak>=pmc.working>0,"BACKEND_MEMORY_FACT")
        return {"pid":pid,"loadedDllBytes":expected["bytes"],"loadedDllSha256":expected["sha256"],"ownedPostgresExe":True,
                "workingSetBytes":int(pmc.working),"peakWorkingSetBytes":int(pmc.peak),"pagefileBytes":int(pmc.pagefile)}
    finally:k.CloseHandle(h)

class Live:
    def __init__(self,exe,args,env,cwd,pgexe,dll,name):
        self.exe=exe;self.args=args;self.name=name;self.env=dict(env);self.env["PGAPPNAME"]=name
        self.pgexe=pgexe;self.dll=dll;self.n=0;self.q=queue.Queue();self.err=hashlib.sha256();self.errorStates=[]
        self.p=subprocess.Popen([str(exe),*args],env=self.env,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",errors="replace",bufsize=1)
        def out():
            for line in self.p.stdout:self.q.put(line.rstrip("\r\n"))
            self.q.put(None)
        def err():
            for line in self.p.stderr:
                self.err.update(line.encode("utf-8",errors="replace"))
                hit=re.search(r"(?i)\b(?:ERROR|FATAL):\s+([A-Z0-9]{5}):",line)
                if hit and len(self.errorStates)<32:self.errorStates.append(hit.group(1).upper())
        threading.Thread(target=out,daemon=True).start();self.errThread=threading.Thread(target=err,daemon=True);self.errThread.start()
        try:
            lines=self.sql("\\set VERBOSITY verbose\nLOAD '$libdir/rum'; SELECT pg_backend_pid();")
            need(len(lines)==1 and lines[0].isdigit(),"BACKEND_PID_OUTPUT")
            self.pid=int(lines[0]);self.before=proc_facts(self.pid,self.pgexe,self.dll)
        except Exception:self.close();raise
    def start(self,sql):
        need(self.p.poll() is None and self.p.stdin is not None,"PSQL_NOT_LIVE")
        self.n+=1;marker=PREFIX+str(self.n)+"__"
        self.p.stdin.write(sql+"\n\\echo "+marker+"\n");self.p.stdin.flush()
        return marker
    def finish(self,marker,seconds=50):
        out=[];deadline=time.monotonic()+seconds;size=0
        while time.monotonic()<deadline:
            try:line=self.q.get(timeout=max(.01,deadline-time.monotonic()))
            except queue.Empty:raise ValueError("PSQL_MARKER_TIMEOUT")
            if line is None:
                self.errThread.join(.5)
                raise ValueError("PSQL_SQLSTATE_"+self.errorStates[-1] if self.errorStates else "PSQL_SESSION_EOF")
            if line==marker:return out
            size+=len(line);need(size<=8*1024*1024 and len(out)<200000,"PSQL_OUTPUT_BOUND")
            out.append(line)
        raise ValueError("PSQL_MARKER_TIMEOUT")
    def sql(self,s,seconds=50):return self.finish(self.start(s),seconds)
    def after(self):
        need(self.sql("SELECT pg_backend_pid();")==[str(self.pid)],"BACKEND_PID_CHANGED")
        return proc_facts(self.pid,self.pgexe,self.dll)
    def close(self):
        if self.p.poll() is None:
            try:self.p.stdin.write("\\q\n");self.p.stdin.flush();self.p.stdin.close();self.p.wait(4)
            except Exception:
                self.p.kill()
                self.p.wait(5)
        for f in (self.p.stdout,self.p.stderr):
            if f:
                try:f.close()
                except Exception:pass
    def __enter__(self):return self
    def __exit__(self,*_):self.close()

def idx_settings(fuzzy=0):
    return f"""SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL enable_bitmapscan=off; SET LOCAL enable_indexonlyscan=off;
SET LOCAL enable_seqscan=off; SET LOCAL enable_sort=off; SET LOCAL enable_indexscan=on;
SET LOCAL rum_fuzzy_search_limit={fuzzy};"""
def oracle_settings():
    return """SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL enable_seqscan=on; SET LOCAL enable_indexscan=off;
SET LOCAL enable_bitmapscan=off; SET LOCAL enable_indexonlyscan=off;
SET LOCAL enable_sort=on; SET LOCAL rum_fuzzy_search_limit=0;"""
def plan(lines):return json.loads("\n".join(lines))[0]["Plan"]
def only_scan(root,rel,index=None,loops=1):
    nodes=[(n,a) for n,a in rank.walk(root) if n.get("Node Type")==("Index Scan" if index else "Seq Scan") and n.get("Relation Name")==rel and (not index or n.get("Index Name")==index)]
    need(len(nodes)==1 and (nodes[0][0].get("Actual Loops") or 0)>=loops,"ACTUAL_SCAN_UNAVAILABLE")
    return nodes[0]
def exact_order_key(scan,terms):
    need(isinstance(terms,list) and len(terms)>0 and all(isinstance(x,str) for x in terms),"ORACLE_SORT_KEYS")
    # Exact PG deparser representations only: reviewed #550 scalar, or full
    # structured key list. Do not split expressions or match substrings.
    choices=[terms]
    if all(t.startswith("((") and t.endswith("))") for t in terms):choices.append([t[1:-1] for t in terms])
    actual=scan.get("Order By")
    allowed=[]
    for keys in choices:
        allowed += [keys,keys[0] if len(keys)==1 else "("+" AND ".join(keys)+")"]
    need(any(actual==x for x in allowed),"EXACT_ORDER_KEY_SEQUENCE")
def direction_fact(scan):
    raw=scan.get("Scan Direction")
    known=raw if type(raw) is str and raw in ("Forward","Backward","NoMovement") else None
    return {"representation":type(raw).__name__,"knownValue":known,
            "valueSha256":hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
            "explicitForwardPlanLabel":known=="Forward",
            "boundedEnumText":raw if type(raw) is str and re.fullmatch(r"[A-Za-z ?_-]{1,24}",raw) else None}

def pg15_runtime_order_am(live,c):
    # Exact own-fixture index/table catalog, obtained through the same
    # owned querying backend. No external DB, no extra read origin.
    rel,idx=c["table"],c["expectedIndex"]
    need(PIN["pgMajor"]==15 and all(re.fullmatch(r"[a-z][a-z0-9_]*",x) for x in (rel,idx)),"PG15_DIRECTION_SCOPE")
    query=f"""SELECT pg_catalog.json_build_object(
      'am',am.amname,'canOrder',pg_catalog.pg_indexam_has_property(am.oid,'can_order'),
      'indexScan',pg_catalog.pg_index_has_property(ix.oid,'index_scan'),
      'backwardScan',pg_catalog.pg_index_has_property(ix.oid,'backward_scan'),
      'orderOperators',EXISTS (SELECT 1 FROM pg_catalog.pg_opclass oc
        JOIN pg_catalog.pg_amop op ON op.amopfamily=oc.opcfamily AND op.amopmethod=am.oid
        WHERE oc.oid=ANY(i.indclass::oid[]) AND op.amoppurpose='o'))
      FROM pg_catalog.pg_class ix JOIN pg_catalog.pg_namespace ixn ON ixn.oid=ix.relnamespace
      JOIN pg_catalog.pg_index i ON i.indexrelid=ix.oid
      JOIN pg_catalog.pg_class t ON t.oid=i.indrelid JOIN pg_catalog.pg_namespace tn ON tn.oid=t.relnamespace
      JOIN pg_catalog.pg_am am ON am.oid=ix.relam
      WHERE ixn.nspname='canary' AND tn.nspname='canary' AND ix.relname='{idx}' AND t.relname='{rel}';"""
    rows=live.sql(query)
    need(len(rows)==1,"PG15_DIRECTION_CATALOG_ROSTER")
    facts=json.loads(rows[0])
    need(facts=={"am":"rum","canOrder":False,"indexScan":True,"backwardScan":False,"orderOperators":True},
         "PG15_OPERATOR_ORDER_AM_CAPABILITY")
    return facts

def direction_contract(scan,live,c,evidence=None):
    d=direction_fact(scan)
    if evidence is not None:evidence["indexDirectionEvidence"]=d
    if d["knownValue"]=="Forward":
        d["scope"]="EXPLICIT_FORWARD_PLAN"
    elif PIN["pgMajor"]==15 and d["knownValue"]=="NoMovement":
        # Older operator-order path label; not a physical direction witness.
        # Requires current actual AM capability and the caller's exact
        # full Order By + no rescuing Sort + actual rank/window comparison.
        d["catalog"]=pg15_runtime_order_am(live,c)
        d["scope"]="PG15_NONBACKWARD_OPERATOR_ORDER_PLAN"
    else:
        raise ValueError("INDEX_DIRECTION")
    return d

def order_plan(ip,op,c,live,minloops=1,inner=False,evidence=None):
    scan,anc=only_scan(ip,c["table"],c["expectedIndex"],minloops)
    seq,oa=only_scan(op,c["table"],None,minloops)
    sorts=[n for n in oa if n.get("Node Type")=="Sort" and (n.get("Actual Loops") or 0)>=minloops]
    need(len(sorts)==1,"EXACT_ORACLE_SORT_NOT_EXECUTED")
    terms=sorts[0].get("Sort Key")
    need(isinstance(terms,list) and len(terms)==len(c["rankTypes"]),"ORACLE_SORT_ARITY")
    if evidence is not None:evidence["indexDirectionEvidence"]=direction_fact(scan)
    rank.verify_oracle_plan(op,c["table"],terms)
    exact_order_key(scan,terms)
    if not inner:
        need(ip is scan or (ip.get("Node Type")=="Limit" and len(ip.get("Plans",[]))==1 and ip["Plans"][0] is scan),"INDEX_PATH_SHAPE")
    d=direction_contract(scan,live,c,evidence)
    need(not any(n.get("Node Type") in ("Sort","Incremental Sort","Gather","Gather Merge") for n in anc),"FULL_SORT_RESCUED")
    return {"orderedKeyCount":len(terms),"indexDirectionEvidence":d,"actualIndexLoops":scan["Actual Loops"],"actualOracleLoops":seq["Actual Loops"],
            "indexTempWrittenBlocks":int(scan.get("Temp Written Blocks",0) or 0),"indexTempReadBlocks":int(scan.get("Temp Read Blocks",0) or 0)}

def pair_case(case_id,table,index,expr,types,where="TRUE",limit=None,offset=0):
    cols=", ".join("encode(pg_catalog."+t+"send("+x+"),'hex')" for x,t in zip(expr,types))
    order=", ".join(x+" ASC NULLS LAST" for x in expr)
    full=f"SELECT id, {cols} FROM canary.{table} WHERE {where} ORDER BY {order}"
    ordered=full+(f" OFFSET {offset}" if offset else "")+(f" LIMIT {limit}" if limit is not None else "")
    return {"id":case_id,"table":table,"expectedIndex":index,"rankTypes":types,"orderExpressions":expr,
            "oracleFullSql":full,"orderedSql":ordered,"offset":offset,"limit":limit,"expectActualOrderedIndex":limit!=0}

def pair_in_tx(live,c,evidence=None):
    idx,oracle=c["orderedSql"],c["oracleFullSql"]
    sql=idx_settings()+"\nEXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+idx+";\n\\echo IDX_ROWS\n"+idx+";\n\\echo ORACLE_PLAN\n"+oracle_settings()+"\nEXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+oracle+";\n\\echo ORACLE_ROWS\n"+oracle+";"
    lines=live.sql(sql);i,j,k=(lines.index(m) for m in ("IDX_ROWS","ORACLE_PLAN","ORACLE_ROWS"))
    ip,op=plan(lines[:i]),plan(lines[j+1:k]);r=order_plan(ip,op,c,live,evidence=evidence)
    a,o=list(reviewed.rows(lines[i+1:j])),list(reviewed.rows(lines[k+1:]))
    r.update(rank.compare_rank_window(a,o,c["rankTypes"],c["offset"],c["limit"]))
    return r,a,o

def stable_members(rows):
    return hashlib.sha256(json.dumps(sorted(rows,key=lambda r:r["id"]),sort_keys=True,separators=(",",":")).encode()).hexdigest()

class Runner:
    def __init__(self,exe,args,env,cwd,postmaster_pid):
        self.exe=Path(exe);self.args=list(args);self.env=dict(env);self.cwd=cwd
        self.pgexe=self.exe.parent/"postgres.exe";self.dll=self.exe.parent.parent/"lib"/"rum.dll"
        self.pm=postmaster_pid;self.cases=[];self.serial=0;self.deadline=time.monotonic()+420;self.failure_detail={}
    def live(self):
        self.serial+=1
        return Live(self.exe,self.args,self.env,self.cwd,self.pgexe,self.dll,f"rum-cny-{self.serial}")
    def sql(self,q):
        p=subprocess.run([str(self.exe),*self.args],input=q,env=self.env,cwd=self.cwd,capture_output=True,encoding="utf-8",errors="replace",timeout=60)
        need(p.returncode==0,"PSQL_FIXED_SETUP_OR_CONTROL")
        return p.stdout.splitlines()
    def check(self,name,run):
        self.failure_detail={}
        if time.monotonic()>self.deadline:self.cases.append({"case":name,"passed":False,"reasonCode":"CANARY_BUDGET_EXCEEDED","executed":False});return
        try:detail=run();self.cases.append({"case":name,"passed":True,**detail})
        except Exception as e:self.cases.append({"case":name,"passed":False,"reasonCode":code(e),**self.failure_detail})
    def reviewed_pair(self,c,workmem=None):
        with self.live() as l:
            captured={}
            def callback(sql):
                if workmem:sql=sql.replace("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;","BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\nSET LOCAL work_mem = '"+workmem+"';",1)
                lines=l.sql(sql);captured["lines"]=lines;return "\n".join(lines)
            try:r=reviewed.run_pair(c,callback,rank)
            except ValueError as e:
                # Same actual rows and plans, no index/oracle rerun. Only the
                # three expected plan-format/path-gate errors reach strict
                # complete revalidation; no rank or catalog gate waived.
                lines=captured.get("lines",[])
                if lines:
                    try:
                        i,j,k=(lines.index(m) for m in ("INDEX_ROWS","ORACLE_PLAN","ORACLE_ROWS"))
                        ip,op=plan(lines[1:i]),plan(lines[j+2:k])
                        self.failure_detail={"planFacts":[{"node":n.get("Node Type"),"relation":n.get("Relation Name"),"index":n.get("Index Name"),"loops":n.get("Actual Loops"),"orderByRepresentation":type(n.get("Order By")).__name__,"direction":direction_fact(n) if n.get("Node Type")=="Index Scan" else None} for n,_ in rank.walk(ip)]}
                    except Exception:pass
                if str(e) not in ("SORT_FORM","ORDER_KEY_SEQUENCE","ORDERED_PLAN_UNAVAILABLE") or not lines or not c["expectActualOrderedIndex"]:raise
                i,j,k=(lines.index(m) for m in ("INDEX_ROWS","ORACLE_PLAN","ORACLE_ROWS"))
                fuzzy="5" if c["id"]=="pure_fuzzy" else "0"
                need(lines[0]==fuzzy and lines[j+1]=="0","GUC_OR_FRAMING")
                ip,op=plan(lines[1:i]),plan(lines[j+2:k])
                facts=order_plan(ip,op,c,l,evidence=self.failure_detail)
                r=rank.compare_rank_window(list(reviewed.rows(lines[i+1:j])),list(reviewed.rows(lines[k+1:])),c["rankTypes"],c["offset"],c["limit"])
                r.update(facts);r["case"]=c["id"];r["orderedPlan"]=True;r["verifiedExactAlternateRepresentation"]=True
            # For successful original adapter, retain the same captured actual plan and record explicit direction.
            if c["expectActualOrderedIndex"] and "indexDirectionEvidence" not in r:
                lines=captured["lines"];i,j,k=(lines.index(m) for m in ("INDEX_ROWS","ORACLE_PLAN","ORACLE_ROWS"))
                r.update(order_plan(plan(lines[1:i]),plan(lines[j+2:k]),c,l,evidence=self.failure_detail))
            # Exact equality separate from any textual substring check.
            r["loadedBefore"]=l.before;r["loadedAfter"]=l.after()
            need(l.pid!=self.pm,"QUERY_BACKEND_NOT_POSTMASTER")
            if workmem:
                lines=captured["lines"];ip=plan(lines[1:lines.index("INDEX_ROWS")]);scan,_=only_scan(ip,c["table"],c["expectedIndex"])
                temp=int(scan.get("Temp Written Blocks",0) or 0)
                need(temp>0,"ACTUAL_INDEX_SPILL_NOT_OBSERVED");r["indexTempWrittenBlocks"]=temp;r["workMem"]=workmem
            return r
    def exact_sql(self,name,sql,rel,idx=None):
        with self.live() as l:
            lines=l.sql("\\pset null NULL\nBEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n"+idx_settings()+"\nSET LOCAL enable_sort=on;\nEXPLAIN (ANALYZE, FORMAT JSON) "+sql+";\n\\echo A\n"+sql+";\n\\echo B\n"+oracle_settings()+"\nEXPLAIN (ANALYZE, FORMAT JSON) "+sql+";\n\\echo C\n"+sql+";\nROLLBACK;")
            i,j,k=(lines.index(x) for x in ("A","B","C"));a=lines[i+1:j];o=lines[k+1:]
            need(a==o,"SQL_EXACT_SEQUENCE_MISMATCH")
            ip,op=plan(lines[:i]),plan(lines[j+1:k])
            if idx:only_scan(ip,rel,idx);only_scan(op,rel)
            return {"sqlSequenceEqual":True,"rows":len(a),"requiredPredicateIndex":bool(idx),"loadedAfter":l.after()}
    def normalization_null(self):
        expr0="a <=> ROW(to_tsquery('pg_catalog.english','alpha | beta'),0)::rum_distance_query"
        exprn="a <=> ROW(to_tsquery('pg_catalog.english','alpha | beta'),NULL::int)::rum_distance_query"
        with self.live() as l:
            got=l.sql("SELECT count(*) FROM canary.docs WHERE ("+expr0+") IS DISTINCT FROM ("+exprn+");")
            need(got==["0"],"NULL_NORMALIZATION_DEFAULT_ZERO")
            return {"allRowsMethodNullEqualsZero":True,"loadedAfter":l.after()}
    def null_errors(self):
        q="SELECT id,a <=> ROW(NULL::tsquery,1)::rum_distance_query FROM canary.docs WHERE a @@ to_tsquery('pg_catalog.english','alpha') ORDER BY a <=> ROW(NULL::tsquery,1)::rum_distance_query"
        with self.live() as l:
            states=[]
            for cfg in (idx_settings(),oracle_settings()):
                lines=l.sql("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n"+cfg+"\n\\set ON_ERROR_STOP off\n"+q+";\n\\echo SQLSTATE :SQLSTATE\nROLLBACK;\n\\set ON_ERROR_STOP on\nSELECT 1;")
                found=[x for x in lines if x.startswith("SQLSTATE ")]
                need(len(found)==1 and lines[-1]=="1","NULL_ERROR_RECOVERY")
                states.append(found[0].split()[1])
            need(states==["XX000","XX000"],"NULL_FIELD_SQLSTATE_MISMATCH")
            zero=q.replace("'alpha') ORDER BY","'nonexistent_lexeme_xyz') ORDER BY")
            for cfg in (idx_settings(),oracle_settings()):
                rows=l.sql("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n"+cfg+"\n"+zero+";\nROLLBACK;")
                need(rows==[],"NULL_ZERO_ROW_EAGER_ERROR")
            return {"sqlStates":states,"zeroRowsNoError":True,"loadedAfter":l.after()}
    def generic(self):
        q="a <=> ROW($1,$2)::rum_distance_query"
        prep="PREPARE cp(tsquery,int) AS SELECT id,encode(float4send("+q+"),'hex') FROM canary.docs ORDER BY "+q+" ASC NULLS LAST LIMIT 4;"
        results=[]
        with self.live() as l:
            l.sql("\\pset null NULL\nSET plan_cache_mode=force_generic_plan;"+prep)
            for lex,m in (("alpha",0),("beta",2),("alpha | beta",8)):
                expr=f"a <=> ROW(to_tsquery('pg_catalog.english','{lex}'),{m})::rum_distance_query"
                c=pair_case("generic","docs","rum_norm_idx",[expr],["float4"],limit=4)
                execute=f"EXECUTE cp(to_tsquery('pg_catalog.english','{lex}'),{m})"
                lines=l.sql("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n"+idx_settings()+"\nEXPLAIN (ANALYZE, FORMAT JSON) "+execute+";\n\\echo A\n"+execute+";\n\\echo B\n"+oracle_settings()+"\nEXPLAIN (ANALYZE, FORMAT JSON) "+c["oracleFullSql"]+";\n\\echo C\n"+c["oracleFullSql"]+";\nROLLBACK;")
                i,j,k=(lines.index(x) for x in ("A","B","C"));ip,op=plan(lines[:i]),plan(lines[j+1:k])
                scan,anc=only_scan(ip,"docs","rum_norm_idx")
                need(not any(n.get("Node Type") in ("Sort","Incremental Sort") for n in anc),"GENERIC_SORT_RESCUED")
                order=scan.get("Order By")
                # Exact bound generic parameter expression, no arbitrary
                # partial substring acceptance. Relation alias not present.
                need(order in ("(a <=> ROW($1, $2)::rum_distance_query)","((a <=> ROW($1, $2)::rum_distance_query))",["(a <=> ROW($1, $2)::rum_distance_query)"]),"GENERIC_ORDER_PARAMETER_NOT_PROVEN")
                seq,oa=only_scan(op,"docs");need(any(n.get("Node Type")=="Sort" and (n.get("Actual Loops") or 0)>0 for n in oa),"GENERIC_ORACLE_SORT")
                r=rank.compare_rank_window(list(reviewed.rows(lines[i+1:j])),list(reviewed.rows(lines[k+1:])),["float4"],0,4);results.append(r)
            l.sql("DEALLOCATE cp;")
            return {"sameSessionGenericExecutions":len(results),"actualParameterizedPlans":len(results),"rankComparisons":results,"loadedAfter":l.after()}
    def lateral(self):
        c={"table":"docs","expectedIndex":"rum_norm_idx","rankTypes":["float4"]}
        prefix="WITH p(k,dq) AS (VALUES (1,ROW(to_tsquery('pg_catalog.english','alpha'),0)::rum_distance_query),(2,ROW(to_tsquery('pg_catalog.english','alpha'),2)::rum_distance_query),(3,ROW(to_tsquery('pg_catalog.english','alpha | beta'),NULL::int)::rum_distance_query),(4,NULL::rum_distance_query)) SELECT p.k,r.id,r.bits FROM p CROSS JOIN LATERAL (SELECT d.id,encode(float4send(d.a <=> p.dq),'hex') AS bits FROM canary.docs d ORDER BY d.a <=> p.dq ASC NULLS LAST"
        idx=prefix+" LIMIT 4) r";oracle=prefix+") r"
        with self.live() as l:
            lines=l.sql("\\pset null NULL\nBEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n"+idx_settings()+"\nEXPLAIN (ANALYZE, VERBOSE, FORMAT JSON) "+idx+";\n\\echo A\n"+idx+";\n\\echo B\n"+oracle_settings()+"\nEXPLAIN (ANALYZE, VERBOSE, FORMAT JSON) "+oracle+";\n\\echo C\n"+oracle+";\nROLLBACK;")
            i,j,k=(lines.index(x) for x in ("A","B","C"));ip,op=plan(lines[:i]),plan(lines[j+1:k])
            # EXPLAIN VERBOSE uses qualified expression output on both the
            # actual parameterized index path and its exact Sort oracle.
            # Preserve the strict equality gate. If representations still
            # differ, record bounded plan identity facts/hashes, not raw SQL.
            index_scan,ia=only_scan(ip,c["table"],c["expectedIndex"],4)
            seq_scan,oa=only_scan(op,c["table"],None,4)
            sorts=[item for item in oa if item.get("Node Type")=="Sort" and (item.get("Actual Loops") or 0)>=4]
            need(len(sorts)==1,"EXACT_ORACLE_SORT_NOT_EXECUTED")
            order_by=index_scan.get("Order By"); sort_key=sorts[0].get("Sort Key")
            def key_evidence(x):
                return {"representation":type(x).__name__,
                        "arity":len(x) if isinstance(x,list) else 1 if isinstance(x,str) else 0,
                        "sha256":hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()}
            self.failure_detail={"explainVerbose":True,"indexOrderKeyEvidence":key_evidence(order_by),
                                 "oracleSortKeyEvidence":key_evidence(sort_key),
                                 "actualIndexLoops":index_scan["Actual Loops"],
                                 "actualOracleLoops":seq_scan["Actual Loops"],
                                 "actualOracleSortLoops":sorts[0]["Actual Loops"],
                                 "actualIndexDirectionForward":index_scan.get("Scan Direction")=="Forward",
                                 "indexAncestorFullSort":any(a.get("Node Type") in ("Sort","Incremental Sort","Gather","Gather Merge") for a in ia)}
            def groups(rows):
                d={}
                for line in rows:
                    key,id_,bit=line.split("|");d.setdefault(int(key),[]).append({"id":int(id_),"rankHex":[None if bit=="NULL" else bit]})
                return d
            a,o=groups(lines[i+1:j]),groups(lines[k+1:])
            need(set(a)==set(o)=={1,2,3,4},"LATERAL_PARAMETER_ROSTER")
            for key in a:rank.compare_rank_window(a[key],o[key],["float4"],0,4)
            # Both the result comparison and the original strict real
            # ordered-path proof are mandatory; neither substitutes for other.
            self.failure_detail["exactRankAndWindowMembership"]=True
            self.failure_detail["groupsCompared"]=4
            r=order_plan(ip,op,c,l,4,True,evidence=self.failure_detail)
            need(l.pid!=self.pm,"QUERY_BACKEND_NOT_POSTMASTER")
            r.update({"actualInnerRescanLoopsAtLeast4":True,"runtimeWholeNullIncluded":True,
                      "groupsCompared":4,"loadedBefore":l.before,"loadedAfter":l.after(),
                      "exactRankAndWindowMembership":True,"explainVerbose":True,
                      "indexOrderKeyEvidence":self.failure_detail["indexOrderKeyEvidence"],
                      "oracleSortKeyEvidence":self.failure_detail["oracleSortKeyEvidence"]});return r
    def mvcc(self):
        c=pair_case("mvcc","docs_mvcc","rum_mvcc_norm_idx",["a <=> ROW(to_tsquery('pg_catalog.english','alpha'),2)::rum_distance_query"],["float4"])
        pre=int(self.sql("SELECT pg_stat_get_tuples_hot_updated('canary.docs_mvcc'::regclass);")[0])
        with self.live() as reader:
            reader.sql("\\pset null NULL\nBEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; SELECT count(*) FROM canary.docs_mvcc;")
            r0,a0,o0=pair_in_tx(reader,c,self.failure_detail)
            writer=self.sql("BEGIN; UPDATE canary.docs_mvcc SET payload=payload||'_hot' WHERE id=8; UPDATE canary.docs_mvcc SET a=to_tsvector('pg_catalog.english','alpha alpha alpha') WHERE id=9; DELETE FROM canary.docs_mvcc WHERE id=30; INSERT INTO canary.docs_mvcc VALUES(100,'fresh',to_tsvector('pg_catalog.english','alpha beta')); COMMIT; SELECT pg_stat_force_next_flush();")
            r1,a1,o1=pair_in_tx(reader,c,self.failure_detail)
            need(stable_members(a0)==stable_members(a1) and {x["id"] for x in a1}==set(range(1,31)),"MVCC_OLD_SNAPSHOT_CHANGED")
            reader.sql("ROLLBACK; BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;")
            r2,a2,o2=pair_in_tx(reader,c,self.failure_detail);need({x["id"] for x in a2}==(set(range(1,30))|{100}),"MVCC_FRESH_SNAPSHOT_IDS")
            reader.sql("ROLLBACK;")
            after_hot=int(self.sql("SELECT pg_stat_get_tuples_hot_updated('canary.docs_mvcc'::regclass);")[0])
            need(after_hot>pre,"ACTUAL_HOT_UPDATE_NOT_PROVEN")
            return {"sameReaderBackend":reader.pid,"oldSnapshotBeforeAfter":True,"freshSnapshotExact":True,"actualHotDelta":after_hot-pre,"allOrderedOracleChecks":[r0,r1,r2],"loadedAfter":reader.after()}
    def cancel(self):
        q="SELECT count(*) FROM generate_series(1,4000) g CROSS JOIN LATERAL (SELECT d.id FROM canary.docs_scale d ORDER BY d.a <=> ROW(to_tsquery('pg_catalog.english','alpha'),2+(g%2))::rum_distance_query ASC NULLS LAST LIMIT 1) r"
        with self.live() as target:
            target.sql("SET statement_timeout='15s'; SET enable_seqscan=off; SET enable_bitmapscan=off; SET enable_sort=off; SET enable_indexscan=on; SET max_parallel_workers_per_gather=0;")
            root=plan(target.sql("EXPLAIN (FORMAT JSON) "+q+";"))
            nodes=[n for n,anc in rank.walk(root) if n.get("Node Type")=="Index Scan" and n.get("Index Name")=="rum_scale_norm_idx" and n.get("Order By")]
            need(len(nodes)==1,"CANCEL_ORDERED_PLAN_UNAVAILABLE")
            marker=target.start("\\set ON_ERROR_STOP off\n"+q+";\n\\echo CANCEL_STATE :SQLSTATE\n\\set ON_ERROR_STOP on\nSELECT 1;")
            # Only the actual PID supplied by our own authenticated backend,
            # with exact active query identity in the disposable database.
            stop=time.monotonic()+4;observed=False
            while time.monotonic()<stop:
                rows=self.sql("SELECT count(*) FROM pg_stat_activity WHERE pid="+str(target.pid)+" AND datname=current_database() AND application_name='"+target.name+"' AND state='active' AND query LIKE 'SELECT count(*) FROM generate_series(1,4000)%';")
                if rows==["1"]:observed=True;break
                time.sleep(.08)
            need(observed,"CANCEL_ACTIVE_ORDERED_QUERY_NOT_OBSERVED")
            proc_facts(target.pid,target.pgexe,target.dll)
            need(self.sql("SELECT pg_cancel_backend("+str(target.pid)+") FROM pg_stat_activity WHERE pid="+str(target.pid)+" AND datname=current_database() AND application_name='"+target.name+"' AND state='active';")==["t"],"CANCEL_REQUEST_NOT_ACKNOWLEDGED")
            lines=target.finish(marker,18);need("CANCEL_STATE 57014" in lines and lines[-1]=="1","CANCEL_SQLSTATE_OR_HEALTH")
            return {"ownedBackendCancelled":True,"actualActiveQueryIdentity":True,"plannedOrderedScan":True,"sqlstate":"57014","sameBackendRecovered":True,"loadedAfter":target.after()}
    def run(self):
        self.sql(SETUP_SQL)
        pairs=reviewed.read_pairs((B/"pairs.json").read_bytes());need(len(pairs)==31,"FIXED_PAIR_COUNT")
        for c in pairs:self.check(c["id"],lambda c=c:self.reviewed_pair(c))
        # Real spill on a scale multi-key pure-distance index scan; no full
        # Sort rescue and explicit actual index temp block evidence mandatory.
        expr=["a <=> ROW(to_tsquery('pg_catalog.english','alpha'),2)::rum_distance_query","a <=> ROW(to_tsquery('pg_catalog.english','beta'),8)::rum_distance_query"]
        spill=pair_case("actual_multikey_spill","docs_scale","rum_scale_norm_idx",expr,["float4","float4"])
        self.check(spill["id"],lambda:self.reviewed_pair(spill,"64kB"))
        # Stock ordered opclasses, one competing tsvector index at a time.
        stock=[
            ("stock_tsvector","stock_tsv_idx","tsv <=> to_tsquery('pg_catalog.english','alpha')","float4","tsv @@ to_tsquery('pg_catalog.english','alpha')"),
            ("stock_tsvector_hash","stock_tsvh_idx","tsv <=> to_tsquery('pg_catalog.english','alpha')","float4","tsv @@ to_tsquery('pg_catalog.english','alpha')"),
            ("stock_timestamp","stock_ts_idx","ts <=> '2026-01-03 00:00:00'::timestamp","float8","ts IS NOT NULL"),
            ("stock_timestamptz","stock_tstz_idx","tstz <=> '2026-01-03 00:00:00+00'::timestamptz","float8","tstz IS NOT NULL")]
        for name,index,expr,typ,where in stock:
            if name=="stock_tsvector_hash":
                self.sql("DROP INDEX canary.stock_tsv_idx; CREATE INDEX stock_tsvh_idx ON canary.stock_tbl USING rum (tsv rum_tsvector_hash_ops); ANALYZE canary.stock_tbl;")
            c=pair_case(name,"stock_tbl",index,[expr],[typ],where)
            self.check(name,lambda c=c:self.reviewed_pair(c))
        for name,index,select,where in [
            ("stock_inet","stock_inet_idx","ip::text","ip >= '10.0.0.2'::inet"),
            ("stock_cidr","stock_cidr_idx","net::text","net >= '10.0.0.0/24'::cidr"),
            ("stock_text","stock_text_idx","txt","txt >= 'apricot'::text"),
            ("stock_varchar","stock_vch_idx","vch","vch >= 'apricot'::varchar"),
            ("stock_anyarray","stock_arr_idx","arr::text","arr && ARRAY[1,3]::int4[]")]:
            sql=f"SELECT id,{select} FROM canary.stock_tbl WHERE {where} ORDER BY id"
            self.check(name,lambda name=name,sql=sql,index=index:self.exact_sql(name,sql,"stock_tbl",index))
        d="a <=> ROW(to_tsquery('pg_catalog.english','alpha'),2)::rum_distance_query"
        for name,order in (("explicit_suffix",d+" ASC NULLS LAST,tag,id"),("desc",d+" DESC NULLS FIRST,id"),("nulls_first",d+" ASC NULLS FIRST,id")):
            sql=f"SELECT id,encode(float4send({d}),'hex') FROM canary.docs ORDER BY {order}"
            self.check(name,lambda name=name,sql=sql:self.exact_sql(name,sql,"docs"))
        self.check("whole_null_sql_equivalence",lambda:self.exact_sql("whole_null","SELECT id,(a <=> NULL::rum_distance_query)::text FROM canary.docs ORDER BY id","docs"))
        self.check("null_normalization_equals_zero",lambda:self.normalization_null())
        self.check("null_query_field_and_zero_rows",self.null_errors)
        self.check("same_session_generic_parameters",self.generic)
        self.check("actual_lateral_rescan",self.lateral)
        self.check("concurrent_mvcc_hot",self.mvcc)
        self.check("bounded_actual_ordered_cancellation",self.cancel)
        passed=sum(x["passed"] is True for x in self.cases)
        need(len(self.cases)==51,"CANARY_DECLARED_CASE_COUNT")
        return {"status":"PASS_DIFFERENTIAL_CANARY" if passed==len(self.cases) else "CANARY_FAILED",
                "totalCases":len(self.cases),"passedCases":passed,"failedCases":len(self.cases)-passed,
                "requiredPurePairs":31,"cases":self.cases,"rawRowsIncluded":False,"actualLoadedDllRequired":True,
                "resourceProof":"actual querying backend, not postmaster","wholeProductAcceptance":False}

def run_canary(psql_exe,psql_args_for_db,env,cwd,postmaster_pid=0):
    return Runner(psql_exe,psql_args_for_db,env,cwd,postmaster_pid).run()
