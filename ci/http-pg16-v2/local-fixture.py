import http.server
import json
import urllib.parse

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, code, payload, extra_headers=None):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _handle(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8", errors="replace") if length > 0 else ""

        if parsed.path.startswith("/status/"):
            code = int(parsed.path.split("/")[2])
            self._send_json(code, {"status": code})
            return

        if parsed.path == "/headers":
            self._send_json(
                200,
                {"ok": True},
                extra_headers={"X-Custom-Header": "pgextwin-ok", "Abcde": "abcde"},
            )
            return

        if parsed.path == "/echo":
            self._send_json(
                200,
                {
                    "method": self.command,
                    "path": parsed.path,
                    "args": {k: v[0] for k, v in qs.items()},
                    "data": body,
                    "content_type": self.headers.get("Content-Type", ""),
                    "x_req": self.headers.get("X-Req-Header", ""),
                },
            )
            return

        self._send_json(404, {"error": "not found"})

    do_GET = _handle
    do_POST = _handle
    do_PUT = _handle
    do_PATCH = _handle
    do_DELETE = _handle
    do_HEAD = _handle

