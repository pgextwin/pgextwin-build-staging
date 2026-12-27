# SMB File Share & Internal Artifact Repository Staging

Last updated: {{LAST_UPDATED_DATE}}

Organizations running Windows Server fleets often publish verified `pgextwin` bundles on an internal SMB file share or read-only artifact repository. This guide outlines a reliable local-first staging and publishing pattern.

## Stage Locally on NTFS Before Publishing

Instead of pointing `pgextwin download --output DIR` directly at a remote network share, stage into a brand-new local NTFS directory first and verify it locally:

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-bundle01
pgextwin verify C:\staging\pg17-x64-bundle01 --json
```

Staging locally avoids transient SMB timeouts during byte rechecks and ensures the completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) are completely written before any consumer host can see the folder.

## Publishing Atomically to an SMB Share

Once local `pgextwin verify` succeeds:

1. Copy the entire verified folder—including its completion receipt and signed feed proof—into a new versioned directory on your SMB share (for example `\\fileserver\pgextwin\pg17-x64-bundle01`).
2. Set NTFS and share permissions on the published directory to **read-only** for consumer hosts so no client can accidentally modify or delete receipt files.
3. Never overwrite an active published folder in place; publish each new intake under a distinct folder name.

## Re-Verifying From Consumer Hosts

Before copying extension binaries onto a target PostgreSQL host, copy the bundle locally from the SMB share (or validate directly against the share) and run `pgextwin verify DIR`:

```powershell
pgextwin verify \\fileserver\pgextwin\pg17-x64-bundle01
```

`pgextwin verify DIR` checks the entire directory with no architecture filter, confirming that the SMB copy matches the original signed feed proof and completion receipt without requiring outbound internet access.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
