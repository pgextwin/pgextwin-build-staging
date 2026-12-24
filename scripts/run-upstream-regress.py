#!/usr/bin/env python3
"""Plan or exercise reviewed upstream tests against the caller's disposable cluster."""
import argparse, collections, hashlib, importlib.util, json, os, re, subprocess, sys
from pathlib import Path, PurePosixPath

SAFE_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,96}")
CLI_UNSAFE = re.compile(r'[&|<>"%^!\r\n]')
REPARSE = 0x400

def need(ok, why):
    if not ok:
        raise ValueError(why)

def read(path):
    def unique(items):
        result = dict(items)
        need(len(result) == len(items), "duplicate JSON key")
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def rooted(root, rel):
    p = PurePosixPath(rel)
    need(not p.is_absolute() and p.as_posix() == rel and all(
        SAFE_NAME.fullmatch(part) for part in p.parts), "unsafe input path")
    dest = root
    for part in p.parts:
        dest = dest / part
        st = dest.lstat()
        need(not dest.is_symlink() and not (getattr(st, "st_file_attributes", 0) & REPARSE),
             "symbolic or reparse input path")
    need(dest.resolve().is_relative_to(root), "fixture escaped root")
    return dest

def slot_for(root, name, major):
    spec = importlib.util.spec_from_file_location("existing_roster",root/"scripts/check-central-roster.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    d = mod.read(root/"metadata/staging-candidate-roster.json")
    mod.entries(root,d)
    return mod.select_slot(d,name,major)

def profile_for(root, slot):
    db = read(root/"metadata/upstream-test-profiles.json")
    need(db["schema"] == "pgextwin.upstream-test-profiles/v1", "profile schema")
    found = [p for p in db["profiles"] if p["name"] == slot["extensionName"] and
             slot["pgMajor"] in p["pgMajors"]]
    need(len(found)<=1, "ambiguous profile")
    if not found:
        return {"harness":"unclassified","sourceState":"PENDING_REVIEWED_DECLARATION"}
    p, = found
    need(p["upstreamCommit"] == slot["upstream"]["upstreamCommit"], "profile upstream pin mismatch")
    return p

def safe_root(p):
    need(p.is_absolute(), "absolute local roots required")
    s = p.resolve(strict=True)
    need(p == s and s.is_dir() and not CLI_UNSAFE.search(str(s)),
         "canonical local directory required")
    for x in (s, *s.parents):
        st = x.lstat()
        need(not x.is_symlink() and not (getattr(st,"st_file_attributes",0)&REPARSE),
             "reparse-point root is outside run scope")
    return s

def schedule_groups(path):
    groups = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        # Pass the original schedule to pg_regress. Reject unfamiliar directives.
        tag, sep, names = line.partition(":")
        need(tag == "test" and sep and names.split(), "schedule contains a non-test directive")
        group = names.split()
        need(len(group)<=100 and all(SAFE_NAME.fullmatch(n) for n in group),
             "invalid schedule test group")
        groups.append(group)
    return groups

def review(profile, source, receipt):
    files = receipt["inputs"]
    need(isinstance(files,dict) and files, "reviewed input files not supplied")
    for rel, digest in files.items():
        p = rooted(source,rel)
        need(p.is_file() and sha(p)==digest, "reviewed input mismatch: "+rel)
    for rel, blob in profile.get("fixedGitBlobs",{}).items():
        need(rel in files and git_blob(rooted(source,rel))==blob,
             "upstream blob differs: "+rel)
    return files

def bind_sql(profile, source, receipt, files):
    opts = profile.get("regressOpts",[])
    # PGXS may pre-create roles, load extensions, or use temp-config. Do not
    # interpret that as a successful option pass-through under --use-existing.
    args = []
    for arg in opts:
        if re.fullmatch(r"--max-(?:connections|concurrent-tests)=[1-9][0-9]{0,2}",arg):
            args.append(arg)
        elif arg=="--inputdir="+profile.get("inputDir","."):
            continue
        else:
            raise ValueError("PGXS option requires a reviewed existing-cluster fixture: "+arg)
    root = profile.get("inputDir",".")
    inputdir = source if root=="." else rooted(source,root)
    prefix = "" if root=="." else root+"/"
    groups = []
    for file in profile.get("scheduleFiles",[]):
        need(file in files,"schedule missing from reviewed inputs")
        groups.extend(schedule_groups(rooted(source,file)))
        args.append("--schedule="+str(rooted(source,file)))
    cases = profile.get("regress",[])
    scheduled = [n for g in groups for n in g]
    planned = scheduled + cases
    need(planned and len(set(planned))==len(planned) and all(SAFE_NAME.fullmatch(n) for n in planned),
         "missing, duplicated or invalid official test list")
    need(receipt["officialOrder"]==planned, "reviewed schedule/REGRESS order does not match pinned profile")
    skips = profile.get("skip",{})
    need(set(skips)<=set(planned) and all(isinstance(x,dict) and x.get("reason") and
         x.get("alternative") for x in skips.values()), "skip requires case, reason and alternative")
    need(not (set(skips)&set(scheduled)), "do not rewrite/mutate an upstream schedule to skip a case")
    run = [n for n in planned if n not in skips]
    need(run, "no executable tests remain; report skipped without passing")
    for n in run:
        sql, exp = prefix+"sql/"+n+".sql", prefix+"expected/"+n+".out"
        need(sql in files and exp in files, "SQL/expected or reviewed generated file missing: "+n)
    # Preserve alternate upstream expected outputs and resultmap exactly.
    for n in run:
        for p in (inputdir/"expected").glob(n+"_*.out"):
            need(prefix+"expected/"+p.name in files,"unreviewed expected variant")
    if (inputdir/"resultmap").exists():
        need(prefix+"resultmap" in files, "resultmap missing from reviewed inputs")
    return args+[n for n in cases if n not in skips],run,inputdir

def run_tool(argv, env, cwd, seconds, stdout, stderr):
    need(all(not CLI_UNSAFE.search(str(v)) for v in argv),"unsafe command argument")
    with stdout.open("xb") as out, stderr.open("xb") as err:
        return subprocess.run([str(x) for x in argv],env=env,cwd=cwd,
                              stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                              timeout=seconds,check=False).returncode

def env_and_cluster(receipt, slot, work):
    pg = safe_root(Path(receipt["pgRoot"]))
    pgdata = safe_root(Path(receipt["pgData"]))
    need(pgdata.is_relative_to(work) and pgdata!=work,
         "caller must supply a disposable cluster under its run work root")
    db = receipt["database"]
    port = receipt["port"]
    user = receipt["user"]
    need((db=="contrib_regression" or re.fullmatch(r"pgextwin_regress_[a-f0-9]{12,32}",db)) and SAFE_NAME.fullmatch(user) and
         type(port) is int and 1024<=port<=65535,"unsafe cluster identity")
    psql = rooted(pg,"bin/psql.exe")
    need(sha(psql)==receipt["psqlSha256"], "psql bytes are not the reviewed Windows SDK")
    child = {k:v for k,v in os.environ.items() if k.upper() in
             {"SYSTEMROOT","WINDIR","TEMP","TMP","SYSTEMDRIVE","COMSPEC","PATHEXT"}}
    child["PATH"] = str(pg/"bin")+os.pathsep+str(Path(child.get("SYSTEMROOT",r"C:\Windows"))/"System32")
    child.update({"PGHOST":"127.0.0.1","PGPORT":str(port),"PGUSER":user,"PGDATABASE":db,
                  "PGCONNECT_TIMEOUT":"5","PGCLIENTENCODING":"UTF8","LC_ALL":"C",
                  "TZ":"UTC","PGTZ":"UTC","PG_COLOR":"never","PG_TEST_EXTRA":""})
    auth_file = rooted(work,receipt["pgpassFile"])
    child["PGPASSFILE"] = str(auth_file)
    query = ("SELECT json_build_object('version', current_setting('server_version'),"
             "'database', current_database(), 'data', current_setting('data_directory'),"
             "'encoding', current_setting('server_encoding'), 'collate', d.datcollate,"
             "'ctype', d.datctype, 'peer', pg_catalog.host(pg_catalog.inet_server_addr()),"
             "'start',extract(epoch FROM pg_postmaster_start_time())::text) "
             "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()")
    p = subprocess.run([str(psql),"-X","-w","-qAt","-v","ON_ERROR_STOP=1","-c",query],env=child,
                       cwd=work,stdin=subprocess.DEVNULL,capture_output=True,timeout=15)
    need(p.returncode==0,"disposable cluster readback failed")
    got=json.loads(p.stdout)
    need(got["version"].split()[0]==slot["postgresqlVersion"],"REGRESS_SERVER_VERSION")
    need(got["peer"]=="127.0.0.1","REGRESS_PEER_NOT_LOOPBACK")
    need(got["database"]==db,"REGRESS_DATABASE_ID")
    need(Path(got["data"]).resolve()==pgdata,"REGRESS_DATA_DIRECTORY")
    need(got["encoding"]=="UTF8","REGRESS_ENCODING")
    need(got["collate"]==got["ctype"]=="C","REGRESS_LOCALE")
    need(got["start"]==receipt["postmasterStartedEpoch"],"REGRESS_POSTMASTER_ID")
    return child,pg,db,port,user

def sql_regress_harness(pg, slot, receipt):
    # EDB's pinned 15.20-4/16.16-4 ZIPs place the SQL driver in bin.
    # Locator receipt: staging Run 51368180476, artifact 17677382267.
    legacy_pins = {
        (15, "15.20"): "8b1553c21d1bcd16f2f98f506cfd2c3d98c1db7861902eff0c0d92318bdd8ad8",
        (16, "16.16"): "0f4bd4acc2b7b66ccd317c4f9f87a5f1543d21dab86778bf1d8fcc17fad6d8ca",
    }
    if slot["pgMajor"] in (15, 16):
        fixed = legacy_pins.get((slot["pgMajor"], slot["postgresqlVersion"]))
        need(fixed is not None and fixed == receipt["harnessSha256"],
             "pg_regress does not match the pinned PG15/16 EDB SDK")
        rel = "bin/pg_regress.exe"
    else:
        rel = "lib/pgxs/src/test/regress/pg_regress.exe"
    reg = rooted(pg, rel)
    need(sha(reg) == receipt["harnessSha256"],
         "pg_regress in same-version SDK not supplied or not reviewed")
    return reg


def regress_command(reg,pg,db,port,user,inp,output,extra,major):
    # PG15 uses inputdir/expected if its fresh outputdir has none. The
    # expecteddir switch is available beginning with PG16.
    expected = [] if major==15 else ["--expecteddir="+str(inp)]
    return [reg,"--use-existing","--host=127.0.0.1","--port="+str(port),"--user="+user,
            "--dbname="+db,"--bindir="+str(pg/"bin"),"--inputdir="+str(inp),
            *expected,"--outputdir="+str(output),*extra]

def execute(slot, profile, receipt, work):
    need(os.name=="nt","actual runner requires Windows")
    need(profile.get("sourceState")=="REVIEWED_FIXED_COMPLETE" and
         receipt["upstreamCommit"]==slot["upstream"]["upstreamCommit"] and
         receipt["recipeSHA256"]==slot["recipeSHA256"] and
         receipt["pgVersion"]==slot["postgresqlVersion"] and
         receipt["approvedPrivateScope"] is True and receipt["outboundEgressBlocked"] is True,
         "reviewed per-slot materials, blocked external egress and separate run authorization required")
    src=safe_root(Path(receipt["sourceRoot"]))
    files=review(profile,src,receipt)
    harness=profile["harness"]
    child,pg,db,port,user=env_and_cluster(receipt,slot,work)
    output = work/"upstream-regress-output"
    output.mkdir(exist_ok=False)
    if harness=="pg-regress":
        extra,ordered,inp=bind_sql(profile,src,receipt,files)
        reg=sql_regress_harness(pg,slot,receipt)
        tool_root=safe_root(Path(receipt["toolRoot"]))
        diff=rooted(tool_root,receipt["diffPath"])
        need(diff.name.lower()=="diff.exe" and sha(diff)==receipt["diffSha256"],
             "exact compatible Windows diff.exe was not supplied")
        child["PATH"]=str(diff.parent)+os.pathsep+child["PATH"]
        child["PGOPTIONS"]=profile.get("pgOptions","")
        cmd=regress_command(reg,pg,db,port,user,inp,output,extra,slot["pgMajor"])
        rc=run_tool(cmd,child,inp,1800,output/"harness.stdout",output/"harness.stderr")
        found=sorted(p.stem for p in (output/"results").glob("*.out"))
        exact=collections.Counter(found)==collections.Counter(ordered)
        passed=len(ordered) if rc==0 and exact else None
    elif harness=="perl-tap":
        need(profile.get("tapMode")=="attached-single-cluster" and
             profile.get("tapTests")==receipt["officialOrder"],"TAP topology or test order is not reviewed")
        ordered=profile["tapTests"]
        need(ordered and len(ordered)==len(set(ordered)) and all(s in files for s in ordered),
             "reviewed TAP files missing")
        perl_root=safe_root(Path(receipt["toolRoot"]))
        perl=rooted(perl_root,receipt["perlPath"])
        prove=rooted(perl_root,receipt["provePath"])
        need(sha(perl)==receipt["harnessSha256"] and sha(prove)==receipt["proveSha256"],
             "Perl/prove original bytes not verified")
        rcs=[]; found=[]; count=0
        for i,rel in enumerate(ordered):
            # Only previously reviewed ordinary local TAP. No implicit glob,
            # fork/service setup, multiple clusters or external server here.
            log=output/(str(i)+".stdout")
            r=run_tool([perl,prove,"--norc","--merge",str(rooted(src,rel))],child,src,600,
                       log,output/(str(i)+".stderr"))
            rcs.append(r)
            raw=log.read_text(encoding="utf-8",errors="replace")
            found.append(rel)
            totals=re.findall(r"(?m)^Files=1, Tests=([1-9][0-9]*)\b",raw)
            count+=int(r==0 and len(totals)==1 and
                       re.search(r"(?m)^Result:\s*PASS\s*$",raw) is not None)
        rc=max(rcs)
        passed=count
    else:
        raise ValueError("no Windows harness for this profile")
    need(all(sha(rooted(src,rel))==h for rel,h in files.items()),"source/expected changed during execution")
    ok=rc==0 and passed==len(ordered)
    return {"status":"PASS_REVIEWED_SCOPE" if ok else "FAIL_OR_INCOMPLETE",
            "executed":len(found),"passed":passed,"observedOutputs":found,"exitStatus":rc,
            "skipReasons":profile.get("skip",{}),"publicationAuthorized":False,
            "formalBindingCount":0,"samePackageBindingPending":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--extension",required=True)
    p.add_argument("--pg-major",type=int,required=True)
    p.add_argument("--execute",action="store_true")
    p.add_argument("--receipt",type=Path)
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    slot=slot_for(a.root,a.extension,a.pg_major)
    profile=profile_for(a.root,slot)
    if a.execute:
        need(a.receipt is not None and a.work is not None,"private run receipt and owned work root required")
        result=execute(slot,profile,read(a.receipt),safe_root(a.work))
    else:
        result={"status":"NOT_RUN","executed":0,"passed":None,"publicationAuthorized":False,
                "formalBindingCount":0}
    print(json.dumps({"slot":slot,"profile":profile,"upstreamRegression":result},
                     ensure_ascii=False,indent=2))
    return 1 if a.execute and result["status"]!="PASS_REVIEWED_SCOPE" else 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError,TypeError,KeyError,subprocess.TimeoutExpired) as ex:
        print("HOLD: "+str(ex),file=sys.stderr)
        sys.exit(2)
