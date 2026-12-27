# Incident Response Guide

This guide outlines how users and operations teams should triage, contain, and report incidents involving **pgextwin** downloads, verification failures, distribution channels, or suspected security issues.

## Incident Categories

Classify the issue before taking corrective action:

- **Integrity or Verification Failure**: `pgextwin verify <DIR>` reports a mismatch, missing receipt, or invalid signed feed proof. Treat the directory as untrusted and stop deployment immediately.
- **Download or Feed Availability Issue**: `pgextwin list` or `pgextwin download` fails due to network errors, upstream availability, or interrupted transfers. Remember that receipts and signed feed proofs are written only when the entire selection succeeds.
- **Security Concern or Vulnerability**: Suspected tampering, compromised artifacts, or security defects. Do not disclose details in public issue trackers; follow `{{SECURITY_POLICY_URL}}`.
- **PostgreSQL or Upstream Extension Runtime Issue**: Crashes, SQL errors, or behavior regressions after an administrator deploys an extension into PostgreSQL. Because `pgextwin` does not modify PostgreSQL or databases, handle database recovery through your organization's backup and rollback procedures.

## Initial Triage and Containment

1. **Stop rollout immediately**
   Do not copy files from a staging directory that failed `pgextwin verify` or completed only partially.

2. **Preserve forensic evidence**
   Keep the affected staging directory read-only or isolated while capturing diagnostics. Do not overwrite it in place.

3. **Collect minimal, reproducible diagnostics**
   Record the following facts without sharing secrets, credentials, or private database data:
   - Output of `pgextwin --version`
   - Exact command line invoked (redacting any internal hostnames or paths)
   - `--json` output and exit code from `pgextwin list`, `pgextwin download`, or `pgextwin verify`
   - Target Windows architecture (`x64` or `x86`) and PostgreSQL major version (`15`–`19`)

4. **Re-test into a brand-new staging directory**
   If the failure appears transient (such as a network timeout), retry `pgextwin download` into a **new** folder name and run `pgextwin verify <NEW_DIR> --json`.

## Reporting and Escalation Channels

- **Security-sensitive findings**: Report privately via `{{SECURITY_POLICY_URL}}`.
- **Non-security defects or feed/package mismatches**: Check `{{TROUBLESHOOTING_GUIDE_URL}}` and `{{RELEASE_NOTES_URL}}` first, then open a report using the channels listed in `{{SUPPORT_GUIDE_URL}}` or `{{ISSUE_TRACKER_URL}}`.
- **Catalog holds**: If a package or license status is under review or marked `HOLD`, wait for an updated signed feed entry rather than substituting unverified binaries.

## Recovery and Post-Incident Review

- Restore database or host state using your verified backup and recovery runbooks (see `{{BACKUP_RECOVERY_GUIDE_URL}}`).
- Discard quarantined or partial staging directories once diagnostics are no longer needed.
- Update internal operational checklists in `{{OPERATIONS_RUNBOOK_URL}}` with any newly discovered environmental constraints or proxy rules.
