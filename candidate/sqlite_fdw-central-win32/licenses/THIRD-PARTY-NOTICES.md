sqlite_fdw 2.5.0 - unofficial Windows x64 candidate build by pgextwin
(not an official upstream release; not yet a formal pgextwin inclusion)

Upstream: pgspider/sqlite_fdw, tag v2.5.0
Upstream commit: 8c98f1e556cadb43eac994de5db23ce8f14eba80
Upstream tree: 5ab764539ea71cf154040e892a8f6e2d1b22b1ad
PostgreSQL: PostgreSQL 18.7 (major 18), Windows x64
License: PostgreSQL-style licence; see License (Copyright (c) 2018
TOSHIBA CORPORATION; Copyright (c) 2011-2016 EnterpriseDB Corporation).
Upstream v2.5.0 lists PG13-17 in its Makefile PGXS gate. The only
source modification is patches/pg18-api.patch (PostgreSQL 18 API
adaptation: PathKey pk_cmptype/CompareType, width argument of
create_foreignscan/join/upper_path, MSVC list_make4 hoist), applied
at build time to a copy and included in the embedded source ZIP
under pgextwin/patches/.

Bundled component: SQLite 3.46.0 amalgamation, statically
linked into sqlite_fdw.dll (no runtime sqlite3.dll dependency).
SQLite is in the public domain; see licenses/SQLite-PUBLIC-DOMAIN.txt.
Amalgamation source: https://www.sqlite.org/2024/sqlite-amalgamation-3460000.zip
Amalgamation zip SHA-256: 712a7d09d2a22652fb06a49af516e051979a3984adb067da86760e60ed51a7f5
The pinned amalgamation zip is embedded under source/ in this ZIP.
Corresponding sqlite_fdw source: source/sqlite_fdw-2.5.0-source.zip.
Install: copy lib/sqlite_fdw.dll to the PostgreSQL lib directory and
share/extension files to share/extension, then CREATE EXTENSION sqlite_fdw.