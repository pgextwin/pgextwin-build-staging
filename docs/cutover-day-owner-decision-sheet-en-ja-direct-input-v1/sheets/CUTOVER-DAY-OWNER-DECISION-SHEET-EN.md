# Cutover-Day Owner Decision Sheet (EN)

- **Scope**: Numbered-option owner decision sheet (EN) for **Phase B cutover day**, anchored to `#1514` (`c5864ba1`, latest G1 evidence delta) and `#1513` (`4d8b0415`, Phase B cutover-day checklist `PB-1`..`PB-6`).
- **Policy Guardrails**: No new formal gates or denominators are added. The 12 placeholder policy decisions (decided 2026-12-27 20:58 JST: official cutover date, 90-day deprecation notice w/ security exception, 7-day best-effort security initial response, zero personal email disclosure / `mailto:` 0 via GitHub PVR & Discussions, GA4 in W5 SEO, Discussions & PVR in W3 Phase B) are NOT re-asked here.
- **Progress**: Owner decision sheet direct input **`0/1 -> 1/1` ready**; G1 live confirmation **`0/1`**, Phase B cutover **`0/2`**, and public launch **`0/1`** remain unchanged.
- **Session Metadata (Kept `null` Until Cutover Day)**:
  - Cutover Date: `{{CUTOVER_RELEASE_DATE}}` (`null`)
  - Decision Session ID: `{{OWNER_DECISION_SESSION_ID}}` (`null`)
  - Re-Measured Build Targets: `{{REMEASURED_BUILD_TARGET_SUMMARY}}` (`null`)
  - Re-Measured Catalog Targets: `{{REMEASURED_CATALOG_TARGET_SUMMARY}}` (`null`)
  - Admin 5 Items Read-Only Summary: `{{ADMIN_5_ITEMS_READONLY_SUMMARY}}` (`null`)

## 1. Cutover-Day Owner Decisions (`OD-1` .. `OD-7`)

### OD-1: G1 Exact Target Re-Measurement & Phase B Start Go/No-Go
- **Context**: Based on `#1514` + `#1513` (`PB-1`) live re-measurement of all 4 repositories and archive-27 protection check.
- **Options**:
  1. **(Recommended) Approve GO for Phase B** — Proceed to `PB-2` only after confirming all 4 re-measured repo IDs/HEADs match expectations and all 27 archived repos are protected.
  2. **HOLD cutover start** — Pause until a specific HEAD drift, pre-cutover item, or candidate delta is resolved.
  3. **NO-GO / Reschedule** — Cancel today's cutover window with zero repository mutations.
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-2: Admin 5 Read-Only Inspection Items Disposition
- **Context**: Disposition of `#1472`/`#1495` 5 admin read-only items (`{{ADMIN_5_ITEMS_READONLY_SUMMARY}}`; names/counts only, no secret values stored).
- **Options**:
  1. **(Recommended) Confirm all 5 items verified & inheritance plan finalized** — Proceed with zero missing signing/deploy settings and zero unintended webhooks/apps.
  2. **Defer non-blocking optional items to post-cutover** — Record explicit owner waiver only for non-security optional items.
  3. **HOLD Phase B** — Stop immediately until missing secrets/variables/bypass rules are audited.
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-3: Build-Line to Catalog-Line Cutover Pacing
- **Context**: Execution order across `B-1..B-7` (build line) and `C-1..C-8` (catalog line) per `#1499`/`#1513`.
- **Options**:
  1. **(Recommended) Sequential gated switch (Build PASS -> Catalog)** — Complete `B-1..B-7` readback PASS before starting `C-1..C-8`.
  2. **Stop after Build line for extended observation** — Hold Catalog switch until Build anonymous readback stabilizes.
  3. **Abort before switching** — Keep both lines untouched (`0/2`).
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-4: Legacy `-dev` Repositories Post-Privatization Retention Posture
- **Context**: Handling of renamed private `build-dev` and `catalog-dev` repositories after `PB-2`.
- **Options**:
  1. **(Recommended) Retain private read-only (no deletion)** — Keep both `-dev` repos private for rollback reference and audit trail.
  2. **Retain private & archive after external verification PASS** — Mark private `-dev` repos read-only/archived once `#1507` passes.
  3. **Restore legacy names (Rollback only)** — Trigger only under `BR-3`/`CR-3` rollback.
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-5: Anomaly Response & Rollback Trigger Disposition
- **Context**: Immediate owner ruling if any `PB-2`..`PB-5` check fails (`{{ROLLBACK_TRIGGER_REASON_OR_NONE}}`).
- **Options**:
  1. **(Recommended) Immediate freeze & execute `BR-1..BR-5` / `CR-1..CR-6` rollback** — Freeze all downstream steps and restore clean pre-cutover state (`#1493` `git apply -R` if needed).
  2. **Bounded private-only hotfix while frozen** — Fix minor non-security config issue while keeping announcements/SEO frozen.
  3. **No anomaly (`NONE`)** — All `PB-1`..`PB-5` checks passed cleanly.
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-6: Post-Cutover Verification Handoff Authorization
- **Context**: Authorizing sequential human verification checklists at `{{DOWNSTREAM_HANDOFF_START_UTC}}`.
- **Options**:
  1. **(Recommended) Authorize full verification sequence (`#1511` -> `#1512` -> `#1509` -> `#1507`)** — Complete all 4 checklists before SEO or announcements.
  2. **Authorize read-only web/docs verification first (`#1511`, `#1509`, `#1507`) and stage `#1512` Windows E2E separately** — Hold public announcement until `#1512` also passes.
  3. **Hold downstream handoff** — Keep verification paused pending `PB-5` settings fix.
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

### OD-7: SEO (`#1508`), Announcements (`#1496`) & Upstream-79 Gate Sequencing
- **Context**: Strict post-verification launch order (zero early SEO, announcement, or upstream outreach).
- **Options**:
  1. **(Recommended) Strictly sequential: External Verify PASS -> W5 SEO (`#1508`) -> Announcements (`#1496`) -> Upstream-79 Individual Approval (`#1505`/`#1515`/`#1516`)**
  2. **Complete W5 SEO (`#1508`) and hold Announcements/Upstream-79 for a later date**
  3. **Hold all external promotion & outreach indefinitely**
- **Record**: Selected Option: `[ ] 1 / [ ] 2 / [ ] 3` | Note: `null`

## 2. Final Owner Decision Recording Block

| Field | Value |
| --- | --- |
| Selected Options Summary (`OD-1`..`OD-7`) | `{{OD_SELECTED_OPTIONS_SUMMARY}}` (`null`) |
| Rollback Trigger Reason (or `NONE`) | `{{ROLLBACK_TRIGGER_REASON_OR_NONE}}` (`null`) |
| Downstream Handoff Start (UTC) | `{{DOWNSTREAM_HANDOFF_START_UTC}}` (`null`) |
| Decision Recorded At (UTC) | `{{DECISION_RECORDED_AT_UTC}}` (`null`) |
| Owner Final Sign-Off | `{{OWNER_FINAL_SIGN_OFF}}` (`null`) |

## 3. Unconfirmed `null` Tokens Maintained in This Sheet (10 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Official Phase B cutover date (YYYY-MM-DD). |
| `{{OWNER_DECISION_SESSION_ID}}` | `null` | Unique identifier for the live cutover-day owner decision session. |
| `{{REMEASURED_BUILD_TARGET_SUMMARY}}` | `null` | Live re-measured legacy/clean build repo IDs, HEADs, and visibility. |
| `{{REMEASURED_CATALOG_TARGET_SUMMARY}}` | `null` | Live re-measured legacy/clean catalog repo IDs, HEADs, and Pages state. |
| `{{ADMIN_5_ITEMS_READONLY_SUMMARY}}` | `null` | Owner read-only name/count check summary for the 5 admin items (no secret values). |
| `{{OD_SELECTED_OPTIONS_SUMMARY}}` | `null` | Recorded option numbers selected by owner across OD-1..OD-7. |
| `{{ROLLBACK_TRIGGER_REASON_OR_NONE}}` | `null` | Exact reason if rollback was triggered, or explicit NONE on clean PASS. |
| `{{DOWNSTREAM_HANDOFF_START_UTC}}` | `null` | UTC timestamp when post-cutover verification handoff begins. |
| `{{DECISION_RECORDED_AT_UTC}}` | `null` | UTC timestamp when the owner completes this decision sheet. |
| `{{OWNER_FINAL_SIGN_OFF}}` | `null` | Owner handle and final approval signature for cutover-day decisions. |
