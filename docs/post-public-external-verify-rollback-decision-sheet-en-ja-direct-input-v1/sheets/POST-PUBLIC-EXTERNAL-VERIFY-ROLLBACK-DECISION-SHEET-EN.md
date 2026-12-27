# Post-Public External Verification Rollback Decision Sheet (EN)

- **Scope**: Rollback decision criteria (`RB-1`..`RB-4`), decision authority, execution steps (`RS-1`..`RS-5`), and EN/JA incident communication copy (`RC-1`..`RC-3`) when an anomaly is detected during `#1507` post-public external verification.
- **Non-Overlapping References**: `#1507` (`c2173a5a`, external verification checklist), `#1517` (`387fbee4`, cutover-day owner decision sheet), `#1518` (`e227148f`, upstream send-day checklist), `#1499` (`a03a6acb`, `BR-1..BR-5` / `CR-1..CR-6`), `#1493` (`5b112a0f`, `git apply -R`).
- **Progress**: Rollback decision sheet direct input **`0/1 -> 1/1` ready**; live external verification **`0/1`**, Phase B **`0/2`**, upstream approval **`0/79`**, and upstream send **`0/79`** remain unchanged.
- **Session Context (Unconfirmed Values Kept `null`)**:
  - Cutover Date: `{{CUTOVER_RELEASE_DATE}}` (`null`) | GA4 ID (SEO phase): `{{GA_ID}}` (`null`)
  - Public Targets: `{{PUBLIC_CATALOG_SITE_URL}}`, `{{PUBLIC_BUILD_REPO_URL}}`, `{{PUBLIC_CATALOG_REPO_URL}}` (`null`)
  - Failing `#1507` Check ID: `{{FAILING_CHECK_ID_OR_NONE}}` (`null`) | Severity: `{{SELECTED_SEVERITY_LEVEL}}` (`null`)

## 1. Decision Authority
- **Decision Owner**: `{{ROLLBACK_DECISION_OWNER_HANDLE}}` — Sole authority to trigger repo rollback (`BR-1..BR-5` / `CR-1..CR-6`) and publish public notices.
- **Verification Operator**: `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}` — Reports `#1507` anomalies immediately and freezes downstream promotion pending owner ruling.

## 2. Rollback Decision Criteria (`RB-1` .. `RB-4`)

### RB-1: Critical Immediate Rollback (`SEV-1`)
- **Trigger Conditions**: Exposed secret/token/personal email (`mailto:` > 0), CLI `pgextwin.exe` SHA-256 mismatch, signed catalog feed trust failure, corrupted Windows `install` E2E behavior, or wrong repository/HEAD published.
- **Mandatory Action**: Immediate freeze of SEO (`#1508`), announcements (`#1496`), and upstream sends (`#1518`) + immediate execution of `RS-1`..`RS-5` (`BR-1..BR-5` / `CR-1..CR-6` / `#1493` `git apply -R`).

### RB-2: High-Severity Freeze & Rollback/Hotfix Decision (`SEV-2`)
- **Trigger Conditions**: GitHub Pages 404 or broken docs site build, unreplaced `{{...}}` tokens exposed on live pages, broken EN/JA or cross-repo links, or anonymous HTTP 404 on public build/catalog/release assets.
- **Mandatory Action**: Freeze all downstream promotion; owner decides between immediate rollback (`RS-3`) or bounded fix + full `#1507` re-verification before unfreezing.

### RB-3: Medium-Severity Bounded Hold (No Promotion) (`SEV-3`)
- **Trigger Conditions**: Minor visual/layout defect with zero security, trust, or download integrity impact.
- **Mandatory Action**: Keep `#1508` SEO, `#1496` announcements, and `#1518` upstream sends on hold until fixed and re-checked.

### RB-4: Clean Verification Pass (No Rollback) (`NONE`)
- **Trigger Conditions**: 100% PASS across `#1507` external verification (site/README, Release/feed, Windows fresh install E2E).
- **Mandatory Action**: Record `NONE` in `{{FAILING_CHECK_ID_OR_NONE}}` / `{{SELECTED_SEVERITY_LEVEL}}`, complete `{{ROLLBACK_SIGN_OFF}}`, and authorize W5 SEO (`#1508`).

## 3. Rollback Execution Sequence (`RS-1` .. `RS-5`)

### RS-1: Freeze All Downstream Promotion & Outreach
- Confirm zero `#1508` SEO submissions, zero `#1496` public announcements, and zero `#1518` upstream messages are triggered.

### RS-2: Capture Sanitized External Verification Failure Evidence
- Save failing `#1507` check ID (`{{FAILING_CHECK_ID_OR_NONE}}`), anonymous HTTP status, and CLI exit code (never store raw secrets/PATs).

### RS-3: Execute Authorized Rollback (`BR-1..BR-5` / `CR-1..CR-6` / `git apply -R`)
- Upon `{{ROLLBACK_DECISION_OWNER_HANDLE}}` approval, execute `#1499` rollback steps (`BR-1..BR-5` for build line, `CR-1..CR-6` for catalog line) and `#1493` `git apply -R` if 68-doc patches were applied.

### RS-4: Anonymous Readback & Archive-27 Integrity Confirmation
- Verify reverted visibility/Pages status in an anonymous browser and confirm all 27 archived repositories remain completely untouched.

### RS-5: Record Decision & Operator/Owner Sign-Off
- Record final ruling, timestamp, and `{{ROLLBACK_SIGN_OFF}}` before scheduling any retry window.

## 4. Incident & Rollback Communication Copy (`RC-1` .. `RC-3`)

### RC-1: Public Temporary Hold / Maintenance Notice
> Notice (`{{CUTOVER_RELEASE_DATE}}`): We are currently reviewing an issue detected during post-launch verification on `{{PUBLIC_CATALOG_SITE_URL}}` (`{{FAILING_CHECK_ID_OR_NONE}}`). Announcements and further updates are temporarily paused while we verify integrity. For questions, please use GitHub Discussions (no personal email addresses are used).

### RC-2: Public Rollback Completed & Next-Window Notice
> Update (`{{CUTOVER_RELEASE_DATE}}`): To protect package and documentation integrity, we have rolled back the recent publication update (`{{SELECTED_SEVERITY_LEVEL}}`). No user action is required. We will share the next release window via GitHub Discussions once full verification passes.

### RC-3: Internal Owner Escalation Brief
> Escalation to `{{ROLLBACK_DECISION_OWNER_HANDLE}}` from `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}`: Post-public external verification (`#1507`) flagged `{{FAILING_CHECK_ID_OR_NONE}}` (proposed severity: `{{SELECTED_SEVERITY_LEVEL}}`) on `{{PUBLIC_CATALOG_SITE_URL}}` / `{{PUBLIC_BUILD_REPO_URL}}` / `{{PUBLIC_CATALOG_REPO_URL}}`. Downstream SEO/announcements/upstream sends are frozen pending your rollback ruling (`RS-3`).

## 5. Unconfirmed `null` Tokens Maintained in This Sheet (10 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Confirmed official clean cutover date (YYYY-MM-DD). |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | Live public catalog website URL under verification. |
| `{{PUBLIC_BUILD_REPO_URL}}` | `null` | Live public build repository URL under verification. |
| `{{PUBLIC_CATALOG_REPO_URL}}` | `null` | Live public catalog repository URL under verification. |
| `{{GA_ID}}` | `null` | GA4 measurement ID issued in W5 SEO phase (kept null until SEO). |
| `{{FAILING_CHECK_ID_OR_NONE}}` | `null` | Failing check ID from #1507 external verification, or explicit NONE. |
| `{{SELECTED_SEVERITY_LEVEL}}` | `null` | Owner-assigned severity ruling (SEV-1 / SEV-2 / SEV-3 / NONE). |
| `{{ROLLBACK_DECISION_OWNER_HANDLE}}` | `null` | Project owner handle authorized to trigger rollback and notices. |
| `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}` | `null` | Operator handle executing #1507 external verification. |
| `{{ROLLBACK_SIGN_OFF}}` | `null` | Final owner sign-off and UTC timestamp after RS-1..RS-5. |
