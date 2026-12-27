# `contact_emails_and_ga`-Only 4 Documents Direct Execution Input Pack (Post-G1 Ready)

- **Scope**: The **4 documents (2 EN/JA pairs, 6 write-slots)** blocked solely by `contact_emails_and_ga`
- **Basis**: `#1428` (`b64a7398`) / `#1431` (`8a312dfb`) / `#1422` (`c83a8e9f`) / `#1416` (`975c090b`)
- **Preserved actuals**: `ready 14/68`, `blocked 54/68`, `cleanApplied 0/68`, both required email tokens kept **`null`** (zero fabrication)

## 1. Target 4 Documents, 6 Write-Slots & Live Preimages

| # | docId | lang | Required Token | Destination Repo | Destination Path | Action | Live Preimage (2026-12-27 JST) | `#1416` Template SHA-256 (12 chars) |
|---:|---|---|---|---|---|---|---|---|
| 1 | `code-of-conduct-en` | en | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/build-clean-candidate` | `CODE_OF_CONDUCT.md` | create | `ABSENT` (`7c040213`) | `445c29a81284` (2,027B) |
| 2 | `code-of-conduct-en` | en | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate` | `CODE_OF_CONDUCT.md` | create | `ABSENT` (`0d3ccb8b`) | `445c29a81284` (2,027B) |
| 3 | `code-of-conduct-ja` | ja | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/build-clean-candidate` | `CODE_OF_CONDUCT_ja.md` | create | `ABSENT` (`7c040213`) | `01c70c2f170a` (2,251B) |
| 4 | `code-of-conduct-ja` | ja | `{{CONDUCT_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate` | `CODE_OF_CONDUCT_ja.md` | create | `ABSENT` (`0d3ccb8b`) | `01c70c2f170a` (2,251B) |
| 5 | `accessibility-en` | en | `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate` | `site/en/docs/accessibility.md` | create | `ABSENT` (`0d3ccb8b`) | `883105252007` (2,369B) |
| 6 | `accessibility-ja` | ja | `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/accessibility.md` | create | `ABSENT` (`0d3ccb8b`) | `f71283a0b162` (2,886B) |

- The other 3 tokens in `contact_emails_and_ga` (`{{SECURITY_CONTACT_EMAIL}}`, `{{PRIVACY_CONTACT_EMAIL}}`, `{{GA_ID}}`) are not consumed by these 4 documents.
- The 4 multi-group documents referencing `contact_emails_and_ga` (`security-en`, `security-ja`, `privacy-en`, `privacy-ja`) remain excluded because they also depend on other condition groups.

## 2. Required Owner Inputs (All Currently `null`)

| Token | `#1422` Index | Current Value | Requirement | Unlocks |
|---|---:|---|---|---|
| `{{CONDUCT_CONTACT_EMAIL}}` | #7 | `null` | Owner-provisioned, delivery-verified public email address | `code-of-conduct-en`, `code-of-conduct-ja` (2 docs / 4 slots) |
| `{{ACCESSIBILITY_CONTACT_EMAIL}}` | #9 | `null` | Owner-provisioned, delivery-verified public email address | `accessibility-en`, `accessibility-ja` (2 docs / 2 slots) |

## 3. Post-G1 Execution, Verification & Abort Conditions

1. Receive G1 owner final confirmation (`#1431`) and explicit owner-supplied, delivery-verified real email value(s) per `#1422` (#7 / #9).
2. Create an isolated `values.json` with only the approved real email value(s) (leave all other tokens `null`/omitted).
3. Record current `main` HEAD on `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` and confirm all 6 target paths remain `ABSENT` (abort on any conflict).
4. Run `#1416` `--check-templates`, unit tests, and `--allow-partial --dry-run` confirming only the target 4 docs / 6 write-slots render with 0 remaining `{{...}}` tokens.
5. After execution approval, run `#1416` `--apply` on local checkouts and verify via `git diff --name-only`, 0 placeholders, EN/JA counterpart links, cross-links, and 0 other blocked docs mixed in.

## 4. Rollback

- **Before commit/push**: Remove only the newly created files at the 6 target paths and keep the recorded `main` HEAD.
- **After owner-authorized commit**: Run `git revert` on the docs-only commit, restoring all 6 paths to `ABSENT` with zero unrelated diffs (never force-push, delete repos, or change visibility).
