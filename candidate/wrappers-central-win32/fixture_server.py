"""Pinned upstream Auth0 fixture, plus local-only candidate functional responses."""
import json
import runpy
import socketserver
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def functional_handler(base_handler):
    class Handler(base_handler):
        def send_json(self, status, value):
            body=json.dumps(value).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url=urlsplit(self.path)
            if url.path not in ("/candidate/paged", "/candidate/denied", "/candidate/malformed"):
                # Preserve the original byte-pinned upstream root behavior.
                return super().do_GET()
            # Use only the fixed public synthetic token; never log request headers.
            if self.headers.get("Authorization") != "Bearer fixture-only":
                return self.send_json(401, {"error":"fixture authorization mismatch"})
            query=parse_qs(url.query)
            if query.get("per_page") != ["50"] or query.get("include_totals") != ["true"]:
                return self.send_json(400, {"error":"fixture pagination parameters differ"})
            if url.path == "/candidate/denied":
                return self.send_json(401, {"error":"fixture denied"})
            if url.path == "/candidate/malformed":
                body=b"{malformed"
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            page=query.get("page")
            if page not in (["0"],["1"]):
                return self.send_json(400, {"error":"unexpected fixture page"})
            start=int(page[0])*50
            users=[
                {"user_id":f"candidate|{i:03d}",
                 "created_at":"2026-01-01T00:00:00.000Z",
                 "updated_at":"2026-01-01T00:00:00.000Z",
                 "logins_count":i, "blocked":False, "identities":[]}
                for i in range(start+1,min(start+51,52))
            ]
            return self.send_json(200, {"start":start,"limit":50,"length":len(users),"total":51,"users":users})
    return Handler


def main():
    if len(sys.argv) != 2:
        raise SystemExit("expected one pinned upstream fixture path")
    fixture=Path(sys.argv[1]).resolve(strict=True)
    ns=runpy.run_path(str(fixture), run_name="wrappers_upstream_fixture")
    with socketserver.TCPServer(("127.0.0.1",3796),functional_handler(ns["MockServerHandler"])) as server:
        server.serve_forever()


if __name__=="__main__":
    main()
