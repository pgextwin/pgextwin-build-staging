# Windows `PATH`, Executable Placement & Side-by-Side CLI Versions

Last updated: {{LAST_UPDATED_DATE}}

Because `pgextwin` is a self-contained Windows CLI that requires no external configuration files or custom `PGEXTWIN_*` environment variables, you can place the executable cleanly in a user or shared tools folder and even keep multiple CLI versions side by side during transition testing.

## Recommended Executable Placement Patterns

- **Single-user workstation**: Place `pgextwin.exe` in a dedicated user-owned ASCII folder such as `%LOCALAPPDATA%\pgextwin\` and add that folder to your user `PATH`.
- **Shared server or CI runner**: Place `pgextwin.exe` in a read-only administrative folder (for example `C:\tools\pgextwin\`) where standard users have execute permission but cannot overwrite the binary.

Always obtain `pgextwin.exe` from {{DOWNLOAD_PAGE_URL}} and verify its integrity before placing it on `PATH`.

## Confirming Which Binary Is Active

When multiple copies of `pgextwin.exe` exist on a host, confirm which path your shell resolves before running `download` or `verify`:

```powershell
Get-Command pgextwin
where.exe pgextwin
pgextwin --version
```

## Running Side-by-Side CLI Versions Safely

To evaluate a new `pgextwin` release without altering production scripts, place the new executable in a separate versioned directory (for example `C:\tools\pgextwin-candidate\pgextwin.exe`) and invoke it by its full path:

```powershell
C:\tools\pgextwin-candidate\pgextwin.exe --version
C:\tools\pgextwin-candidate\pgextwin.exe verify .\stage-pg17-x64 --json
```

Because `pgextwin` stores no global state or registry configuration, side-by-side executables never interfere with each other.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
