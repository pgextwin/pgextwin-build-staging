# Windows System Clock, NTP Drift & TLS Verification Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Accurate system time on Windows staging hosts is essential for HTTPS TLS certificate validation and auditable change records. Virtual machines restored from old snapshots, lab hosts, and intermittently connected bastion servers often experience clock drift that causes `pgextwin list` or `pgextwin download` to fail TLS checks. This guide explains how to diagnose and prevent clock-related failures.

## 2. How Clock Drift Affects pgextwin Operations

- **HTTPS TLS validation (`list` / `download`)**: When the Windows system clock lags behind or runs ahead of a server certificate's validity window, Windows TLS validation rejects the connection before any catalog or package bytes are accepted.
- **Audit timestamp consistency**: Change logs and `pgextwin verify DIR --json` records become harder to correlate across staging hubs and isolated target servers when host clocks diverge.
- **Zero hidden time overrides**: `pgextwin` reads no external configuration files and no custom `PGEXTWIN_*` environment variables, and does not bypass OS TLS certificate validity checks.

## 3. Checking Windows Time Synchronization Before Staging

Before running a staging batch—especially after resuming a paused VM or snapshot—inspect the Windows Time (`w32tm`) service status and verify the current UTC timestamp:

```powershell
w32tm /query /status
(Get-Date).ToUniversalTime().ToString("o")
```

If the host clock is out of sync, coordinate with your Windows domain controller or authorized NTP source (`{{INTERNAL_NTP_POLICY}}`) to resynchronize time before running `pgextwin`.

## 4. Running Staging and Verification After Clock Sync

Once the system clock is accurate, execute the standard non-invasive workflow into a brand-new `--output DIR` inside an existing parent directory (ASCII letters, digits, `-`, `_` only; avoid Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\stage\pg17_x64_20261227 --json
pgextwin verify C:\stage\pg17_x64_20261227 --json
```

When the entire selection succeeds, `pgextwin` writes the completion receipt and signed `pgextwin.catalog.feed/v1` proof into `DIR`. For bulk downloads (`pgextwin download --all`), always pass explicit `--origin` and `--arch` flags (`standalone` tools are included only when no numeric `--pg MAJOR` `15`–`19` is selected).

## 5. Offline Verification on Isolated Hosts

On air-gapped or isolated Windows servers, confirm the local host clock is reasonably synchronized with your internal time source before running `pgextwin verify DIR --json` and recording the audit log. Remember that `pgextwin verify DIR` validates the entire directory without an architecture filter and requires no outbound internet connection.

## 6. Operational Checklist

- Check `w32tm /query /status` after every VM snapshot restore before running `pgextwin list` or `pgextwin download`.
- Never disable TLS certificate validation as a workaround for clock skew; fix the system clock instead.
- Record UTC timestamps alongside `pgextwin --version` and `pgextwin verify DIR --json` outputs.
- Use `pgextwin COMMAND --help` offline to review supported command flags.
