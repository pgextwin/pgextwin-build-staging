# [PRE-PUBLICATION DRAFT] Sitemap / Hreflang / Robots Direct Input (EN/JA, 41 Items / 82 Units + Common Pages)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Direct input for `sitemap.xml` (`<url>` + `<xhtml:link rel="alternate" hreflang=...>`), `hreflang` (`en` / `ja` / `x-default`), `robots.txt`, and cutover apply notes.
> Dedup check: 0 existing open staging PRs for sitemap/hreflang/robots. Grounded in `#1966` (v5), `#1967` (SEO/OGP), `#1968` (JSON-LD), `#1952` (non-included 23 + in-progress 2), and published `pgextwin/catalog` (`site/robots.txt`, `site/sitemap.xml`).
> No formal inclusion, publication, signing, merging, upstream submission, external registration, or `catalog`/`build` writes.

## Summary Counts

- **Entity units ready**: **82** (**EN: 41** / **JA: 41**) — `approved_16`: 32, `not_included_23`: 46, `in_progress_2`: 4
- **Common page units ready**: **4** (**EN: 2** / **JA: 2**) — Catalog index (`/en/`, `/ja/`) + Non-included index (`/en/not-included.html`, `/ja/not-included.html`)
- **Total units (entities + common)**: **86** (**EN: 43** / **JA: 43**)

## Remaining Placeholders (2 Types)

| Placeholder | Entity Entries (of 41) | Entity Units (of 82) | All Units incl. Common (of 86) | Replacement Timing |
| --- | ---: | ---: | ---: | --- |
| `{{RELEASE_DATE_UTC}}` | 16 | 32 | 34 | At public GitHub Release publication |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | 50 | 52 | At formal inclusion cutover review |

## `robots.txt` (`site/robots.txt` — Aligned with Published Policy)

```text
User-agent: *
Allow: /

Sitemap: https://pgextwin.github.io/catalog/sitemap.xml
```

## `changefreq` / `priority` Policy

| Scope | `changefreq` | `priority` | Rationale |
| --- | --- | ---: | --- |
| Common: Catalog index (`/en/`, `/ja/`) | `weekly` | `1.0` | Primary landing page updated on every extension release |
| Common: Non-included index (`not-included.html`) | `monthly` | `0.6` | Reference page updated on periodic catalog reviews |
| `approved_16` (16 items / 32 units) | `monthly` | `0.8` | Approved Windows x64 extensions updated on upstream/packaging releases |
| `in_progress_2` (`wrappers`, `pgsodium`; 4 units) | `weekly` | `0.5` | Active packaging investigation; higher change frequency |
| `not_included_23` (23 items / 46 units) | `monthly` | `0.4` | Non-included status reference entries |

## Apply Procedure Notes

1. **Target paths**: `site/sitemap.xml`, `site/robots.txt`, `site/{en,ja}/index.html`, `site/{en,ja}/not-included.html`.
2. **Anchor vs. standalone URL note**: Current `pgextwin/catalog` uses single-page anchors (`#pkg-<ext>`, `#item-<id>`, `#in-progress-<id>`). Because the sitemaps.org protocol advises against fragment URLs in `<loc>`, apply the 4 common page `<url>` entries to `site/sitemap.xml` under the current layout, and expand the 82 entity `<url>` entries if standalone per-item pages are introduced.
3. **Cutover substitution**: Replace `{{RELEASE_DATE_UTC}}` and `{{LAST_CONFIRMED_DATE_UTC}}` with verified UTC dates at publication cutover.

> Full 82 entity + 4 common page dataset: `sitemap-hreflang-robots-41-en-ja-v1.json` (validated by `test_sitemap_hreflang_robots_41_en_ja_v1.py`).
