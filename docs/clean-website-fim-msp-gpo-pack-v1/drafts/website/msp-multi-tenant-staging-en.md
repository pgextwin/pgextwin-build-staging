# MSP & Multi-Client Staging Isolation Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Audience

This guide is designed for Managed Service Providers (MSPs) and shared database operations teams that stage Windows PostgreSQL extensions on behalf of multiple clients. It outlines how to keep client artifacts, verification proofs, and operational logs strictly separated when using `pgextwin`.

## 2. Isolation Principles

`pgextwin` is non-invasive and stateless across runs: it does not maintain a shared global cache, does not read external configuration files, and does not use custom `PGEXTWIN_*` environment variables. Each invocation writes only to the explicit `--output DIR` you pass, which makes per-client directory isolation straightforward.

- **One client, one parent root**: Provision a dedicated parent directory per client (for example, `D:\staging\client_alpha\`, `D:\staging\client_beta\`) with NTFS ACLs scoped to the service account or operator group authorized for that client.
- **Brand-new folder per batch**: Because `--output DIR` must be a brand-new folder name inside an existing parent directory (ASCII letters, digits, `-`, `_`; no Windows reserved device names), each client request naturally produces an immutable batch directory.
- **Independent verification artifacts**: Every successful batch contains its own completion receipt and signed `pgextwin.catalog.feed/v1` proof inside `DIR`, eliminating cross-client evidence mixing.

## 3. Recommended Directory Naming Convention

Adopt a deterministic naming pattern that encodes the client identifier, PostgreSQL major version (`15`–`19`), architecture (`x64` or `x86`), and batch sequence:

```text
D:\staging\<client_id>\pg<major>_<arch>_<batch_id>
```

Example for a client targeting PostgreSQL 17 on `x64`:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output D:\staging\client_alpha\pg17_x64_20261227_01 --json
pgextwin verify D:\staging\client_alpha\pg17_x64_20261227_01 --json
```

When staging standalone tools that are not bound to a PostgreSQL major version, remember that `standalone` items are included only when no numeric `--pg MAJOR` is selected (for example, `--origin standalone --pg all --arch x64`).

## 4. Preventing Cross-Client Contamination

1. **Separate operator sessions or credentials**: Avoid running commands for two clients in the same unlogged interactive shell; capture command transcripts and `--json` outputs into each client's dedicated evidence repository (`{{CLIENT_EVIDENCE_STORE}}`).
2. **No shared mutable staging folders**: Never copy or merge files between two clients' staging directories. If two clients need the same extension, run `pgextwin download` separately into each client's own `--output DIR` so each client receives an independent, self-verifiable receipt and feed proof.
3. **Explicit scope flags on bulk downloads**: Always pass explicit `--origin` and `--arch` values when using `pgextwin download --all`, and review `pgextwin list --json` first to confirm the exact package set before downloading.

## 5. Per-Client Verification and Handoff

Before transferring staged artifacts to a client environment:

- Run `pgextwin verify DIR --json` inside the client's staging root and store the JSON result with the handoff record.
- Confirm `pgextwin verify DIR` validates the entire directory (it does not apply an architecture filter) and passes with zero errors.
- Record the CLI version via `pgextwin --version` in the client's change log so audits can trace which CLI release produced the staged directory.

## 6. Decommissioning Client Staging Data

When a client engagement concludes or a staged batch is superseded, remove only that client's dedicated parent or batch folder according to your contractual retention schedule (`{{RETENTION_POLICY_REF}}`). Because `pgextwin` leaves no shared database or system-wide registry state behind, deleting the client's staging directory cleanly removes all staged artifacts for that client.
