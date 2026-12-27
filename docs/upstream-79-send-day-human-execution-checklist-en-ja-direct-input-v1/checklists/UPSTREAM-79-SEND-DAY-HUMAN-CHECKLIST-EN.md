# Upstream Contact 79 Items — Send-Day Human Execution Checklist (EN)

- **Scope**: Chronological send-day human execution checklist (EN) for dispatching **owner-approved upstream contacts** from the 79-item ledger, bridging `#1420` (`2c2a36ab`) & `#1505` (`32fe2122`) to `#1515` (`bbdbee0a`, reply monitoring) and `#1516` (`7920bb99`, reply templates).
- **Progress**: Send-day checklist direct input **`0/1 -> 1/1` ready**; upstream approval **`0/79`**, live send **`0/79`**, and live reply monitoring **`0/79`** remain unchanged.
- **Verified 79-Item Breakdown (`0` Duplicates / `0` Missing)**:
  - **Contribution / Report Track (25 items)**: `ready` **24** + `defer` **1**
  - **Permission-Request Track (54 items)**: `watch` **6** + `hold` **48**
  - **Total**: **79 items** (`25 + 54 = 79`)

## 1. Chronological Send-Day Checklist (`US-1` .. `US-6`)

### US-1: Pre-Send Gate — Public Launch, W5 SEO & Individual Owner Approval Check
- **Target**: Confirmed prerequisite dates (`{{PUBLIC_LAUNCH_DATE}}`, `{{SEO_COMPLETION_DATE}}`) and owner individual approval list (`{{APPROVED_ITEM_IDS_REF}}`, count `{{OWNER_APPROVED_COUNT_FOR_BATCH}}`).
- **Procedure**: Confirm formal public launch (`#1513`/`#1517`), post-public external verification (`#1507`), and W5 SEO (`#1508`) are all PASS; verify that every item scheduled for `{{UPSTREAM_SEND_DATE}}` has explicit individual owner approval (`#1418`/`#1505`).
- **Pass Criteria**: 100% of prerequisites PASS; 0 unapproved items included in today's send queue.
- **Evidence**: Record prerequisite dates and owner approval reference in `{{SEND_RECEIPT_LEDGER_LOCATION}}`.
- **Stop / Failure Condition**: If public launch, SEO, or individual approval is incomplete, abort send day immediately (`0` messages sent).

### US-2: 79-Item Target Filter & Hold/Defer Exclusion Guard (25 + 54 = 79)
- **Target**: Exact status filtering across all 79 items (`ready 24`, `defer 1`, `watch 6`, `hold 48`).
- **Procedure**: Confirm `hold` 48 and `defer` 1 are strictly excluded unless explicitly re-approved by the owner; confirm today's batch is a strict subset of owner-approved items (`0` duplicates, `0` missing IDs).
- **Pass Criteria**: Zero `hold`/`defer` leakage; exact 79-item reconciliation (`approved_for_today + skipped_or_held == 79`).
- **Evidence**: Save filtered target count breakdown in `{{SEND_RECEIPT_LEDGER_LOCATION}}`.
- **Stop / Failure Condition**: Any `hold` or `defer` item appearing in the active send queue halts dispatch immediately until fixed.

### US-3: Per-Item Content, Live URL & Zero-PII Pre-Flight Check
- **Target**: Each approved message draft from `#1420` right before sending.
- **Procedure**: Verify every referenced public catalog/build URL returns anonymous HTTP 200; confirm zero unreplaced `{{...}}` tokens, zero personal email addresses (`mailto:` 0; point to GitHub Discussions / Private Vulnerability Reporting), and zero private master notes copied into the message.
- **Pass Criteria**: 100% of queued messages pass URL, token, and privacy checks.
- **Evidence**: Record pre-flight PASS check per batch in `{{SEND_RECEIPT_LEDGER_LOCATION}}`.
- **Stop / Failure Condition**: Even 1 unreplaced token, broken link, or leaked personal email blocks sending that item immediately.

### US-4: Paced Authorized Dispatch & Anti-Spam Guard
- **Target**: Active target repository/Issue/Discussion/contact channel for each approved item.
- **Procedure**: Verify each target repository is live (not archived, deleted, or locked) immediately before posting; send manually within `{{SEND_BATCH_PACE_LIMIT}}` without automated bulk blasting or duplicate posts.
- **Pass Criteria**: Every sent item targets a verified active channel within `{{SEND_BATCH_PACE_LIMIT}}`, with zero duplicate posts.
- **Evidence**: Capture live thread URL and UTC send timestamp for each sent item.
- **Stop / Failure Condition**: If a target repo is archived/locked or GitHub rate-limiting triggers, pause the batch and record `{{SEND_DAY_STOP_REASON_OR_NONE}}`.

### US-5: Send Receipt Recording & Immediate Stop on Error/Mismatch
- **Target**: Every dispatched item and any error/bounce event during `{{UPSTREAM_SEND_DATE}}`.
- **Procedure**: Log item ID, send timestamp (UTC), public thread URL, and status (`SENT` / `SKIPPED_ARCHIVED` / `ERROR`) into `{{SEND_RECEIPT_LEDGER_LOCATION}}` immediately after each send. If any wrong-recipient or unexpected policy error occurs, stop the batch immediately.
- **Pass Criteria**: 1-to-1 receipt recorded for every sent message (`{{SEND_DAY_ACTUAL_SENT_COUNT}}`); zero unlogged sends.
- **Evidence**: Updated private receipt ledger (`{{SEND_RECEIPT_LEDGER_LOCATION}}`).
- **Stop / Failure Condition**: Wrong target, unexpected permission block, or missing receipt halts remaining sends immediately.

### US-6: End-of-Day 79-Item Reconciliation & Handoff to `#1515` / `#1516`
- **Target**: Full 79-item end-of-day tally and handoff to post-send reply monitoring (`#1515`) and reply templates (`#1516`).
- **Procedure**: Verify `sent ({{SEND_DAY_ACTUAL_SENT_COUNT}}) + not_sent_or_held == 79` (`0` duplicates, `0` missing), pass the confirmed sent-receipt subset to `#1515` for monitoring, and record `{{UPSTREAM_SEND_DAY_OPERATOR_SIGN_OFF}}`.
- **Pass Criteria**: Exact 79-item reconciliation, `0` unauthorized sends, handoff logged, sign-off completed.
- **Evidence**: Signed end-of-day summary archived in `{{SEND_RECEIPT_LEDGER_LOCATION}}`.
- **Stop / Failure Condition**: Unreconciled counts or unlogged errors block sign-off and next-day batch execution.

## 2. Unconfirmed `null` Tokens Maintained in This Checklist (10 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{PUBLIC_LAUNCH_DATE}}` | `null` | Confirmed official clean cutover / public launch date (YYYY-MM-DD). |
| `{{SEO_COMPLETION_DATE}}` | `null` | Confirmed completion date of W5 SEO external 6 actions (YYYY-MM-DD). |
| `{{UPSTREAM_SEND_DATE}}` | `null` | Actual date when owner-approved upstream sends are executed (YYYY-MM-DD). |
| `{{OWNER_APPROVED_COUNT_FOR_BATCH}}` | `null` | Exact count of items individually approved by the owner for today's batch. |
| `{{APPROVED_ITEM_IDS_REF}}` | `null` | Private reference to the owner-signed list of approved upstream item IDs. |
| `{{SEND_BATCH_PACE_LIMIT}}` | `null` | Owner-approved maximum sends per session/hour to avoid rate-limit or spam flags. |
| `{{SEND_RECEIPT_LEDGER_LOCATION}}` | `null` | Private non-public ledger location where send receipts and thread URLs are saved. |
| `{{SEND_DAY_ACTUAL_SENT_COUNT}}` | `null` | Actual verified count of messages sent on send day. |
| `{{SEND_DAY_STOP_REASON_OR_NONE}}` | `null` | Exact reason if batch was paused/stopped early, or explicit NONE. |
| `{{UPSTREAM_SEND_DAY_OPERATOR_SIGN_OFF}}` | `null` | Operator/owner handle and UTC completion timestamp for US-1..US-6. |
