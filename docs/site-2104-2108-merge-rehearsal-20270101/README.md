# Site Generation Patch Merge Rehearsal (#2104 + #2108) — 2027-01-01

`pgextwin/catalog` 現行 `main`（`ea8a8715b4ecfb2584d6df335e077994287a4fce`）の隔離コピー上で、stagingドラフトPR `#2104`（HEAD `7ddfd49656336a742aeb348dc479cff552aea0ae`）と `#2108`（HEAD `ed6e087daa5b0e1d3f78d2fec02e0b176ac838fb`）の両順適用リハーサル・競合解消パッチ候補作成・両適用後の機械照合を実施した記録です。

> 本PRは **リハーサル記録と解消パッチ候補のみ** を `pgextwin/pgextwin-build-staging` に置くドラフトPRです。`pgextwin/catalog` / `pgextwin/build` への直接変更・マージ・公開・署名・上流送信は一切行っていません。新規ゲート・分母・正式結合条件の追加もありません。

## 1. 両順適用リハーサル結果（競合の有無）

| 適用順 | 1本目 (`git apply --check`) | 2本目 (`git apply --check`) | 2本目 (`git apply -3`) |
| --- | --- | --- | --- |
| `#2104 → #2108` | OK | **CONFLICT** (`tools/site/build_site.py:116`) | **CONFLICT** (`tools/site/build_site.py` 2箇所; `.github/workflows/pages-deploy.yml` は競合なし) |
| `#2108 → #2104` | OK | **CONFLICT** (`tools/site/build_site.py:118`) | **CONFLICT** (`tools/site/build_site.py` 同一2箇所) |

### 競合箇所（2箇所・両順とも同一）

1. **`tools/site/build_site.py` — `JS` 定数（`filter.js` の `apply()` 関数）**
   - `#2104`: スロット単位の絞り込み（`data-origins` / `data-pg-central` / `data-pg-external`）を追加
   - `#2108`: 収録/外部の内訳カウンタ（`shownC`, `shownE`）と `{central}` / `{external}` 置換を追加
   - **解消**: `#2104` の `originOk` / `pgOk` 判定を維持しつつ、一致カードに対して `#2108` の `shownC` / `shownE` 集計とテンプレート置換を実行（DOMセクション配置と一致）。
2. **`tools/site/build_site.py` — `site/{lang}/cli.html` 生成ブロック**
   - `#2104`: オンライン標準の `pgextwin install` 例2行から `--proof-dir` を除去
   - `#2108`: 直下のリンク文言を `{c['link_install']}` / `{c['link_cliref']}` にローカライズし、`chrome(lang,1,body,path=f"{lang}/cli.html")` へ `path=` を追加
   - **解消**: `--proof-dir` 除去・リンク文言ローカライズ・`chrome(..., path=f"{lang}/cli.html")` のすべてを統合。

## 2. 推奨適用順と解消パッチ候補

- **一括適用（推奨）**: `combined-2104-2108.patch` を `pgextwin/catalog` (`ea8a8715`) へ単一適用
- **2段適用する場合の推奨順**: **`#2104`（P1/P2サイト生成ロジック修正）→ `2108-after-2104.patch`（軽微欠陥・文言・言語切替・ルートHTML・`pages-deploy.yml`）**
- **等価性**: 一括適用（`combined-2104-2108.patch`）と2段適用（`#2104` → `2108-after-2104.patch`）の作業ツリーは `diff -ru --exclude=.git` で**バイト完全一致**（forward / reverse `git apply --check` ともに PASS、`.github/workflows/pages-deploy.yml` YAML妥当性 OK）。

## 3. 両適用後の生成結果 機械照合サマリー

`python3 tools/site/build_site.py` 実行結果: `site=generated files=56`

| 項目 | EN | JA | 判定 |
| --- | --- | --- | --- |
| `index.html` install例総数 / ミスマッチ | 79件（カード78＋トップ1） / 0件 | 79件（カード78＋トップ1） / 0件 | PASS |
| PG19 install例 (`pg_hint_plan` / `pgaudit`) | `1.9.0` rev `1` / `19.0` rev `1` | `1.9.0` rev `1` / `19.0` rev `1` | PASS |
| `--proof-dir` 残存 (`index.html` / `cli.html`) | `0` / `0` | `0` / `0` | PASS |
| 外部絞り込み PG15–19件数（`pg_show_plans` PG15–18含む） | `5, 5, 5, 6, 2` | `5, 5, 5, 6, 2` | PASS |
| 言語切替（EN 26 + JA 26） | `52/52` 一致（ミスマッチ `0`） | 同左 | PASS |
| 件数内訳（初期表示・`filter.js` 連動） | `85`（収録 `78`・外部/スタンドアロン `7`） | `85`（収録 `78`・外部/スタンドアロン `7`） | PASS |
| 公式優先 369 ダウンロードリンク維持 | `369/369`（欠落 `0`、baseと同数） | `369/369`（欠落 `0`、baseと同数） | PASS |
| JA開発者向け未訳リンク残存 | — | `0` 件 | PASS |
| ルートページ (`site/index.html`) 装飾・上書き防止 | `assets/styles.css` 適用、`pages-deploy.yml` 上書きなし | 同左 | PASS |
| 非収録23件 vs 公式ビルド監視5件 別枠明示 | `Official builds under observation (5)`（重複 `0`） | `公式ビルド監視中 (5)`（重複 `0`） | PASS |

## 4. 収録ファイル

- `combined-2104-2108.patch`: `pgextwin/catalog` `ea8a8715` 向けの統合解消パッチ候補
- `2108-after-2104.patch`: `#2104` 適用後に競合なしで適用できる `#2108` 解消パッチ候補
- `mechanical-reconciliation.json`: 両順リハーサル・競合・生成結果の全機械照合データ（18/18 assertions PASS）
- `test_site_2104_2108_rehearsal.py`: 機械照合および両解消パッチの検証テスト（`python3 -m unittest`）
