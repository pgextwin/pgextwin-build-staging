# Stage 3: Clean Windows x64 Fresh Install & Verification Guide (EN)

- **Target Environment**: Clean Windows x64 host (`{{WINDOWS_E2E_HOST_OS_BUILD}}`) with a disposable local PostgreSQL installation (`15`–`19`, tested: `{{WINDOWS_E2E_PG_VERSION_TESTED}}`)
- **CLI Release**: `{{CLI_RELEASE_TAG}}` (`{{CLI_VERSION}}`) | Binary: `{{CLI_EXE_URL}}` | SHA-256: `{{CLI_SHA256}}`

## Non-Invasive CLI Scope

`pgextwin` follows the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`). It only stages and verifies files into a brand-new `--output DIR` and never modifies PostgreSQL installations, Windows services, the Windows Registry, external config files, or custom `PGEXTWIN_*` environment variables.

## Fresh End-to-End Steps (`S3-1` to `S3-5`)

1. **Fetch & Hash-Check CLI (`S3-1`)**: Download `{{CLI_EXE_URL}}` into a fresh temporary folder, verify `Get-FileHash .\pgextwin.exe -Algorithm SHA256` against `{{CLI_SHA256}}`, and confirm `.\pgextwin.exe --version` matches `{{CLI_VERSION}}`.
2. **Anonymous Catalog Listing (`S3-2`)**: Run `.\pgextwin.exe list --origin central --pg 17 --arch x64` (adjusting `--pg` to match `{{WINDOWS_E2E_PG_VERSION_TESTED}}`) and confirm exit code `0`.
3. **Download & Offline Verification (`S3-3`)**: Stage a representative extension into a fresh output directory and verify it offline:
   ```powershell
   .\pgextwin.exe download <extension> --origin central --pg <major> --arch x64 --output C:\pgextwin-verify\run01
   .\pgextwin.exe verify C:\pgextwin-verify\run01
   ```
   Confirm both commands exit with code `0`.
4. **PostgreSQL Load Test (`S3-4`)**: Copy the verified files from `C:\pgextwin-verify\run01` into the disposable local PostgreSQL instance, then run `CREATE EXTENSION <extension>;` and `\dx` in `psql`. Confirm zero DLL or ABI errors.
5. **Clean Teardown (`S3-5`)**: Run `DROP EXTENSION <extension>;`, remove the copied extension files and temporary `C:\pgextwin-verify\run01` folder, and verify the disposable PostgreSQL directory returns cleanly to its pre-test state.

## Pass Criteria & Stop Conditions

- **Pass**: Exact CLI hash and version match, exit code `0` for `list` / `download` / `verify`, clean `CREATE EXTENSION` and `DROP EXTENSION`, and zero leftover files after teardown.
- **Stop Condition**: Any hash mismatch, verification error, DLL/ABI load failure, or teardown residue blocks downstream SEO submissions and public announcements until resolved and re-verified.
