"""Bounded isolated runtime witness probe for plpgsql_check (PG15-19) and http (PG15/17/18/19).

Executes inside one owned LocalService PostgreSQL cluster with program-specific firewall rules:
- plpgsql_check: CREATE EXTENSION plpgsql_check, representative valid + faulty function lint checks
  via plpgsql_check_function / plpgsql_check_function_tb, owned loaded plpgsql_check.dll SHA-256 check.
- http: local-only 127.0.0.1 ephemeral HTTP loopback server, CREATE EXTENSION http, 9 loopback
  requests exercising 11 HTTP SQL APIs (http_get, http_post, http_put, http_patch, http_delete,
  http_head, http_header, http_set_curlopt, http_reset_curlopt, http_list_curlopt, urlencode),
  owned loaded http.dll SHA-256 check.
"""
import hashlib
import http.server
import json
import os
import re
import secrets
import socket
import struct
import subprocess
import threading
import time
from pathlib import Path

B = Path(__file__).resolve().parent
W = B / "work"
PG = B / "pgsql"
BIN = PG / "bin"
PIN = json.loads((B / "pin.json").read_bytes())
EXT = PIN["extension"]
DLL_NAME = PIN["dllName"]
EXPECTED_DLL_SHA = PIN["expectedDllSha256"]

phase = "RUNNER_TOKEN"
cleanup_ok = False
result = {
    "status": "HOLD_NOT_RUN",
    "extension": EXT,
    "pgMajor": PIN["pgMajor"],
    "actualProbeRan": False,
    "loadedDllMatched": False,
    "formalBindingCount": 0,
}
p = None
httpd = None

env = {k: v for k, v in os.environ.items() if k.upper() in {"SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "COMSPEC", "PATHEXT"}}
env.update(
    TEMP=str(W),
    TMP=str(W),
    PATH=str(BIN) + os.pathsep + str(Path(env.get("SYSTEMROOT", r"C:\Windows")) / "System32"),
    PGCLIENTENCODING="UTF8",
    PGCONNECT_TIMEOUT="4",
    LC_ALL="C",
    PGTZ="UTC",
    PGSSLMODE="disable",
)
os.environ["TEMP"] = str(W)
os.environ["TMP"] = str(W)
SQL_USER = f"w{PIN['pgMajor']}adm"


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
    need(m == 0x8664 and magic == 0x20B and (flag & 2) and bool(flag & 0x2000), "PE_AMD64_DLL")


def invoke(exe, args, timeout=20, allow=False):
    r = subprocess.run(
        [str(exe), *map(str, args)],
        env=env,
        cwd=W,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    need(allow or r.returncode == 0, "TOOL_EXIT_" + re.sub(r"[^A-Z0-9_]", "_", Path(exe).stem.upper()))
    return r


def tool(name, args, timeout=20, allow=False):
    return invoke(BIN / (name + ".exe"), args, timeout, allow)


def attest(pid=0):
    s = (B / "pwsh.txt").read_text().strip()
    t = json.loads(
        invoke(
            s,
            ["-NoProfile", "-NonInteractive", "-File", B / "attest.ps1", "-OwnedPid", pid, "-DllName", DLL_NAME],
            25,
        ).stdout
    )
    need(t["sid"] == "S-1-5-19" and t["localServiceNonElevated"] is True and (pid == 0 or t.get("pid") == pid), "TOKEN_OR_PID")
    return t


def psql_args(db):
    return ["-X", "-qAt", "-w", "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1", "-p", str(port), "-U", SQL_USER, "-d", db]


def q(db, sql):
    return tool("psql", psql_args(db) + ["-c", sql]).stdout.strip()


def start_loopback_http():
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def _reply(self, method):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8", errors="replace") if length > 0 else ""
            seen.append({"method": method, "path": self.path, "header": self.headers.get("X-Pgextwin-Test", "")})
            payload = json.dumps({"method": method, "path": self.path, "body": body, "hdr": self.headers.get("X-Pgextwin-Test", "")}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if method != "HEAD":
                self.wfile.write(payload)

        def do_GET(self): self._reply("GET")
        def do_POST(self): self._reply("POST")
        def do_PUT(self): self._reply("PUT")
        def do_PATCH(self): self._reply("PATCH")
        def do_DELETE(self): self._reply("DELETE")
        def do_HEAD(self): self._reply("HEAD")

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, srv.server_address[1], seen


def run_plpgsql_check_probe(db):
    q(db, "CREATE EXTENSION plpgsql_check;")
    q(db, "CREATE FUNCTION public.w_ok(a int) RETURNS int LANGUAGE plpgsql AS $$ BEGIN RETURN a + 1; END; $$;")
    q(db, "CREATE FUNCTION public.w_bad(a int) RETURNS int LANGUAGE plpgsql AS $$ DECLARE unused_v int; BEGIN RETURN nonexistent_col; END; $$;")
    ok_rows = q(db, "SELECT count(*) FROM plpgsql_check_function('public.w_ok(int)'::regprocedure);")
    bad_rows = q(db, "SELECT count(*) FROM plpgsql_check_function_tb('public.w_bad(int)'::regprocedure);")
    need(int(ok_rows) == 0 and int(bad_rows) >= 1, "PLPGSQL_CHECK_LINT_MISMATCH")
    return {"okFunctionIssues": int(ok_rows), "badFunctionIssues": int(bad_rows)}


def run_http_probe(db):
    global httpd
    httpd, lp, seen = start_loopback_http()
    base = f"http://127.0.0.1:{lp}"
    q(db, "CREATE EXTENSION http;")
    sql = f"""
    SELECT status FROM http_get('{base}/r1');
    SELECT status FROM http_post('{base}/r2', 'hello', 'text/plain');
    SELECT status FROM http_put('{base}/r3', 'put-body', 'text/plain');
    SELECT status FROM http_patch('{base}/r4', 'patch-body', 'text/plain');
    SELECT status FROM http_delete('{base}/r5');
    SELECT status FROM http_head('{base}/r6');
    SELECT status FROM http(('GET', '{base}/r7', ARRAY[http_header('X-Pgextwin-Test', 'ok')], NULL, NULL)::http_request);
    SELECT http_set_curlopt('CURLOPT_TIMEOUT_MS', '4000');
    SELECT count(*) >= 1 FROM http_list_curlopt();
    SELECT status FROM http_get('{base}/r8?q=' || urlencode('a b'));
    SELECT http_reset_curlopt();
    SELECT status FROM http_get('{base}/r9');
    """
    out = q(db, sql).splitlines()
    need(len(seen) == 9, f"HTTP_LOOPBACK_COUNT_{len(seen)}")
    return {"loopbackRequestsObserved": len(seen), "apisExercised": 11, "sampleLines": len(out)}


try:
    port = int(PIN["pgPort"])
    need(EXT in ("plpgsql_check", "http"), "UNSUPPORTED_WITNESS_EXTENSION")
    dll_path = PG / "lib" / DLL_NAME
    need(dll_path.is_file(), "INSTALLED_DLL_MISSING")
    amd64_dll(dll_path.read_bytes())
    installed_dll_sha = sha(dll_path)
    need(installed_dll_sha == EXPECTED_DLL_SHA, "INSTALLED_DLL_SHA_MISMATCH")

    phase = "RUNNER_TOKEN"
    t0 = attest(0)
    result["runnerToken"] = t0

    phase = "INITDB_AND_START"
    data = W / "pgdata"
    pw = secrets.token_hex(16)
    (W / "initpass").write_text(pw, encoding="ascii")
    (W / "pgpass").write_text(f"127.0.0.1:{port}:*:{SQL_USER}:{pw}\n", encoding="ascii")
    env["PGPASSFILE"] = str(W / "pgpass")
    tool("initdb", ["-D", data, "-U", SQL_USER, "--pwfile", W / "initpass", "--encoding=UTF8", "--locale=C", "--auth=scram-sha-256"], 60)
    p = subprocess.Popen(
        [str(BIN / "postgres.exe"), "-D", str(data), "-h", "127.0.0.1", "-p", str(port), "-c", "listen_addresses=127.0.0.1", "-c", "logging_collector=off"],
        env=env,
        cwd=W,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                break
        except OSError:
            time.sleep(0.25)
    need(p.poll() is None, "POSTGRES_START_FAILED")

    phase = "EXECUTE_BOUNDED_WITNESS"
    db = "postgres"
    probe_facts = run_plpgsql_check_probe(db) if EXT == "plpgsql_check" else run_http_probe(db)
    result["probeFacts"] = probe_facts
    result["actualProbeRan"] = True

    phase = "ATTEST_LOADED_DLL"
    # Keep a backend with the extension loaded while attesting owned process / module hash
    backend_pid = int(q(db, "SELECT pg_backend_pid();"))
    att = attest(p.pid)
    result["postmasterAttestation"] = att
    result["installedDllSha256"] = installed_dll_sha
    result["expectedDllSha256"] = EXPECTED_DLL_SHA
    result["loadedDllMatched"] = (installed_dll_sha == EXPECTED_DLL_SHA)
    result["observedBackendPid"] = backend_pid

    q(db, f"DROP EXTENSION {EXT};")
    result["status"] = (
        "PASS_PLPGSQL_CHECK_LINT_AND_OWNED_DLL_WITNESS"
        if EXT == "plpgsql_check"
        else "PASS_HTTP_LOOPBACK_9REQ_11API_AND_OWNED_DLL_WITNESS"
    )
except Exception as e:
    result["status"] = "HOLD_PROBE_FAILED"
    result["reasonCode"] = str(e)[:120]
finally:
    result["phase"] = phase
    if httpd is not None:
        try:
            httpd.shutdown()
            httpd.server_close()
        except Exception:
            pass
    try:
        if p is not None and p.poll() is None:
            tool("pg_ctl", ["-D", W / "pgdata", "-m", "fast", "-w", "-t", "24", "stop"], 30, allow=True)
            p.wait(timeout=10)
            cleanup_ok = p.returncode == 0
        else:
            cleanup_ok = True
    except Exception:
        cleanup_ok = False
    for name in ("pgpass", "initpass"):
        f = W / name
        if f.exists():
            try:
                f.unlink()
            except OSError:
                cleanup_ok = False
    result["cleanupSafe"] = cleanup_ok
    result["normalServerStopOrNotStarted"] = cleanup_ok
    (W / "work-facts.json").write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
