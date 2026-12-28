# plv8 Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.

## Pinned inputs (measured 2026-12-28)

- PLV8 3.2.5, tag `v3.2.5`, commit
  `094d10827d4626d0139ab296905fdada8ebe5b74` (plv8/plv8, latest stable
  tag; no GitHub releases/assets are published upstream, and upstream
  removed Windows support in 3.2.0 when it switched to the v8-cmake build,
  so there is no official or maintained Windows binary to fetch).
- V8 11.5 via the pinned `deps/v8-cmake` submodule
  (`90d6634d820af06f14c642a9ef3a7bfa7ab4667a`, bnoordhuis/v8-cmake), whose
  CMakeLists carries MSVC/Windows support.
- EDB PostgreSQL `postgresql-17.12-4-windows-x64-binaries.zip`,
  SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
  (measured by streaming download; workflow re-verifies before use).

## Runtime bundling decision: V8 statically bundled, no user runtime

Unlike pljava, there is no user-side JavaScript runtime to depend on:
V8 is built from source with MSVC (CMake/Ninja, Release, i18n off so no
ICU data files) and statically linked into `plv8-3.2.5.dll`, together with
the control/SQL files. The user needs nothing beyond PostgreSQL itself.
Scale estimate: the V8 source build is the dominant cost (hundreds of
translation units; tens of minutes on a 4-core runner, several MB of DLL),
while the PLV8 glue is six C++ files. That cost is paid once per
PostgreSQL major in CI, not by users.

## Licence / notices

- PLV8 itself: PostgreSQL-style permissive licence (`COPYRIGHT`): the
  copyright notice and permission paragraphs must appear in all copies.
  PGXN metadata likewise declares the PostgreSQL licence.
- V8: BSD-3-Clause; v8-cmake: BSD-3-Clause. V8 also embeds third-party
  components (e.g. zlib, googletest, jinja2/markupsafe at build time)
  whose notices live under `v8/LICENSE*` and `v8/third_party/*/LICENSE*`
  in the submodule. Before any formal inclusion, collect the full notice
  set for the actually-linked components and ship it with the package;
  this probe lists the licence files present so that set can be pinned.

## Probe

`.github/workflows/plv8-win32-probe.yml` builds V8 with MSVC (CMake/Ninja;
measured 49.7 min on the runner, cached between probe iterations),
compiles the six PLV8 sources (C++20) against the pinned EDB PG17 headers,
links `plv8-3.2.5.dll`, installs control/SQL, then verifies
`CREATE EXTENSION plv8`, `plv8_version()`, and a JavaScript function call.
Verified green: run 52318565873 (`CREATE_EXTENSION_OK`,
`PLV8_VERSION_RESULT 3.2.5`, `ADD_JS_RESULT 42`, `PROBE_OK`).
Candidate-local patches applied in the workflow: inspector codegen pointed
at the Python interpreter directly (CMake 4.x removed FindPythonInterp),
Interlocked64 argument casts and a `struct stat` guard in the EDB headers
for C++ compilation, and a heap buffer replacing a GNU VLA in
`plv8_type.cc`. Note: do not pipe `pg_ctl start` output in PowerShell; the
daemon inherits the pipe and the pipeline never sees EOF.
