# Step 4: 非収録ページ表示 残り6件（23/29 → 29/29）直接入力パック（HOLD）

## 結論・live実測サマリー
- **判定**: **表示可能 `0/6`（合計 `23 + 0 = 23/29` / `NO_GO_HOLD`）**
- **live実測根拠**:
  - `pgextwin/catalog` live `main` HEAD: `69cebbe314d2f0ae44406d215c6184c30ded020b`（`site/data/not-included.json`: 13件、`identities/*.json`: 64件、`packages/*.json`: 53件、`packages` なしの `identities`: 11件）
  - PR `#679`（`13/29 → 19/29`）＋ PR `#681`（`19/29 → 23/29`, HEAD `de15e8e49c49c65445c66542649bf8fddf4a1b7f`）により、公開 `pgextwin/catalog` 上の非収録対象は `researchOnlyIdentitiesExtra = 0`（全23件が実体化済み）
  - 残り6件（`remaining_01`〜`remaining_06`）は、PR `#610`（`unified-outreach-public-safe-worksheet.json`, SHA-256 `bbcb6e440e43065e4c4d81cbfbd2cec1bc077e659dada369162c3a76d4f465c8`）で `sourcePrivateAudienceOnly: true` / `sourceRowsPublicExportFalse: 79` / `noPrivateContentExported: true` と定められた私的マスタ領域に属するため、公開リポジトリ `pgextwin/pgextwin-build-staging` へ無断転記・捏造せず全表示項目を `null` として直接入力テンプレート化しました。
- **補足（既存23件の監査状況）**: PR `#681` `not-included-23-report.json` 上、補完10件は全チェック合格、既存 `catalog@main` 13件は `site/data/not-included.json` 内の直接 `lastReviewed` 未設定（うち7件は `identities/` にも日付なし）・8件に `landscape-decisions.json` との文言差分あり（本パックでは既存23件・検証器・dot領域には未接触）。

## 残り6件の表示入力状態（`site/data/not-included.json` 直接投入形式）

| Slot | 通番 | 公開ヒント | `id` | `reason.en/ja` | `lastReviewed` | `officialUrl` | 表示可能 |
|---|---|---|---|---|---|---|---|
| `remaining_01` | 24/29 | PR `#610` `kcacheNotCentral=true`（`pg_stat_kcache`、`catalog` に公開 identity なし） | `null` | `null` | `null` | `null` | No (`HOLD`) |
| `remaining_02` | 25/29 | なし（私的マスタのみ） | `null` | `null` | `null` | `null` | No (`HOLD`) |
| `remaining_03` | 26/29 | なし（私的マスタのみ） | `null` | `null` | `null` | `null` | No (`HOLD`) |
| `remaining_04` | 27/29 | なし（私的マスタのみ） | `null` | `null` | `null` | `null` | No (`HOLD`) |
| `remaining_05` | 28/29 | なし（私的マスタのみ） | `null` | `null` | `null` | `null` | No (`HOLD`) |
| `remaining_06` | 29/29 | なし（私的マスタのみ） | `null` | `null` | `null` | `null` | No (`HOLD`) |

### fixed / null 内訳
- **コア表示3項目（`reason.en`, `reason.ja`, `lastReviewed`, `officialUrl` = 4リーフ項目 × 6件）**: fixed **0** / null **24**
- **識別・配置メタ（`id`, `displayName.en`, `displayName.ja`, `targetTierId`, `officialLabel.en`, `officialLabel.ja` = 6リーフ項目 × 6件）**: fixed **0** / null **36**
- **表示スキーマ合計（10リーフ項目 × 6件）**: fixed **0** / null **60**
- **固定コンテキストメタデータ（`slotKey`, `catalogBaseCommit`, `prerequisiteSupplementPr`, `publicBoundaryRule` × 6件）**: fixed **24**

## 担当別ブロッカー（計 7件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 0 | なし（NOTICE/bridge/seq優先dispatch領域には未接触） |
| `agy` | 0 | なし |
| `オーナー` (`owner`) | 4 | `OWNER-1-AUTHORIZE-PUBLIC-SAFE-EXPORT-REMAINING-6`, `OWNER-2-CONFIRM-PG-STAT-KCACHE-INCLUSION-AND-IDENTITY`, `OWNER-3-APPROVE-PUBLIC-REASONS-AND-TIER-ASSIGNMENT-6`, `OWNER-4-CONFIRM-CANDIDATE-4-SCOPE-AND-FINAL-29-SIGNOFF` |
| `Muse手動確認・適用` (`manual_dispatch_muse`) | 2 | `MUSE-1-VERIFY-LAST-REVIEWED-AND-OFFICIAL-URLS-6`, `MUSE-2-APPLY-TO-CATALOG-AND-RUN-PARITY-CHECKS` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-EXTERNAL-OFFICIAL-LINK-AVAILABILITY-6` |

## 29/29 へ進める手順（ブロッカー解消後）
1. オーナーが `OWNER-1`〜`OWNER-4` を承認し、残り6件の公開可能エクスポート（`id` / `displayName` / `targetTierId` / `reason.en` / `reason.ja`）を確定。
2. Muse が `MUSE-1` として 6件の `lastReviewed`（ISO-8601）と `officialUrl` / `officialLabel` を実測確定（`UPSTREAM-EXTERNAL-OFFICIAL-LINK-AVAILABILITY-6` 確認）。
3. 本パックの `items[].notIncludedJsonEntry` 6件を PR `#681` の `site/data/not-included.json` へ反映し、`sync_not_included_readme.py --check` / `test_not_included.py` / `build_pages.py` / `projection-parity.mjs` / `validate-not-included-29.py` を実行して `29/29` を確定。
