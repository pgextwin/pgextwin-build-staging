# SEO Metadata and Structured Data Guide

This guide defines the public-facing metadata copy, canonical rules, and structured data conventions for the **pgextwin** Website across English (`en`) and Japanese (`ja`) pages.

## Public Page Titles and Meta Descriptions

Keep titles and meta descriptions factual, concise, and aligned with the non-invasive CLI 1.0 contract (never claiming automated installation or database modification):

- **Home page title (`en`)**: `pgextwin — Signed PostgreSQL Extension Binaries for Windows`
- **Home page meta description (`en`)**: `Discover, download, and verify signed Windows binaries for PostgreSQL 15–19 extensions and standalone tools with the non-invasive pgextwin CLI.`
- **Documentation page title pattern (`en`)**: `<Page Title> | pgextwin Documentation`
- **Catalog / reference page description pattern (`en`)**: Describe the exact scope of the page (for example, CLI commands `list`, `download`, `verify`, catalog origins `central` / `external` / `standalone`, or PostgreSQL major versions `15`–`19`).

## Canonical and Bilingual `hreflang` Rules

- Every public HTML page must emit a self-referencing `<link rel="canonical" href="{{CANONICAL_PAGE_URL}}" />` resolved only after post-G1 publication.
- Pair English and Japanese equivalents bidirectionally with `hreflang="en"`, `hreflang="ja"`, and `hreflang="x-default"` pointing to `{{WEBSITE_EN_BASE_URL}}`.
- Do not index staging, draft, or preview hostnames; canonical tags must point strictly to the finalized public base URL (`{{WEBSITE_BASE_URL}}`).

## Structured Data (JSON-LD) Conventions

Use standard `SoftwareApplication` / `WebSite` JSON-LD templates filled strictly from verified post-G1 release metadata:

- **`name`**: `pgextwin`
- **`operatingSystem`**: `Windows`
- **`applicationCategory`**: `DeveloperApplication`
- **`url`**: `{{WEBSITE_BASE_URL}}`
- **`softwareVersion`**: `{{CLI_RELEASE_VERSION}}` (resolved post-G1; never fabricate)
- **`license`**: `{{LICENSE_PAGE_URL}}`
- **`description`**: `Non-invasive Windows CLI and signed catalog for discovering, downloading, and verifying PostgreSQL 15–19 extension binaries and standalone tools.`

## Pre-Publication Verification Checklist

- Confirm zero unresolved `{{...}}` tokens remain in rendered HTML `<head>` tags or JSON-LD blocks.
- Validate JSON-LD syntax and verify that every described capability matches the CLI 1.0 contract (`list`, `download`, `verify`, `COMMAND --help`, `--version`).
- Coordinate shared `<head>` snippet injection with the companion site-apply configuration (`{{DISCOVERABILITY_INDEXING_GUIDE_URL}}` and `{{SOCIAL_SHARING_GUIDE_URL}}`).
