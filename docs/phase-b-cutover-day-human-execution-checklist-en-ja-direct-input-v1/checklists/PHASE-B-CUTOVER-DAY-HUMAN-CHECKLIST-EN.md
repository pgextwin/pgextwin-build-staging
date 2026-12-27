# Phase B Cutover-Day Human Execution Checklist (EN)

- **Scope**: Chronological human-facing cutover-day execution checklist (EN) for **Phase B clean repository switch** (`build` line and `catalog` line).
- **Authoritative References (Integrated Without Duplication)**: `#1499` (`a03a6acb`, Phase B pre-execution runbook `B-1..B-7` / `C-1..C-8` / `BR-1..BR-5` / `CR-1..CR-6`), `#1497` (`cd2804ee`) & `#1501` (`383a162d`, G1 exact target presentation), `#1495` (`edc3ec1e`, pre-cutover 5-category checklist & `null` ledger), `#1511` (`e1ad8853`, 68-doc EN/JA link/display checklist), `#1512` (`0d582e8e`, CLI 1.0 Windows E2E checklist).
- **Progress**: Cutover-day checklist direct input **`0/1 -> 1/1` ready**; actual Phase B cutover remains **`0/2` repos** and G1 live confirmation remains **`0/1`**.
- **Unconfirmed Values Rule**: All live repository names, numeric repository IDs, default-branch HEAD SHAs, cutover date (`{{CUTOVER_RELEASE_DATE}}`), and operator sign-off (`{{PHASE_B_OPERATOR_SIGN_OFF}}`) remain `null` until re-measured right before execution.

## 1. Chronological Cutover-Day Checklist (`PB-1` .. `PB-6`)

### PB-1: G1 Exact Target Final Confirmation & Live Re-Measurement Gate (`G1` / `B-1` / `C-1`)
- **Target**: G1 owner sign-off (`#1497`/`#1501`), pre-cutover 5-category checklist (`#1495`, including 5 admin read-only checks), 27 archived repositories (strictly out-of-scope / untouched), and live re-measurement of:
  - Legacy build: `{{LEGACY_BUILD_REPO_NAME}}` (ID `{{LEGACY_BUILD_REPO_ID}}`, HEAD `{{LEGACY_BUILD_HEAD_SHA}}`)
  - Clean build candidate: `{{CLEAN_BUILD_REPO_NAME}}` (ID `{{CLEAN_BUILD_REPO_ID}}`, HEAD `{{CLEAN_BUILD_HEAD_SHA}}`)
  - Legacy catalog: `{{LEGACY_CATALOG_REPO_NAME}}` (ID `{{LEGACY_CATALOG_REPO_ID}}`)
  - Clean catalog candidate: `{{CLEAN_CATALOG_REPO_NAME}}` (ID `{{CLEAN_CATALOG_REPO_ID}}`)
- **Procedure**: Re-measure all four repositories with owner privileges right before starting; confirm zero unexpected commits, zero secret/personal-email leaks (`mailto:` 0), and confirm all 27 archived repos are excluded from every rename/visibility action.
- **Pass Criteria**: G1 approved, all 5 pre-cutover categories PASS, all 4 live targets re-measured and recorded, archive-27 protection confirmed.
- **Evidence**: Save private pre-cutover snapshot log (repo IDs, HEAD SHAs, visibility, protection, Actions permissions; no secret values).
- **Stop / Failure Condition**: Any unconfirmed G1 item, unexpected HEAD drift, secret leak, or unresolved admin `null` item halts Phase B before any rename starts.

### PB-2: Legacy Build & Catalog Rename to `-dev` and Privatization (`B-2` / `C-2`)
- **Target**: Legacy build (`{{LEGACY_BUILD_REPO_NAME}}`) and legacy catalog (`{{LEGACY_CATALOG_REPO_NAME}}`).
- **Procedure**:
  1. Confirm no unintended workflows are running on `{{LEGACY_BUILD_REPO_NAME}}`; rename to `-dev` target and set visibility to **private** (`B-2`).
  2. Disable GitHub Pages publishing on `{{LEGACY_CATALOG_REPO_NAME}}`, then rename to `-dev` target and set visibility to **private** (`C-2`).
- **Pass Criteria**: Both legacy repositories are renamed to `-dev`, return anonymous HTTP 404 (private), and have zero active public Pages endpoints.
- **Evidence**: Record rename timestamps (`{{CUTOVER_RELEASE_DATE}}`), anonymous 404 checks, and private visibility confirmation.
- **Stop / Failure Condition**: Any rename collision, failed privatization, or lingering public Pages endpoint on legacy catalog halts progression to `PB-3`.

### PB-3: Clean Candidate Build & Catalog Rename and Public Cutover (`B-3` / `C-3`)
- **Target**: Clean build candidate (`{{CLEAN_BUILD_REPO_NAME}}`) and clean catalog candidate (`{{CLEAN_CATALOG_REPO_NAME}}`).
- **Procedure**:
  1. Rename `{{CLEAN_BUILD_REPO_NAME}}` to the authorized public build name and confirm **public** visibility (`B-3`).
  2. Rename `{{CLEAN_CATALOG_REPO_NAME}}` to the authorized public catalog name and confirm **public** visibility (`C-3`).
- **Pass Criteria**: Both promoted repositories are reachable with anonymous HTTP 200 and retain exact pre-cutover HEAD SHAs (`{{CLEAN_BUILD_HEAD_SHA}}` and catalog HEAD).
- **Evidence**: Save anonymous HTTP 200 readback logs and post-rename repository ID match records (`{{CLEAN_BUILD_REPO_ID}}` / `{{CLEAN_CATALOG_REPO_ID}}`).
- **Stop / Failure Condition**: Any HTTP 404/5xx, unexpected HEAD mismatch, or repository ID discrepancy triggers immediate freeze and `PB-6` rollback evaluation.

### PB-4: GitHub Pages, Discussions & Private Vulnerability Reporting Enablement (`B-5` / `C-4` / `C-6`)
- **Target**: Public build and public catalog repository features per Placeholder-12 decisions.
- **Procedure**:
  1. Enable **Private Vulnerability Reporting** on public build (`B-5`) and public catalog (`C-6`), keeping personal email undisclosed (`mailto:` 0).
  2. Enable **GitHub Pages** publishing source on public catalog (`C-4`) and confirm live site delivery.
  3. Enable **GitHub Discussions** on public catalog (`C-6`) and record live URLs to resolve `#1504` `null` tokens (`{{DISCUSSIONS_URL}}` / `{{SECURITY_ADVISORY_URL}}`).
- **Pass Criteria**: Public build has `hasPages=false` + PVR enabled; public catalog has Pages HTTP 200 + Discussions enabled + PVR enabled.
- **Evidence**: Save feature-enablement readback and anonymous HTTP 200 verification for Pages and Discussions.
- **Stop / Failure Condition**: Pages build failure, persistent 404, or inability to enable PVR/Discussions halts downstream external verification and announcements.

### PB-5: Post-Cutover Settings Verification & Downstream Checklist Handoff (`B-4`, `B-6..B-7`, `C-5`, `C-7..C-8`)
- **Target**: `main` branch protection, required status checks, least-privilege Actions permissions, and readiness for downstream human verification checklists.
- **Procedure**:
  1. Confirm `main` branch protection, required checks, and least-privilege Actions on both public build (`B-4`) and public catalog (`C-5`).
  2. Confirm readback parity (`B-7` / `C-8`) and hand off sequentially to `#1511` (68-doc EN/JA link & display checklist), `#1512` (CLI 1.0 Windows E2E checklist), `#1509` (non-included 29 EN/JA checklist), and `#1507` (post-public external verification) BEFORE `#1508` (SEO) or `#1496` (announcements).
- **Pass Criteria**: Branch protection and Actions permissions verified on 2/2 public repos; zero unprotected `main` branches; zero leaked `{{...}}` tokens; downstream handoff sequence confirmed.
- **Evidence**: Save read-only settings readback and handoff record under `{{CUTOVER_RELEASE_DATE}}`.
- **Stop / Failure Condition**: Missing branch protection, excessive Actions write permissions, or leaked unreplaced tokens freezes all downstream steps immediately.

### PB-6: Rollback Decision Gate & Archive-27 Integrity Readback (`BR-1..BR-5` / `CR-1..CR-6`)
- **Target**: Full cutover-day Go/No-Go decision and atomic rollback readiness.
- **Procedure**:
  - **If PASS across `PB-1`..`PB-5`**: Verify all 27 archived repositories remain untouched and record `{{PHASE_B_OPERATOR_SIGN_OFF}}`.
  - **If FAIL at any stage**: Freeze all downstream tasks (`#1507` external verify, `#1508` SEO, `#1496` announcements, upstream outreach) and execute `#1499` rollback (`BR-1..BR-5` for build line, `CR-1..CR-6` for catalog line, plus `#1493` `git apply -R` if docs were applied), then read back all 4 repo IDs/HEADs/visibility and archive-27 integrity.
- **Pass Criteria**: Either clean `PB-1`..`PB-5` PASS + archive-27 intact + sign-off recorded, OR complete verified rollback with zero residual public exposure.
- **Evidence**: Archive signed checklist and readback logs.
- **Stop / Failure Condition**: Never proceed to SEO, announcements, or upstream outreach while any `PB-1`..`PB-5` failure remains unresolved.

## 2. Unconfirmed `null` Tokens Maintained in This Checklist (12 Items)

*(In addition, 18 document `null` tokens from `#1499`/`#1504` and 5 admin read-only `null` items from `#1472`/`#1495` remain strictly `null`.)*

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Official Phase B cutover date (YYYY-MM-DD). |
| `{{LEGACY_BUILD_REPO_NAME}}` | `null` | Re-measured live legacy build repository name right before rename. |
| `{{LEGACY_BUILD_REPO_ID}}` | `null` | Re-measured numeric repository ID of legacy build repo. |
| `{{LEGACY_BUILD_HEAD_SHA}}` | `null` | Re-measured default-branch HEAD SHA of legacy build repo. |
| `{{CLEAN_BUILD_REPO_NAME}}` | `null` | Re-measured live clean build candidate repository name right before rename. |
| `{{CLEAN_BUILD_REPO_ID}}` | `null` | Re-measured numeric repository ID of clean build candidate repo. |
| `{{CLEAN_BUILD_HEAD_SHA}}` | `null` | Re-measured default-branch HEAD SHA of clean build candidate repo. |
| `{{LEGACY_CATALOG_REPO_NAME}}` | `null` | Re-measured live legacy catalog repository name right before rename. |
| `{{LEGACY_CATALOG_REPO_ID}}` | `null` | Re-measured numeric repository ID of legacy catalog repo. |
| `{{CLEAN_CATALOG_REPO_NAME}}` | `null` | Re-measured live clean catalog candidate repository name right before rename. |
| `{{CLEAN_CATALOG_REPO_ID}}` | `null` | Re-measured numeric repository ID of clean catalog candidate repo. |
| `{{PHASE_B_OPERATOR_SIGN_OFF}}` | `null` | Owner/operator handle and UTC completion timestamp upon finishing PB-1..PB-6. |
