# Windows Long Paths (`MAX_PATH`), OneDrive Sync & Reparse-Point Staging Rules

Last updated: {{LAST_UPDATED_DATE}}

Windows filesystem features such as legacy 260-character path limits (`MAX_PATH`), cloud-synced folders (OneDrive / SharePoint), and NTFS reparse points can interfere with binary staging and integrity checks if overlooked. This guide outlines safe local path practices for `pgextwin`.

## Keeping Parent Staging Paths Short

Always stage into a shallow, ASCII-only local NTFS root such as `C:\pgextwin-stage\` rather than deeply nested user profile directories:

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-stage\pg17-x64-01
pgextwin verify C:\pgextwin-stage\pg17-x64-01
```

Keeping the parent directory short leaves ample headroom below the traditional 260-character Windows path limit for nested files inside staged archives, and ensures downstream Windows tools that do not opt into long-path support can still read the directory cleanly.

## Avoiding Cloud-Synced Folders (OneDrive / Desktop / Documents)

Do **not** place `--output DIR` inside a OneDrive-synced folder (including Desktop or Documents when Known Folder Move is enabled):

- Cloud sync clients can lock newly written files during `pgextwin download`'s byte recheck.
- Files-On-Demand dehydration or sync conflict copies can alter directory contents after staging and cause `pgextwin verify DIR` to fail.

## Avoiding NTFS Junctions, Symlinks & Reserved Names

- Stage into a real local NTFS parent directory rather than a symbolic link or junction point.
- Ensure the new folder name passed to `--output DIR` uses only ASCII letters, digits, `-`, and `_`, and never uses Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
