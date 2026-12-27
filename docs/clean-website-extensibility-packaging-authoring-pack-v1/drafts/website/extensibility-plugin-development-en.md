# Extensibility and Plugin Development Guide

This guide explains how **pgextwin** is extended in Windows automation workflows today and clarifies the boundary around CLI plugins under the CLI 1.0 contract.

## Composition Over In-Process Plugins (CLI 1.0 Boundary)

Under the **pgextwin** CLI 1.0 contract, the CLI binary does **not** include an in-process plugin loader, dynamic hook API, or plugin subcommand (`list`, `download`, `verify`, `COMMAND --help`, and `--version` are the only supported commands). Whether a future major release will introduce an official CLI plugin API is currently **unconfirmed**.

Instead of loading third-party code inside the verification tool, `pgextwin` is designed to be composed safely by external scripts and orchestration tools:

- **Structured `--json` output**: `pgextwin list`, `pgextwin download`, and `pgextwin verify` emit machine-readable JSON so PowerShell, Python, .NET, or CI wrappers can inspect results deterministically.
- **Strict exit-status gating**: External wrappers rely on exit code `0` vs. non-zero to decide whether to proceed to organization-specific deployment steps.
- **Non-invasive isolation**: Keeping deployment, service restarts, and SQL execution outside `pgextwin` preserves the integrity guarantee of `pgextwin verify DIR`.

## Building Safe External Wrappers

When writing an internal wrapper or helper tool around `pgextwin`:

1. Invoke `pgextwin` explicitly with deterministic flags (`--origin`, `--pg`, `--arch`, `--output`, `--json`).
2. Generate a brand-new ASCII folder name (`-`, `_`, letters, digits; no Windows reserved device names) inside an existing parent directory for each `--output DIR`.
3. Run `pgextwin verify <DIR> --json` and halt immediately on any non-zero exit code.
4. Keep custom post-verification steps (such as copying files to a PostgreSQL instance or logging to an internal ticketing system) in your own audited wrapper rather than modifying the staging directory.

## Related Guides

- PowerShell and shell integration patterns: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- Exit status and JSON output contract: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- Custom extension packaging overview: `{{CUSTOM_PACKAGING_GUIDE_URL}}`
- Extension authoring guide for Windows: `{{EXTENSION_AUTHORING_GUIDE_URL}}`
