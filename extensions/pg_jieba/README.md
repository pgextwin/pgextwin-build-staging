# pg_jieba candidate (PG18, Windows x64)

Candidate-only staging build of pg_jieba v2.0.1 (`jaiminpan/pg_jieba`,
tag `v2.0.1`, commit `8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b`, control
`default_version = '1.1.0'`) with pinned `libjieba` submodule
(`yanyiwu/cppjieba`, commit `45809955f5a345886ec3d49cbed3ec68ced70b1c`,
v5.0.0) for PostgreSQL 18 on Windows x64. This is not a formal pgextwin
inclusion, not an official upstream release, and not published anywhere;
the CI artifact is the only output.

- License: BSD-3-Clause (`licenses/LICENSE`, byte-identical to upstream;
  Copyright (c) 2015, Jaimin Pan). Bundled/compiled components from the
  pinned `libjieba` submodule (`cppjieba` v5.0.0, `limonp` headers, and
  dictionary/model data originating from `fxsjy/jieba`) are MIT-licensed;
  their MIT texts are reproduced in `licenses/cppjieba-LICENSE`,
  `licenses/limonp-LICENSE`, and `licenses/jieba-LICENSE`. See
  `licenses/THIRD-PARTY-NOTICES.md` (including excluded test/unused files
  `deps/gtest`, `deps/limonp/Md5.hpp`, `dict/pos_dict`, and the dictionary
  training-corpus provenance note).
- Upstream source is verified byte-exact in CI before applying one minimal
  separate patch (`patches/0001-fix-jieba_lextype-palloc-size.patch`) to fix
  a proven `0xC0000374` (`STATUS_HEAP_CORRUPTION`) crash in upstream `v2.0.1`
  `jieba_lextype()` (writing `descr[size].lexid = 0` past
  `palloc(sizeof(LexDescr) * size)` when called via `ts_token_type('jieba')`
  in `ALLOCSET_SMALL_SIZES`). Build additions: `windows-compat.h`
  (force-included header defining `NOMINMAX`, guarding `<sys/stat.h>` for
  PostgreSQL `win32_port.h`, and pre-including `cppjieba/Jieba.hpp` ahead
  of `postgres.h`), MSVC `/std:c++20 /D_HAS_AUTO_PTR_ETC=1 /D_HAS_FEATURES_REMOVED_IN_CXX20=1` (for PG18
  `PG_MODULE_MAGIC` designated initializers plus `limonp` C++11 adaptors),
  and a generated `.def` export list.
- Dictionaries: installed into `share/tsearch_data/` matching upstream
  `CMakeLists.txt` and `pg_jieba.cpp` / `pg_jieba.sql` paths
  (`jieba.dict.utf8`, `jieba.hmm_model.utf8`, `jieba.user.dict.utf8`,
  `jieba.stop`, `jieba.idf.utf8`). Note that `v2.0.1` uses hardcoded
  dictionary basenames in `pg_jieba.cpp` (GUC-based `pg_jieba.c` was added
  only on untagged post-`v2.0.1` `master`).
- Build/smoke/package: `build-candidate.ps1`, driven by
  `.github/workflows/pg_jieba-candidate.yml` (`windows-2022`, Chocolatey
  `postgresql18` 18.7.1, MSVC). Smoke: `tests/smoke.sql` against a
  disposable UTF-8 cluster (`CREATE EXTENSION pg_jieba`, `ts_token_type`,
  `ts_parse` for `jieba` and `jiebaqry`, `to_tsvector` / `to_tsquery`
  matching, HMM + user dictionary tokens, and stopword filtering).
- Known upstream `v2.0.1` note: `jieba_lextype` allocates
  `palloc(sizeof(LexDescr) * size)` and writes `descr[size].lexid = 0`
  (fixed only on untagged `master`). See PR notes / remaining conditions.
- Remaining conditions before any formal inclusion: dictionary corpus
  provenance confirmation, assessment of untagged upstream `master` fixes
  (including `jieba_lextype` allocation size and GUC support), PG15-17/PG19
  frames, catalog/registry integration, signing, and publication decisions.
