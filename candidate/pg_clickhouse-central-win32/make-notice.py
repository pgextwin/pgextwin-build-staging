import argparse, hashlib, json
from pathlib import Path

def checked(path, pin):
    data = Path(path).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha"] or blob != pin["blob"]:
        raise ValueError("Pinned source license bytes differ: " + pin["name"])
    return data

def build_notice(upstream, curl, lz4, zstd, pins):
    header = "pg_clickhouse 0.11.1 (ClickHouse/pg_clickhouse, commit 36c797a8a07af7656dbaef2c57677072f63ed23c) - Apache-2.0\npg-clickhouse-c (vendored, commit 153d3e6abf483816f1d8ecd2dabff265aed37a2e) - Apache-2.0, header-only\nclickhouse-c (vendored, commit 084498e63a8e814d8f8ab9a32b923d7d6c3c7d9f) - Apache-2.0, header-only\ncurl 8.24.0 (curl/curl, tag curl-8_24_0) - curl license, statically linked libcurl with Windows Schannel TLS (no OpenSSL); source: https://github.com/curl/curl/releases/tag/curl-8_24_0\nLZ4 1.12.0 (lz4/lz4, commit 36f36d0f3e59668936da3d2b3a48e85cd1613062) - BSD-2-Clause (lib/), statically linked; source: https://github.com/lz4/lz4/releases/tag/v1.12.0\nZstandard 1.6.0 (facebook/zstd, commit 916e8e70b33317d469a41ee837e47317807815c8) - BSD-3-Clause, statically linked; source: https://github.com/facebook/zstd/releases/tag/v1.6.0\nOpenSSL: not linked and not redistributed. Native (binary) driver TLS is unsupported in this Windows build; HTTP driver TLS uses Windows Schannel via libcurl.\n\n".encode("ascii")
    sources = {"upstream": Path(upstream), "curl": Path(curl), "lz4": Path(lz4), "zstd": Path(zstd)}
    members = []
    for pin in pins["licenses"]:
        data = checked(sources[pin["source"]] / pin["path"], pin)
        members.append(("===== " + pin["label"] + " =====\n").encode("ascii") + data + (b"" if data.endswith(b"\n") else b"\n"))
    result = header + b"\n".join(members)
    if len(result) != pins["notice"]["bytes"] or hashlib.sha256(result).hexdigest() != pins["notice"]["sha"]:
        raise ValueError("Candidate aggregate bytes differ")
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--upstream", required=True)
    p.add_argument("--curl", required=True)
    p.add_argument("--lz4", required=True)
    p.add_argument("--zstd", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    pins = json.loads((Path(__file__).parent / "input.json").read_text(encoding="utf-8"))
    Path(a.output).write_bytes(build_notice(a.upstream, a.curl, a.lz4, a.zstd, pins))
