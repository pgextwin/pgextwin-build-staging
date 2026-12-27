# Verify Guide

This guide explains how to verify a downloaded `pgextwin` output folder before deploying any files to your PostgreSQL server.

> **Read-Only Guarantee:** `pgextwin verify` inspects local files only. It never modifies downloaded files, PostgreSQL binaries, configuration files, or databases.

## 1. Run Directory Verification

Pass the output folder created by `pgextwin download` to `pgextwin verify`:

```powershell
pgextwin verify DIR [--json]
```

- `DIR` is the output directory produced by a completed `pgextwin download` run.
- `--json` emits structured verification output suitable for CI/CD logs and automated checks.
- `pgextwin verify DIR` checks the **entire directory** with **no architecture filter**.

## 2. What Is Verified

When a `pgextwin download` selection succeeds completely, `pgextwin` saves both a receipt and a signed feed proof into `DIR`. Running `pgextwin verify DIR` validates:

1. **Signed feed proof**: Confirms the saved catalog proof against the signed feed contract (`{{SIGNED_FEED_DOC_URL}}`).
2. **Receipt integrity**: Confirms the expected package files recorded in the receipt are present.
3. **Original file bytes**: Rechecks every downloaded file's bytes against the verified metadata so corruption, truncation, or tampering is detected before deployment.

## 3. Handling Verification Failures

If `pgextwin verify DIR` reports any failure (for example, a missing receipt from an interrupted download, a modified file, or a hash/signature mismatch):

1. **Do not deploy** files from that directory into your PostgreSQL installation.
2. Re-run `pgextwin download` into a **new** output folder (`--output NEW_DIR`) following the `--output` naming rules.
3. Run `pgextwin verify NEW_DIR` again and confirm it passes before proceeding.

For common error messages and network/proxy checks, see the Troubleshooting Guide (`{{TROUBLESHOOTING_URL}}`) and FAQ (`{{FAQ_URL}}`).
