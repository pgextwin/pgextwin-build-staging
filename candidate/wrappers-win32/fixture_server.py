"""Use the byte-pinned upstream fixture handler without exposing a listening service outside runner loopback."""
import runpy
import socketserver
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 2:
        raise SystemExit("expected one pinned upstream fixture path")
    fixture = Path(sys.argv[1]).resolve(strict=True)
    ns = runpy.run_path(str(fixture), run_name="wrappers_upstream_fixture")
    with socketserver.TCPServer(("127.0.0.1", 3796), ns["MockServerHandler"]) as server:
        server.serve_forever()

if __name__ == "__main__":
    main()
