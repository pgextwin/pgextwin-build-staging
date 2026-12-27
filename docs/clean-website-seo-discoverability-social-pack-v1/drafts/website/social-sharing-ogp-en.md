# Social Sharing and Open Graph Guide

This guide defines Open Graph (`og:*`) and social card metadata copy for **pgextwin** so links shared in chat tools, issue trackers, and social platforms render accurate previews in both English and Japanese.

## Open Graph (`og:*`) Baseline Tags

Populate every public page `<head>` with resolved post-G1 values:

- **`og:type`**: `website` (landing pages) or `article` (documentation guides)
- **`og:site_name`**: `pgextwin`
- **`og:locale`**: `en_US` on English pages (`og:locale:alternate` = `ja_JP`)
- **`og:title`**: Match the page `<title>` concisely without keyword stuffing
- **`og:description`**: `Discover, download, and verify signed Windows PostgreSQL 15–19 extension binaries and standalone tools with the non-invasive pgextwin CLI.`
- **`og:url`**: `{{CANONICAL_PAGE_URL}}`
- **`og:image`**: `{{OG_IMAGE_URL}}` (absolute HTTPS URL resolved post-G1)
- **`og:image:alt`**: `pgextwin — Signed PostgreSQL extension binaries and verification CLI for Windows`

## Social Card Tag Rules

- **`twitter:card`**: `summary_large_image` when `{{OG_IMAGE_URL}}` is published, or `summary` if no banner asset is attached.
- **`twitter:title`** and **`twitter:description`**: Mirror `og:title` and `og:description` to keep preview copy consistent across platforms.
- Do not include unverified social account handles (`twitter:site` / `twitter:creator`) unless an official handle is confirmed and published.

## Copywriting Boundaries for Social Previews

- Describe only verified capabilities: `pgextwin list`, `pgextwin download`, `pgextwin verify`, signed catalog feed verification, and Windows PostgreSQL `15`–`19` binary distribution.
- Avoid unverified superlatives, fabricated extension counts, or claims of automated installation.

## Related Guides

- Page titles, meta descriptions, and JSON-LD: `{{SEO_METADATA_GUIDE_URL}}`
- `robots.txt` and `sitemap.xml` policies: `{{DISCOVERABILITY_INDEXING_GUIDE_URL}}`
- Accessibility alt-text standards: `{{ACCESSIBILITY_GUIDE_URL}}`
