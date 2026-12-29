"""Bounded Redis RESP2 subset fixture, not an actual Redis/Valkey service."""
import argparse
import fnmatch
import json
from pathlib import Path
import socketserver
from threading import Lock

MAX_ARGS = 8
MAX_ARG = 2048
WRITE_KEY = b"fixture:write"


def bulk(value):
    return b"$-1\r\n" if value is None else b"$%d\r\n" % len(value) + value + b"\r\n"


def array(*parts):
    return b"*%d\r\n" % len(parts) + b"".join(parts)


class Fixture(socketserver.ThreadingTCPServer):
    daemon_threads = False
    block_on_close = True
    allow_reuse_address = False

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.timeout = .25
        self.lock = Lock()
        self.data = {b"single": b"hello", b"fixture:alpha": b"A",
                     b"fixture:beta": b"B", b"binary:one": b"\x00\xffA\x00"}
        self.counts = dict(select=0, dbsize=0, scan=0, get=0, set=0, delete=0, rejected=0)

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(8)
        return sock, addr

    def observation(self):
        with self.lock:
            return dict(self.counts, writePresent=WRITE_KEY in self.data)


class Handler(socketserver.StreamRequestHandler):
    def read_args(self):
        line = self.rfile.readline(64)
        if not line:
            return None
        if not line.startswith(b"*") or not line.endswith(b"\r\n"):
            raise ValueError("array required")
        count = int(line[1:-2])
        if not 1 <= count <= MAX_ARGS:
            raise ValueError("argument count")
        args = []
        for _ in range(count):
            line = self.rfile.readline(64)
            if not line.startswith(b"$") or not line.endswith(b"\r\n"):
                raise ValueError("bulk required")
            length = int(line[1:-2])
            if not 0 <= length <= MAX_ARG:
                raise ValueError("argument length")
            value = self.rfile.read(length)
            if len(value) != length or self.rfile.read(2) != b"\r\n":
                raise ValueError("truncated argument")
            args.append(value)
        return args

    def execute(self, args):
        command = args[0].upper()
        s = self.server
        with s.lock:
            if command == b"SELECT" and args[1:] == [b"0"]:
                s.counts["select"] += 1
                return b"+OK\r\n"
            if command == b"DBSIZE" and len(args) == 1:
                s.counts["dbsize"] += 1
                return b":%d\r\n" % len(s.data)
            if command == b"SCAN" and len(args) == 6 and args[1] == b"0" and args[2].upper() == b"MATCH" and args[3] in (b"fixture:*", b"binary:*") and args[4].upper() == b"COUNT" and args[5] == b"20000":
                s.counts["scan"] += 1
                keys = sorted(k for k in s.data if fnmatch.fnmatchcase(k, args[3]))
                return array(bulk(b"0"), array(*(bulk(k) for k in keys)))
            if command == b"GET" and len(args) == 2 and (args[1] == b"single" or args[1].startswith((b"fixture:", b"binary:"))):
                s.counts["get"] += 1
                return bulk(s.data.get(args[1]))
            if command == b"SET" and len(args) == 4 and args[1] == WRITE_KEY and args[2] in (b"inserted", b"not-written") and args[3].upper() == b"NX":
                s.counts["set"] += 1
                if WRITE_KEY in s.data:
                    return bulk(None)
                s.data[WRITE_KEY] = args[2]
                return b"+OK\r\n"
            if command == b"DEL" and args[1:] == [WRITE_KEY]:
                s.counts["delete"] += 1
                return b":%d\r\n" % int(s.data.pop(WRITE_KEY, None) is not None)
            s.counts["rejected"] += 1
            return b"-ERR unsupported bounded fixture command\r\n"

    def handle(self):
        try:
            while True:
                args = self.read_args()
                if args is None:
                    break
                response = self.execute(args)
                self.wfile.write(response)
                self.wfile.flush()
        except (TimeoutError, ConnectionError):
            pass
        except (ValueError, OverflowError):
            with self.server.lock:
                self.server.counts["rejected"] += 1
            self.wfile.write(b"-ERR malformed bounded fixture request\r\n")


def main():
    p = argparse.ArgumentParser()
    for key in ("ready", "stop", "metrics"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    with Fixture() as server:
        ready = a.ready.with_suffix(".tmp")
        ready.write_text(json.dumps({"port": server.server_address[1]}), encoding="utf-8")
        ready.replace(a.ready)
        while not a.stop.exists():
            server.handle_request()
    a.metrics.write_text(json.dumps(server.observation()), encoding="utf-8")


if __name__ == "__main__":
    main()
