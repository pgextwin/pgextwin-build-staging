# Third-party notices: pg_jieba candidate

This candidate ZIP is an unofficial pgextwin Windows x64 build. It is not an
official upstream release and not yet a formal pgextwin inclusion.

## pg_jieba v2.0.1 (control version 1.1.0)

- Upstream: jaiminpan/pg_jieba, tag v2.0.1,
  commit 8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b,
  tree ca729479bf113976ca9636dfc66fc3006b29b3cb
- Copyright (c) 2015, Jaimin Pan (jaimin.pan@gmail.com)
- License: BSD-3-Clause. The full license text is in `LICENSE` at the root
  of this ZIP and in `extensions/pg_jieba/licenses/LICENSE` in the staging
  repository, byte-identical to the upstream `LICENSE` file (blob
  `61d60f8999dbfb02b790c25c5248543abf749746`, verified in CI).
- Build additions and CI patch by pgextwin (upstream tree is verified
  byte-exact before patching):
  - `windows-compat.h` (force-included header defining `NOMINMAX`, guarding
    `<sys/stat.h>` to match PostgreSQL's `win32_port.h`, pre-including
    `cppjieba/Jieba.hpp` ahead of `postgres.h`, and undefining limonp's
    `print` macro), MSVC `/std:c++20 /D_HAS_AUTO_PTR_ETC=1 /D_HAS_FEATURES_REMOVED_IN_CXX20=1`
    (for PG18 `PG_MODULE_MAGIC` designated initializers alongside `limonp`
    C++11 functional adaptors), and a generated linker `.def` export list.
  - Separate CI patch `patches/0001-fix-jieba_lextype-palloc-size.patch`:
    changes `palloc(sizeof(LexDescr) * size)` to `palloc(sizeof(LexDescr) * (size + 1))`
    in `jieba_lextype()` (`pg_jieba.cpp`) so the trailing sentinel write
    `descr[size].lexid = 0` does not overflow the Windows heap allocation
    (`0xC0000374` `STATUS_HEAP_CORRUPTION` during `ts_token_type('jieba')`
    under `ALLOCSET_SMALL_SIZES`).

## cppjieba v5.0.0 (`libjieba` git submodule)

- Upstream: yanyiwu/cppjieba, commit
  45809955f5a345886ec3d49cbed3ec68ced70b1c (pinned by upstream `.gitmodules`
  and gitlink), tree 3ee1270de4391f34238f82ce1920d5dbf642cebe
- Header-only C++ library (`include/cppjieba/*.hpp`) compiled into
  `pg_jieba.dll`.
- Copyright (c) 2013 Yanyi Wu
- License: MIT. Commit `45809955f5a345886ec3d49cbed3ec68ced70b1c` declares
  MIT in `README.md` / `README_EN.md` (`http://yanyiwu.mit-license.org`)
  without a standalone root `LICENSE` file (which was removed in upstream
  commit `56c524f7a8a3` and later restored in `23ce5c705087`). To satisfy the
  MIT notice-inclusion condition, the MIT license text is reproduced in
  `licenses/cppjieba-LICENSE` (repository and candidate ZIP).

## limonp (vendored in `libjieba/deps/limonp/`)

- Upstream: yanyiwu/limonp (vendored headers in `libjieba/deps/limonp/`).
- Only four headers are transitively included when compiling `pg_jieba.cpp`:
  `StringUtil.hpp`, `Logging.hpp`, `StdExtension.hpp`, and `LocalVector.hpp`.
- Copyright (c) 2013 Yanyi Wu (`wuyanyi09@gmail.com`)
- License: MIT. The vendored directory carries no `LICENSE` file, so the
  MIT license text from `yanyiwu/limonp` is reproduced in
  `licenses/limonp-LICENSE` (repository and candidate ZIP).
- Excluded components present in the pinned `libjieba` submodule tree that
  are NOT compiled, linked, or packaged into `pg_jieba.dll` or the candidate
  ZIP:
  - `libjieba/deps/limonp/Md5.hpp` (RSA Data Security, Inc. MD5 notice) —
    not included by any header compiled into `pg_jieba.dll`.
  - `libjieba/deps/gtest/` (GoogleTest, BSD-3-Clause) — upstream unit-test
    harness only; not compiled, linked, or packaged.

## Dictionary and model data (`libjieba/dict/*`)

The following dictionary/model files from the pinned `yanyiwu/cppjieba`
tree (`45809955f5a345886ec3d49cbed3ec68ced70b1c`) are packaged verbatim
under `share/tsearch_data/`, matching upstream `CMakeLists.txt` install
rules and `pg_jieba.cpp` / `pg_jieba.sql` runtime paths:

- `share/tsearch_data/jieba.dict.utf8`
  (from `libjieba/dict/jieba.dict.utf8`, blob `0015948de30f38fa97dd20adef231c1909bd8efd`)
  — Max-Probability segmentation dictionary loaded by `pg_jieba.cpp` (`DICT_PATH = "jieba.dict"`).
- `share/tsearch_data/jieba.hmm_model.utf8`
  (from `libjieba/dict/hmm_model.utf8`, blob `2e1f807a0f31eeee3abe4cd1e0a0419d143af96a`)
  — HMM segmentation model loaded by `pg_jieba.cpp` (`HMM_PATH = "jieba.hmm_model"`).
- `share/tsearch_data/jieba.user.dict.utf8`
  (from `libjieba/dict/user.dict.utf8`, blob `6a42ee4e06fb197d968d2bb39becad65e01b2e57`)
  — Default user dictionary loaded by `pg_jieba.cpp` (`USER_DICT = "jieba.user.dict"`).
- `share/tsearch_data/jieba.stop`
  (from `libjieba/dict/stop_words.utf8`, blob `32ac9e67dc44222534de99cc298dccd4b8de9907`)
  — Stopword list loaded by PostgreSQL's `simple` template for `jieba_stem`
  (`stopwords = 'jieba'` in `pg_jieba.sql`).
- `share/tsearch_data/jieba.idf.utf8`
  (from `libjieba/dict/idf.utf8`, blob `4ca9cecfc1d4108d639f06b83d42ab930a79fa92`)
  — IDF weight table installed by upstream `CMakeLists.txt` (not directly
  opened by `pg_jieba.cpp` at `v2.0.1`).

Not packaged:
- `libjieba/dict/pos_dict/{char_state_tab,prob_emit,prob_start,prob_trans}.utf8`
  exist in the pinned `cppjieba` submodule tree, but are neither installed
  by `pg_jieba`'s `CMakeLists.txt` nor loaded by `pg_jieba.cpp` (`MixSegment`
  looks up POS tags from `jieba.dict.utf8` via `DictTrie`).

License and provenance:
- The dictionary and model files are distributed in `yanyiwu/cppjieba`
  under MIT and originate from Python `jieba` (`fxsjy/jieba`, Copyright (c)
  2013 Sun Junyi, MIT), credited by both `pg_jieba/README.md` and
  `cppjieba/README.md`. The `fxsjy/jieba` MIT license text is reproduced in
  `licenses/jieba-LICENSE` (repository and candidate ZIP).
- Provenance note: while `fxsjy/jieba` and `yanyiwu/cppjieba` distribute
  these statistical dictionaries/models under MIT, neither upstream
  documents the original training corpus provenance in per-file headers
  (e.g., `jieba.dict.utf8` uses ICTCLAS-compatible POS tags). This should be
  reviewed before any formal inclusion or public distribution decision.
