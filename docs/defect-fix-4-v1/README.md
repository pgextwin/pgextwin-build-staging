# Defect fix candidate: anon / ip4r / pg_background / pg_bulkload / pgsentinel

Local application candidate for `pgextwin/build-clean-candidate` at HEAD
`f285ef1c`. Apply `candidate.patch` locally to the clean candidate; do not
merge this staging draft PR. No dispatch while GitHub Actions billing is
stopped. Fix direction judged by agy (Neon) and verified against primary
sources; full judgment in the local lane record.

## Root causes and fixes (5 files)

1. **anon 0/5** — `scripts/upstream_source.py` imports `github_contents`,
   absent from the clean candidate (excluded at initial commit; no other
   clean file references it). Fix: inline the `decode_file` equivalent
   (base64 + size + Git blob SHA-1 verification) into `upstream_source.py`
   so it is standard-library self-contained.
2. **ip4r 0/5 and pg_bulkload 0/1** — same root cause: Windows git
   `core.autocrlf=true` rewrites LF upstream sources to CRLF at checkout,
   breaking exact patch application (ip4r) and SHA-256 pins over upstream
   files (pg_bulkload legacy header pin `8bc2e567...` verified identical
   to the LF upstream original; CRLF bytes hash differently). Pin updates
   would be a wrong fix. Fix: `git config --global core.autocrlf false`
   (plus `core.symlinks false`) as the first build-job step in
   `.github/workflows/build-extension.yml`, before any checkout. This also
   covers adapter-side clones and unrun LF pins (pllua, pg_repack).
3. **pg_background 0/5** — `extensions/pg_background/patches/windows-v2.patch`
   (POSIX `random()` -> `pg_strong_random()` on Windows) exists in the
   clean candidate but no adapter applies it (its application lived in an
   excluded workflow), so MSVC link fails on unresolved `random`. Fix:
   apply it exactly in `adapter.ps1`, same pattern as ip4r.
   `pg_strong_random` is already used upstream for worker cookies.
4. **pgsentinel|15** — catalog matrix and the 296-slot ledger list
   pgsentinel PG15-19, but the clean manifest declares `[16,17,18,19]`
   (clean total 295, the only mismatch among 63 extensions; the PG15 slot
   was left in `variants/pgsentinel-pg15`). The adapter also rejects PG15
   and never applies its existing `patches/windows-v2.patch`. Fix: majors
   `[15,16,17,18,19]`, guard `15..19`, apply the patch for PG16-19.
   This restores the existing 296 / ordinary-180 denominators.

## Verification done locally (no dispatch)

- `candidate.patch` applies cleanly to the five clean files at `f285ef1c`.
- Inlined decoder passes blob-digest accept/reject checks; workflow YAML
  parses; pgsentinel manifest majors parse as `[15,16,17,18,19]`.
- pg_bulkload header pin matches the LF upstream original at the pinned
  commit; CRLF-normalized bytes hash differently.

## After billing is restored

Re-production list (91 billing-refused + 35 not dispatched + 16 defect
slots) is appended to the wave-production result record. Success counts
only from real runs with verified artifacts. No formal inclusion,
publication, signing, merge, or upstream submission is part of this
candidate.
