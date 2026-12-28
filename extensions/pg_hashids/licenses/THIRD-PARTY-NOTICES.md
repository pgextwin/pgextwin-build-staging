# Third-party notices: pg_hashids candidate

This candidate ZIP is an unofficial pgextwin Windows x64 build. It is not an
official upstream release and not yet a formal pgextwin inclusion.

## pg_hashids 1.2.1

- Upstream: iCyberon/pg_hashids, tag v1.2.1,
  commit 16907249ccbc300b31c89c3eccd6042c5674505f
- Copyright (c) 2013 Magnus Persson
- License: MIT. The full license text is in `LICENSE` at the root of this
  ZIP and in `extensions/pg_hashids/licenses/LICENSE` in the staging
  repository, byte-identical to the upstream `LICENSE` file. The MIT
  condition is to include the copyright notice and permission notice in all
  copies or substantial portions of the software; both are reproduced in
  that `LICENSE` file.
- Modification by pgextwin (disclosed): the build applies one patch to a
  copy of upstream `pg_hashids.c` -- `palloc(bytes_encoded)` becomes
  `palloc(bytes_encoded + VARHDRSZ)` at both encode sites, fixing an
  under-allocation by VARHDRSZ that corrupts the heap on Windows. The
  pinned upstream tree itself is not modified. Other build additions:
  `windows-compat.h`/`hashids-compat.h` (force-included PGDLLEXPORT
  declarations and ssize_t typedef) and a generated linker .def export
  list.

## hashids.c 1.1.3 (bundled in upstream)

- Files: `hashids.c`, `hashids.h` in the upstream pg_hashids tree
  (HASHIDS_VERSION "1.1.3"); upstream README states it uses
  tzvetkoff/hashids.c.
- Copyright (C) 2014 Latchezar Tzvetkoff
- License: MIT. The bundled copies carry no copyright header and the
  upstream pg_hashids `LICENSE` does not mention hashids.c, so the
  hashids.c MIT license text (from tzvetkoff/hashids.c) is reproduced in
  `licenses/hashids.c-LICENSE` in this ZIP and in
  `extensions/pg_hashids/licenses/hashids.c-LICENSE` in the staging
  repository, to satisfy the MIT notice-inclusion condition for the
  bundled component.
