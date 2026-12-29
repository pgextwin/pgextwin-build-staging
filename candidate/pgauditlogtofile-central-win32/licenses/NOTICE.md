pgauditlogtofile 1.8.7 - unofficial Windows x64 candidate build by pgextwin
(not an official upstream release; not yet a formal pgextwin inclusion)

Upstream: fmbiete/pgauditlogtofile
Upstream tag: v1.8.7 (extension/control version 1.8)
Upstream commit: 1bdbf5a3f3c12f257a907670f52690e4fe6f8c91
Upstream tree: 667054d1fb42fd969f13453bf798000e5e16fa2d
PostgreSQL: PostgreSQL 18.7 (major 18)
Architecture: Windows x64
License: PostgreSQL License; see LICENSE and COPYING for the full
texts and copyright notices, which must appear in all copies.

Upstream source files are unmodified. pgextwin additions are the
compat/ Windows shims (pthread surface, strsep, GNU attribute
drop, sleep/umask mapping) and this packaging; see THIRD-PARTY-NOTICES.md.

Runtime requirements: load via shared_preload_libraries after
pgaudit (pgAudit is not bundled here). Optional audit-log
compression uses the PostgreSQL-bundled zlib1.dll / liblz4.dll /
libzstd.dll from the PostgreSQL bin directory; they are not bundled.