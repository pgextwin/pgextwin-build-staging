"""Byte-exact, candidate-only composition of the existing #1808 notice."""
import argparse
import hashlib
from pathlib import Path

HEADER = (
    b"redis_fdw 3.0.0 (pg-redis-fdw/redis_fdw, commit 44cb2f1491ca31ad7d331f15516fdde16f5dac04) - PostgreSQL License\n"
    b"hiredis 1.5.1 (redis/hiredis, commit 644e39907c7722a992a51e54f892f4d416a910bd) - BSD-3-Clause, statically linked, non-TLS build (no hiredis_ssl, no OpenSSL); source: https://github.com/redis/hiredis/releases/tag/v1.5.1\n\n"
)
ROOT_SHA = "301132a40d47d01b726c82710adf2f1301edcdc6bae027d50363a36e2a3d461a"
HIREDIS_SHA = "dca05ce8fc87a8261783b4aed0deef8becc9350b6aa770bc714d0c1833b896eb"
NOTICE_SHA = "eff4f619c64cb34ca0c104040d1fe4fbc4cec5eca58e960776900d5f2c65f0ff"


def materialize(root: bytes, hiredis: bytes) -> bytes:
    def sha(raw):
        return hashlib.sha256(raw).hexdigest()
    if sha(root) != ROOT_SHA or sha(hiredis) != HIREDIS_SHA:
        raise ValueError("Pinned original license bytes differ")
    def terminated(raw):
        return raw if raw.endswith(b"\n") else raw + b"\n"
    result = (HEADER + b"===== redis_fdw License (PostgreSQL License) =====\n"
              + terminated(root) + b"===== hiredis COPYING (BSD-3-Clause) =====\n"
              + terminated(hiredis))
    if sha(result) != NOTICE_SHA:
        raise ValueError("Candidate aggregate bytes differ")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--hiredis", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.output.write_bytes(materialize(a.root.read_bytes(), a.hiredis.read_bytes()))
