# CLI Upgrade Smoke-Test & Regression Verification Checklist

Last updated: {{LAST_UPDATED_DATE}}

Before replacing `pgextwin.exe` on production staging hosts or CI runners with a newer release from {{DOWNLOAD_PAGE_URL}}, run this short smoke-test checklist against a side-by-side copy of the new executable.

## Step 1: Confirm Version & CLI Contract Surface

Invoke the candidate binary by its explicit path and confirm version and help output:

```powershell
C:\tools\pgextwin-new\pgextwin.exe --version
C:\tools\pgextwin-new\pgextwin.exe list --help
C:\tools\pgextwin-new\pgextwin.exe download --help
C:\tools\pgextwin-new\pgextwin.exe verify --help
```

## Step 2: Re-Verify an Existing Archived Staging Directory

Confirm backward compatibility with previously archived staging directories by running `verify` against an existing read-only known-good directory:

```powershell
C:\tools\pgextwin-new\pgextwin.exe verify C:\pgextwin-archive\known-good-pg17-x64 --json
```

Confirm that the existing completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) continue to pass cleanly.

## Step 3: Run a Fresh List, Download & Verify Smoke Test

Execute a minimal end-to-end smoke test into a brand-new disposable `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names):

```powershell
C:\tools\pgextwin-new\pgextwin.exe list --origin central --pg 17 --arch x64 --json
C:\tools\pgextwin-new\pgextwin.exe download --all --origin standalone --pg all --arch x64 --output C:\pgextwin-smoke\cli-smoke-01
C:\tools\pgextwin-new\pgextwin.exe verify C:\pgextwin-smoke\cli-smoke-01 --json
```

## Step 4: Promote & Clean Up Smoke Directory

Only after all three checks pass, replace the production `pgextwin.exe` binary (retaining the previous executable in an archive folder for instant rollback) and delete `C:\pgextwin-smoke\cli-smoke-01`.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
