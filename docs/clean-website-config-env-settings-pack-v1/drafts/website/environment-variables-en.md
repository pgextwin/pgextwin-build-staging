# Environment Variables Guide

This guide explains how standard Windows and shell environment variables interact with **pgextwin**, and clarifies what is controlled by the operating system versus explicit CLI arguments.

## No Hidden CLI Override Variables Required

Under the `pgextwin` CLI 1.0 contract, command behavior is governed by explicit command-line flags (`--query`, `--origin`, `--pg`, `--arch`, `--category`, `--output`, `--all`, and `--json`) rather than custom environment variables. This prevents accidental cross-version or cross-architecture downloads when the same shell session is reused across multiple PostgreSQL instances.

## Standard Windows and Shell Environment Factors

While `pgextwin` relies on explicit flags for selection and verification, standard operating system and shell settings still affect execution:

- **`PATH`**: Add the directory containing the `pgextwin` executable to `PATH` (or invoke it by full path) so scripts resolve the intended binary version. Confirm with `pgextwin --version`.
- **Network and proxy settings**: Standard Windows HTTP/HTTPS proxy settings and corporate TLS trust stores govern outbound HTTPS access when fetching the signed catalog feed and package bytes.
- **Console encoding**: When piping `--json` output in Windows PowerShell or Command Prompt, ensure UTF-8 output handling is configured in your shell or script so JSON parsing remains consistent.
- **File system permissions and working directory**: The user account running `pgextwin download` needs write permission to the existing parent directory of `--output DIR`, and `pgextwin verify DIR` needs read permission across the entire target directory.

## Separation from PostgreSQL Environment Variables

Standard PostgreSQL client variables (such as `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, or `PGDATA`) are **not** read or modified by `pgextwin`. Because `pgextwin` never connects to a PostgreSQL server or alters local data directories, you can safely run `list`, `download`, and `verify` in shells that have PostgreSQL variables set without risking unintended database changes.

## Related Guides

- Configuration principles and automation patterns: `{{CONFIGURATION_GUIDE_URL}}`
- Complete CLI option and constraint reference: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- Troubleshooting network and path issues: `{{TROUBLESHOOTING_GUIDE_URL}}`
