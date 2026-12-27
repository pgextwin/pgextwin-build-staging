# Release Verification and Checksum Audit Walkthrough

This end-to-end walkthrough guides Windows administrators and security reviewers through verifying a **pgextwin** staging bundle from initial catalog inspection to independent whole-directory verification.

## Step 1: Confirm the CLI Binary and Contract

Start every verification session by recording the exact CLI version:

```powershell
pgextwin --version
```

Confirm that only supported CLI 1.0 commands (`list`, `download`, `verify`, `COMMAND --help`, `--version`) are used and that no database or service mutation occurs during staging.

## Step 2: Inspect the Signed Catalog Entry

Query the signed catalog feed (`pgextwin.catalog.feed/v1`) for your exact target PostgreSQL major version (`15`–`19`) and architecture (`x64` or `x86`):

```powershell
pgextwin list --pg 17 --arch x64 --origin central --json
```

## Step 3: Stage into a Fresh Directory

Download into a brand-new ASCII folder inside an existing parent directory:

```powershell
pgextwin download <NAME> --pg 17 --arch x64 --output .\audit_pg17_x64 --json
```

During download, `pgextwin` transfers and rechecks original bytes. The completion receipt and signed feed proof are saved into `.\audit_pg17_x64` only if the entire selection succeeds.

## Step 4: Run Independent Whole-Directory Verification

Verify the entire staging directory before handing it to deployment teams:

```powershell
pgextwin verify .\audit_pg17_x64 --json
```

- `pgextwin verify` checks the entire directory with **no architecture filter**.
- Proceed only when exit code `0` is returned. If verification fails, quarantine the directory immediately and follow `{{INCIDENT_RESPONSE_GUIDE_URL}}`.

## Related Guides

- Signed feed, receipts, and proof format: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- Supply-chain and audit verification: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Staging directory hygiene and naming rules: `{{STAGING_HYGIENE_GUIDE_URL}}`
- Incident response guide: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
