# icu_ext candidate (PG18, Windows x64)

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
- Scope of this frame: one PostgreSQL 18 Windows x64 candidate build
  with SQL smoke. PG15-17 and PG19 are later frames.

## ICU linkage (the bundled-component question)

icu_ext calls the ICU C API (`unicode/ucol.h`, `udat.h`, `ubrk.h`,
`unum.h`, `utrans.h`, `uspoof.h`, ...; upstream Makefile:
`SHLIB_LINK = $(ICU_LIBS)`). The EDB PostgreSQL 18 Windows install
already ships ICU 77.1 DLLs in its `bin` directory
(`icuuc77.dll`, `icuin77.dll`, `icudt77.dll`), and `postgres.exe`
itself is linked against them.

This candidate therefore does **not** bundle ICU. `build-candidate.ps1`:

1. detects the `icuuc<major>.dll` / `icuin<major>.dll` pair actually
   present in the PostgreSQL `bin` directory and fails if it is not
   the pinned major (77);
2. downloads the matching ICU4C 77.1 Win64 MSVC2022 release archive
   from `unicode-org/icu` (SHA-256 pinned) and uses only its headers
   and import libraries (`lib64/icuuc.lib`, `lib64/icuin.lib`) to
   compile and link;
3. verifies with `dumpbin /dependents` that the produced
   `icu_ext.dll` depends on `icuuc77.dll` and `icuin77.dll` by those
   names, so at runtime it resolves to the PostgreSQL-bundled copies
   (same ICU data, same version as the server).

Because ICU is not redistributed, no ICU binary notice is strictly
required in the ZIP; the ZIP still carries `THIRD-PARTY-NOTICES.md`
and `licenses/ICU-LICENSE.txt` (Unicode License v3, verbatim from the
ICU4C 77.1 archive) recording the runtime/build-time dependency and
its copyright notice, which satisfies the Unicode License condition
that the copyright and permission notice appear with copies or in
associated documentation.

Remaining conditions before any formal inclusion: PG15-17/PG19 frames
(each PostgreSQL major bundles a different ICU major, so the pinned
ICU4C build-time archive must be matched per major), the usual
formal-inclusion review, and owner approval. Nothing here is
published or announced.

One MSVC shim is force-included (`compat/windows-compat.h`):
PostgreSQL 18's `fmgrprotos.h` declares `icu_unicode_version()` as a
plain extern while `PG_FUNCTION_INFO_V1` declares it `PGDLLEXPORT`,
which MSVC rejects (C2375, different linkage; `PGDLLEXPORT` is
defined unconditionally in `port/win32.h`, so it cannot be
predefined away). The shim renames the upstream implementation
symbol to `icu_ext_icu_unicode_version_impl` in the upstream
translation units, and `compat/icu-unicode-version-forwarder.c`
provides the exported `icu_unicode_version` symbol forwarding to
it. No upstream source file is modified.

`build-candidate.ps1` performs the pinned-identity check, the ICU
detection/download, the MSVC build of the unmodified upstream sources,
export verification, disposable-cluster smoke (`tests/smoke.sql`) and
packaging, and asserts the ZIP membership.
