# pljava Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.

## Pinned inputs (measured 2026-12-28)

- PL/Java 1.6.10, tag `V1_6_10`, commit
  `d29f8f902fe85674afee68bd23d26ee1344e189c` (tada/pljava, latest stable
  release; upstream states 1.6.10 built/run with PostgreSQL 18 down to 9.5).
- EDB PostgreSQL `postgresql-17.12-4-windows-x64-binaries.zip`,
  SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
  (measured by streaming download; workflow re-verifies before use).

## Runtime bundling decision: JVM is NOT bundled

The candidate ships only the PL/Java native DLL, its jar, control and SQL
files (extracted by the upstream packaging jar). The Java runtime is a
user-side dependency, matching upstream design:

- User installs a 64-bit JDK/JRE, Java 9 or later (21 LTS recommended for
  the first frame; build-time JDK need not equal run-time JDK).
- User sets `pljava.libjvm_location` to that installation's
  `bin\server\jvm.dll`.
- On Java 18+ the user must also set `pljava.vmoptions` to contain
  `-Djava.security.manager=allow` (policy enforcement, Java 18-23) or
  `=disallow` (no policy enforcement; the only mode on Java 24+).
- Rationale: bundling a JVM would add hundreds of MB, a second update
  channel, and OpenJDK redistribution obligations, while upstream already
  externalises the JVM location. The probe verifies the non-bundled form
  end to end on Windows: MSVC build, packaging-jar install,
  `CREATE EXTENSION pljava`, and execution of a Java function against the
  runner's user-side JDK 21.

## Licence / notices

PL/Java is BSD-3-Clause (`COPYRIGHT` in the source tree): binary
redistribution must reproduce the copyright notice, conditions and
disclaimer in the documentation/materials provided with the distribution;
neither Tada AB nor contributor names may endorse derived products without
prior written permission. Ship the upstream `COPYRIGHT` text with the
candidate package. No JVM is redistributed, so no OpenJDK licence duties
arise from this candidate.

## Probe

`.github/workflows/pljava-win32-probe.yml` builds with Maven + MSVC against
the pinned EDB PG17, installs via the packaging jar, starts PostgreSQL with
`pljava.libjvm_location` pointing at the runner JDK 21
(`-Djava.security.manager=allow`), creates the extension, installs a
trivial Java jar with `sqlj.install_jar`, and calls the Java function from
SQL. Verified green: run 52320057390 (`CREATE_EXTENSION_OK`,
`GREET_RESULT hello, pgextwin`, `PROBE_OK`). Note for future probes: do not
pipe `pg_ctl start` output in PowerShell; the daemon inherits the pipe and
the pipeline never sees EOF, which looks exactly like a hung extension.
