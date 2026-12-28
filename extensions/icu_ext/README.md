# icu_ext candidate (PG15-19, Windows x64)

Candidate-only staging work (hold group B1). This is not a formal
pgextwin inclusion, not a publication, and not an official upstream
release. No upstream contact has been made for this candidate.

- Upstream: `dverite/icu_ext`, tag `v1.11.0`
- Pinned commit: `707adfc7b96cac212f37bc30aea655df22a66c6f`
- Pinned tree: `42b115c459334314351cf2899531ff1260bed772`
- License: PostgreSQL License (`licenses/LICENSE.md` is byte-identical
  to the upstream `LICENSE.md` blob
  `4565762e5b13db5dda93b639f201f75f60aeb377`; copyright Daniel Verite).
  The PostgreSQL License requires the copyright notice and the
  permission/disclaimer paragraphs to appear in all copies, so the
  candidate ZIP carries `LICENSE.md` verbatim at its root.
- Upstream ships source only; there is no official Windows DLL.
- Scope: PostgreSQL 15-19 Windows x64 candidate builds (matrix;
  PG18 first, verified, then extended) with SQL smoke.

## ICU linkage (the bundled-component question)

icu_ext calls the ICU C API (`unicode/ucol.h`, `udat.h`, `ubrk.h`,
`unum.h`, `utrans.h`, `uspoof.h`, ...; upstream Makefile:
`SHLIB_LINK = $(ICU_LIBS)`). The EDB PostgreSQL 18 Windows install
already ships ICU 77.1 DLLs in its `bin` directory
(`icuuc77.dll`, `icuin77.dll`, `icudt77.dll`), and `postgres.exe`
itself is linked against them.

This candidate therefore does **not** bundle ICU. `build-candidate.ps1`:

1. detects the `icuuc<major>.dll` / `icuin<major>.dll` pair actually
   present in the PostgreSQL `bin` directory (PG18: ICU 77) and
   fails if no ICU4C archive is pinned for that major;
2. downloads the matching ICU4C Win64 release archive from
   `unicode-org/icu` (67.1 for PG15-17, 77.1 for PG18, 78.3 for PG19;
   71.1/73.2/74.2/76.1 also pinned, all by SHA-256)
   and uses only its headers and import libraries
   (`lib64/icuuc.lib`, `lib64/icuin.lib`) to compile and link;
3. verifies with `dumpbin /dependents` that the produced
   `icu_ext.dll` depends on `icuuc<major>.dll` and
   `icuin<major>.dll` by those names, so at runtime it resolves to
   the PostgreSQL-bundled copies (same ICU data, same version as
   the server). The smoke also asserts `icu_version()` reports the
   bundled ICU major.

Because ICU is not redistributed, no ICU binary notice is strictly
required in the ZIP; the ZIP still carries `THIRD-PARTY-NOTICES.md`
and `licenses/ICU-LICENSE.txt` (Unicode License v3, verbatim from the
ICU4C 77.1 archive) recording the runtime/build-time dependency and
its copyright notice, which satisfies the Unicode License condition
that the copyright and permission notice appear with copies or in
associated documentation.

Remaining conditions before any formal inclusion: the usual
formal-inclusion review and owner approval. Nothing here is
published or announced.

One MSVC shim is force-included (`compat/windows-compat.h`):
PostgreSQL 18's `fmgrprotos.h` declares `icu_unicode_version()` as a
plain extern while `PG_FUNCTION_INFO_V1` declares it `PGDLLEXPORT`,
which MSVC rejects (C2375, different linkage; `PGDLLEXPORT` is
defined unconditionally in `port/win32.h`, so it cannot be
predefined away). The shim declares `icu_unicode_version`
`PGDLLEXPORT` before any upstream header pulls in `fmgrprotos.h`,
so the later plain declaration inherits the dllexport linkage.
No upstream source file is modified.

`build-candidate.ps1` performs the pinned-identity check, the ICU
detection/download, the MSVC build of the unmodified upstream sources,
export verification, disposable-cluster smoke (`tests/smoke.sql`) and
packaging, and asserts the ZIP membership.
