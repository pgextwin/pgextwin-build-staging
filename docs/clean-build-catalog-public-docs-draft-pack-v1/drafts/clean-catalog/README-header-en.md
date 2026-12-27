# pgextwin Catalog

> Draft header/overview for Phase B public cutover of `pgextwin/catalog` (ID `1512723737`, baseline `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`). Preserve the verified `## Non-included` (29 items) section below this header verbatim.

Catalog and command-line tools for locating, verifying, and installing PostgreSQL 15–19 extension archives on Windows x64. [日本語](README_ja.md)

## Overview

- **Website**: [pgextwin Catalog]({{SITE}}en/)
- **CLI commands**: `list`, `download`, `verify`, `install` (see [CLI contract](tools/registry-v1/README.md) for JSON output and exit codes)
- **Central vs. external packages**: The signed Catalog clearly distinguishes central builds produced in `pgextwin/build` from original packages supplied by external providers.
- **Non-included items**: 29 reviewed items that are not included in the catalog are documented separately with reasons, verification dates, and official links.

## Quick Start (Post-Phase B)

1. Download `pgextwin.exe` (`{{CLI_VERSION}}`) from GitHub Releases and verify its SHA-256 (`{{CLI_SHA256}}`).
2. Run `pgextwin list` to inspect available extensions for your PostgreSQL major version (15–19).
3. Use `pgextwin download`, `pgextwin verify`, and `pgextwin install` to verify checksums and signatures before installation.

<!-- Keep existing verified ## Non-included (29 items) section from catalog-clean-candidate@0d3ccb8b unchanged below -->
