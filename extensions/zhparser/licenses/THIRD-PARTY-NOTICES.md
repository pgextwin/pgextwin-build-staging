# Third-party notices: zhparser candidate

This candidate ZIP is an unofficial pgextwin Windows x64 build. It is not an
official upstream release and not yet a formal pgextwin inclusion.

## zhparser v2.3

- Upstream: `amutu/zhparser`, tag `v2.3`,
  commit `dd292fd591edbcb7ebee79d3c3cdc969e9cddced`,
  tree `6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81`
- Copyright: Portions Copyright (c) 2012-2013, Jov(amutu@amutu.com)
  (README.md lists 2012-2017)
- License: PostgreSQL License. The full license text is in `LICENSE` at the
  root of this ZIP and in `extensions/zhparser/licenses/LICENSE` in the
  staging repository, byte-identical to the upstream `COPYRIGHT` file
  (blob `047740bda63daaa3dd99a4a8e984516bb9cd244d`).
- No upstream source file was modified. Build additions by pgextwin:
  `compat/windows-compat.h` (force-included PG header ordering and
  `PGDLLEXPORT` declarations for the four `PG_FUNCTION_INFO_V1` entry points)
  and a generated linker `.def` export list.

## SCWS 1.2.3 (statically linked into `zhparser.dll`)

- Upstream: `hightman/scws`, tag `1.2.3`,
  commit `a04ef5e655213eb6b07fb57761d0eac72c281ad4`,
  tree `668fac3b12492fb0bfae5f432c856e4c6fa6565e`
- Copyright: Copyright (C) 2010-2013 by hightman / Copyright (C) 2007-2013,
  hightman (`COPYING`); `configure.ac` lists 2007-2016.
- License: BSD-3-Clause. The full upstream `COPYING` text is reproduced
  byte-identically in `licenses/scws-COPYING` in this ZIP and in
  `extensions/zhparser/licenses/scws-COPYING` in the staging repository
  (blob `cca9b78e8fe847ce212879872bd244b345666292`).
- Note on upstream `web/about.php`: `web/about.php` in the SCWS 1.2.3 tree
  states that SCWS has been officially released under the BSD open-source
  license since 1.1.9 (`COPYING` is BSD-3-Clause), while an older Chinese
  paragraph in `web/about.php` still mentions not modifying/porting `libscws`
  without consent. This candidate builds `libscws` from the unmodified
  upstream source files and statically links it into `zhparser.dll` using
  separate added build shims only: `compat/scws-compat.h` (renaming SCWS
  `pstrdup` to `scws_pstrdup` to avoid collision with PostgreSQL's `pstrdup`,
  forcing `_O_BINARY` on `open()` in `xdb.c` for binary `.xdb` reads on
  Windows, and pre-including `<math.h>`/`<windows.h>` ahead of
  `config_win32.h`), `compat/scws/unistd.h` (for `xdict.c`'s unconditional
  `#include <unistd.h>`), and a generated `version.h` from `version.h.in`.

### Sub-components within SCWS 1.2.3 (`libscws`)

1. **`libscws/lock.c` and `libscws/lock.h` (PHP License v3.01 + University of
   Washington notice)**
   - These two files in upstream `hightman/scws` carry the PHP Version 5
     header (`Copyright (c) 1997-2007 The PHP Group`, Author: Sascha
     Schumann `<sascha@schumann.cx>`, PHP License v3.01,
     `http://www.php.net/license/3_01.txt`).
   - Required PHP License v3.01 acknowledgment:
     > This product includes PHP software, freely available from
     > `<http://www.php.net/software/>`.
   - The `#elif defined(WIN32)` section of `libscws/lock.c` (compiled in
     this Windows build) additionally contains the following notice,
     reproduced verbatim:

     ```text
     Program:   Unix compatibility routines

     Author:  Mark Crispin
          Networks and Distributed Computing
          Computing & Communications
          University of Washington
          Administration Building, AG-44
          Seattle, WA  98195
          Internet: MRC@CAC.Washington.EDU

     Date:    14 September 1996
     Last Edited: 14 August 1997

     Copyright 1997 by the University of Washington

      Permission to use, copy, modify, and distribute this software and its
     documentation for any purpose and without fee is hereby granted, provided
     that the above copyright notice appears in all copies and that both the
     above copyright notice and this permission notice appear in supporting
     documentation, and that the name of the University of Washington not be
     used in advertising or publicity pertaining to distribution of the software
     without specific, written prior permission.  This software is made available
     "as is", and
     THE UNIVERSITY OF WASHINGTON DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED,
     WITH REGARD TO THIS SOFTWARE, INCLUDING WITHOUT LIMITATION ALL IMPLIED
     WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE, AND IN
     NO EVENT SHALL THE UNIVERSITY OF WASHINGTON BE LIABLE FOR ANY SPECIAL,
     INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
     LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, TORT
     (INCLUDING NEGLIGENCE) OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
     WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
     ```

   - Note for formal inclusion review: because `libscws/lock.c` carries the
     PHP License v3.01 header (with its naming/endorsement and acknowledgment
     clauses), formal pgextwin inclusion/publication should confirm
     acceptability of the PHP-3.01 notice in `libscws`.

2. **`libscws/crc32.c`**
   - Carries attribution comment:
     `Original code by Spencer Garrett <srg@quick.com>` (AUTODIN II CRC-32
     table), distributed in SCWS under `COPYING`.

## Bundled tsearch data files (`share/tsearch_data/`)

1. **`rules.utf8.ini`**
   - Bundled byte-exact from `amutu/zhparser` `v2.3`
     (blob `766608c77e9e0fa738d369dc068cb9ae667abba2`, 4,396 bytes,
     sha256 `45395f794226581fb1cc02b44ae1481804152511fc59fa677e2f7b755440479c`).
   - Originates from `hightman/scws` `etc/rules.utf8.ini` (imported into
     `amutu/zhparser` on 2013-02-24; differs from SCWS 1.2.3's
     `etc/rules.utf8.ini` by two `[attrs]` lines added later in SCWS).
   - Covered by SCWS's BSD-3-Clause license (`licenses/scws-COPYING`) and
     `amutu/zhparser`'s `COPYRIGHT` (`LICENSE`).

2. **`dict.utf8.xdb`**
   - Bundled byte-exact from `amutu/zhparser` `v2.3`
     (blob `5afe1078394164a8b16c425762e4d7345eb6fc0d`, 14,315,393 bytes,
     sha256 `fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2`).
   - Provenance as documented upstream:
     - `amutu/zhparser` committed `dict.utf8.xdb` on 2013-10-23 (`CHANGELOG`
       0.1.3: "add the Chinese dict for SCWS") and its `README.md` points to
       `http://www.xunsearch.com/scws/download.php` for SCWS XDB dictionaries.
       `amutu/zhparser` does not include a separate per-file license header or
       data-license notice for `dict.utf8.xdb`.
     - In `hightman/scws` (`1.2.3`), `web/download.php` distributes the
       general-purpose Simplified Chinese UTF-8 XDB dictionary
       (`scws-dict-chs-utf8.tar.bz2`, ~280k words) separately from the git
       source tree; `README.md` describes it as a self-collected general
       internet vocabulary word-frequency dictionary provided free of charge;
       `web/about.php` states that the software and all code and files
       including dictionaries (`词典`) and rule set files (`规则集文件`) were
       independently created by `hightman` and released under the BSD license
       since version 1.1.9.
   - Caveat for formal inclusion review: neither `amutu/zhparser` nor the
     binary `dict.utf8.xdb` file carries an explicit per-file license header
     or underlying corpus attribution breakdown, and SCWS distributes the XDB
     tarball outside the `hightman/scws` git repository. Redistribution
     clearance for bundling `dict.utf8.xdb` should be confirmed explicitly
     before any formal pgextwin inclusion or publication.
