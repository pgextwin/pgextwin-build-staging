# Press, Media Kit & Citation Guidelines

Last updated: {{LAST_UPDATED_DATE}}

This page helps journalists, technical authors, conference speakers, and researchers describe and cite `pgextwin` accurately.

## Project Name & Accurate Description

- **Official project name**: `pgextwin` (lowercase in technical contexts and command references).
- **Factual one-line summary**: `pgextwin` is a non-invasive Windows command-line utility for inspecting a signed PostgreSQL extension catalog (`pgextwin.catalog.feed/v1`), staging extension binaries into new directories, and verifying staged files offline.
- **Scope accuracy**: When describing `pgextwin`, note that it does **not** install, upgrade, or uninstall software and does **not** modify PostgreSQL server configurations or databases.

## Citing `pgextwin` in Technical Articles or Research

To keep reproducible references clear in blog posts, talks, or papers, record both the CLI version string returned by `pgextwin --version` and the official website URL:

```powershell
pgextwin --version
```

Include the PostgreSQL major version (`15`–`19`), architecture (`x64` or `x86`), and origin (`central`, `external`, or `standalone`) whenever documenting a specific catalog example.

## Official Assets & Media Inquiries

- Official website: {{PUBLIC_WEBSITE_URL}}
- Official brand & media assets (when published): {{BRAND_ASSETS_URL}}
- Press and media inquiries: {{MEDIA_CONTACT_EMAIL}}

Do not represent `pgextwin` as an official product of the PostgreSQL Global Development Group or any upstream extension vendor.
