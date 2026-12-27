# Windows Console Code Pages, UTF-8 Output & ASCII Path Rules

Last updated: {{LAST_UPDATED_DATE}}

Localized Windows installations (such as Japanese Windows using legacy code page `CP932` in older consoles) can introduce character-encoding surprises when redirecting CLI output or naming directories. This guide explains how to keep `pgextwin` commands predictable across any Windows locale.

## Strict ASCII Naming Rules for `--output DIR`

`pgextwin download` enforces locale-independent naming rules on the new folder passed to `--output DIR`:

- The folder name must use **ASCII letters, digits, `-`, and `_` only**.
- Non-ASCII characters (such as Japanese kanji/kana, accented letters, or spaces) in the new output folder name are not permitted.
- Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) are rejected.
- The parent directory must already exist, and the target folder itself must be brand-new.

Prefer clean ASCII paths for the parent directory as well (for example `C:\pgextwin-staging\pg17-x64-run01`) so scripts and `pgextwin verify DIR` behave identically across English and localized Windows hosts.

## Capturing `--json` Output Safely in UTF-8

In Windows PowerShell 5.1, the `>` redirection operator defaults to UTF-16LE, whereas PowerShell 7+ defaults to UTF-8 without BOM. When saving `pgextwin list --json` or `pgextwin verify DIR --json` for downstream tools or cross-platform parsers, set UTF-8 explicitly:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 .\catalog-pg17-x64.json
pgextwin verify C:\pgextwin-staging\pg17-x64-run01 --json | Set-Content -Encoding utf8 .\verify-pg17-x64.json
```

In `cmd.exe`, switch the active console code page to UTF-8 (`chcp 65001`) before redirecting JSON output if your tooling expects UTF-8.

## Checking CLI Version & Help Across Locales

`pgextwin` does not read custom `PGEXTWIN_*` environment variables or external config files. Confirm basic console behavior cleanly on any localized host with:

```powershell
pgextwin --version
pgextwin download --help
```

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
