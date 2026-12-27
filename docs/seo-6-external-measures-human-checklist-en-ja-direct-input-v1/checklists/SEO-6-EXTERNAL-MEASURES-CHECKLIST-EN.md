# SEO External Measures (6 Channels) — Human-Executable Checklist (EN)

- **Execution timestamp (UTC)**: `{{SEO_EXECUTED_AT_UTC}}`
- **Public site / sitemap URL**: `{{PUBLIC_SITE_URL}}` / `{{PUBLIC_SITEMAP_URL}}`
- **Release date / CLI version & tag**: `{{RELEASE_DATE}}` / `{{CLI_RELEASE_VERSION}}` (`{{CLI_RELEASE_TAG}}`)
- **GA4 Measurement ID**: `{{GA_ID}}` (issued during `SEO-3`; strictly `null` prior to execution)
- **Authoritative refs**: `#1419` (`2b1e5a9c`), `#1507` (`c2173a5a`), `#1504` (`54f7f9f0`), `#1505` (`32fe2122`)

> **Strict Gate**: Execute ONLY after formal Phase B cutover (`2/2`) AND post-publication external verification (`S1-1..S3-5`, `#1507`) are 100% PASS. Do not submit or register anything before formal publication.

---

### - [ ] `SEO-1`: Google Search Console (`google-search-console`)
- **Target**: Official public site property `{{PUBLIC_SITE_URL}}` and sitemap `{{PUBLIC_SITEMAP_URL}}`.
- **Preconditions**: Logged-out HTTP 200 verified for `{{PUBLIC_SITE_URL}}` and `{{PUBLIC_SITEMAP_URL}}`; `<meta name="robots" content="noindex">` removed on public production pages.
- **Procedure**: Add the URL-prefix/domain property in Google Search Console, complete official ownership verification (DNS TXT or HTML verification file), and submit `{{PUBLIC_SITEMAP_URL}}`.
- **Expected Result**: Ownership verified cleanly and sitemap status reports `Success` with zero fetch errors.
- **Evidence to Record**: Verification confirmation screenshot (redacting private account IDs) and sitemap submission timestamp.
- **Abort / Rollback Handling**: If `noindex` or 404 is reported, halt immediately, fix public Pages output, and re-submit.

### - [ ] `SEO-2`: Bing Webmaster Tools (`bing-webmaster-tools`)
- **Target**: Official public site `{{PUBLIC_SITE_URL}}` and sitemap `{{PUBLIC_SITEMAP_URL}}` on Bing Webmaster Tools.
- **Preconditions**: `SEO-1` ownership verification completed (or standalone Bing verification token prepared).
- **Procedure**: Register `{{PUBLIC_SITE_URL}}` (via Search Console import or Bing XML/meta verification) and submit `{{PUBLIC_SITEMAP_URL}}`.
- **Expected Result**: Site verified and sitemap accepted with zero crawl/parse errors.
- **Evidence to Record**: Verified site status and sitemap acceptance log with UTC timestamp.
- **Abort / Rollback Handling**: On verification or crawl failure, pause `SEO-3..SEO-6` until root cause on public site is resolved.

### - [ ] `SEO-3`: Google Analytics / GA4 (`analytics`)
- **Target**: GA4 web data stream for `{{PUBLIC_SITE_URL}}` and `{{GA_ID}}` injection into the 2 public docs/site slots (`#1504`).
- **Preconditions**: Placeholder 12 decision confirmed (GA4 enabled; Measurement ID issued in SEO step); `S1-5` scan passed.
- **Procedure**: Create the GA4 web stream for `{{PUBLIC_SITE_URL}}`, obtain the real Measurement ID (`{{GA_ID}}`, format `G-...`), inject it via `#1504` fail-closed runner, and confirm anonymous realtime hit reception without personal data collection.
- **Expected Result**: Valid `{{GA_ID}}` live on public pages, zero `{{GA_ID}}` placeholders remaining, and realtime pageview recorded.
- **Evidence to Record**: Sanitized realtime hit confirmation and `0` leftover `{{GA_ID}}` scan output.
- **Abort / Rollback Handling**: If malformed tag or privacy/CSP error occurs, revert the GA4 injection commit immediately.

### - [ ] `SEO-4`: winget / Windows Package Manager (`winget`)
- **Target**: Official `microsoft/winget-pkgs` submission for `pgextwin` (`{{CLI_RELEASE_VERSION}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`).
- **Preconditions**: `S2-1`, `S2-2`, and `S3-1..S3-5` (`#1507`) all PASS; `{{CLI_EXE_URL}}` returns anonymous HTTP 200 and matches `{{CLI_SHA256}}`.
- **Procedure**: Populate the multi-file winget manifest with verified `{{CLI_RELEASE_VERSION}}`, `{{CLI_EXE_URL}}`, and `{{CLI_SHA256}}`, run `winget validate`, and submit the PR to `microsoft/winget-pkgs`.
- **Expected Result**: `winget validate` passes locally and automated winget-pkgs validation checks pass on the PR.
- **Evidence to Record**: `winget validate` output and submitted `winget-pkgs` PR URL.
- **Abort / Rollback Handling**: If validation or hash check fails, close/convert PR to draft immediately and do not retry blindly.

### - [ ] `SEO-5`: Scoop (`scoop`)
- **Target**: Scoop app manifest for `pgextwin` (`{{CLI_RELEASE_VERSION}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`).
- **Preconditions**: `S2-1` and `S2-2` PASS; official `{{CLI_EXE_URL}}` and `{{CLI_SHA256}}` verified.
- **Procedure**: Populate the Scoop JSON manifest with exact version, URL, SHA-256, and license metadata, validate locally (`scoop install` / `scoop checkver` on clean Windows), and publish/submit per `#1419`.
- **Expected Result**: Local Scoop manifest validation and clean install/uninstall succeed with exact hash match.
- **Evidence to Record**: Manifest validation log and published bucket commit/PR URL.
- **Abort / Rollback Handling**: On hash or schema mismatch, withdraw/revert the manifest before proceeding to `SEO-6`.

### - [ ] `SEO-6`: awesome-postgres (`awesome-postgres`)
- **Target**: Submission PR (`{{AWESOME_POSTGRES_PR_URL}}`) to `dhamaniasad/awesome-postgres`.
- **Preconditions**: `SEO-1..SEO-5` completed; public website (`{{PUBLIC_SITE_URL}}`) and Release (`{{CLI_RELEASE_TAG}}`) live and verified (`#1507`).
- **Procedure**: Verify contribution guidelines and alphabetical/category placement in `dhamaniasad/awesome-postgres`, open a single concise PR with factual description (63 extensions, PostgreSQL 15–19, Windows x64, zero hype), and record `{{AWESOME_POSTGRES_PR_URL}}`.
- **Expected Result**: Single clean PR opened following upstream contribution rules with zero CI/lint failures.
- **Evidence to Record**: Recorded PR URL (`{{AWESOME_POSTGRES_PR_URL}}`) and UTC timestamp (unlocking upstream-79 owner approval `#1505`).
- **Abort / Rollback Handling**: If maintainer requests changes or declines, follow maintainer guidance immediately without duplicate PRs.
