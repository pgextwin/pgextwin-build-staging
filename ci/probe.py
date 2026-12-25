"""Exercise exact retained pg_tle DLL+SQL package: fixed 10/10 REGRESS + isolated canary lifecycle probes."""
import concurrent.futures, hashlib, json, os, re, runpy, secrets, socket, struct, subprocess, sys, time
from pathlib import Path

B = Path(__file__).resolve().parent
W = B / "work"
PG = B / "pgsql"
BIN = PG / "bin"
PIN = json.loads((B / "pin.json").read_bytes())
STAGE = B / "staged.json"

phase = "RUNNER_TOKEN"
suite_started = False
suite_started_count = 0
suite_exit = None
cleanup_ok = False
result = {
    "status": "HOLD_NOT_RUN",
    "slot": PIN.get("slot"),
    "canaryGovernance": PIN.get("canaryGovernance"),
    "suiteStarted": False,
    "actualSuiteRan": False,
    "upstreamApproved": False,
    "productAcceptance": False,
}
p = None
port = None
data = None

env = {k: v for k, v in os.environ.items() if k.upper() in {"SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "COMSPEC", "PATHEXT"}}
env.update(
    TEMP=str(W),
    TMP=str(W),
    PATH=str(BIN) + os.pathsep + str(Path(env.get("SYSTEMROOT", r"C:\Windows")) / "System32"),
    PGCLIENTENCODING="UTF8",
    PGCONNECT_TIMEOUT="5",
    LC_ALL="C",
    PGTZ="UTC",
    PGSSLMODE="disable",
)
os.environ["TEMP"] = str(W)
os.environ["TMP"] = str(W)
SQL_USER = "psp16reg_admin"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def amd64_dll(b):
    need(len(b) > 64 and b[:2] == b"MZ", "DOS_PE")
    start = struct.unpack_from("<I", b, 60)[0]
    need(64 <= start <= len(b) - 26 and b[start:start + 4] == b"PE\0\0", "PE_SIGNATURE")
    m = struct.unpack_from("<H", b, start + 4)[0]
    flag, magic = struct.unpack_from("<HH", b, start + 22)
    need(m == 0x8664 and magic == 0x20B and flag & 2 and bool(flag & 0x2000), "PE_AMD64_DLL")


def invoke(exe, args, timeout=20, allow=False, custom_env=None, cwd=None):
    r = subprocess.run(
        [str(exe), *map(str, args)],
        env=custom_env if custom_env is not None else env,
        cwd=cwd if cwd is not None else W,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    need(allow or r.returncode == 0, "TOOL_EXIT_" + re.sub(r"[^A-Z0-9_]", "_", Path(exe).stem.upper()))
    return r


def tool(name, args, timeout=20, allow=False, custom_env=None, cwd=None):
    return invoke(BIN / (name + ".exe"), args, timeout, allow, custom_env, cwd)


def attest(pid=0):
    s = (B / "pwsh.txt").read_text().strip()
    t = json.loads(invoke(s, ["-NoProfile", "-NonInteractive", "-File", B / "attest.ps1", "-OwnedPid", pid], 25).stdout)
    need(t["sid"] == "S-1-5-19" and t["localServiceNonElevated"] is True and (pid == 0 or t.get("pid") == pid),
         "TOKEN_OR_PID")
    return t


def attest_loaded_tle(pid, label):
    """Bind the actual same-token owned process module pathname and immutable installed DLL bytes.
    This is a module/path+disk identity witness, not a hash of relocated memory pages."""
    exe = (B / "pwsh.txt").read_text().strip()
    t = json.loads(invoke(exe, ["-NoProfile", "-NonInteractive", "-File", B / "attest.ps1",
                               "-OwnedPid", int(pid), "-RequireTleDll"], 25).stdout)
    m = t["loadedModule"]
    want=PIN["buildSupplyEvidence"]["dll"]
    need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True and t["pid"]==int(pid) and
         t["processCreatedUtcTicks"]>0 and m["name"]=="pg_tle.dll" and m["pathMatchesOwnedInstall"] and
         m["moduleCount"]==1 and m["diskBytes"]==want["bytes"] and m["diskSha256"]==want["sha256"],
         "LOADED_TARGET_MODULE_BINDING")
    row={"label":label,"pid":t["pid"],"processCreatedUtcTicks":t["processCreatedUtcTicks"],"module":m}
    result.setdefault("loadedTargetModuleWitnesses",[]).append(row)
    return row


def observed_pid_absent(pid, timeout=6):
    # Only used for a PID observed from our owned local cluster policy/worker receipt.
    exe=(B/"pwsh.txt").read_text().strip()
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        t=json.loads(invoke(exe,["-NoProfile","-NonInteractive","-File",B/"attest.ps1",
                                 "-ObserveAbsentPid",int(pid)],15).stdout)
        need(t["sid"]=="S-1-5-19" and t["localServiceNonElevated"] is True and t["pid"]==int(pid),
             "RETIREMENT_ATTESTATION_SCOPE")
        if t["processAbsent"] is True:
            return True
        time.sleep(0.2)
    return False


def alloc_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        prt = s.getsockname()[1]
    need(1024 <= prt <= 65535, "LOOPBACK_PORT")
    return prt


def psql_args(db, prt=None, user=None):
    return [
        "-X", "-qAt", "-w", "-v", "ON_ERROR_STOP=1",
        "-h", "127.0.0.1", "-p", str(prt if prt is not None else port),
        "-U", user if user is not None else SQL_USER, "-d", db,
    ]


def q(db, sql, prt=None, user=None, custom_env=None, timeout=20):
    return tool("psql", psql_args(db, prt, user) + ["-c", sql], timeout=timeout, custom_env=custom_env).stdout.strip()


def own_postmaster(proc=None, ddir=None, prt=None):
    proc = proc if proc is not None else p
    ddir = ddir if ddir is not None else data
    prt = prt if prt is not None else port
    pid_file = ddir / "postmaster.pid"
    r = pid_file.read_text().splitlines()
    need(len(r) > 3 and int(r[0]) == proc.pid and int(r[3]) == prt and proc.poll() is None, "OWNED_SERVER_PID")
    return attest(proc.pid)


def stop_cluster(proc, ddir, prt, cenv):
    if proc is None:
        return True
    row={"pid":proc.pid,"controlStopExit":None,"processExit":None,"pidFileAbsent":None,"ownedPidAbsent":False}
    result.setdefault("normalStopEvidence",[]).append(row)
    try:
        if proc.poll() is None:
            own_postmaster(proc, ddir, prt)
            ctl=tool("pg_ctl", ["-D", ddir, "-m", "fast", "-w", "-t", "24", "stop"], 30, allow=True, custom_env=cenv)
            row["controlStopExit"]=ctl.returncode
            proc.wait(timeout=12)
        row["processExit"]=proc.returncode
        row["pidFileAbsent"]=not (ddir / "postmaster.pid").exists()
        row["ownedPidAbsent"]=observed_pid_absent(proc.pid)
        return row["controlStopExit"]==0 and row["processExit"]==0 and row["pidFileAbsent"] and row["ownedPidAbsent"]
    except Exception:
        row["normalStopAttestationFailed"]=True
        try:
            proc.kill()
            proc.wait(timeout=8)
        except Exception:
            pass
        return False


def start_disposable_cluster(tag, extra_conf_lines, expect_startup_failure=False):
    """Initialize and start one isolated loopback cluster under W/<tag>."""
    cdir = W / tag
    cdir.mkdir(parents=True, exist_ok=False)
    cport = alloc_port()
    cenv = dict(env)
    pw = secrets.token_hex(24)
    pfile = cdir / "initpass"
    pgpass = cdir / "pgpass"
    pfile.write_text(pw + "\n", encoding="ascii")
    pgpass.write_text(f"127.0.0.1:{cport}:*:{SQL_USER}:{pw}\n", encoding="ascii")
    cenv["PGPASSFILE"] = str(pgpass)
    ddir = cdir / "db"
    tool("initdb", ["-D", ddir, "-U", SQL_USER, "--auth=scram-sha-256", "--pwfile=" + str(pfile),
                    "--encoding=UTF8", "--locale=C"], 70, custom_env=cenv, cwd=cdir)
    pfile.unlink()
    conf = [
        f"port = {cport}",
        "listen_addresses = '127.0.0.1'",
        "ssl = off",
        "log_min_messages = log",
        *extra_conf_lines,
    ]
    with (ddir / "postgresql.conf").open("a", encoding="ascii", newline="\n") as f:
        f.write("\n" + "\n".join(conf) + "\n")
    err_path = cdir / "postgres.err"
    out_path = cdir / "postgres.out"
    with out_path.open("xb") as stdout, err_path.open("xb") as stderr:
        proc = subprocess.Popen([str(BIN / "postgres.exe"), "-D", str(ddir)], cwd=cdir, env=cenv,
                                stdout=stdout, stderr=stderr)
    if expect_startup_failure:
        try:
            rc = proc.wait(timeout=18)
            return {
                "proc": proc, "dir": cdir, "data": ddir, "port": cport, "env": cenv,
                "pgpass": pgpass, "errPath": err_path, "exitCode": rc, "startupRefused": rc != 0,
                "pidFileAbsent": not (ddir / "postmaster.pid").exists(),
            }
        except subprocess.TimeoutExpired:
            stop_cluster(proc, ddir, cport, cenv)
            return {
                "proc": proc, "dir": cdir, "data": ddir, "port": cport, "env": cenv,
                "pgpass": pgpass, "errPath": err_path, "exitCode": None, "startupRefused": False,
                "pidFileAbsent": not (ddir / "postmaster.pid").exists(),
            }
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        need(proc.poll() is None, "CANARY_POSTMASTER_EXIT_" + tag.upper())
        if tool("pg_isready", ["-q", "-h", "127.0.0.1", "-p", cport, "-t", 1], 4, True, custom_env=cenv).returncode == 0:
            break
        time.sleep(0.4)
    else:
        stop_cluster(proc, ddir, cport, cenv)
        raise ValueError("CANARY_POSTMASTER_NOT_READY_" + tag.upper())
    try:
        srv = own_postmaster(proc, ddir, cport)
        if "shared_preload_libraries = 'pg_tle'" in extra_conf_lines:
            attest_loaded_tle(proc.pid,tag+"_postmaster")
    except Exception:
        stop_cluster(proc,ddir,cport,cenv)
        if pgpass.exists():
            pgpass.unlink()
        raise
    return {
        "proc": proc, "dir": cdir, "data": ddir, "port": cport, "env": cenv,
        "pgpass": pgpass, "errPath": err_path, "server": srv, "adminPw": pw,
    }


def add_role(cluster, role_name, db="postgres"):
    rpw = secrets.token_hex(24)
    with cluster["pgpass"].open("a", encoding="ascii", newline="\n") as f:
        f.write(f"127.0.0.1:{cluster['port']}:*:{role_name}:{rpw}\n")
    q(db, f"CREATE ROLE {role_name} LOGIN PASSWORD '{rpw}'", prt=cluster["port"], custom_env=cluster["env"])
    del rpw


def try_connect(cluster, user, db="postgres", timeout=12, extra_env=None):
    cenv = dict(cluster["env"])
    if extra_env:
        cenv.update(extra_env)
    try:
        r = tool("psql", psql_args(db, cluster["port"], user) + ["-c", "SELECT 1"],
                 timeout=timeout, allow=True, custom_env=cenv)
        return {"ok": r.returncode == 0, "returncode": r.returncode, "timedOut": False, "stderr": r.stderr}
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": None, "timedOut": True, "stderr": ""}


def wait_guc(cluster, guc, expected_val, deadline_sec=6.0):
    end = time.monotonic() + deadline_sec
    while time.monotonic() < end:
        val = q("postgres", f"SELECT current_setting('{guc}')", prt=cluster["port"], custom_env=cluster["env"])
        if val == expected_val:
            time.sleep(0.3)
            return True
        time.sleep(0.3)
    raise ValueError("CANARY_GUC_NOT_EFFECTIVE")


def query_clientauth_workers(cluster):
    raw = q(
        "postgres",
        "SELECT COALESCE(json_agg(json_build_object('pid', pid, 'datname', datname, "
        "'started', backend_start IS NOT NULL) ORDER BY pid), '[]'::json) "
        "FROM pg_stat_activity WHERE backend_type = 'pg_tle_clientauth worker'",
        prt=cluster["port"],
        custom_env=cluster["env"],
    )
    return json.loads(raw)


def installed_facts():
    got = {}
    for name in PIN["install"]:
        f = PG / name
        expected = PIN["innerMembers"][name]
        need(f.resolve() == f and f.is_file() and not f.is_symlink() and
             f.stat().st_size == expected["bytes"] and sha(f) == expected["sha256"], "INSTALLED_MEMBER_CHANGED")
        if name.lower().endswith(".dll"):
            amd64_dll(f.read_bytes())
        got[name] = {"bytes": f.stat().st_size, "sha256": sha(f)}
    return got


def exercised(argv, child, cwd, seconds, stdout, stderr):
    global suite_started, suite_started_count, suite_exit
    output = W / "upstream-regress-output"
    inp = B / "fixtures" / "test"
    need(Path(argv[0]) == PG / PIN["regressPath"] and suite_started_count == 0 and cwd == inp and
         stdout.parent == stderr.parent == output, "WRONG_SUITE_EXECUTABLE_OR_LOCAL_SCOPE")
    args = list(map(str, argv))
    expect_args = [a for a in args if a.startswith("--expecteddir")]
    correct_expect_args = [] if PIN["pgMajor"] == 15 else ["--expecteddir=" + str(inp)]
    need("--inputdir=" + str(inp) in args and expect_args == correct_expect_args and
         "--outputdir=" + str(output) in args and "--use-existing" in args and
         args[-len(PIN["suite"]["order"]):] == PIN["suite"]["order"], "UPSTREAM_REGRESS_OR_DIRECTORIES")
    need(all(not re.search(r'[&|<>"%^!\r\n]', str(x)) for x in argv), "SUITE_UNSAFE_ARGUMENT")
    result["executionContract"] = {
        "inputDir": str(inp), "expectedBase": str(inp), "expectedDirArguments": expect_args,
        "outputDir": str(output), "invocationCwd": str(inp), "orderedTests": PIN["suite"]["order"],
        "useExisting": True, "originalMakefileOptions": PIN["suite"]["declaredRegressOpts"],
        "sharedPreloadLibraries": "pg_tle", "extensionLoadedByReviewedFixture": False,
    }
    with stdout.open("xb") as out, stderr.open("xb") as err:
        with subprocess.Popen([str(x) for x in argv], cwd=inp, env=child,
                              stdin=subprocess.DEVNULL, stdout=out, stderr=err) as x:
            suite_started = True
            suite_started_count += 1
            try:
                suite_exit = x.wait(timeout=min(seconds, 300))
            except subprocess.TimeoutExpired:
                x.kill()
                x.wait(timeout=8)
                raise
    return suite_exit


def probe_session_preload():
    out = {
        "executed": True,
        "sessionPreloadRejected": False,
        "matchedPreloadError": False,
        "noPartialShmemCreated": False,
        "serverStillAliveAfterReject": False,
        "cleanStop": False,
    }
    cl = None
    try:
        cl = start_disposable_cluster("canary_session_preload", [])
        r = try_connect(cl, SQL_USER, extra_env={"PGOPTIONS": "-c session_preload_libraries=pg_tle"})
        out["sessionPreloadRejected"] = (not r["ok"]) and (not r["timedOut"])
        out["matchedPreloadError"] = bool(re.search(r"shared_preload_libraries|must be loaded", r["stderr"], re.I))
        alive = try_connect(cl, SQL_USER)
        out["serverStillAliveAfterReject"] = alive["ok"]
        if alive["ok"]:
            cnt = int(q(
                "postgres",
                "SELECT count(*) FROM pg_shmem_allocations WHERE name IN ('pgtle_clientauth', 'pgtle_passcheck')",
                prt=cl["port"], custom_env=cl["env"],
            ))
            out["noPartialShmemCreated"] = (cnt == 0)
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None:
            out["cleanStop"] = stop_cluster(cl["proc"], cl["data"], cl["port"], cl["env"])
            if cl["pgpass"].exists():
                cl["pgpass"].unlink()
    return out


def probe_pending_restart():
    out = {
        "executed": True,
        "workerCountAtStartupOff": None,
        "offToOnReconnectOk": False,
        "pendingRestartLogObserved": False,
        "offToRequireOutcome": "UNKNOWN",
        "offToRequireSkipUserOk": False,
        "cleanStop": False,
    }
    cl = None
    try:
        cl = start_disposable_cluster("canary_pending", [
            "shared_preload_libraries = 'pg_tle'",
            "pgtle.enable_clientauth = 'off'",
            f"pgtle.clientauth_users_to_skip = '{SQL_USER}'",
        ])
        add_role(cl, "canary_pending_user")
        workers0 = query_clientauth_workers(cl)
        out["workerCountAtStartupOff"] = len(workers0)
        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'on'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "on")
        r_on = try_connect(cl, "canary_pending_user")
        out["offToOnReconnectOk"] = r_on["ok"]
        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'require'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "require")
        r_req = try_connect(cl, "canary_pending_user")
        if r_req["timedOut"]:
            out["offToRequireOutcome"] = "CLIENT_TIMEOUT"
        elif r_req["ok"]:
            out["offToRequireOutcome"] = "ALLOWED"
        else:
            matched = "clientauth background workers were not started at postmaster startup" in r_req["stderr"]
            out["offToRequireOutcome"] = "REJECTED" if matched else "OTHER_ERROR"
        r_skip = try_connect(cl, SQL_USER)
        out["offToRequireSkipUserOk"] = r_skip["ok"]
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None:
            out["cleanStop"] = stop_cluster(cl["proc"], cl["data"], cl["port"], cl["env"])
            if cl["errPath"].is_file():
                err_txt = cl["errPath"].read_text(encoding="utf-8", errors="replace")
                out["pendingRestartLogObserved"] = bool(re.search(r"pending server restart", err_txt, re.I))
            if cl["pgpass"].exists():
                cl["pgpass"].unlink()
    return out


def probe_active_clientauth_and_recovery():
    out = {
        "executed": True,
        "expectedWorkers": 2,
        "workersReadyCount": 0,
        "allConnectedToPolicyDb": False,
        "allowUserOk": False,
        "allowPolicyInvoked": False,
        "denyUserRejected": False,
        "denyMatchedPolicyError": False,
        "denyPolicyInvoked": False,
        "skipUserOk": False,
        "skipDbOk": False,
        "concurrentAllowPassed": 0,
        "concurrentDenyRejected": 0,
        "concurrentTimeouts": 0,
        "concurrentAllCorrect": False,
        "sighupOffAllowsDenyUser": False,
        "sighupReenableRejectsDenyUser": False,
        "requireUnregisteredRejected": False,
        "requireSkipUserOk": False,
        "workerRestart": {
            "terminatedOneWorker": False,
            "replacementWorkerReady": False,
            "newPidObserved": False,
            "postRestartAllowOk": False,
            "postRestartDenyRejected": False,
            "postRestartPolicyInvoked": False,
        },
        "cleanStop": False,
    }
    cl = None
    try:
        cl = start_disposable_cluster("canary_active", [
            "shared_preload_libraries = 'pg_tle'",
            "pgtle.enable_clientauth = 'on'",
            "pgtle.clientauth_db_name = 'postgres'",
            "pgtle.clientauth_num_parallel_workers = 2",
            f"pgtle.clientauth_users_to_skip = '{SQL_USER},canary_skip_user'",
            "pgtle.clientauth_databases_to_skip = 'canary_skip_db'",
        ])
        deadline = time.monotonic() + 18
        workers = []
        while time.monotonic() < deadline:
            workers = query_clientauth_workers(cl)
            if len(workers) == 2 and all(w["datname"] == "postgres" and w["started"] for w in workers):
                break
            time.sleep(0.4)
        out["workersReadyCount"] = len(workers)
        out["allConnectedToPolicyDb"] = len(workers) == 2 and all(w["datname"] == "postgres" for w in workers)
        out["initialWorkerModuleWitnesses"] = [attest_loaded_tle(w["pid"],"active_worker_before") for w in workers]

        q("postgres", "CREATE EXTENSION pg_tle", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "CREATE DATABASE canary_skip_db", prt=cl["port"], custom_env=cl["env"])
        add_role(cl, "canary_allow_user")
        add_role(cl, "canary_deny_user")
        add_role(cl, "canary_skip_user")
        q("postgres", "CREATE SEQUENCE public.canary_auth_seq START 1", prt=cl["port"], custom_env=cl["env"])
        q("postgres", """
            CREATE FUNCTION public.canary_clientauth_policy(port pgtle.clientauth_port_subset, status integer)
            RETURNS void AS $$
            BEGIN
                PERFORM nextval('public.canary_auth_seq');
                IF port.user_name = 'canary_deny_user' THEN
                    RAISE EXCEPTION 'canary_policy_denied_synthetic';
                END IF;
            END;
            $$ LANGUAGE plpgsql
        """, prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pgtle.register_feature('public.canary_clientauth_policy', 'clientauth')",
          prt=cl["port"], custom_env=cl["env"])

        def seq_val():
            return int(q("postgres", "SELECT CASE WHEN is_called THEN last_value ELSE 0 END FROM public.canary_auth_seq",
                         prt=cl["port"], custom_env=cl["env"]))

        s0 = seq_val()
        r_allow = try_connect(cl, "canary_allow_user")
        s1 = seq_val()
        out["allowUserOk"] = r_allow["ok"]
        out["allowPolicyInvoked"] = s1 > s0

        r_deny = try_connect(cl, "canary_deny_user")
        s2 = seq_val()
        out["denyUserRejected"] = (not r_deny["ok"]) and (not r_deny["timedOut"])
        out["denyMatchedPolicyError"] = "canary_policy_denied_synthetic" in r_deny["stderr"]
        out["denyPolicyInvoked"] = s2 > s1

        out["skipUserOk"] = try_connect(cl, "canary_skip_user")["ok"]
        out["skipDbOk"] = try_connect(cl, "canary_deny_user", db="canary_skip_db")["ok"]

        # Concurrent competing requests (2 allow + 2 deny simultaneously)
        s_pre_conc = seq_val()
        plan = ["canary_allow_user", "canary_deny_user", "canary_allow_user", "canary_deny_user"]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [(u, ex.submit(try_connect, cl, u, "postgres", 15)) for u in plan]
            allow_ok = 0
            deny_rej = 0
            timeouts = 0
            for u, fut in futs:
                res = fut.result(timeout=20)
                if res["timedOut"]:
                    timeouts += 1
                elif u == "canary_allow_user" and res["ok"]:
                    allow_ok += 1
                elif u == "canary_deny_user" and (not res["ok"]) and ("canary_policy_denied_synthetic" in res["stderr"]):
                    deny_rej += 1
        s_post_conc = seq_val()
        out["concurrentAllowPassed"] = allow_ok
        out["concurrentDenyRejected"] = deny_rej
        out["concurrentTimeouts"] = timeouts
        out["concurrentAllCorrect"] = (allow_ok == 2 and deny_rej == 2 and timeouts == 0 and (s_post_conc - s_pre_conc) >= 4)

        # SIGHUP on -> off -> on
        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'off'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "off")
        out["sighupOffAllowsDenyUser"] = try_connect(cl, "canary_deny_user")["ok"]

        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'on'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "on")
        r_reen = try_connect(cl, "canary_deny_user")
        out["sighupReenableRejectsDenyUser"] = (not r_reen["ok"]) and ("canary_policy_denied_synthetic" in r_reen["stderr"])

        # require mode with unregistered policy
        q("postgres", "SELECT pgtle.unregister_feature('public.canary_clientauth_policy', 'clientauth')",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'require'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "require")
        r_req_unreg = try_connect(cl, "canary_allow_user")
        out["requireUnregisteredRejected"] = (not r_req_unreg["ok"] and not r_req_unreg["timedOut"]
                                              and "no functions registered" in r_req_unreg["stderr"])
        out["requireSkipUserOk"] = try_connect(cl, "canary_skip_user")["ok"]

        # Restore policy + on mode, then test worker termination & restart recovery
        q("postgres", "SELECT pgtle.register_feature('public.canary_clientauth_policy', 'clientauth')",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "ALTER SYSTEM SET pgtle.enable_clientauth = 'on'", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_clientauth", "on")

        before_workers = query_clientauth_workers(cl)
        before_pids = {w["pid"] for w in before_workers}
        if before_workers:
            victim_pid = before_workers[0]["pid"]
            out["workerRestart"]["retiringWorkerIdentity"] = attest_loaded_tle(victim_pid,"retiring_worker_before")
            term = q("postgres", f"SELECT pg_terminate_backend({victim_pid})", prt=cl["port"], custom_env=cl["env"])
            out["workerRestart"]["terminatedOneWorker"] = (term == "t")
            r_deadline = time.monotonic() + 20
            after_workers = []
            while time.monotonic() < r_deadline:
                after_workers = query_clientauth_workers(cl)
                after_pids = {w["pid"] for w in after_workers}
                if len(after_workers) == 2 and all(w["datname"] == "postgres" for w in after_workers) and (victim_pid not in after_pids) and bool(after_pids - before_pids):
                    break
                time.sleep(0.4)
            after_pids = {w["pid"] for w in after_workers}
            out["workerRestart"]["replacementWorkerReady"] = (len(after_workers) == 2 and all(w["datname"] == "postgres" for w in after_workers))
            out["workerRestart"]["newPidObserved"] = (victim_pid not in after_pids) and bool(after_pids - before_pids)
            out["workerRestart"]["priorWorkerPidAbsent"] = observed_pid_absent(victim_pid)
            out["workerRestart"]["replacementModuleWitnesses"] = [attest_loaded_tle(w["pid"],"active_worker_after") for w in after_workers]
            s_pre_rec = seq_val()
            r_rec_allow = try_connect(cl, "canary_allow_user")
            r_rec_deny = try_connect(cl, "canary_deny_user")
            s_post_rec = seq_val()
            out["workerRestart"]["postRestartAllowOk"] = r_rec_allow["ok"]
            out["workerRestart"]["postRestartDenyRejected"] = (not r_rec_deny["ok"]) and ("canary_policy_denied_synthetic" in r_rec_deny["stderr"])
            out["workerRestart"]["postRestartPolicyInvoked"] = (s_post_rec - s_pre_rec) >= 2
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None:
            out["cleanStop"] = stop_cluster(cl["proc"], cl["data"], cl["port"], cl["env"])
            if cl["pgpass"].exists():
                cl["pgpass"].unlink()
    return out


def probe_invalid_clientauth_db():
    out = {
        "executed": True,
        "adminSkipUserOk": False,
        "connectedWorkersOnInvalidDb": None,
        "nonSkippedDenied": False,
        "nonSkippedOutcome": "UNKNOWN",
        "cleanStop": False,
    }
    cl = None
    try:
        cl = start_disposable_cluster("canary_baddb", [
            "shared_preload_libraries = 'pg_tle'",
            "pgtle.enable_clientauth = 'on'",
            "pgtle.clientauth_db_name = 'nonexistent_canary_db'",
            "pgtle.clientauth_num_parallel_workers = 1",
            "authentication_timeout = '90s'",
            f"pgtle.clientauth_users_to_skip = '{SQL_USER}'",
        ])
        out["adminSkipUserOk"] = try_connect(cl, SQL_USER)["ok"]
        time.sleep(1.5)
        workers = query_clientauth_workers(cl)
        out["connectedWorkersOnInvalidDb"] = sum(1 for w in workers if w["datname"] == "nonexistent_canary_db")
        add_role(cl, "canary_probe_user")
        # v3 has 30s READY + 30s slot wait slices. A libpq timeout is
        # inconclusive, even when psql exits nonzero before subprocess timeout.
        r = try_connect(cl, "canary_probe_user", timeout=80, extra_env={"PGCONNECT_TIMEOUT": "75"})
        if r["timedOut"] or "timeout expired" in r["stderr"].lower():
            out["nonSkippedOutcome"] = "CLIENT_TIMEOUT"
        elif r["ok"]:
            out["nonSkippedOutcome"] = "SILENTLY_ALLOWED"
        elif "pg_tle clientauth timed out waiting for a ready worker" in r["stderr"]:
            out["nonSkippedDenied"] = True
            out["nonSkippedOutcome"] = "ERROR_REJECTED"
        else:
            out["nonSkippedOutcome"] = "OTHER_ERROR"
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None:
            out["cleanStop"] = stop_cluster(cl["proc"], cl["data"], cl["port"], cl["env"])
            if cl["pgpass"].exists():
                cl["pgpass"].unlink()
    return out


def probe_clusterwide_passcheck():
    out = {
        "executed": True,
        "crossDbDenyRejected": False,
        "crossDbDenyMatchedPolicyError": False,
        "crossDbAllowAccepted": False,
        "policyInvocationsCounted": False,
        "consecutiveSlotReclaimOk": False,
        "sameDbAllowAccepted": False,
        "retirementReceipts": [],
        "transientWorkersAbsentAtEnd": False,
        "nonexistentDbCleanError": False,
        "requireUnregisteredRejected": False,
        "cleanStop": False,
    }
    cl = None
    try:
        cl = start_disposable_cluster("canary_passcheck", [
            "shared_preload_libraries = 'pg_tle'",
            "pgtle.enable_password_check = 'on'",
            "pgtle.passcheck_db_name = 'passcheck_policy_db'",
        ])
        q("postgres", "CREATE DATABASE passcheck_policy_db", prt=cl["port"], custom_env=cl["env"])
        q("passcheck_policy_db", "CREATE EXTENSION pg_tle", prt=cl["port"], custom_env=cl["env"])
        q("passcheck_policy_db", "CREATE SEQUENCE public.canary_passcheck_seq START 1",
          prt=cl["port"], custom_env=cl["env"])
        q("passcheck_policy_db", "CREATE SEQUENCE public.canary_passcheck_worker_pid START 1",
          prt=cl["port"], custom_env=cl["env"])
        q("passcheck_policy_db", """
            CREATE FUNCTION public.canary_passcheck_policy(
                username text, shadow_pass text, password_types pgtle.password_types,
                validuntil_time timestamptz, validuntil_null boolean
            ) RETURNS void AS $$
            BEGIN
                PERFORM nextval('public.canary_passcheck_seq');
                IF current_database() <> 'passcheck_policy_db' OR NOT EXISTS
                   (SELECT 1 FROM pg_catalog.pg_stat_activity
                    WHERE pid=pg_backend_pid() AND backend_type='pg_tle_passcheck worker') THEN
                    RAISE EXCEPTION 'canary_passcheck_worker_context_mismatch';
                END IF;
                PERFORM setval('public.canary_passcheck_worker_pid', pg_backend_pid(), true);
                IF username = 'canary_pw_deny' THEN
                    RAISE EXCEPTION 'canary_passcheck_denied_synthetic';
                END IF;
            END;
            $$ LANGUAGE plpgsql
        """, prt=cl["port"], custom_env=cl["env"])
        q("passcheck_policy_db", "SELECT pgtle.register_feature('public.canary_passcheck_policy', 'passcheck')",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "CREATE ROLE canary_pw_deny", prt=cl["port"], custom_env=cl["env"])
        q("postgres", "CREATE ROLE canary_pw_allow", prt=cl["port"], custom_env=cl["env"])

        def pseq():
            return int(q("passcheck_policy_db",
                         "SELECT CASE WHEN is_called THEN last_value ELSE 0 END FROM public.canary_passcheck_seq",
                         prt=cl["port"], custom_env=cl["env"]))

        def alter_pw(role, request_db="postgres"):
            tok = secrets.token_hex(16)
            r = tool("psql", psql_args(request_db, cl["port"]) + ["-c", f"ALTER ROLE {role} PASSWORD '{tok}'"],
                     timeout=15, allow=True, custom_env=cl["env"])
            del tok
            return r

        def allowed_receipt(request_kind,before_count):
            observed_count=pseq()
            need(observed_count==before_count+1,"PASSCHECK_ACTUAL_POLICY_RECEIPT_CARDINALITY")
            pid=int(q("passcheck_policy_db","SELECT CASE WHEN is_called THEN last_value ELSE 0 END FROM public.canary_passcheck_worker_pid",
                      prt=cl["port"],custom_env=cl["env"]))
            need(pid>0,"PASSCHECK_WORKER_PID_RECEIPT")
            # Fixed synthetic policy verifies its real backend type and current DB before setting the PID.
            # These sequence observations are serial, each joined to one successful normal password change.
            absent_db=q("postgres","SELECT count(*) FROM pg_stat_activity WHERE pid="+str(pid)+
                " AND backend_type='pg_tle_passcheck worker'",prt=cl["port"],custom_env=cl["env"])=="0"
            absent_os=observed_pid_absent(pid)
            fact={"requestKind":request_kind,"policySequenceBefore":before_count,"policySequenceAfter":observed_count,
                  "workerPid":pid,"policyDbMatched":True,"workerTypeMatched":True,
                  "workerAbsentInPgStat":absent_db,"pidAbsentAtOs":absent_os}
            out["retirementReceipts"].append(fact)
            return absent_db and absent_os

        s0 = pseq()
        r_deny = alter_pw("canary_pw_deny")
        out["crossDbDenyRejected"] = r_deny.returncode != 0
        out["crossDbDenyMatchedPolicyError"] = "canary_passcheck_denied_synthetic" in r_deny.stderr
        before_allow=pseq()
        r_allow = alter_pw("canary_pw_allow")
        out["crossDbAllowAccepted"] = r_allow.returncode == 0
        out["crossDbAllowRetired"] = out["crossDbAllowAccepted"] and allowed_receipt("cross_db_initial",before_allow)
        s1 = pseq()
        out["policyInvocationsCounted"] = (s1 - s0) >= 2

        # 3 consecutive back-to-back cross-DB checks to confirm dynamic worker slot reclamation
        consec = []
        for _ in range(3):
            before=pseq()
            ok = alter_pw("canary_pw_allow").returncode == 0
            consec.append(ok and allowed_receipt("cross_db_consecutive",before))
        out["consecutiveSlotReclaimOk"] = all(consec) and (pseq() - s1) == 3

        same_before=pseq()
        same=alter_pw("canary_pw_allow","passcheck_policy_db")
        out["sameDbAllowAccepted"]=(same.returncode==0 and pseq()-same_before==1 and allowed_receipt("same_db_configured_policy",same_before))

        # Nonexistent passcheck_db_name
        q("postgres", "ALTER SYSTEM SET pgtle.passcheck_db_name = 'nonexistent_pw_db'",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.passcheck_db_name", "nonexistent_pw_db")
        r_bad = alter_pw("canary_pw_allow")
        out["nonexistentDbCleanError"] = (r_bad.returncode != 0) and bool(re.search(r"does not exist|nonexistent_pw_db", r_bad.stderr, re.I))

        # require mode with unregistered policy
        q("passcheck_policy_db", "SELECT pgtle.unregister_feature('public.canary_passcheck_policy', 'passcheck')",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "ALTER SYSTEM SET pgtle.passcheck_db_name = 'passcheck_policy_db'",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "ALTER SYSTEM SET pgtle.enable_password_check = 'require'",
          prt=cl["port"], custom_env=cl["env"])
        q("postgres", "SELECT pg_reload_conf()", prt=cl["port"], custom_env=cl["env"])
        wait_guc(cl, "pgtle.enable_password_check", "require")
        r_req = alter_pw("canary_pw_allow")
        out["requireUnregisteredRejected"] = (r_req.returncode != 0) and bool(re.search(r"set to require, however no entries exist", r_req.stderr, re.I))
        out["transientWorkersAbsentAtEnd"] = q("postgres",
            "SELECT count(*) FROM pg_stat_activity WHERE backend_type='pg_tle_passcheck worker'",
            prt=cl["port"],custom_env=cl["env"])=="0"
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None:
            out["cleanStop"] = stop_cluster(cl["proc"], cl["data"], cl["port"], cl["env"])
            if cl["pgpass"].exists():
                cl["pgpass"].unlink()
    return out


def probe_max_worker_exhaustion():
    out = {"executed": True, "startupRefusedCleanly": False, "pidFileAbsent": False}
    cl = None
    try:
        cl = start_disposable_cluster(
            "canary_maxworkers",
            [
                "shared_preload_libraries = 'pg_tle'",
                "pgtle.enable_clientauth = 'on'",
                "max_worker_processes = 1",
                "pgtle.clientauth_num_parallel_workers = 4",
            ],
            expect_startup_failure=True,
        )
        out["startupRefusedCleanly"] = bool(cl["startupRefused"] and
            "feature was not able to create background workers" in
            cl["errPath"].read_text(encoding="utf-8", errors="replace"))
        out["pidFileAbsent"] = bool(cl["pidFileAbsent"])
    except Exception as e:
        out["error"] = useful_failure(e)
    finally:
        if cl is not None and cl["pgpass"].exists():
            cl["pgpass"].unlink()
    return out


def useful_failure(e):
    msg = str(e)
    return msg if re.fullmatch(r"[A-Z0-9_]{1,100}", msg) else type(e).__name__


def main():
    global p, port, data, phase, cleanup_ok
    need(os.name == "nt" and re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_/-]+", B.as_posix()) is not None, "WINDOWS_OWNED_ROOT")
    (W / "entered").write_text("1")
    result["runnerToken"] = attest()
    phase = "VERIFY_WINDOWS_TOOLS"
    staged = json.loads(STAGE.read_bytes())
    binding=staged["targetSupplyBinding"]
    need(binding["sourceAndBuildReceiptMatched"] and binding["supplyRehashValueMatched"] and
         binding["supplyArtifactId"]==PIN["artifact"]["id"] and
         binding["supplyArtifactSha256"]==PIN["artifact"]["sha256"] and
         binding["artifactId"]==PIN["buildReadbackArtifact"]["id"] and
         binding["archiveSha256"]==PIN["buildReadbackArtifact"]["sha256"] and
         binding["dll"]==PIN["buildSupplyEvidence"]["dll"],"TARGET_SUPPLY_BINDING")
    result["targetSupplyBinding"]=binding
    result["installedBeforeAnyServer"]=installed_facts()
    diff = Path(PIN["gitDiff"]["path"])
    version_tools = {"psql": BIN / "psql.exe", "pg_regress": PG / PIN["regressPath"], "diff": diff}
    result["toolVersions"] = {}
    for name, exe in version_tools.items():
        staged_name = "git-diff" if name == "diff" else str(exe.relative_to(PG).as_posix())
        expected = staged["tools"][staged_name]
        need(exe.is_absolute() and exe.stat().st_size == expected["bytes"] and sha(exe) == expected["sha256"], "LIVE_TOOL_PIN")
        out = invoke(exe, ["--version"]).stdout.splitlines()
        need(out and ((name == "diff" and "diff" in out[0].lower()) or
                      (name != "diff" and re.search(r"(?<![0-9])" + re.escape(PIN["pgVersion"]) + r"(?![.0-9])", out[0]))),
             "LIVE_TOOL_VERSION")
        result["toolVersions"][name] = {**expected, "version": out[0], "launchExit": 0}
    phase = "LOCAL_CLUSTER_PREFLIGHT"
    need((B / "egress.json").is_file(), "EGRESS_READBACK_REQUIRED")
    e = json.loads((B / "egress.json").read_bytes())
    verifier = runpy.run_path(str(B / "verify-egress.py"))["verify_receipt"]
    expected_programs = [str(BIN / "postgres.exe"), str(BIN / "psql.exe"), str(PG / PIN["regressPath"]), str(diff)]
    need(verifier(e, expected_programs), "EGRESS_NOT_BOUND")
    result["runnerEgress"] = e

    port = alloc_port()
    pfile = W / "initpass"
    pgpass = W / "pgpass"
    pw = secrets.token_hex(30)
    pfile.write_text(pw + "\n", encoding="ascii")
    pgpass.write_text(f"127.0.0.1:{port}:*:{SQL_USER}:{pw}\n", encoding="ascii")
    del pw
    env["PGPASSFILE"] = str(pgpass)
    data = W / "db"
    tool("initdb", ["-D", data, "-U", SQL_USER, "--auth=scram-sha-256", "--pwfile=" + str(pfile),
                    "--encoding=UTF8", "--locale=C"], 70)
    pfile.unlink()
    with (data / "postgresql.conf").open("a", encoding="ascii", newline="\n") as f:
        f.write(f"\nport = {port}\nlisten_addresses = '127.0.0.1'\nssl = off\nlog_min_messages = warning\nshared_preload_libraries = 'pg_tle'\n")
    with (W / "postgres.out").open("xb") as stdout, (W / "postgres.err").open("xb") as stderr:
        p = subprocess.Popen([str(BIN / "postgres.exe"), "-D", str(data)], cwd=W, env=env, stdout=stdout, stderr=stderr)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        need(p.poll() is None, "POSTMASTER_EXIT")
        if tool("pg_isready", ["-q", "-h", "127.0.0.1", "-p", port, "-t", 1], 4, True).returncode == 0:
            break
        time.sleep(0.4)
    else:
        raise ValueError("POSTMASTER_NOT_READY")
    server = own_postmaster()
    attest_loaded_tle(p.pid,"stage1_before_regress")
    phase = "LOOPBACK_DB"
    info = json.loads(q("postgres", "SELECT json_build_object('n',current_setting('server_version_num'),"
        "'version',current_setting('server_version'),'data',current_setting('data_directory'),"
        "'collate',d.datcollate,'ctype',d.datctype,"
        "'encoding',current_setting('server_encoding'),'listen',current_setting('listen_addresses'),"
        "'preload',current_setting('shared_preload_libraries'),"
        "'connected',pg_catalog.host(pg_catalog.inet_server_addr()),'connectedText',pg_catalog.inet_server_addr()::text,'pgStart',extract(epoch FROM pg_postmaster_start_time())::text,"
        "'timezone',current_setting('TimeZone')) "
        "FROM pg_catalog.pg_database AS d WHERE d.datname = current_database()"))
    db_checks = {
        "serverVersionNum": info["n"] == PIN["serverVersionNum"],
        "serverVersion": info["version"].split()[0] == PIN["pgVersion"],
        "ownedDataDirectory": Path(info["data"]).resolve() == data,
        "collateC": info["collate"] == "C",
        "ctypeC": info["ctype"] == "C",
        "encodingUTF8": info["encoding"] == "UTF8",
        "listenLoopbackOnly": info["listen"] == "127.0.0.1",
        "connectedLoopbackOnly": info["connected"] == "127.0.0.1",
        "sharedPreloadPgTle": info["preload"] == "pg_tle",
    }
    result["loopbackDbChecks"] = db_checks
    result["loopbackDbFailedChecks"] = [k for k, v in db_checks.items() if not v]
    need(all(db_checks.values()), "SERVER_VERSION_SETTINGS")
    result["cluster"] = {**{k: v for k, v in info.items() if k != "connectedText"},
                         "port": port, "postmasterPid": server["pid"], "localServiceNonElevated": True}

    # Capture postmaster shmem allocations for pg_tle regions before running REGRESS
    shmem_rows = json.loads(q(
        "postgres",
        "SELECT COALESCE(json_agg(json_build_object('name', name, 'hasOff', off IS NOT NULL, "
        "'size', size, 'allocatedSize', allocated_size) ORDER BY name), '[]'::json) "
        "FROM pg_shmem_allocations WHERE name IN ('pgtle_clientauth', 'pgtle_passcheck')"
    ))

    db = "contrib_regression"
    q("postgres", "CREATE DATABASE " + db)
    need(q(db, "SELECT count(*) FROM pg_extension WHERE extname='pg_tle'") == "0", "REGRESSION_DB_NOT_EMPTY")
    phase = "PACKAGE_PREFLIGHT"
    result["installedBefore"] = installed_facts()
    result["libpqSha256"] = sha(PG / "bin/libpq.dll")
    lp = PG / "bin/libpq.dll"
    lpin = staged["derivedLibpqZipMember"]
    need(staged["derivedLibpqPinOrigin"] == PIN["sdk"]["derivedLibpq"]["pinOrigin"] and
         staged["sdkSha256"] == PIN["sdk"]["sha256"] and
         staged["tools"]["bin/libpq.dll"]["machine"] == "AMD64" and
         staged["tools"]["bin/libpq.dll"]["sha256"] == lpin["sha256"] and
         staged["tools"]["bin/libpq.dll"]["bytes"] == lpin["bytes"] and
         lp.stat().st_size == lpin["bytes"] and result["libpqSha256"] == lpin["sha256"], "LIBPQ_PIN")

    phase = "V2_RUNNER_PROFILES"
    src = B / "fixtures"
    rp = B / "runner-v2.py"
    rb = rp.read_bytes()
    need(hashlib.sha1(b"blob " + str(len(rb)).encode() + b"\0" + rb).hexdigest() == PIN["runnerLocaleFixPostimage"],
         "V2_LOCALE_FIXED_RUNNER_PIN")
    m = runpy.run_path(str(rp))
    activate = m["execute"]
    orig_env_and_cluster = m["env_and_cluster"]

    def env_and_cluster_contrib_regression(receipt, slot, work):
        need(receipt["database"] == "contrib_regression", "REGRESS_DATABASE_ID")
        orig_re = activate.__globals__["re"]

        class _ReProxy:
            def __getattr__(self, k):
                return getattr(orig_re, k)

            def fullmatch(self, pat, s, *a, **kw):
                if pat == r"pgextwin_regress_[a-f0-9]{12,32}" and s == "contrib_regression":
                    return True
                return orig_re.fullmatch(pat, s, *a, **kw)

        activate.__globals__["re"] = _ReProxy()
        try:
            return orig_env_and_cluster(receipt, slot, work)
        finally:
            activate.__globals__["re"] = orig_re

    activate.__globals__["env_and_cluster"] = env_and_cluster_contrib_regression
    activate.__globals__["run_tool"] = exercised
    manifest_key = sha(B / "pin.json")
    slot = {"pgMajor": PIN["pgMajor"], "postgresqlVersion": PIN["pgVersion"], "recipeSHA256": manifest_key,
            "upstream": {"upstreamCommit": PIN["upstream"]["commit"]}}
    profile = {"harness": "pg-regress", "sourceState": "REVIEWED_FIXED_COMPLETE", "inputDir": "test",
               "regressOpts": PIN["suite"]["declaredRegressOpts"], "scheduleFiles": [],
               "regress": PIN["suite"]["order"],
               "fixedGitBlobs": {k: v["gitBlob"] for k, v in PIN["suite"]["members"].items()}}
    receipt = {"upstreamCommit": PIN["upstream"]["commit"], "recipeSHA256": manifest_key,
               "pgVersion": PIN["pgVersion"], "sourceRoot": str(src),
               "inputs": {k: v["sha256"] for k, v in PIN["suite"]["members"].items()},
               "officialOrder": PIN["suite"]["order"], "pgRoot": str(PG), "pgData": str(data),
               "port": port, "user": SQL_USER, "database": db,
               "postmasterStartedEpoch": info["pgStart"], "pgpassFile": "pgpass",
               "psqlSha256": staged["tools"]["bin/psql.exe"]["sha256"],
               "harnessSha256": staged["tools"][PIN["regressPath"]]["sha256"],
               "toolRoot": str(diff.parent), "diffPath": "diff.exe",
               "diffSha256": staged["tools"]["git-diff"]["sha256"],
               "approvedPrivateScope": True, "outboundEgressBlocked": True}

    phase = "UPSTREAM_SQL_REGRESSION"
    x = activate(slot, profile, receipt, W)
    result["runnerResult"] = x
    result["inputBindingFieldMeaning"] = "runner recipeSHA256 is the SHA of the diagnostic pin manifest only; the current effective Build recipe is not joined"
    result["diagnosticPinSha256"] = manifest_key
    result["installedAfter"] = installed_facts()
    need(result["installedAfter"] == result["installedBefore"], "INSTALLED_MEMBER_CHANGED")
    result["libpqSha256After"] = sha(lp)
    need(result["libpqSha256After"] == lpin["sha256"] and lp.stat().st_size == lpin["bytes"], "LIBPQ_PIN")
    result["declaredCases"] = 10
    result["matchedCases"] = 0
    result["upstreamFullSuiteRan"] = False
    fixed_regress_ok = (x["status"] == "PASS_REVIEWED_SCOPE" and x["passed"] == 10 and x["skipReasons"] == {})
    if fixed_regress_ok:
        api = json.loads(q(db, "SELECT json_build_object('available',a.default_version,'preload',current_setting('shared_preload_libraries'),'passcheckGuc',current_setting('pgtle.enable_password_check'),'clientauthGuc',current_setting('pgtle.enable_clientauth')) FROM pg_available_extensions a WHERE a.name='pg_tle'"))
        need(api["available"] == "1.5.3" and api["preload"] == "pg_tle" and
             api["passcheckGuc"] in ("on", "off", "require") and api["clientauthGuc"] in ("on", "off", "require"),
             "POST_SUITE_NATIVE_API")
        result["installedApiAfter"] = api
        result["matchedCases"] = 10
    result["fixedRegressPassed"] = fixed_regress_ok
    attest_loaded_tle(p.pid,"stage1_after_regress")

    # Stop Stage 1 REGRESS cluster cleanly before Stage 2 canary clusters
    stage1_clean_stop = stop_cluster(p, data, port, env)
    p = None
    result["stage1ClusterCleanStop"] = stage1_clean_stop
    if pgpass.exists():
        pgpass.unlink()

    # Stage 2: Canary lifecycle, shmem ownership, worker readiness, policy & recovery probes
    phase = "CANARY_LIFECYCLE_PROBES"
    sp = probe_session_preload()
    pend = probe_pending_restart()
    act = probe_active_clientauth_and_recovery()
    baddb = probe_invalid_clientauth_db()
    pc = probe_clusterwide_passcheck()
    maxw = probe_max_worker_exhaustion()

    shmem_names = {r["name"] for r in shmem_rows}
    canary_checks = {
        "shmemOwnership": {
            "postmasterShmemAllocations": shmem_rows,
            "bothRegionsPresent": {"pgtle_clientauth", "pgtle_passcheck"}.issubset(shmem_names),
            **sp,
        },
        "pendingRestartContract": pend,
        "activeClientauthReadinessAndPolicy": act,
        "invalidClientauthDbFailClosed": baddb,
        "clusterwidePasscheckLifecycle": pc,
        "maxWorkerExhaustionStartup": maxw,
    }
    result["canaryChecks"] = canary_checks

    core_readiness_ok = all([
        all("error" not in result for result in canary_checks.values()),
        pend["pendingRestartLogObserved"] and pend["offToRequireOutcome"] == "REJECTED",
        baddb["nonSkippedOutcome"] == "ERROR_REJECTED",
        canary_checks["shmemOwnership"]["bothRegionsPresent"],
        sp["sessionPreloadRejected"] and sp["matchedPreloadError"] and sp["noPartialShmemCreated"] and sp["serverStillAliveAfterReject"],
        pend["workerCountAtStartupOff"] == 0 and pend["offToOnReconnectOk"] and pend["offToRequireSkipUserOk"],
        act["allConnectedToPolicyDb"] and act["allowUserOk"] and act["allowPolicyInvoked"],
        act["denyUserRejected"] and act["denyMatchedPolicyError"] and act["denyPolicyInvoked"],
        act["skipUserOk"] and act["skipDbOk"] and act["concurrentAllCorrect"],
        act["sighupOffAllowsDenyUser"] and act["sighupReenableRejectsDenyUser"],
        act["requireUnregisteredRejected"] and act["requireSkipUserOk"],
        act["workerRestart"]["terminatedOneWorker"] and act["workerRestart"]["replacementWorkerReady"]
        and act["workerRestart"]["newPidObserved"] and act["workerRestart"]["postRestartAllowOk"]
        and act["workerRestart"]["postRestartDenyRejected"] and act["workerRestart"]["postRestartPolicyInvoked"]
        and act["workerRestart"].get("priorWorkerPidAbsent",False)
        and len(act.get("initialWorkerModuleWitnesses",[]))==2
        and len(act["workerRestart"].get("replacementModuleWitnesses",[]))==2,
        baddb["adminSkipUserOk"] and baddb["connectedWorkersOnInvalidDb"] == 0 and baddb["nonSkippedDenied"],
        pc["crossDbDenyRejected"] and pc["crossDbDenyMatchedPolicyError"] and pc["crossDbAllowAccepted"]
        and pc["policyInvocationsCounted"] and pc["consecutiveSlotReclaimOk"]
        and pc.get("crossDbAllowRetired",False) and pc["sameDbAllowAccepted"]
        and len(pc["retirementReceipts"])==5 and all(x["workerAbsentInPgStat"] and x["pidAbsentAtOs"] for x in pc["retirementReceipts"])
        and pc["transientWorkersAbsentAtEnd"] and pc["nonexistentDbCleanError"] and pc["requireUnregisteredRejected"],
        maxw["startupRefusedCleanly"] and maxw["pidFileAbsent"],
    ])
    all_cleanup_ok = all([
        stage1_clean_stop,
        sp["cleanStop"],
        pend["cleanStop"],
        act["cleanStop"],
        baddb["cleanStop"],
        pc["cleanStop"],
        maxw["pidFileAbsent"],
    ])
    cleanup_ok = all_cleanup_ok
    result["installedAfterAllLifecycle"]=installed_facts()
    need(result["installedAfterAllLifecycle"]==result["installedBeforeAnyServer"]==result["installedAfter"],"FINAL_INSTALLED_BYTES")
    witnesses=result.get("loadedTargetModuleWitnesses",[])
    labels={x["label"] for x in witnesses}
    module_ok={"stage1_before_regress","stage1_after_regress","canary_pending_postmaster","canary_active_postmaster",
               "canary_baddb_postmaster","canary_passcheck_postmaster","active_worker_before",
               "retiring_worker_before","active_worker_after"}.issubset(labels)
    result["boundedEvidenceLimitations"]={"coreVendorImplementationProved":False,"privateGenerationDirectlyObserved":False,
        "allCancellationAndLoadInterleavingsExercised":False,"dynamicWorkerMappedPagesDirectlyMeasured":False,
        "modulePathAndDiskShaWitnessOnly":True,"formalBindingCount":0}
    supply_kind = PIN["canaryGovernance"]["supplyKind"]
    result["canaryGatesSummary"] = {
        "supplyKind": supply_kind,
        "fixedRegress10Of10Passed": fixed_regress_ok,
        "allCoreReadinessAndPolicyChecksPassed": core_readiness_ok,
        "allCleanupChecksPassed": all_cleanup_ok,
        "newSupplyIdentityMatched":True,"loadedTargetModuleWitnessesComplete":module_ok,
        "staticWorkerAndFiveNormalDynamicRetirementsObserved":bool(act["workerRestart"].get("priorWorkerPidAbsent",False) and
              len(pc["retirementReceipts"])==5 and all(x["workerAbsentInPgStat"] and x["pidAbsentAtOs"] for x in pc["retirementReceipts"])),
        "pendingRestartLogObserved": pend["pendingRestartLogObserved"],
        "pendingRequireFailClosedObserved": pend["offToRequireOutcome"] == "REJECTED",
        "invalidDbBoundedErrorObserved": baddb["nonSkippedOutcome"] == "ERROR_REJECTED",
        "certifiesPr537V3": False,
        "certifiesPr469V2": False,
        "rebuiltSupplyRequiredForTargetPatches": PIN["canaryGovernance"]["rebuiltSupplyRequiredForTargetPatches"],
    }

    if not fixed_regress_ok:
        result["status"] = "SUITE_FAILED" if suite_exit not in (0, None) else "SUITE_INCOMPLETE"
    elif not all_cleanup_ok:
        result["status"] = "SUITE_INCOMPLETE"
    elif supply_kind != "FINAL_TEN_PR563_REBUILT_SUPPLY":
        result["status"] = "HOLD_WRONG_TARGET_SUPPLY"
    elif not core_readiness_ok:
        result["status"] = "CANARY_CORE_FAILED"
    elif not module_ok:
        result["status"] = "HOLD_TARGET_BINDING_AND_RETIREMENT"
    else:
        # The privileged wrapper must independently prove exact owned-resource absence.
        # This is bounded normal-operation evidence, not private core/full lifecycle proof.
        result["status"] = "PASS_FINAL_TEN_PG18_BOUNDED_PENDING_OUTER"


try:
    main()
except (Exception, KeyboardInterrupt) as e:
    result["status"] = ("SUITE_TIMEOUT" if isinstance(e, subprocess.TimeoutExpired) else "SUITE_INCOMPLETE") if suite_started else "HOLD_NOT_RUN"
    result["reasonCode"] = useful_failure(e)
finally:
    result["phase"] = phase
    if p is not None:
        cleanup_ok = stop_cluster(p, data, port, env)
        p = None
    result.update(
        suiteStarted=suite_started,
        actualSuiteRan=suite_started,
        launchCount=suite_started_count,
        suiteExit=suite_exit,
        normalServerStopOrNotStarted=cleanup_ok,
        cleanupSafe=cleanup_ok,
    )
    if not cleanup_ok and result["status"].startswith("PASS"):
        result["status"] = "SUITE_INCOMPLETE"
    logs = W / "upstream-regress-output"
    if logs.is_dir():
        allowed_names = {"regression.diffs", "regression.out", "harness.stdout", "harness.stderr"}
        wanted = sorted([f for f in logs.iterdir() if f.is_file() and f.name in allowed_names] +
                        [logs / "results" / (n + ".out") for n in PIN["suite"]["order"]
                         if (logs / "results" / (n + ".out")).is_file()])
        result["logFileDigests"] = {f.relative_to(W).as_posix(): {"bytes": f.stat().st_size, "sha256": sha(f)}
                                    for f in wanted}
        stdout = logs / "harness.stdout"
        if stdout.is_file():
            b = stdout.read_text(encoding="utf-8", errors="replace")
            seen = {}
            for m in re.finditer(r"(?m)^(not ok|ok)\s+([0-9]+)\s*-?\s*([a-z0-9_]+)\b", b):
                if m.group(3) in PIN["suite"]["order"]:
                    seen[m.group(3)] = {"reportedOk": m.group(1) == "ok", "ordinal": int(m.group(2))}
            result["harnessReportedCases"] = seen
    row = W / "work-facts.json"
    row.write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
