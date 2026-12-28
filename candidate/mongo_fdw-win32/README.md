# mongo_fdw Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.
Input: staging PR #1760 component B2 direct input (mongo_fdw section).

- Upstream: EnterpriseDB/mongo_fdw REL-5_6_0
  (commit 9f7a925acb72f7b2f4128316eb82006671b8b31a), LGPL-3.0.
- Client libraries (versions pinned by upstream `INSTALL.md` /
  `autogen.sh`): Mongo C Driver 1.30.2 (commit
  d3180598cb2a1078a077fde4d15383c44f710256), Apache-2.0, and
  json-c 0.18-20240915 (commit
  41a55cfcedb54d9c1874f2f0eb07b504091d7e37), MIT.  Both are built
  from source and shipped as separate dynamic DLLs
  (`mongoc-1.0.dll`, `bson-1.0.dll`, `json-c.dll`, installed into
  `bin/` because PostgreSQL's library directory is not in the
  Windows DLL search path).
- TLS: Windows Schannel (`ENABLE_SSL=WINDOWS`); no OpenSSL
  dependency and no OpenSSL DLL redistributed.  SASL, Snappy,
  zlib and zstd compression are disabled in this probe.
- PostgreSQL: EDB 17.12-1 Windows x64 binaries ZIP, SHA-256 pinned
  in the workflow.
- Probe: build `mongo_fdw.dll` + dependency DLLs,
  `dumpbin /dependents`, `LOAD 'mongo_fdw'`,
  `CREATE EXTENSION mongo_fdw` smoke test.
- Notices: the workflow assembles `THIRD-PARTY-NOTICES.txt` with
  the full mongo_fdw LGPL-3.0 text, the Mongo C Driver
  Apache-2.0 license/NOTICE, the json-c MIT license, pinned
  versions, and source locations.
- Remaining conditions: real MongoDB connection test, SASL /
  compression feature decisions, PG15/16/18/19 frames.
