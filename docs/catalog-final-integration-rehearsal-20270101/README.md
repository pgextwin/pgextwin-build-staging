# Catalog Final Integration Rehearsal (#2105 → #2106 → #2110 → #2107 → Site Rebuild) — 2027-01-01

`pgextwin/catalog` 現行 `main`（`ea8a8715b4ecfb2584d6df335e077994287a4fce`）の隔離コピー上で、候補5件（`#2105`、`#2106`、`#2104`＋`#2108` の統合候補 `#2110`、`#2107`）を順に適用し、サイト再生成と全テスト・機械照合を実施した最終統合リハーサル記録です。

> 本PRは **staging上のリハーサル記録のみ** です。`pgextwin/catalog`・`pgextwin/build` への適用・マージ・公開・署名・上流送信・削除は一切行っていません。正式結合条件・ゲート・未完了項目・分母の追加もありません。

## 1. 適用順と競合結果（総競合数: 0件・解消不要）

| 手順 | 対象PR | HEAD | パッチ | `git apply` 結果 | 競合 |
| --- | --- | --- | --- | --- | --- |
| 1 | `#2105`（週次feed/grant同時配信） | `3f7751cb235c259470e19fb6489c0931fc92d0d0` | `candidates/weekly-grant-feed-pair/candidate.patch` | CLEAN OK | 0 |
| 2 | `#2106`（CLI指定版取得共通化） | `bd84ca277657f667312198d76888ef3c213b03dc` | `candidates/cli-public-exact-receipts/candidate.patch` | CLEAN OK | 0 |
| 3 | `#2110`（`#2104`+`#2108` 統合） | `f557310892b297b95f30a2900e434ee7ae6466ba` | `docs/site-2104-2108-merge-rehearsal-20270101/combined-2104-2108.patch` | CLEAN OK | 0 |
| 4 | `#2107`（production E2E 369資産整合） | `cb9d76a5d119eda25b56eb12f2e57e18f1fb3c21` | `docs/cli-production-e2e-fix-candidate-20270101/cli-production-e2e.yml.patch` | CLEAN OK | 0 |
| 5 | サイト再生成 | — | `python3 tools/site/build_site.py` / `--check` | `files=56` PASS | 0 |

- `.github/workflows/pages-deploy.yml` にも `#2105` と `#2110` の双方が触れますが、変更領域が重複しないため素の `git apply` で競合ゼロでした。

## 2. `#2109`＋`#2108` 併用時競合の `#2110` 採用による解消確認

- `dot` が作成した `#2109`（HEAD `2516e2cb228d25757a51ef5b1504d9ae22f00913`）は `#2105`・`#2106`・`#2104`・`#2107` を統合しており、`#2104` 単独の `tools/site/build_site.py` 変更を含むため、`#2108` を併用すると `tools/site/build_site.py` のフィルター処理（`JS` の `apply()`）および `site/{lang}/cli.html` ブロックで競合が発生していました。
- 本リハーサルで **`#2104`＋`#2108` の代わりに競合解消済み統合パッチ `#2110`（`combined-2104-2108.patch`）を採用した結果、全4パッチで競合 0 件・解消不要となり、`#2108` と `#2109` 併用時の `tools/site/build_site.py` フィルター処理競合が完全に解消することを確認しました。**

## 3. テスト・機械照合結果（全PASS）

- **ワークフロー YAML 検証**: 変更4ファイル（`cli-install-grant.yml`, `cli-production-e2e.yml`, `cli-signed-catalog-feed.yml`, `pages-deploy.yml`）すべて YAML パース OK
- **Python `registry-v1` テスト（5モジュール）**: **41/41 OK**（うち `test_pair_delivery` **7/7 OK**）
- **unsigned feed コンパイル**: `369` 資産、SHA-256 `8f142629d4662b35f2adc973a79188236c260fe11ab05981efd96a4e61a09d0d` 一致
- **.NET CLI テスト（SDK `11.0.100`, Linux x64）**:
  - `EnablePgExtWinInstallPlan=false`: `--download-exact-fixture` **36/36 PASS**、`--download-exact-roster` **`slots=369 aliasSlots=10` PASS**、contract checks **1127 PASS**
  - `EnablePgExtWinInstallPlan=true`: `--download-exact-fixture` **36/36 PASS**、`--download-exact-roster` **`slots=369 aliasSlots=10` PASS**、contract checks **274 PASS**（Linux上につき Windows専用2件スキップ）
- **サイト再生成・機械照合（EN/JA）**:
  - `build_site.py`: `files=56`、`build_site.py --check`: **PASS**
  - **公式優先資産リンク維持**: EN **369/369**（欠落 `0`）、JA **369/369**（欠落 `0`）
  - **言語切替**: **52/52**（EN 26 + JA 26、ミスマッチ `0`）
  - **install例**: EN/JA 各 **79/79** 一致（PG19 `pg_hint_plan 1.9.0` rev `1`、`pgaudit 19.0` rev `1`、ミスマッチ `0`）、`--proof-dir` 残存 `0`（`index.html` / `cli.html` とも）
  - **外部絞り込み PG15–19**: EN/JA とも **`5, 5, 5, 6, 2`**
  - **件数内訳**: EN/JA とも **`85`**（収録 **`78`**・外部/スタンドアロン **`7`**）
  - **その他軽微欠陥・別枠明示**: JA開発者向け未訳リンク `0`、ルート `site/index.html` 装飾あり・`pages-deploy.yml` 上書きなし、公式ビルド監視 `(5)` を非収録 `23` 件と別枠明示
