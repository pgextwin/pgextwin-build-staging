# Community Office Hours & Webinar Runbook

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Format

Community office hours and live webinars give Windows PostgreSQL users a recurring space to watch real `pgextwin` workflows, ask operational questions, and share feedback. This runbook standardizes preparation, live screen-sharing hygiene, Q&A handling, and post-session publishing so hosts can run smooth sessions in English or Japanese.

## 2. Pre-Session Checklist (T-48 Hours to T-15 Minutes)

1. **Confirm event logistics**: Verify the registration link (`{{WEBINAR_PLATFORM_URL}}`), session time zone, host/co-host roles, and recording disclosure notice.
2. **Prepare a clean Windows demo profile**: Use a dedicated non-admin Windows profile with a short ASCII staging root (for example, `C:\webinar_stage\`) and large terminal fonts for screen sharing.
3. **Verify CLI binary and pre-staged fallback**: Run `pgextwin --version` and stage one verified fallback directory ahead of time so offline `pgextwin verify DIR` demos succeed even if live network latency spikes:

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\webinar_stage\fallback_pg17_x64 --json
pgextwin verify C:\webinar_stage\fallback_pg17_x64 --json
```

## 3. Recommended 45-Minute Session Agenda

- **00–05 min — Welcome & Scope**: State the active `pgextwin --version` and clarify the non-invasive boundary (`pgextwin` lists, downloads, and verifies packages without mutating PostgreSQL installations or the Windows Registry).
- **05–20 min — Live Walkthrough**: Demonstrate `pgextwin list`, `pgextwin download` into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), and `pgextwin verify DIR --json` confirming the completion receipt and signed `pgextwin.catalog.feed/v1` proof.
- **20–40 min — Open Q&A**: Answer attendee questions on `--origin` (`central`, `external`, `standalone`, `all`), `--category` (`extensions`, `spatial`, `tools`, `drivers`), PostgreSQL majors (`15`–`19`), and `x64`/`x86` selection.
- **40–45 min — Next Steps**: Point attendees to `{{SITE_BASE_URL}}` and `pgextwin COMMAND --help` for offline flag reference.

## 4. Screen-Sharing and Privacy Hygiene

- Close unrelated browser tabs, messaging apps, and notifications before sharing your screen.
- Because `pgextwin` reads no external configuration files and no custom `PGEXTWIN_*` environment variables, you can run commands cleanly without exposing private environment variables.
- Remind attendees not to paste confidential hostnames, credentials, or internal IP addresses into public webinar chat.

## 5. Handling Unconfirmed Questions Accurately

When an attendee asks about an unannounced release date, unsupported CLI subcommand, or future roadmap item:

1. State clearly what the verified CLI 1.0 contract supports today (`list`, `download`, `verify`, `--version`, `COMMAND --help`).
2. Log the question as a follow-up note (`{{COMMUNITY_NOTES_CHANNEL}}`) rather than guessing or promising unconfirmed dates or features.

## 6. Post-Session Follow-Up

Publish a concise written summary (date, active `pgextwin --version`, demonstrated commands, and anonymized Q&A highlights) to `{{COMMUNITY_NOTES_CHANNEL}}`, and remove temporary `C:\webinar_stage\` directories after verifying any recording artifacts.
