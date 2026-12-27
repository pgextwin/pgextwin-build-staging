# Staging Directory Hygiene and Naming Rules

This guide documents the exact `--output DIR` naming constraints enforced by **pgextwin** and recommends clean folder layouts for teams managing repeated downloads on Windows.

## Mandatory `--output DIR` Constraints

Every `pgextwin download` invocation enforces strict path safety rules:

- **Existing parent directory**: The parent directory of `--output DIR` must already exist and be writable by the executing Windows user.
- **Brand-new leaf folder**: The target folder itself must **not** already exist; `pgextwin` never overwrites an existing staging directory.
- **Allowed characters**: The new folder name must contain only ASCII letters (`A`–`Z`, `a`–`z`), digits (`0`–`9`), hyphens (`-`), and underscores (`_`).
- **No Windows reserved device names**: Names such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, and `LPT1`–`LPT9` are prohibited.

## Recommended Naming Convention for Teams

Encode target metadata directly in the ASCII folder name so operators never confuse bundles across hosts:

```text
C:\pgextwin_stage\
  pg17_x64_central_20261227_01\
  pg16_x64_central_20261227_01\
  standalone_x64_20261227_01\
```

- Keep the parent path short to stay well within Windows path-length limits.
- Never mix packages for different PostgreSQL major versions in the same staging folder.

## Preserving Integrity After Download

- A completion receipt and signed feed proof are saved inside `DIR` only when the entire download selection succeeds.
- Do not add custom notes, edit files, or delete individual items inside a verified staging folder—any change invalidates `pgextwin verify DIR`.
- Delete incomplete folders from failed runs promptly once diagnostics are captured.

## Related Guides

- Release verification walkthrough: `{{RELEASE_VERIFICATION_WALKTHROUGH_URL}}`
- Resource management and storage planning: `{{RESOURCE_MANAGEMENT_GUIDE_URL}}`
- Multi-version PostgreSQL management on Windows: `{{MULTI_VERSION_PG_GUIDE_URL}}`
- Data retention and privacy operations: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
