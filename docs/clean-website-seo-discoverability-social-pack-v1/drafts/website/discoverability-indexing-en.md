# Discoverability and Indexing Guide

This guide documents how **pgextwin** manages `robots.txt`, XML `sitemap.xml`, and bilingual URL discoverability so search engines index only verified public documentation and catalog pages.

## `robots.txt` Policy

Keep `robots.txt` minimal and explicit once the public Website domain is live:

```text
User-agent: *
Allow: /
Sitemap: {{SITEMAP_XML_URL}}
```

- Serve `robots.txt` at the root of `{{WEBSITE_BASE_URL}}` only after formal public release.
- Never publish staging or private repository URLs inside `robots.txt`.

## `sitemap.xml` Coverage and Maintenance

Include only stable, public, canonical URLs in `sitemap.xml`:

- Bilingual landing pages (`{{WEBSITE_EN_BASE_URL}}`, `{{WEBSITE_JA_BASE_URL}}`)
- Published documentation guides across EN and JA directories (`{{WEBSITE_EN_DOCS_DIR}}`, `{{WEBSITE_JA_DOCS_DIR}}`)
- Public release notes, changelog, licensing, and catalog overview pages
- Exclude temporary previews, raw draft packs, and internal verification artifacts.
- Populate `<lastmod>` only from verified build or commit timestamps at publication time; never invent future or placeholder dates.

## Bilingual Navigation and Internal Linking

- Maintain 1:1 URL slugs between English and Japanese documentation trees so language switchers and `hreflang` links stay symmetric.
- Cross-link closely related topics (for example, Download/Verify, CLI Reference, Licensing, and Operations Runbook) using clear descriptive anchor text rather than generic labels.

## Separation from External Channel Submissions

On-site `robots.txt`, `sitemap.xml`, and HTML metadata prepare the Website for organic indexing. External directory or search-console submissions (such as search engine webmaster tools or package-manager listings) remain separate post-publication actions and are not triggered by this documentation pack.

## Related Guides

- Metadata copy and JSON-LD conventions: `{{SEO_METADATA_GUIDE_URL}}`
- Social sharing and Open Graph cards: `{{SOCIAL_SHARING_GUIDE_URL}}`
- Internationalization and EN/JA parity rules: `{{I18N_GUIDE_URL}}`
