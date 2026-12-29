import argparse, hashlib, json
from pathlib import Path

def checked(path, pin):
    data = Path(path).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha"] or blob != pin["blob"]:
        raise ValueError("Pinned source license bytes differ: " + pin["name"])
    return data

def build_notice(upstream, mariadb, pins):
    header = "mysql_fdw REL-2_10_0 (EnterpriseDB/mysql_fdw, commit de822edd6c1229677d9a9174d2d3b10082d59d24) - PostgreSQL License\nMariaDB Connector/C 3.4.12 (mariadb-corporation/mariadb-connector-c, commit 660ebb9518d6aad20d2aa09386909880a3d6ae06) - LGPL-2.1, dynamic DLL (libmariadb.dll) shipped separately and loaded at runtime; source: https://github.com/mariadb-corporation/mariadb-connector-c/releases/tag/v3.4.12\nMySQL Connector/C (GPL-2.0) is not used, not linked, and not redistributed.\nTLS: Windows Schannel via WITH_SSL=SCHANNEL; no OpenSSL DLL redistributed.\n\n".encode("ascii")
    sources = {"upstream": Path(upstream), "mariadb": Path(mariadb)}
    members = []
    for pin in pins["licenses"]:
        data = checked(sources[pin["source"]] / pin["path"], pin)
        members.append(("===== " + pin["name"] + " =====\n").encode("ascii") + data + (b"" if data.endswith(b"\n") else b"\n"))
    result = header + b"\n".join(members)
    if len(result) != pins["notice"]["bytes"] or hashlib.sha256(result).hexdigest() != pins["notice"]["sha"]:
        raise ValueError("Candidate aggregate bytes differ")
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--upstream", required=True)
    p.add_argument("--mariadb", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    pins = json.loads((Path(__file__).parent / "input.json").read_text(encoding="utf-8"))
    Path(a.output).write_bytes(build_notice(a.upstream, a.mariadb, pins))
