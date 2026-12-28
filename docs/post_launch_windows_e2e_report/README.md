# Post-Launch External Verification — Windows Fresh-Install E2E Report (EN/JA)

- **Checked Date**: `2026-12-28` (JST)
- **Windows Real-Machine Availability**: **Unavailable** (Linux `x86_64` execution environment; no Windows host, Wine, or .NET runtime).
- **Substitute Anonymous Verification**: **PASS** (unauthenticated fetch of `cli-v1.0.0` `pgextwin.exe` & `SHA256SUMS.txt`, PE32+ x64 binary header check, pinned signed feed `https://pgextwin.github.io/catalog/feed/v1/current.json` fetch, Sigstore v0.3 DSSE PAE ECDSA(SHA-256) cryptographic verification, substitute `list`/`download`/`verify`, and `vector` PG17 x64 ZIP layout inspection).
- **Status**: Native Windows x64 E2E (`pgextwin.exe` execution + Windows PostgreSQL `CREATE EXTENSION`) remains **0/1** until executed on a Windows x64 host; all non-Windows anonymous artifact, hash, signature, and archive checks are verified and recorded here.

## Files
- `report-en.md` — English verification report
- `report-ja.md` — Japanese verification report
- `test_windows_e2e_report.py` — Automated integrity & leak-prevention tests
