# Maintenance Guide

This guide covers planned maintenance practices for Windows hosts and staging repositories that rely on **pgextwin** artifacts across PostgreSQL updates, routine refreshes, and package lifecycle transitions.

## Maintenance Principles

- **Fresh directory per maintenance cycle**: Never overwrite an existing staging folder. Create a new ASCII folder name (letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory for every maintenance window.
- **Exact major-version alignment**: Always match `--pg MAJOR` (`15`–`19`) to the exact target PostgreSQL major version. Keep standalone tools separate by omitting the numeric major flag when querying or downloading standalone utilities.
- **Verification before change windows**: Complete `pgextwin download` and `pgextwin verify <DIR> --json` ahead of the maintenance window so that network or feed checks do not block production cutovers.
- **Non-invasive separation**: Because `pgextwin` never installs, upgrades, or uninstalls packages or touches PostgreSQL, keep database backup, extension upgrade SQL, and service restart steps in your dedicated PostgreSQL maintenance plan.

## Maintenance Window Checklist

### Before the Window

1. Confirm a verified PostgreSQL backup and rollback plan (see `{{BACKUP_RECOVERY_GUIDE_URL}}`).
2. Review `{{CHANGELOG_URL}}`, `{{VERSIONING_POLICY_URL}}`, and `{{DEPRECATION_POLICY_URL}}` for relevant changes.
3. Run `pgextwin list --pg <MAJOR> --arch <ARCH> --json` to confirm target availability and origin (`central`, `external`, `standalone`).
4. Download artifacts into a new dated staging folder and run `pgextwin verify <DIR> --json` until it passes cleanly.

### During the Window

1. Confirm the verified staging bundle matches the planned PostgreSQL major version and architecture.
2. Execute your organization's documented Windows file-deployment and PostgreSQL maintenance steps.
3. Run post-change smoke checks on the database according to your internal verification plan.

### After the Window

1. Archive the `--json` logs and staging receipt with your change ticket.
2. Retain or purge older staging directories according to your organization's retention policy.

## Handling Deprecations and Lifecycle Changes

- Track PostgreSQL major-version lifecycle milestones and deprecation notices in `{{DEPRECATION_POLICY_URL}}`.
- When preparing a PostgreSQL major-version upgrade, stage and verify artifacts for the target `--pg MAJOR` in a separate directory well before cutover.
- If a previously used extension is no longer listed or is held pending upstream or license review, consult `{{LICENSING_GUIDE_URL}}` and `{{RELEASE_NOTES_URL}}` before deciding on a replacement or deferring the upgrade.

## Related Guides

- Day-to-day execution steps: `{{OPERATIONS_RUNBOOK_URL}}`
- Failure triage and recovery escalation: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
- Release versioning and compatibility policies: `{{VERSIONING_POLICY_URL}}`
