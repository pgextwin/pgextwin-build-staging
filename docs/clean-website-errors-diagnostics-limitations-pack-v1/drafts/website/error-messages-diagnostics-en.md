# Error Messages and Diagnostics Guide

This guide explains common error categories returned by **pgextwin**, how to interpret validation and verification failures, and what diagnostic details to collect before escalating an issue.

## Argument and Selection Validation Errors

Most command-line errors occur before any network transfer begins when options violate the CLI 1.0 contract:

- **Missing or invalid `--pg MAJOR`**: Single PostgreSQL-bound downloads (`pgextwin download NAME`) require a numeric PostgreSQL major version (`15`–`19`). Standalone tools are included only when no numeric major version is selected.
- **Missing required flags for bulk downloads**: `pgextwin download --all` requires explicit `--origin` (`central`, `external`, `standalone`, or `all`) and `--arch` (`x64`, `x86`, or `all`).
- **Invalid `--output DIR` path**: The output path must be a brand-new folder name composed of ASCII letters, digits, hyphens (`-`), or underscores (`_`) inside an existing parent directory, and must not use Windows reserved device names.
- **Unsupported command**: `pgextwin` only supports `list`, `download`, `verify`, `COMMAND --help`, and `--version`. It intentionally rejects invasive commands that would modify PostgreSQL or install software.

## Download and Verification Errors

- **Interrupted or partial download**: Every download transfers and rechecks original bytes. If any item in a selection fails, the receipt and signed feed proof are not written into `DIR`. Discard the incomplete directory and retry using a new folder name.
- **Verification mismatch (`pgextwin verify DIR`)**: Indicates a missing receipt, invalid signed feed proof, or altered/missing file inside `DIR`. Stop immediately, quarantine the directory, and do not copy files into PostgreSQL.
- **Catalog or package unavailable**: A package may be absent for a given PostgreSQL major version or architecture, or held pending build or license review (`HOLD`). Confirm availability with `pgextwin list --pg <MAJOR> --arch <ARCH> --json`.

## Collecting Reproducible Diagnostics

Before opening a report, gather the following minimal information (excluding secrets or private database data):

1. Exact CLI version from `pgextwin --version`.
2. Full command line invoked (with internal paths redacted).
3. Exit status and `--json` output from the failing command.
4. Target Windows architecture (`x64` or `x86`) and PostgreSQL major version (`15`–`19`).

## Related Guides

- Exit status and machine-readable JSON output: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- Known limitations and Windows platform constraints: `{{KNOWN_LIMITATIONS_GUIDE_URL}}`
- General troubleshooting and FAQ: `{{TROUBLESHOOTING_GUIDE_URL}}`
- Incident response for verification failures: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
