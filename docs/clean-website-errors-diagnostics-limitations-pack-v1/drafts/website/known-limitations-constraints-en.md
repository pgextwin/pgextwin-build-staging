# Known Limitations and Platform Constraints

This guide documents intentional design boundaries and Windows-specific platform constraints in **pgextwin** so administrators can plan deployments accurately.

## Intentional Non-Invasive Design Boundaries

- **No installation or database mutation**: `pgextwin` never installs, upgrades, or uninstalls packages, never edits `postgresql.conf`, never restarts Windows services, and never connects to PostgreSQL databases.
- **No partial completion receipts**: If a multi-package download fails partway through, no completion receipt or signed feed proof is written. Re-run into a fresh staging directory.
- **No architecture filter on `verify`**: `pgextwin verify DIR` always validates the entire directory to guarantee bundle-wide integrity.

## Windows File System and Naming Constraints

- **Fresh ASCII output folders**: `--output DIR` must point to a new folder name using only ASCII letters, digits, hyphens (`-`), and underscores (`_`) inside an existing parent directory.
- **Windows reserved device names prohibited**: Folder names such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, and `LPT1`–`LPT9` are disallowed.
- **Path length and permissions**: Keep staging parent paths short to avoid Windows path-length limits, and ensure the executing account has write access to the parent directory during `download` and read access during `verify`.

## PostgreSQL Version and Catalog Scope Constraints

- **Strict major-version matching**: Single PostgreSQL-bound extensions require an explicit numeric `--pg MAJOR` (`15`–`19`). Binaries built for one PostgreSQL major version are not interchangeable across other major versions.
- **Standalone tool selection**: `standalone` tools are included only when no numeric PostgreSQL major version is selected.
- **Catalog holds and exclusions**: Extensions that fail build/smoke checks, lack clear license verification, or are incompatible with Windows are held (`HOLD`) or excluded rather than published unverified.

## Related Guides

- Error messages and diagnostic steps: `{{ERROR_MESSAGES_GUIDE_URL}}`
- Exit status and JSON output: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- Licensing and hold policy: `{{LICENSING_GUIDE_URL}}`
- Versioning and deprecation policy: `{{DEPRECATION_POLICY_URL}}`
