# Public Launch-Day Announcement Final Check Checklist (EN)

- **Scope**: Human-facing pre-post final verification checklist (EN) for the **3 channels x EN/JA (6 drafts)** in `#1496` (`c4bae761`) right before publishing on launch day.
- **Authoritative References**: `#1496` (`c4bae761`, 3 announcement drafts x EN/JA), `#1507` (`c2173a5a`, post-public external verification), `#1508` (`1025e4c8`, W5 SEO checklist), `#1519` (`3c03a029`, rollback decision sheet).
- **Progress**: Launch-day announcement final checklist direct input **`0/1 -> 1/1` ready**; live announcements **`0/1`**, SEO **`0/6`**, upstream approval **`0/79`**, and upstream send **`0/79`** remain unchanged.

## 1. Pre-Post Final Check Checklist (`AN-1` .. `AN-6`)

### AN-1: Prerequisite Gate — Phase B, External Verification, Rollback Clearance & SEO PASS
- **Target**: Completion records for Phase B (`#1513`/`#1517`), `#1507` external verification, `#1519` rollback sheet (`NONE`), and `#1508` W5 SEO.
- **Procedure**: Verify all prerequisite gates are explicitly PASS before opening any posting interface (never announce ahead of external verification or SEO).
- **Pass Criteria**: 100% prerequisite PASS; zero open `SEV-1`/`SEV-2`/`SEV-3` holds in `#1519`.
- **Evidence**: Link signed prerequisite checklists and `{{RELEASE_DATE}}` confirmation.
- **Stop / Failure Condition**: Any unresolved external verification failure or pending rollback halts all announcements immediately.

### AN-2: 10 `#1496` Null Tokens Replacement & Zero Leftover Placeholder Check
- **Target**: All 9 body tokens (`{{RELEASE_DATE}}`, `{{CLI_VERSION}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`, `{{SIGNED_FEED_URL}}`, `{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}`) plus site-side ledger token `{{GA_ID}}`.
- **Procedure**: Inject confirmed live values into all 6 drafts from `#1496` and run a literal search for `{{`, `}}`, `null`, and `TBD`.
- **Pass Criteria**: 0 unreplaced placeholders across all 6 drafts; `{{CLI_SHA256}}` matches the live release checksum character-for-character; `{{GA_ID}}` confirmed active on site only (not leaked into post text).
- **Evidence**: Save zero-match search check log.
- **Stop / Failure Condition**: Even 1 leftover `{{...}}` token or mismatched SHA-256 blocks posting immediately.

### AN-3: Verified Facts & Placeholder-12 Policy Consistency Check
- **Target**: Every numerical claim, command name, and support/security policy statement in all 6 drafts.
- **Procedure**: Confirm exact parity with verified facts: **PostgreSQL 15–19 (Windows x64)**, **63 extensions / 296 combinations**, **NOTICE 83/83**, **CLI 1.0 (`list`/`download`/`verify`/`install`)**, signed feed verification, **29 non-included extensions** linked to their dedicated page, **personal email undisclosed (`mailto:` 0)** via GitHub Discussions & Private Vulnerability Reporting, **7-day best-effort security initial response**, and **90-day deprecation notice** (with security emergency exception).
- **Pass Criteria**: 100% factual and policy consistency; zero fabricated claims or personal email exposure.
- **Evidence**: Check off factual audit row in launch log.
- **Stop / Failure Condition**: Any inaccurate count, unverified feature claim, or `mailto:` exposure halts posting until corrected.

### AN-4: 3 Channels x EN/JA Final Proofread (6 Drafts from `#1496`)
- **Target**: (1) GitHub Release / Discussions (EN/JA), (2) Website News (EN/JA), and (3) X single post (<= 280 chars target) + 3-post thread (EN/JA).
- **Procedure**: Read every EN and JA draft aloud/carefully for natural tone, accurate terminology, intact Markdown formatting, and X character/thread limits.
- **Pass Criteria**: All 6 drafts read naturally in both EN and JA with zero typos, broken Markdown, or truncated X posts.
- **Evidence**: Record proofread completion note for all 3 channels.
- **Stop / Failure Condition**: Truncated text, garbled Japanese/English, or broken code/link formatting blocks posting.

### AN-5: Anonymous HTTP 200 Link, Preview & Zero-Staging-URL Check
- **Target**: Every URL embedded in the 6 final drafts.
- **Procedure**: Open every link in an incognito/anonymous browser to verify HTTP 200 delivery and confirm zero `pgextwin-build-staging`, `*-clean-candidate`, or `*-dev` URLs remain.
- **Pass Criteria**: 100% of embedded URLs return anonymous HTTP 200; 0 staging/candidate/dev URLs.
- **Evidence**: Save anonymous URL check log.
- **Stop / Failure Condition**: Any 404 link or staging/candidate URL immediately blocks posting.

### AN-6: Owner Final Approval, Posting Sequence & Post-Post Verification
- **Target**: Live publication sequence and post-post readback.
- **Procedure**: Obtain explicit owner approval (`{{ANNOUNCEMENT_OPERATOR_SIGN_OFF}}`), post in canonical order (**1. Website News -> 2. GitHub Release/Discussions -> 3. X**), then verify each live post in an anonymous browser.
- **Pass Criteria**: All 3 channels live with working links and clean rendering; owner sign-off recorded.
- **Evidence**: Archive live post URLs and signed checklist.
- **Stop / Failure Condition**: If any live post shows a broken link or wrong checksum, pause subsequent channels and correct or hold per `#1519`.

## 2. Unconfirmed `null` Tokens Maintained in This Checklist (11 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{RELEASE_DATE}}` | `null` | Confirmed official public launch date (YYYY-MM-DD). |
| `{{CLI_VERSION}}` | `null` | Confirmed CLI 1.0 production version string. |
| `{{CLI_RELEASE_TAG}}` | `null` | Confirmed CLI 1.0 GitHub Release tag. |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | `null` | Confirmed anonymous HTTP 200 GitHub Release download URL. |
| `{{CLI_EXE_URL}}` | `null` | Confirmed anonymous HTTP 200 pgextwin.exe download URL. |
| `{{CLI_SHA256}}` | `null` | Measured lowercase SHA-256 of production pgextwin.exe. |
| `{{SIGNED_FEED_URL}}` | `null` | Confirmed live signed catalog feed v1 URL. |
| `{{DISCUSSIONS_URL}}` | `null` | Confirmed live GitHub Discussions URL after Phase B enablement. |
| `{{SECURITY_ADVISORY_URL}}` | `null` | Confirmed live GitHub Private Vulnerability Reporting URL. |
| `{{GA_ID}}` | `null` | GA4 measurement ID issued in W5 SEO phase (ledger-tracked, not pasted in announcement copy). |
| `{{ANNOUNCEMENT_OPERATOR_SIGN_OFF}}` | `null` | Owner/operator handle and UTC timestamp upon completing AN-1..AN-6. |
