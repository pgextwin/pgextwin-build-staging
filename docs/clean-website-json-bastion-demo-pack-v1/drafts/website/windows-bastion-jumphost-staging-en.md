# Windows Bastion & Jump-Host Staging Workflow Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Architecture Role

In segmented enterprise networks, PostgreSQL database servers rarely have direct outbound internet access. Instead, operators stage extension packages on a hardened Windows bastion (jump host) and transfer verified artifacts into the isolated database zone. This guide explains how to run `pgextwin` cleanly in a bastion workflow.

## 2. Why pgextwin Suits Hardened Jump Hosts

- **Zero-install, zero-daemon footprint**: `pgextwin` runs as a standalone executable without installing Windows services, modifying the Windows Registry, or touching any PostgreSQL installation.
- **No persistent side state**: Because `pgextwin` does not read external configuration files or custom `PGEXTWIN_*` environment variables, multiple operators sharing a jump host cannot accidentally inherit another operator's hidden CLI settings.
- **Self-contained handoff directory**: Every successful `pgextwin download` writes the downloaded binaries, completion receipt, and signed `pgextwin.catalog.feed/v1` proof into a single brand-new `--output DIR`.

## 3. Staging on the Bastion Host

Create a ticket-scoped brand-new output directory inside an existing staging root (ASCII letters, digits, `-`, `_` only; avoid Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\bastion_stage\chg_20261227_pg17_x64 --json
pgextwin verify D:\bastion_stage\chg_20261227_pg17_x64 --json
```

For bulk staging on the bastion, always pass explicit `--origin` and `--arch` flags with `pgextwin download --all`. When standalone tools are required, omit any numeric `--pg MAJOR` (`15`–`19`) by using `--pg all` with `--origin standalone`.

## 4. Crossing the Network Boundary Safely

1. **Verify before transfer**: Do not copy any staging directory off the bastion until `pgextwin verify DIR --json` succeeds.
2. **Preserve directory contents verbatim**: Transfer the entire `DIR` intact (including the completion receipt and signed feed proof) through your approved bastion transfer channel (`{{BASTION_TRANSFER_CHANNEL}}`).
3. **Re-verify inside the target zone**: Once the folder arrives in the isolated internal zone, run `pgextwin verify DIR --json` again offline to confirm zero corruption or truncation during transit. Because `pgextwin verify DIR` validates the entire directory without an architecture filter, any missing or altered file is detected immediately.

## 5. Bastion Session Hygiene and Teardown

Shared jump hosts should not accumulate stale staging directories:

- Archive the `pgextwin --version` string and both pre-transfer and post-transfer `pgextwin verify DIR --json` outputs in your change ticket (`{{CHANGE_TICKET_SYSTEM}}`).
- Remove the temporary bastion staging folder once the internal zone confirms successful offline verification.
- Use `pgextwin COMMAND --help` directly on the bastion whenever operators need to confirm command syntax without leaving the jump-host session.

## 6. Operator Checklist

- Confirm `pgextwin.exe` on the bastion matches the approved release binary.
- Use a unique brand-new `--output DIR` per change ticket.
- Require passing `pgextwin verify DIR --json` both before leaving the bastion and after arrival in the isolated zone.
- Clean up bastion staging directories after handoff confirmation.
