# pgextwin build

> Draft for Phase B public cutover of `pgextwin/build` (ID `1512723678`, baseline `01b8be6266b5054ec5f5f695828309f8c1e22beb`). Keep private-preview cautions until Phase B cutover completes.

Build and verify selected PostgreSQL 15–19 extensions on Windows x64. Choose a package matching your PostgreSQL major version and verify its SHA-256 checksum and available provenance before installation.

## Where to Start

- **Catalog & installation guides**: [pgextwin Catalog]({{SITE}}en/)
- **Published central packages**: [GitHub Releases](https://github.com/pgextwin/build/releases)
- **CLI & signed catalog verification**: See `pgextwin/catalog` (`list`, `download`, `verify`, `install`)

## Scope & Verification

- **Target platform**: Windows x64 (`PostgreSQL 15, 16, 17, 18, 19`)
- **Per-package verification**: Every distributed central archive includes a SHA-256 checksum, license files, and third-party notices.
- **Upstream stewardship**: Upstream projects maintain the extensions themselves; pgextwin packages and tests Windows x64 builds without altering upstream license terms.

## License

Original pgextwin build tooling and documentation are licensed under the [PostgreSQL License](LICENSE). Third-party extensions, bundled libraries, patches containing upstream code, and their notices retain their own terms. See [third-party notices](THIRD-PARTY-NOTICES.md).

[日本語](README_ja.md)
