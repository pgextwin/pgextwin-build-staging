# plpgsql_check 最終5枠 実BUILD_COMPARE証跡・直接適用パック（0/5 → 5/5 READY）

- **対象HEAD（`pgextwin/private-prep` `candidate/final-296-v1`）**: `07f7a08036f0f6c2cbf5147c8069577a228eadae`
- **到達状態**: **ready 5/5（+5枠、0/5 → 5/5）** — PR `#812` 配線後に実行完了した全5枠の実 `BUILD_COMPARE` 成果物（`unsigned-inner.zip` + `readback.json`）をオフライン実物照合し、7/7メンバー・`PACKAGE-INFO.txt` 修正済みライセンス表示（`License: MIT (see LICENSE)`）・`LICENSE`/`UPSTREAM-README.md` の byte-exact 一致を確認済み。
- **ガバナンス**: ドラフトPRのみ（`formalBindingCount=0`、正式収録・公開・署名・マージ・Geminiによるdispatchなし）

## 1. 重複確認結果
- 既存PR `#723`・`#802` は配線前（`e279daef`）の `ready 0/5` HOLDパック、`#812` は `plpgsql_check|15..19` の `private-prep` 配線PRであり、完了済み5 Run（`51870398348`〜`51871845553`）の実成果物照合・ready入力記録を行うPRおよび同一ブランチは **重複なし（0件）**。

## 2. 全5枠 実物照合結果（5/5 READY）

| slot | Run ID | Artifact ID | `unsigned-inner.zip` (B) | ZIP SHA-256 (prefix) | 修正済み表示/通知 | 履歴比較 (`installComparison`) |
|---|---|---|---:|---|---|---|
| `plpgsql_check|15` | `51870398348` | `17881871120` | `128,813` | `cf27063dcc91f53f...` | PASS (`MIT`) | `CHANGED_REVIEW_EXISTING_RETEST_RULE` |
| `plpgsql_check|16` | `51871139497` | `17882345425` | `129,111` | `0a420b93fa60f552...` | PASS (`MIT`) | `CHANGED_REVIEW_EXISTING_RETEST_RULE` |
| `plpgsql_check|17` | `51871400251` | `17881736644` | `129,083` | `9d680e55a6cdc235...` | PASS (`MIT`) | `CHANGED_REVIEW_EXISTING_RETEST_RULE` |
| `plpgsql_check|18` | `51871626430` | `17881797936` | `129,121` | `9efbd23329699524...` | PASS (`MIT`) | `CHANGED_REVIEW_EXISTING_RETEST_RULE` |
| `plpgsql_check|19` | `51871845553` | `17881724414` | `129,549` | `432b144f58d8c6b7...` | PASS (`MIT`) | `CHANGED_REVIEW_EXISTING_RETEST_RULE` |

- 全5枠とも `buildExit=0`、`cleanupSafe=true`、`status=BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY`、`metaStatus=MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY`、`correctedDisplayLineMatched=true`、`diagnosticPackageMetadataVerified=true`、`unsigned-inner.zip` 7/7メンバーと `readback.json` の SHA-256・バイト数が完全一致。
- 追加 dispatch は不要（全5枠の `single-slot-final-<run_id>-a1` が取得済み。再取得コマンドおよび `07f7a080` 上の workflow 入力契約は JSON に全枠記載済み）。

## 3. 正式閉包（`formalBindingCount > 0`）に向けた残存不足入力
1. **`SUP-PLPGSQL-1`（Muse 供給可能）**: 全5枠で `installComparisonToHistoricalReference=CHANGED_REVIEW_EXISTING_RETEST_RULE`（`actualRuntimeCertified=false`）のため、既存再テスト規則に基づく再テスト／ランタイム認証証跡の紐付け。
2. **`SUP-PLPGSQL-2`（Owner 承認＋最終外装必須）**: `freshSbomAndCurrentRecipeBindingStillRequired=true`、`actualOrdinaryPackageMetadataAndSbomValidatedByThisTool=false`、`actualFinalMetadataBinding=false` の解消（最終 producer 外装 ZIP・SPDX/SHA-256 sidecar・正式承認）。
