# Cross-Environment Artifact Promotion (Dev / Staging / Production)

Last updated: {{LAST_UPDATED_DATE}}

Running `pgextwin download` separately in development, staging, and production can pull newer catalog updates between environments. This guide explains how to stage once and promote the exact same verified directory across environments.

## Why Promote a Verified Directory Instead of Re-Downloading

When `pgextwin download` completes, it transfers and rechecks original bytes and writes both a completion receipt and a signed catalog feed proof (`pgextwin.catalog.feed/v1`) into `--output DIR` only if the entire selection succeeds. Promoting that immutable directory guarantees that production receives the exact bytes validated in development and staging.

## Step 1: Stage Once in a Dedicated Intake Environment

Create a brand-new staging directory name (ASCII letters, digits, `-`, and `_` inside an existing parent folder; no Windows reserved device names) and capture the selection you intend to promote:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json > selection-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output .\release-candidate-pg17-x64
```

Verify the directory immediately on the intake host before moving it into your artifact repository:

```powershell
pgextwin verify .\release-candidate-pg17-x64 --json
```

## Step 2: Store the Verified Bundle as Immutable

Archive or upload the entire `.\release-candidate-pg17-x64` directory—including its downloaded files, completion receipt, and signed feed proof—into your internal artifact store or read-only file share. Do not edit, rename, or omit files inside the directory after verification, because any change invalidates the receipt check.

## Step 3: Re-Verify at Each Promotion Gate

Before applying the bundle in Development, Staging, or Production, retrieve the archived directory and run `pgextwin verify DIR` on the target host (or jump box):

```powershell
pgextwin verify .\release-candidate-pg17-x64
```

`pgextwin verify DIR` validates the entire directory with no architecture filter. Remember that `pgextwin` never installs, upgrades, or uninstalls software and never modifies PostgreSQL or database state; your organization's deployment runbook performs the actual placement during each environment's approved change window.

## Handling Promotion Rejections

If validation fails in Staging or QA, do not overwrite the existing staging folder in place. Stage a brand-new `--output DIR` with a distinct folder name after reviewing {{RELEASE_NOTES_URL}}, verify it cleanly, and restart promotion from Development.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Release notes: {{RELEASE_NOTES_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
