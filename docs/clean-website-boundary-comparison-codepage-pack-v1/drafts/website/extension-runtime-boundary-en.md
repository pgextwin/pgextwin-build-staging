# Extension Runtime Dependencies & Activation Boundary Checklist

Last updated: {{LAST_UPDATED_DATE}}

`pgextwin` intentionally stops at verified staging. Understanding where `pgextwin`'s responsibility ends and where Windows/PostgreSQL runtime activation begins helps DBAs avoid surprise startup or `CREATE EXTENSION` errors.

## What `pgextwin` Verifies Before Handoff

When you stage and verify an extension with `pgextwin`:

```powershell
pgextwin download NAME --pg 17 --arch x64 --output .\stage-pg17-x64-ext
pgextwin verify .\stage-pg17-x64-ext
```

`pgextwin` guarantees that:

- Every downloaded file was rechecked against its original bytes.
- The completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) were written only after the entire selection succeeded.
- No existing PostgreSQL directory, `postgresql.conf`, Windows service, or database schema was touched.

## Runtime Prerequisites Checked by the Operator

Before placing verified files into your PostgreSQL server and enabling an extension, review the upstream extension's own documentation for:

1. **Architecture and PostgreSQL major match**: Confirm the staged `--pg MAJOR` (`15`–`19`) and `--arch` (`x64` or `x86`) match your running PostgreSQL server binary.
2. **Windows runtime DLLs**: Confirm any required system runtimes (such as Microsoft Visual C++ Redistributable versions required by the upstream extension) are present on the target host.
3. **`shared_preload_libraries` requirements**: Some extensions must be listed in `postgresql.conf` and require a PostgreSQL service restart before `CREATE EXTENSION` will succeed.
4. **Extension dependency order**: Extensions that depend on other extensions (or core `contrib` modules) must have their prerequisites available first.

## Safe Activation Workflow

1. Run `pgextwin verify DIR` on the target host right before copying files.
2. Test placement and `CREATE EXTENSION` in a non-production PostgreSQL instance matching the same major version and architecture.
3. Only promote the verified directory to production after testing confirms clean startup and extension activation.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
