# 296枠インベントリ整合実測レポート（v1）

作成: Muse  
対象分子変化: **296枠インベントリ整合実測 `0/1 → 1/1`（+1）**  
実修正パッチ要否: **不要（差分 0 件・重複 0 件・欠落 0 件）**

## 1. 先行判定：残り公開ドキュメントの即パッチ可否（0/10 件）

全 68 文書のうち、候補 PR 適用済み 54 文書（`build-clean-candidate` PR #1 HEAD `9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6`・`catalog-clean-candidate` PR #2 HEAD `f2677bc56fd0f04af66ca622c6ab866d83474486`）および PR #1576 で候補 `CLI_SHA256` 適用パッチ化済みの 4 文書を除いた **残り 10 文書** を全件検査しました。

| docId | 適用先スロット | 残存未確定トークン | 即パッチ可否 |
|---|---|---|---|
| `changelog-en` / `changelog-ja` | `build/catalog: CHANGELOG*.md` | `{{CLI_VERSION}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}` | 不可（切替日・正式タグ待ち） |
| `docs-hub-en` / `docs-hub-ja` | `catalog: site/{en,ja}/docs/index.md` | `{{CLI_RELEASE_TAG}}`, `{{REVIEW_DATE}}` | 不可（切替日・正式タグ待ち） |
| `privacy-en` / `privacy-ja` | `catalog: site/{en,ja}/docs/privacy.md` | `{{EFFECTIVE_DATE}}`, `{{GA_ID}}` | 不可（発効日・GA_ID 待ち） |
| `release-notes-en` / `release-notes-ja` | `build: docs/releases/release-notes-*.md` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_CATALOG_SHA256}}` | 不可（切替日・正式 SHA 待ち） |
| `terms-en` / `terms-ja` | `catalog: site/{en,ja}/docs/terms.md` | `{{EFFECTIVE_DATE}}` | 不可（発効日待ち） |

真正値が既に揃っている未適用公開文書は **0/10 件** のため、指示に従い **296枠インベントリ整合の実測** へ切り替えました。

## 2. 296枠・63拡張・非収録29件の実測突合結果

実リポジトリ 2 本の現行候補 HEAD から実ファイルを直接取得して全件突合しました。

- **build 側**: `pgextwin/build-clean-candidate` PR #1（`candidate/ready20-docs-20261228`, HEAD `9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6`）
- **catalog 側**: `pgextwin/catalog-clean-candidate` PR #2（`candidate/ready20-docs-20261228`, HEAD `f2677bc56fd0f04af66ca622c6ab866d83474486`）

| 項目 | build 側実測 | catalog 側実測 | 期待値 | 差分 | 判定 |
|---|---|---|---|---|---|
| 収録拡張数 | **63**（`extensions/*/extension.json`） | **63**（`site/data/central-preview.json`） | 63 | 0 | PASS |
| 総枠数（PG 15–19 × 拡張） | **296** | **296** | 296 | 0 | PASS |
| PG 15 枠数 | 59 | 59 | 59 | 0 | PASS |
| PG 16 枠数 | 61 | 61 | 61 | 0 | PASS |
| PG 17 枠数 | 61 | 61 | 61 | 0 | PASS |
| PG 18 枠数 | 62 | 62 | 62 | 0 | PASS |
| PG 19 枠数 | 53 | 53 | 53 | 0 | PASS |
| 非収録拡張数 | — | **29**（`site/data/not-included.json`） | 29 | 0 | PASS |
| 公式監視拡張数 | — | **5**（`site/data/official-watch.json`） | 5 | 0 | PASS |
| 63拡張 ∩ 非収録29件 | 0 | 0 | 0 | 0 | PASS |
| 公式監視5件 ⊆ 63拡張 | True（5/5） | True（5/5） | True | 0 | PASS |

### 内訳検算
- 全 PG 15–19（5 系統）対応拡張: **52 拡張 × 5 = 260 枠**
- 一部 PG 系統のみ対応拡張: **11 拡張 = 36 枠**（`pg_bulkload` [18], `pg_failover_slots` [15–18], `pg_store_plans` [15–18], `pg_textsearch` [17–19], `pg_variables` [15–18], `pgfr_analyze` [15–18], `pgfr_record` [15–18], `plan_filter` [15–18], `pllua` [16], `timescaledb` [16–18], `timeseries` [15–18]）
- 合計: `260 + 36 = 296 枠`、`59 + 61 + 61 + 62 + 53 = 296 枠`（完全一致）。
- `variants/pgsentinel-pg15`（`pgsentinel` 1.5.2, PG 15–19）は既存 63 拡張内 `pgsentinel` のビルド変種であり、重複枠は生じません。
- `build/extensions/*` 全 63 拡張でディレクトリ名と `extension.json.name` が 63/63 一致し、参照される `adapter.ps1` およびテスト契約ファイルも欠落 0 件です。

### 非インベントリ衛生メモ（差分 0・実修正パッチ不要の補足）
- `build-clean-candidate` 側に `scripts/__pycache__/*.pyc` が 4 ファイル追跡されていますが、296枠・63拡張・非収録29件のインベントリ整合には影響ありません。
- `catalog-clean-candidate` の `site/data/central-preview.json` は `releaseEligible: false`（公開前候補状態の想定通り）です。

## 3. 検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/inventory-296-live-consistency-audit-v1/verify_inventory_296_live_audit.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/inventory-296-live-consistency-audit-v1 -p "test_*.py" -v
```
