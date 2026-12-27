# Frequently Asked Questions (FAQ) — pgextwin

[日本語](faq-ja.md)

> Draft for Phase B public cutover (`{{SITE}}en/faq/`).

## General

### What is pgextwin?
pgextwin is an unofficial Windows x64 catalog, build pipeline (`pgextwin/build`), and standalone CLI (`pgextwin/catalog`) that helps you locate, download, and verify PostgreSQL 15–19 extensions with SHA-256 checksums, provenance, and preserved upstream licenses.

### Which PostgreSQL versions are supported?
Windows x64 builds of PostgreSQL **15, 16, 17, 18, and 19**. Because PostgreSQL extension binaries are major-version-specific, always match `--pg MAJOR` to your installed server.

### Does `pgextwin` modify my PostgreSQL installation or database?
No. By design (`tools/registry-v1/README.md`), no `pgextwin` command installs files into Program Files or alters any database. The CLI downloads and verifies original bytes with signed catalog proofs so you retain full control over deployment.

## Packages & Licensing

### What is the difference between `central`, `external`, and `standalone` origins?
- **`central`**: Windows x64 extension packages built and tested in `pgextwin/build`.
- **`external`**: Original archives supplied directly by external upstream providers, indexed and integrity-checked via the signed catalog.
- **`standalone`**: Standalone tools not tied to a single PostgreSQL major version (selected only when no numeric `--pg MAJOR` is specified).

### Why are some well-known extensions listed under "Non-included"?
29 reviewed items are explicitly documented under **Non-included** (with factual reasons and official upstream links) when redistribution licenses, bundled dependency notices, or Windows binary terms cannot be established cleanly.

### How are licenses handled?
Original pgextwin tooling and documentation use the PostgreSQL License. Every packaged extension, bundled library, and upstream-derived patch retains its own license and third-party notices inside the archive.
