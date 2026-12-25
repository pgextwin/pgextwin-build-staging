# Pre-Publication Static SEO Validator (`seo-prepub-validator-v1`)

Offline read-only static SEO validation script and execution evidence for the `pgextwin` catalog website (`pgextwin/catalog` offline static build) and root entrypoint (`pgextwin/pgextwin.github.io`).

## Governance & Scope Guardrails
- **Mode**: Offline static validator + execution evidence preservation (draft PR only).
- **Governance baseline**: Diagnosed `296/296` slots, repair pending `0`, formal binding `0/296`.
- **No prohibited actions**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no live HTTP deployment checks, and no production site mutation (`inputsUnchanged: true`).

## Audited Inputs (Public Read-Only Snapshots)
| Target | Repository | Commit | Files | HTML Pages | Base URL |
| --- | --- | --- | ---: | ---: | --- |
| Catalog static site (built offline via `scripts/build_pages.py --inputs site/inputs.json`) | `pgextwin/catalog` | `69cebbe314d2f0ae44406d215c6184c30ded020b` | 168 | 159 (158 localized + 1 launcher) | `https://pgextwin.github.io/catalog/` |
| Root redirect & `robots.txt` | `pgextwin/pgextwin.github.io` | `6530fac17fa632a6b65079c54777f0b79a6d3aaf` | 6 | 2 (`index.html`, `404.html`) | `https://pgextwin.github.io/` |

## Self-Test Result (`--self-test`)
- **Result**: **PASS (8/8 cases)** — recorded in `self-test.json`.
- Verified detection of: clean bilingual pass, duplicate `<title>`, empty `<meta name="description">`, non-self-referencing `canonical`, missing `og:image` local asset, missing page in `sitemap.xml`, `Disallow: /` in `robots.txt` + `noindex` on indexable page, and broken internal link + broken `#fragment` anchor.

## Measured Static SEO Validation Results
- **Overall Verdict**: **PASS** (`8,779 / 8,779` checks passed, `0` failed, `0` findings, `inputsUnchanged: true`).

| Category | Checked | Passed | Failed | Notes |
| --- | ---: | ---: | ---: | --- |
| `title` | 161 | 161 | 0 | 158 unique localized titles (length 43–86 chars) + 1 launcher + 2 root pages |
| `description` | 158 | 158 | 0 | 158 unique localized descriptions (length 98–217 chars) |
| `canonical` | 159 | 159 | 0 | 158 self-referencing canonicals + `en`/`ja`/`x-default` hreflang parity + 1 root canonical -> `/catalog/` |
| `ogp` | 158 | 158 | 0 | `og:type`, `og:site_name`, `og:title`, `og:description`, `og:url`, `og:locale`, `og:image` (`og-card.png` exists) |
| `sitemap` | 158 | 158 | 0 | Valid XML, 158/158 localized URL parity, 0 duplicates, 0 dangling URLs, launcher excluded |
| `robots` | 163 | 163 | 0 | 2 `robots.txt` (`User-agent: *`, `Sitemap` present, no `Disallow: /`), 158 indexable pages, 3 `noindex` redirect/404 pages |
| `internal_links` | 7,822 | 7,822 | 0 | 6,781 internal page links + 477 internal asset links + 564 `#fragment` anchors (0 broken) |
| **Total** | **8,779** | **8,779** | **0** | `5,770` external URLs skipped in offline static mode |

## Unobserved / Missing Inputs (Explicitly Recorded)
1. **`LIVE_GITHUB_PAGES_HTTP_AND_EXTERNAL_LINKS_UNOBSERVED`**: Live GitHub Pages HTTP status/headers and 5,770 external URLs were not fetched in this offline static check.
2. **`PRIVATE_STAGING_SITE_NOT_EXPORTED_TO_PUBLIC_STAGING`**: Only public `pgextwin/catalog` offline build output and public `pgextwin/pgextwin.github.io` were audited for this public draft PR; private staging site repositories were not exported into public staging.

## Re-run Commands
```bash
python3 scripts/validate-seo-prepub.py --self-test
python3 scripts/validate-seo-prepub.py \
  --catalog-dir /path/to/built_catalog_site \
  --root-dir /path/to/pgextwin.github.io \
  --out-json docs/seo-prepub-validator-v1/seo-validation-report.json
```
