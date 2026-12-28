# Stage 1: Anonymous Website & Repository README Verification Guide (EN)

- **Target Scope**: `{{PUBLIC_SITE_URL}}` (EN/JA), `https://github.com/pgextwin/build`, `https://github.com/pgextwin/catalog`
- **Release Context**: Release Tag `{{RELEASE_TAG}}` | Cutover Date `{{RELEASE_DATE}}` | Analytics ID (Wave B): `{{GA_ID}}`

## Purpose

Confirm from an unauthenticated (incognito browser and anonymous HTTP client) perspective that the published Catalog Website, bilingual documentation, non-included list, and repository entry pages load cleanly with no broken links or draft artifacts.

## Verification Steps (`S1-1` to `S1-5`)

1. **Anonymous HTTP Reachability (`S1-1`)**: Open `{{PUBLIC_SITE_URL}}` (English and Japanese home pages) in a private/incognito browser window and via anonymous `curl -fsSI`. Confirm HTTP `200` and clean rendering with no missing assets.
2. **Documentation Hub & Bilingual Links (`S1-2`)**: Navigate through the EN and JA Documentation Hubs (`site/en/docs/index.md` and `site/ja/docs/index.md`) and verify cross-language switches, Terms of Use, Accessibility Statement, and Privacy Policy links return zero `404` errors.
3. **Non-Included List Parity (`S1-3`)**: Confirm both EN and JA catalog pages display all **29/29** reviewed non-included items with factual status notes, last-reviewed dates, and working upstream reference links.
4. **Public Repository Entry Pages (`S1-4`)**: In an unauthenticated browser, inspect `README.md` / `README_ja.md`, `SECURITY.md`, `SUPPORT.md`, and `CHANGELOG.md` on `pgextwin/build` and `pgextwin/catalog`. Confirm zero stale references to internal staging or candidate repository names.
5. **Leak & Placeholder Scan (`S1-5`)**: Verify that zero unresolved `{{...}}` template tokens (outside Wave B if GA4 is not yet enabled) and zero personal email addresses or `mailto:` links appear on any published page.

## Pass Criteria & Stop Conditions

- **Pass**: All checks return HTTP `200`, `0` broken links, `29/29` non-included items in EN and JA, `0` stale repository names, and `0` personal email or unintended placeholder leaks.
- **Immediate Halt**: If any unresolved placeholder or personal email/`mailto:` exposure is detected (`S1-5`), halt downstream SEO submissions and public announcements immediately and remediate first.
