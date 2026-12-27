# Conference Booth & Demo Station Operations Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Event Readiness

Technical conferences, PostgreSQL community days, and exhibition booths often suffer from congested venue Wi-Fi and shared demonstration laptops. This guide explains how presenters and booth staff can prepare a reliable, repeatable Windows demo station for showcasing `pgextwin` both online and offline.

## 2. Pre-Staging an Offline Fallback Bundle

Never rely exclusively on venue internet during a live demo. Before traveling to the event, stage and verify a reference directory on the demo workstation:

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\demo_stage\pre_staged_pg17_x64 --json
pgextwin verify C:\demo_stage\pre_staged_pg17_x64 --json
```

Keep `C:\demo_stage\pre_staged_pg17_x64` read-only so you can demonstrate `pgextwin verify C:\demo_stage\pre_staged_pg17_x64` offline at any time, even if conference Wi-Fi drops completely. The directory contains the downloaded package files, completion receipt, and signed `pgextwin.catalog.feed/v1` proof.

## 3. Running Live Visitor Demonstrations

When venue connectivity is available, demonstrate the full three-step non-invasive workflow (`list` → `download` → `verify`) using a fresh `--output DIR` for each visitor session:

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\demo_stage\live_demo_01
pgextwin verify C:\demo_stage\live_demo_01
```

- **Unique folder per run**: Because `--output DIR` must be a brand-new folder name inside an existing parent directory (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), increment the suffix (`live_demo_01`, `live_demo_02`, ...) or clear temporary live folders between visitors.
- **Safe to show on shared screens**: `pgextwin` reads no external config files and no custom `PGEXTWIN_*` environment variables, reducing the risk of accidentally displaying private environment secrets on a booth monitor.
- **Quick command reference**: Use `pgextwin COMMAND --help` on screen to show available `--origin` (`central`, `external`, `standalone`, `all`), `--category` (`extensions`, `spatial`, `tools`, `drivers`), `--pg` (`15`–`19` or `all`), and `--arch` (`x64`, `x86`, `all`) options.

## 4. Demonstrating Tamper Detection Safely

Booth visitors frequently ask how offline integrity verification works. To show tamper detection without modifying your read-only golden folder:

1. Copy `C:\demo_stage\pre_staged_pg17_x64` to a throwaway folder such as `C:\demo_stage\tamper_test_01`.
2. Run `pgextwin verify C:\demo_stage\tamper_test_01` to show it passes initially.
3. Modify or remove one file inside `tamper_test_01`, then run `pgextwin verify C:\demo_stage\tamper_test_01` again to demonstrate that `pgextwin verify` checks the entire directory and flags the discrepancy.
4. Delete `C:\demo_stage\tamper_test_01` immediately afterward.

## 5. Display and Accessibility Tips for Booth Monitors

- Increase terminal font size so command lines and `--json` output remain legible from two meters away.
- Keep directory paths short (`C:\demo_stage\...`) so commands do not wrap awkwardly across multiple lines on a projector or booth display.
- Direct attendees to the official public documentation URL (`{{SITE_BASE_URL}}`) or printed QR handout (`{{BOOTH_HANDOUT_REF}}`) for full reference details.

## 6. Post-Event Teardown

Because `pgextwin` does not modify PostgreSQL installations, Windows services, or the Windows Registry, cleaning up a rented or shared demo laptop after the conference requires only removing the `C:\demo_stage\` folder and the `pgextwin.exe` binary.
