# Signed Feed, Receipts, and Proof Format Guide

This guide explains how **pgextwin** protects catalog metadata and downloaded Windows binaries using a signed catalog feed envelope, completion receipts, and whole-directory verification.

## Signed Catalog Feed Envelope

- **Format identifier**: The catalog feed uses `pgextwin.catalog.feed/v1`.
- **Exact-byte preservation**: The published distribution envelope carries the exact signed catalog feed bytes so JSON reformatting or transit tampering is detected during verification.
- **Trust root and refresh policy**: Trust root validity and refresh cadence are verified before every public release (public endpoint URL to be confirmed at post-G1 release: `{{PUBLIC_FEED_ENDPOINT_URL}}`).

## Completion Receipts and Signed Feed Proofs

When you run `pgextwin download ... --output <DIR> --json`:

1. `pgextwin` transfers and rechecks the original bytes of every selected artifact.
2. Only when the **entire** selection succeeds does `pgextwin` write the completion receipt and the signed feed proof into `<DIR>`.
3. If a download is interrupted or any selected item fails, no completion receipt is saved—discard the partial directory and retry into a brand-new folder name.

## Offline Whole-Directory Verification (`pgextwin verify`)

```powershell
pgextwin verify .\stage_pg17_x64 --json
```

- `pgextwin verify DIR` checks the entire directory with **no architecture filter**, validating the downloaded artifacts against the saved receipt and signed feed proof.
- Do not modify, rename, or remove files inside `<DIR>` before verification or offline transfer.
- `pgextwin verify` is strictly read-only and non-invasive: it never installs software or modifies PostgreSQL.

## Related Guides

- Supply-chain and audit evidence checklist: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Offline and air-gapped transfer workflow: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- Incident response for verification mismatches: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
- Catalog origins and categories: `{{CATALOG_ORIGINS_GUIDE_URL}}`
