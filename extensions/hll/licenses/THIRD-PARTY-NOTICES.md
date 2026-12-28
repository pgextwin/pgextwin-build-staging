# Third-party notices: hll candidate

This candidate ZIP is an unofficial pgextwin Windows x64 build. It is not an
official upstream release and not yet a formal pgextwin inclusion.

## hll (postgresql-hll) 2.21

- Upstream: citusdata/postgresql-hll, tag v2.21,
  commit 2ea763a879b129101eccd7a48639f8da7fbe2354
- Copyright 2013 Aggregate Knowledge, Inc. (per-file notices in the
  upstream source)
- License: Apache License, Version 2.0 (Apache-2.0). The full license text
  is in `LICENSE` at the root of this ZIP and in
  `extensions/hll/licenses/LICENSE` in the staging repository, byte-identical
  to the upstream `LICENSE` file.
- The upstream distribution contains no `NOTICE` file, so Apache-2.0
  section 4(d) attribution reproduction does not apply.
- No upstream source file was modified. Windows build additions by
  pgextwin (not part of upstream): `windows-shim/byteswap.h`,
  `windows-shim/MurmurHash3.h` (declaration restatement for MSVC/stdint),
  `windows-shim/windows-compat.h` (__builtin_ctzll/__builtin_offsetof
  mappings), a generated linker .def export list, and the mechanical
  IFPARALLEL expansion of `hll--2.14--2.15.sql` for PostgreSQL >= 10
  (the same expansion the upstream Makefile's cpp step performs).

## MurmurHash3 (bundled in upstream)

- Files: `src/MurmurHash3.cpp`, `include/MurmurHash3.h` in the upstream tree
- MurmurHash3 was written by Austin Appleby and is placed in the public
  domain; the author disclaims copyright to that source code (notice in the
  upstream files themselves).
