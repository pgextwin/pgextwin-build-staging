# Third-party notices: pgagent candidate

This candidate ZIP is an unofficial pgextwin Windows x64 build. It is not an
official upstream release and not a formal pgextwin inclusion.

## pgAgent 4.2.3

- Upstream: `pgadmin-org/pgagent` (**ARCHIVED / [DEPRECATED]**),
  tag `pgagent-4.2.3`, commit `5b10c3d435d3f92ccc2f05b69ff10516ef3154e0`,
  tree `19a74e50635b7c43f6ee132ca8be50232ffc8abe`
- Copyright (C) 2002 - 2024, The pgAdmin Development Team
- License: PostgreSQL License (`PostgreSQL`). The full license text is in
  `LICENSE` at the root of this ZIP and in
  `extensions/pgagent/licenses/LICENSE` in the staging repository,
  byte-identical to the upstream `LICENSE` file (git blob
  `34e41f0c924afe3471c4b859778558e930381868`). The PostgreSQL License
  condition is to include the copyright notice and the three license
  paragraphs in all copies; all are reproduced in `LICENSE`.
- No upstream source file was modified. Build additions by pgextwin:
  `windows-compat.h` (force-included `<winsock2.h>`, `<windows.h>` with
  `WIN32_LEAN_AND_MEAN`, and `<boost/predef/os/windows.h>` for MSVC +
  modern Boost compatibility) and direct MSVC compilation (`build-candidate.ps1`)
  using `_WIN32_WINNT=0x0601` (instead of upstream CMake's `0x0501`) and
  invoking upstream `cmake/MakeExt.cmake` unmodified to generate
  `pgagent--4.2.sql` and `pgagent.control`.

## pgaevent (Windows Event Log message DLL, in upstream)

- Files: `pgaevent/pgaevent.c`, `pgaevent/pgaevent.def`,
  `pgaevent/pgamsgevent.mc`, `pgaevent/pgamsgevent.h`,
  `pgaevent/pgamsgevent.rc`, `pgaevent/MSG00001.bin`
- Upstream `pgaevent/README` notes this directory was adapted from
  PostgreSQL's `src/bin/pgevent` (Laurent Ballester). Source headers carry
  `Copyright (C) 2002 - 2024, The pgAdmin Development Team` under the
  PostgreSQL License; PostgreSQL itself is likewise licensed under the
  PostgreSQL License (`Portions Copyright (c) 1996-2024, PostgreSQL Global
  Development Group`).
- Built into `bin/pgaevent.dll` and bundled in this candidate ZIP.

## Boost 1.93.0 (statically linked into `bin/pgagent.exe`)

- Upstream: `boostorg/boost`, tag `boost-1.93.0`, archive
  `boost-1.93.0-b2-nodocs.7z`
  (SHA256 `44916d00f6c45a61d621188a09f43c36aad8e2dd84b275930bc986f7414fbd34`)
- License: Boost Software License 1.0 (`BSL-1.0`).
- Statically linked libraries: `boost_filesystem`, `boost_thread`,
  `boost_date_time`, `boost_chrono`, `boost_atomic` (plus header-only
  `asio`, `format`, `regex`, `lexical_cast`, `tokenizer`, `algorithm`,
  `locale/encoding_utf.hpp`, `predef`).
- Although `BSL-1.0` exempts machine-executable object code from notice
  reproduction, the verbatim license text (`LICENSE_1_0.txt`, git blob
  `36b7cd93cdfbac762f5be4c6ce276df2ea6305c2`, verified in CI against the
  downloaded Boost archive) is reproduced in
  `licenses/boost-LICENSE_1_0.txt` in this ZIP and in
  `extensions/pgagent/licenses/boost-LICENSE_1_0.txt` in the staging
  repository.

## Build-time-only upstream files (NOT bundled in binary ZIP)

- `cmake/FindPackageHandleStandardArgs.cmake` and
  `cmake/FindPackageMessage.cmake` in the upstream source tree are copied
  from CMake 3.30.4 under the BSD 3-Clause License (`BSD-3-Clause`). They
  are neither compiled nor executed by this candidate build and are not
  included in the candidate ZIP.

## Dynamic runtime dependencies (NOT bundled in binary ZIP)

- `libpq.dll` (and its transitive TLS/crypto DLLs) provided by the target
  PostgreSQL 18 Windows x64 installation (`bin/`).
- Microsoft Visual C++ runtime DLLs (`vcruntime140.dll`, `msvcp140.dll`,
  `ucrtbase.dll`, already required by PostgreSQL on Windows) and standard
  Windows system DLLs.

## Dictionaries and data files

- None. Upstream `pgagent` ships no text-search dictionaries, word lists,
  timezone/geo databases, or third-party data sets. The only embedded
  binary resources are upstream `include/pgAgent.ico` (Win32 icon) and
  `pgaevent/MSG00001.bin` (compiled Win32 Event Log message table from
  `pgaevent/pgamsgevent.mc`), both under the PostgreSQL License.
