# Remote Administration over WinRM & OpenSSH on Windows

Last updated: {{LAST_UPDATED_DATE}}

System administrators managing Windows fleets without Remote Desktop (RDP) routinely execute maintenance commands over PowerShell Remoting (WinRM) or OpenSSH for Windows. This guide covers practical patterns for running `pgextwin` cleanly in non-interactive remote sessions.

## Non-Interactive Execution & Explicit Paths

Because remote sessions often start in a user profile or system directory different from your staging root, always pass explicit paths to `--output DIR` and `pgextwin verify DIR`, and use `--json` for structured output:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-remote01 --json
pgextwin verify C:\staging\pg17-x64-remote01 --json
```

Remember that `--output DIR` must always be a brand-new folder name (ASCII letters, digits, `-`, and `_` inside an existing parent directory; no Windows reserved device names).

## Avoiding WinRM Double-Hop Issues

Under default WinRM authentication, accessing a remote SMB file share from inside a remote session can fail due to credential delegation ("double-hop") restrictions. Stage and verify into a local NTFS directory on the remote host first:

1. Run `pgextwin download` into a local path such as `C:\staging\pg17-x64-remote01`.
2. Run `pgextwin verify C:\staging\pg17-x64-remote01 --json` inside the same session to confirm the completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) pass.
3. Transfer the verified folder via your approved file-copy channel (`Copy-Item -ToSession`, `scp`, or your deployment tool) rather than writing directly to a UNC path over WinRM.

## Clean Remote Boundaries

`pgextwin` does not require external configuration files or custom `PGEXTWIN_*` environment variables, so remote sessions do not need pre-seeded user profiles or registry keys. Likewise, `pgextwin` never installs, upgrades, or uninstalls software and never touches PostgreSQL services or databases.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
