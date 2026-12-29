Third-party notices for the pgauditlogtofile 1.8.7 Windows x64 candidate

1. pgauditlogtofile (fmbiete/pgauditlogtofile v1.8.7,
   commit 1bdbf5a3f3c12f257a907670f52690e4fe6f8c91)
   PostgreSQL License. Verbatim texts: LICENSE and COPYING at the
   ZIP root (copyright Francisco Miguel Biete Banon, the PostgreSQL
   Global Development Group, the Regents of the University of
   California, and 2ndQuadrant Ltd. for the pglog-derived parts).

2. zlib (PostgreSQL-bundled header/import library used at build
   time; runtime library is the PostgreSQL-bundled zlib1.dll,
   not redistributed here)
   Copyright (c) 1995-2022 Jean-loup Gailly and Mark Adler.
   License text: licenses/ZLIB-LICENSE.txt.

3. LZ4 (PostgreSQL-bundled lz4frame.h/import library used at
   build time; runtime library is the PostgreSQL-bundled
   liblz4.dll, not redistributed here)
   Copyright (c) 2011-2020 Yann Collet. BSD 2-Clause license for
   the library. License texts: licenses/LZ4-LICENSE.txt and
   licenses/LZ4-LIB-LICENSE.txt.

4. Zstandard (PostgreSQL-bundled zstd.h/import library used at
   build time; runtime library is the PostgreSQL-bundled
   libzstd.dll, not redistributed here)
   Copyright (c) Meta Platforms, Inc. and affiliates. BSD license.
   License text: licenses/ZSTD-LICENSE.txt.

5. pgAudit (runtime dependency, loaded before pgauditlogtofile in
   shared_preload_libraries) is not bundled in this ZIP.