# SEO External Measures Execution Direct-Input Runbook (6 Measures)

**STATUS: DIRECT-INPUT PACK READY (`6/6`) — ACTUAL EXTERNAL EXECUTION: `0/6` (POST-PUBLICATION ONLY). Official procedures verified on `2026-12-27`.**

## 1. Strict Execution Order Overview

| Order | Measure | Primary Channel / Target | Executed | Reused Staging Inputs |
|---:|---|---|---|---|
| 1 | **Google Search Console** (`google-search-console`) | https://support.google.com/webmasters/answer/9008080?hl=en | `false` (`0/6`) | #610 (seo-preparation.json), #621 (validate-seo-prepub.py), #1093 (inputs.json: channels.search) |
| 2 | **Bing Webmaster Tools** (`bing-webmaster-tools`) | https://www.bing.com/webmasters/help/add-and-verify-site-12184f8b | `false` (`0/6`) | #610 (seo-preparation.json), #1093 (inputs.json: channels.bing), #1103 (submission/verification notes) |
| 3 | **Analytics** (`analytics`) | https://support.google.com/analytics/answer/9311124?hl=en | `false` (`0/6`) | #1093 (inputs.json: GA_ID binding), #1103 (DevTools verification checklist), #1307 (site-apply EN/JA head snippets) |
| 4 | **winget** (`winget`) | https://learn.microsoft.com/en-us/windows/package-manager/package/ | `false` (`0/6`) | #1093 (inputs.json: channels.winget), #1103 (submission draft & local validation checklist), #1307 (external-drafts/winget/*.yaml) |
| 5 | **Scoop** (`scoop`) | https://github.com/ScoopInstaller/Scoop/wiki/App-Manifests | `false` (`0/6`) | #1093 (inputs.json: channels.scoop), #1103 (submission/checkver checklist), #1307 (external-drafts/scoop/pgextwin.json) |
| 6 | **awesome-postgres** (`awesome-postgres`) | https://github.com/dhamaniasad/awesome-postgres | `false` (`0/6`) | #830 (initial awesome-postgres draft), #1093 (inputs.json: awesome-postgres), #1103 (PR copy draft) |

## 2. Reused vs. Newly Added (Deduplication Audit)

| Staging PR | HEAD SHA | Reused (Not Duplicated Here) |
|---|---|---|
| `#610` | `ff42ff7ec262` | Initial post-publication SEO preparation metadata (seo-preparation.json) (Metadata worksheet is referenced, not copied) |
| `#621` | `277777cd9c4a` | Offline pre-publication static SEO validator (scripts/validate-seo-prepub.py) (Validator script is reused as-is, not rewritten) |
| `#830` | `f86645877034` | Legacy 6-channel initial prep & manifest generator (superseded on repo/CLI naming by #1093) (Legacy generator script and pre-clean copy are not re-emitted) |
| `#1093` | `f01e0a9bb603` | Canonical 10-binding placeholder schema (BUILD_ID..GA_ID) and clean-repo/CLI-1.0 inputs.json (10 placeholder definitions and inputs.json are referenced verbatim, not re-created) |
| `#1103` | `c219aafb2432` | Submission copy drafts, local/HTTP/DevTools verification snippets, and private receipt templates (PR prose drafts and receipt templates are referenced, not copied) |
| `#1292` | `6f44459edcc1` | Live preflight measurements of legacy public pgextwin.github.io surface (robots.txt, sitemap.xml, 4 pages) (Preflight measurement snapshots are referenced, not re-run or duplicated) |
| `#1307` | `c02ecf5700ee` | Clean-catalog 0d3ccb8b site-apply files (robots.txt, sitemap.xml, EN/JA head snippets) and draft winget/scoop/awesome-postgres files (Site-apply HTML/XML/TXT files and YAML/JSON draft manifests are referenced, not duplicated) |

**Newly added in this pack**:
- Fresh 2026-12-27 official-documentation verification and citations (URL + access date) for all 6 measures.
- Strict cross-measure execution order 1->6 (GSC -> Bing [GSC import] -> Analytics [GA4] -> winget -> Scoop -> awesome-postgres).
- Explicit post-execution verification and pre-/post-merge rollback/undo steps for every measure.
- Live official policy checks captured: winget ManifestVersion evolution beyond #1093's 1.6.0 (validate with wingetcreate at submit time) and Scoop Main bucket popularity gate (>=500 stars & >=150 forks) with self-hosted BucketTemplate Path B fallback.
- Explicit deduplication/reuse matrix referencing #610, #621, #830, #1093, #1103, #1292, and #1307 without re-emitting any draft YAML/JSON/HTML/copy files.

## Measure 1: Google Search Console (`google-search-console`)

- **Execution Order**: `1 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [Verify your site ownership - Search Console Help](https://support.google.com/webmasters/answer/9008080?hl=en) (accessed `2026-12-27`)
  - [FAQs regarding sitemaps - Google Search Central Community](https://support.google.com/webmasters/thread/118169350/faqs-regarding-sitemaps?hl=en) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `SITE_BASE_URL` = `{{SITE}}` (`PLACEHOLDER_POST_PUBLICATION`) — Live HTTPS URL-prefix property (trailing slash), e.g., https://pgextwin.github.io/catalog/
  - `SITEMAP_URL` = `{{SITE}}sitemap.xml` (`PLACEHOLDER_POST_PUBLICATION`) — XML sitemap served at HTTP 200 and referenced in robots.txt
  - `GSC_VERIFICATION_METHOD` = `HTML_FILE_OR_META_TAG` (`DETERMINED_POLICY`) — HTML file (google{{GSC_VERIFY_TOKEN}}.html) or <meta name='google-site-verification' content='{{GSC_VERIFY_TOKEN}}' /> in homepage <head>; Search Console does not follow cross-domain redirects for verification files
  - `GSC_VERIFY_TOKEN` = `{{GSC_VERIFY_TOKEN}}` (`PLACEHOLDER_OWNER_CONSOLE`) — Generated by Google Search Console wizard under the owner Google account
- **Prerequisites**:
  - Phase B clean cutover (#1417) and formal catalog publication complete; {{SITE}}, {{SITE}}robots.txt, and {{SITE}}sitemap.xml return anonymous HTTP 200
  - No cross-domain redirect on {{SITE}} verification file path
  - Clean-catalog site-apply SEO files (#1307) applied and live
  - Owner Google Account ready for Search Console property ownership
- **Execution Steps**:
  1. Open Google Search Console under the owner Google Account and add a URL-prefix property for {{SITE}}.
  2. Select HTML file upload (or HTML <meta> tag in <head>) and obtain the user-specific verification token {{GSC_VERIFY_TOKEN}}.
  3. Deploy the verification file (or <meta> tag) to the live {{SITE}} repository, confirm anonymous HTTP 200 readback, and click Verify in Search Console.
  4. In Search Console -> Sitemaps, submit {{SITE}}sitemap.xml (XML sitemap protocol; Google ignores <priority> and <changefreq>).
  5. Optionally run URL Inspection -> Test Live URL on EN/JA homepages and request initial indexing.
- **Post-Execution Verification**:
  - Search Console Settings -> Ownership verification shows 'Verified' for {{SITE}}.
  - Sitemaps report shows {{SITE}}sitemap.xml status 'Success' with expected EN/JA URL count and zero parse errors.
  - URL Inspection live test on {{SITE}}en/ and {{SITE}}ja/ reports 'URL is available to Google' with valid canonical.
- **Rollback / Undo Steps**:
  - If an incorrect property URL or token was registered: remove the property in Search Console (Settings -> Remove property).
  - Remove the deployed google{{GSC_VERIFY_TOKEN}}.html file (or <meta name='google-site-verification'> tag) from the live site repository; per official docs, removing the verification file/tag revokes ownership verification.
  - If an invalid sitemap was submitted: open Sitemaps -> select sitemap -> More options -> Remove sitemap.
- **Reused Staging Artifacts**: #610 (seo-preparation.json), #621 (validate-seo-prepub.py), #1093 (inputs.json: channels.search), #1103 (runbook/receipt), #1292 (live robots/sitemap check), #1307 (site-apply robots.txt & sitemap.xml)
- **Newly Added Delta**: 2026-12-27 official Search Console Help verification/redirect/sitemap citations, strict order #1 prerequisite for Bing import, and explicit verification-revocation rollback steps.

## Measure 2: Bing Webmaster Tools (`bing-webmaster-tools`)

- **Execution Order**: `2 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [Add and Verify site - Bing Webmaster Tools](https://www.bing.com/webmasters/help/add-and-verify-site-12184f8b) (accessed `2026-12-27`)
  - [Sitemaps - Bing Webmaster Tools](https://www.bing.com/webmasters/help/sitemaps-3b5cf6ed) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `SITE_BASE_URL` = `{{SITE}}` (`PLACEHOLDER_POST_PUBLICATION`) — Select only {{SITE}} during Google Search Console import (or manual URL add)
  - `SITEMAP_URL` = `{{SITE}}sitemap.xml` (`PLACEHOLDER_POST_PUBLICATION`) — Imported automatically from GSC or submitted manually in Sitemaps tool
  - `BING_VERIFICATION_FALLBACK` = `GSC_IMPORT_PRIMARY_OR_BINGSITEAUTH_XML` (`DETERMINED_POLICY`) — Primary: Import from verified Google Search Console; Fallback: BingSiteAuth.xml or <meta> tag (never DNS CNAME on github.io subdomain)
- **Prerequisites**:
  - Measure 1 (Google Search Console) verified for {{SITE}} (required for primary GSC Import path)
  - Anonymous HTTP 200 confirmed for {{SITE}}, {{SITE}}robots.txt, and {{SITE}}sitemap.xml
  - Owner Microsoft/Bing Webmaster Tools account ready
- **Execution Steps**:
  1. Sign in to Bing Webmaster Tools and choose 'Import your sites from GSC' (primary official path).
  2. Authorize read access to Google Search Console, select ONLY the {{SITE}} property (do not import unrelated sites), and click Import to auto-verify ownership and import sitemaps.
  3. Fallback if GSC import is unavailable: add {{SITE}} manually and verify via BingSiteAuth.xml at site root or <meta> tag in <head>.
  4. Confirm {{SITE}}sitemap.xml appears in Bing Webmaster Tools -> Sitemaps (or submit it manually if not auto-imported).
- **Post-Execution Verification**:
  - Bing Webmaster Tools dashboard lists {{SITE}} as verified.
  - Sitemaps tool shows {{SITE}}sitemap.xml with status 'Success' and discovered URLs > 0.
  - URL Inspection in Bing Webmaster Tools confirms {{SITE}} returns HTTP 200 and is indexable.
- **Rollback / Undo Steps**:
  - In Bing Webmaster Tools -> Settings -> Delete site, remove {{SITE}} if misconfigured.
  - If GSC OAuth link was granted solely for import and should be revoked: revoke Bing Webmaster Tools third-party access in Google Account security settings.
  - If manual fallback was used: delete BingSiteAuth.xml (or remove the Bing <meta> tag) from the live site repository.
- **Reused Staging Artifacts**: #610 (seo-preparation.json), #1093 (inputs.json: channels.bing), #1103 (submission/verification notes), #1307 (site-apply sitemap.xml & robots.txt)
- **Newly Added Delta**: 2026-12-27 official Bing Webmaster Tools Add/Verify & Sitemaps citations, explicit dependency ordering immediately after Measure 1 (GSC), and OAuth/site-removal rollback steps.

## Measure 3: Analytics (`analytics`)

- **Execution Order**: `3 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [[GA4] Troubleshoot tag setup on your website - Analytics Help](https://support.google.com/analytics/answer/9311124?hl=en) (accessed `2026-12-27`)
  - [Google Analytics (GA4 account, property, and web data stream creation)](https://analytics.google.com) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `GA_MEASUREMENT_ID` = `{{GA_ID}}` (`PLACEHOLDER_OWNER_CONSOLE`) — GA4 Web data stream Measurement ID (format G-XXXXXXXXXX) created by owner
  - `SITE_BASE_URL` = `{{SITE}}` (`PLACEHOLDER_POST_PUBLICATION`) — Stream URL for the GA4 Web data stream
  - `PRIVACY_POLICY_DISCLOSURE` = `{{PRIVACY_POLICY_URL}}` (`PLACEHOLDER_POST_PUBLICATION`) — Published privacy/analytics disclosure page aligned with #1414/#1416
- **Prerequisites**:
  - Owner explicitly approves enabling GA4 analytics and confirms privacy disclosure wording on the live site (#1414/#1416)
  - Formal publication live at {{SITE}} (HTTP 200)
  - Owner Google Account ready at analytics.google.com
- **Execution Steps**:
  1. At https://analytics.google.com, create a GA4 property for pgextwin (configure reporting time zone and currency, accept Terms of Service & Data Processing Amendment).
  2. Add a Web data stream pointing to {{SITE}} and copy the generated Measurement ID {{GA_ID}}.
  3. Substitute {{GA_ID}} into the approved EN/JA <head> Google tag (gtag.js) snippet (#1307 / #1416) and deploy to the live site.
  4. Open {{SITE}} in a clean browser session without ad-blockers and check GA4 Realtime report within 1-2 minutes.
- **Post-Execution Verification**:
  - Live page source of {{SITE}}en/ and {{SITE}}ja/ contains the exact {{GA_ID}} gtag.js snippet with zero residual {{GA_ID}} placeholder text.
  - Browser DevTools Network tab shows successful collect requests to Google Analytics for {{GA_ID}} with zero console errors.
  - GA4 Realtime report registers active user and page_view events on {{SITE}}.
- **Rollback / Undo Steps**:
  - Revert the gtag.js commit on the live site repository so no client requests are sent to {{GA_ID}}.
  - Verify via DevTools Network tab that zero requests are emitted to googletagmanager.com / google-analytics.com.
  - In GA4 Admin -> Data Streams -> select stream -> Delete stream (or move property to Trash Can) if permanently decommissioning.
- **Reused Staging Artifacts**: #1093 (inputs.json: GA_ID binding), #1103 (DevTools verification checklist), #1307 (site-apply EN/JA head snippets), #1414 & #1416 (GA_ID placeholder classification & clean-apply bundle)
- **Newly Added Delta**: 2026-12-27 official GA4 Analytics Help & setup citations, explicit privacy-disclosure gate alignment with #1414/#1416, and clean tag-revert + stream-deletion rollback steps.

## Measure 4: winget (`winget`)

- **Execution Order**: `4 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [Submit packages to Windows Package Manager | Microsoft Learn](https://learn.microsoft.com/en-us/windows/package-manager/package/) (accessed `2026-12-27`)
  - [Create your package manifest | Microsoft Learn](https://learn.microsoft.com/en-us/windows/package-manager/package/manifest) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `PACKAGE_IDENTIFIER` = `pgextwin.pgextwin` (`DETERMINED_CANONICAL`) — Publisher.Package format per #1093/#1307
  - `CLI_VERSION` = `{{VERSION}}` (`PLACEHOLDER_CLI_1_0`) — Formal CLI 1.0 release version (e.g. 1.0.0) without leading 'cli-v'
  - `INSTALLER_URL` = `{{EXE}}` (`PLACEHOLDER_CLI_1_0`) — Public GitHub Release browser_download_url for pgextwin.exe (portable x64)
  - `INSTALLER_SHA256` = `{{SHA256}}` (`PLACEHOLDER_CLI_1_0`) — 64-char SHA-256 of the exact public release artifact
  - `CLI_LICENSE_SPDX` = `{{LICENSE}}` (`PLACEHOLDER_CLI_1_0`) — Verified standalone CLI SPDX license identifier
  - `MANIFEST_SCHEMA_VERSION` = `{{WINGET_MANIFEST_VERSION}}` (`PLACEHOLDER_AT_SUBMISSION`) — Verify current accepted ManifestVersion via wingetcreate new / winget validate at submission time (Microsoft Learn currently documents newer schema versions beyond #1093's 1.6.0)
- **Prerequisites**:
  - Formal public CLI 1.0 release published on clean repository {{BUILD_URL}} with downloadable {{EXE}} and verified {{SHA256}}
  - Formal public catalog live at {{SITE}} and {{CATALOG_URL}}
  - Windows test host with winget and wingetcreate installed (`winget install wingetcreate`)
  - Owner GitHub account authorized to fork and open a PR against microsoft/winget-pkgs
- **Execution Steps**:
  1. Populate the 3 multi-file YAML manifests (pgextwin.pgextwin.yaml, .installer.yaml, .locale.en-US.yaml) under manifests/p/pgextwin/pgextwin/{{VERSION}}/ using #1307 drafts and current wingetcreate schema.
  2. Validate locally on Windows: `winget validate --manifest manifests/p/pgextwin/pgextwin/{{VERSION}}/` and test local install with `winget install --manifest ...`.
  3. Submit PR to `microsoft/winget-pkgs` via `wingetcreate submit` (or GitHub PR from fork) adhering to Windows Package Manager repository policies.
  4. Monitor automated validation bot checks and reviewer feedback on the winget-pkgs PR.
- **Post-Execution Verification**:
  - microsoft/winget-pkgs PR passes all automated validation pipelines and is merged.
  - After index propagation, `winget search pgextwin` and `winget show pgextwin.pgextwin` return version {{VERSION}} with matching SHA-256 and publisher URL.
  - Clean Windows install test `winget install pgextwin.pgextwin` succeeds and `pgextwin --version` matches {{VERSION}}.
- **Rollback / Undo Steps**:
  - Before PR merge: close the open PR on microsoft/winget-pkgs and delete the fork branch.
  - After PR merge (if a broken release or wrong URL/hash was published): submit an immediate removal or replacement manifest PR to microsoft/winget-pkgs per repository policy (do not silently overwrite the published GitHub Release asset, which breaks InstallerSha256 validation).
- **Reused Staging Artifacts**: #1093 (inputs.json: channels.winget), #1103 (submission draft & local validation checklist), #1307 (external-drafts/winget/*.yaml)
- **Newly Added Delta**: 2026-12-27 official Microsoft Learn manifest/submission citations, schema-version drift warning vs #1093's 1.6.0 (use wingetcreate/winget validate at submit time), and pre-/post-merge rollback procedure.

## Measure 5: Scoop (`scoop`)

- **Execution Order**: `5 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [App Manifests · ScoopInstaller/Scoop Wiki](https://github.com/ScoopInstaller/Scoop/wiki/App-Manifests) (accessed `2026-12-27`)
  - [Criteria for including apps in the main bucket · ScoopInstaller/Scoop Wiki](https://github.com/ScoopInstaller/Scoop/wiki/Criteria-for-including-apps-in-the-main-bucket) (accessed `2026-12-27`)
  - [Buckets · ScoopInstaller/Scoop Wiki](https://github.com/ScoopInstaller/Scoop/wiki/Buckets) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `CLI_VERSION` = `{{VERSION}}` (`PLACEHOLDER_CLI_1_0`) — Formal CLI 1.0 release version
  - `INSTALLER_URL` = `{{EXE}}` (`PLACEHOLDER_CLI_1_0`) — Version-specific download URL for pgextwin.exe
  - `INSTALLER_SHA256` = `{{SHA256}}` (`PLACEHOLDER_CLI_1_0`) — 64-char lowercase SHA-256 hash
  - `HOMEPAGE_URL` = `{{SITE}}` (`PLACEHOLDER_POST_PUBLICATION`) — Public homepage URL
  - `CLI_LICENSE_SPDX` = `{{LICENSE}}` (`PLACEHOLDER_CLI_1_0`) — Verified standalone CLI SPDX license
  - `SCOOP_TARGET_BUCKET` = `{{SCOOP_TARGET_BUCKET}}` (`PLACEHOLDER_POPULARITY_GATE`) — ScoopInstaller/Main ONLY if GitHub popularity threshold (>=500 stars & >=150 forks) is met; otherwise self-hosted bucket via ScoopInstaller/BucketTemplate with topic 'scoop-bucket'
- **Prerequisites**:
  - Formal public CLI 1.0 release published with versioned {{EXE}} and {{SHA256}}
  - Popularity check against ScoopInstaller/Main criteria (>=500 GitHub stars and >=150 forks for a well-known non-GUI developer tool); if unmet at launch, owner approves self-hosted Scoop bucket path first
  - Windows test host with Scoop installed for local manifest validation
- **Execution Steps**:
  1. Populate `bucket/pgextwin.json` from #1307 draft with verified `version`, `description`, `homepage`, `license`, `architecture.64bit.url`, `hash`, `bin`, `checkver`, and `autoupdate`.
  2. Validate locally on Windows: `scoop install ./bucket/pgextwin.json`, verify `pgextwin --version`, then `scoop uninstall pgextwin`.
  3. Path A (if Main bucket criteria >=500 stars & >=150 forks are met): open a PR to `ScoopInstaller/Main` adding `bucket/pgextwin.json`.
  4. Path B (immediate launch fallback if Main criteria are not yet met): create a dedicated public bucket repo (e.g., `pgextwin/scoop-pgextwin`) from `ScoopInstaller/BucketTemplate`, add `bucket/pgextwin.json`, and add GitHub topic `scoop-bucket` for Scoop Directory discovery.
- **Post-Execution Verification**:
  - Target PR merged (Path A) or bucket repo live with CI green (Path B).
  - Fresh install test succeeds (`scoop install pgextwin` for Main, or `scoop bucket add pgextwin <repo-url> && scoop install pgextwin` for custom bucket).
  - `pgextwin --version` matches {{VERSION}} and `scoop checkver pgextwin` resolves cleanly.
- **Rollback / Undo Steps**:
  - Path A before merge: close PR on ScoopInstaller/Main; after merge: submit a fix/removal PR to ScoopInstaller/Main.
  - Path B (self-hosted bucket): revert the commit in the bucket repository (or remove the `scoop-bucket` topic / archive the bucket repository if withdrawing).
- **Reused Staging Artifacts**: #1093 (inputs.json: channels.scoop), #1103 (submission/checkver checklist), #1307 (external-drafts/scoop/pgextwin.json)
- **Newly Added Delta**: 2026-12-27 official Scoop Wiki citations (App-Manifests, Main-bucket >=500 stars / >=150 forks gate, and Buckets/BucketTemplate fallback), explicit Path A vs Path B decision rule, and rollback steps.

## Measure 6: awesome-postgres (`awesome-postgres`)

- **Execution Order**: `6 / 6`
- **Status**: `READY_POST_PUBLICATION_NOT_EXECUTED` (`executed: false`)
- **Official Procedure Citations**:
  - [dhamaniasad/awesome-postgres (README & contribution policy: 1 PR per change)](https://github.com/dhamaniasad/awesome-postgres) (accessed `2026-12-27`)
- **Required Inputs / Placeholders**:
  - `SITE_BASE_URL` = `{{SITE}}` (`PLACEHOLDER_POST_PUBLICATION`) — Live public catalog URL (or {{CATALOG_URL}}) returning anonymous HTTP 200
  - `ENTRY_SECTION` = `CLI_OR_EXTENSIONS_OR_UTILITIES` (`DETERMINED_POLICY`) — Single matching section in dhamaniasad/awesome-postgres README.md (alphabetical order, concise 1-line description)
  - `ENTRY_TEXT` = `* [pgextwin]({{SITE}}) - Unofficial Windows x64 binary catalog and CLI installer for PostgreSQL 15-19 extensions.` (`PLACEHOLDER_POST_PUBLICATION`) — Single bullet matching repository formatting conventions
- **Prerequisites**:
  - Formal publication live at {{SITE}} and {{CATALOG_URL}} (anonymous HTTP 200; must pass awesome-postgres link checks)
  - Measures 1-5 completed or in stable post-publication state so landing page and CLI install instructions are complete
  - Check open/closed PRs and README.md in `dhamaniasad/awesome-postgres` to confirm no existing pgextwin entry or duplicate PR
  - Owner explicitly approves the single-change PR text
- **Execution Steps**:
  1. Fork `dhamaniasad/awesome-postgres` and inspect `CONTRIBUTING.md` and `README.md` for exact section placement and alphabetical order.
  2. Add exactly ONE bullet entry for `pgextwin` in the single best-fit section (1 PR per change per `CONTRIBUTING.md`).
  3. Verify Markdown syntax and live HTTP 200 status of the linked URL.
  4. Open one concise pull request to `dhamaniasad/awesome-postgres` using the reviewed PR description (#1103 / #1307).
- **Post-Execution Verification**:
  - Pull request CI / link checks pass with zero broken links.
  - Once merged, `pgextwin` appears in `dhamaniasad/awesome-postgres` README.md and `dhamaniasad.github.io/awesome-postgres` with a working link to {{SITE}}.
- **Rollback / Undo Steps**:
  - Before merge: close the open pull request on `dhamaniasad/awesome-postgres` and delete the fork branch.
  - After merge (if URL changed or entry must be withdrawn): open a single-change follow-up PR updating or removing the `pgextwin` bullet.
- **Reused Staging Artifacts**: #830 (initial awesome-postgres draft), #1093 (inputs.json: awesome-postgres), #1103 (PR copy draft), #1307 (external-drafts/awesome-postgres/pr-draft.md)
- **Newly Added Delta**: 2026-12-27 official dhamaniasad/awesome-postgres citation (1 PR per change rule), explicit execution order #6 (after live site + package managers), duplicate-PR check, and rollback procedure.
