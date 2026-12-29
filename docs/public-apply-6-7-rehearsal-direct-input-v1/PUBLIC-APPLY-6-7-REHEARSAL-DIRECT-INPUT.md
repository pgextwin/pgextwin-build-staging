# 公開反映 6・7 適用リハーサル直接入力（非収録ページ分類・対応中一覧 Website 反映）

- **作成日**: `2026-12-29`
- **ステータス**: staging 適用リハーサル直接入力（ドラフト PR・**`pgextwin/catalog` および `pgextwin/build` 無変更**・公開／マージ／正式収録／署名／上流送信なし）
- **進捗分子**: 内部「公開反映2件 適用リハーサル直接入力」**`0/1 → 1/1`**。親 6「非収録ページ分類 **`0/1`**」・親 7「対応中一覧の公開・Website 反映 **`0/1`**」は公開適用まで **`0/1` 不変**（新規ゲート・新分母の追加なし）。
- **文面方針**: 既存確定文面（`catalog#33`・`#1833`・`#1834`）の参照のみ。新規の公開文面起草および内部 hold 内容の公開側転記は行わない。

## 1. 入力正本（着手時 `gh` 実測照合済み）

| リポジトリ / PR | 状態 | ブランチ | 実測 HEAD / マージコミット | 役割 |
|---|---|---|---|---|
| `pgextwin/catalog#32` | `MERGED` | `feat/catalog-summaries-categories-119-v1` | merge `146be91bf9c7f8f3546b58daefffd40d85f5ee90` | 前提ベースライン（マージ済み） |
| `pgextwin/catalog#33` | `OPEN / draft` | `feat/in-progress-list-page-candidate-v1` | `030f20ae684f092b06c08577edd87559c50dc949` | 非収録 31 件（10/7/5/9）・対応中一覧候補の正本 |
| `pgextwin/pgextwin-build-staging#1833` | `OPEN / draft` | `rehearsal/not-included-4cat-30-direct-input-v1` | `b6390fd38bc7aa199db23734332a9d73f8d4356c` | 項目 6: 非収録 31 件 公開適用直接入力 |
| `pgextwin/pgextwin-build-staging#1834` | `OPEN / draft` | `rehearsal/in-progress-10-website-copy-direct-input-v1` | `8593ff916e49a54be60890ac801fd7d3d274c285` | 項目 7: 対応中 10 件 Website 反映直接入力 |

## 2. 件数整合（ベースライン 31 件 = 10 / 7 / 5 / 9・対応中 10 件 ID 一覧）

- **非収録合計**: **31 件**（収録確定後に正式収録分 $k$ 件を同時控除し $31 - k$ 件へ更新）
- **`in-progress`（対応中・10 件）**: `pg_uuidv7`, `hll`, `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pg_statsinfo`, `pg_similarity`, `pgsodium`, `wrappers`
  - 対応中一覧（項目 7）の基準 10 件と完全一致（収録確定後は $10 - k_{	ext{in\_progress}}$ 件へ更新）。
- **`planned`（対応予定・7 件）**: `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `semver`, `sslutils`, `file_textarray_fdw`, `pldotnet`
- **`ineligible-by-terms`（条件により収録不可・5 件）**: `edb_language_pack`, `asp_bluefin`, `timescaledb_toolkit`, `plpgsql_sec`, `citus`
- **`out-of-scope`（対象外・9 件）**: `postgresql_minor_updates`, `edb_commercial_tools`, `periods`, `documentdb`, `pg_mooncake`, `vectors`, `pg_net`, `zombodb`, `pgagent`

## 3. 適用対象ファイル（`pgextwin/catalog` 側・本 PR では無変更）

1. `site/data/not-included.json`（項目 6 & 7: `catalog#33` 31 件から収録確定分 $k$ 件を同時控除）
2. `tools/site/build_site.py`（項目 6: L282 非収録件数アサーションを $31 - k$ へ整合、L319 `index.html` 固定 `(30)` を動的 `len(non)` へ修正）
3. `tools/site/render_in_progress_candidate.py`（項目 7: 対応中一覧 $10 - k_{	ext{in\_progress}}$ 件を `#1834` 既存文面参照で再生成）
4. `site/en/not-included.html` & `site/ja/not-included.html`（項目 6: `build_site.py` で4分類グループ表示を再生成）
5. `site/en/in-progress.html` & `site/ja/in-progress.html`（項目 7: id・表示名・状態・最終確認日の EN/JA 一覧を再生成）
6. `site/en/index.html` & `site/ja/index.html`（項目 6 & 7: 非収録リンク件数 $31 - k$ と対応中一覧導線を同期）
7. `tools/site/test_not_included_classification.py`（項目 6 & 7: 控除後件数・4分類順序・EN/JA 対訳・`https://` URL・`build_site.py --check` 検証）

## 4. 適用順序

1. 公開直前一括判断の結果から正式収録確定リスト（計 $k$ 件・うち対応中からの控除 $k_{	ext{in\_progress}}$ 件）を確定する。
2. `pgextwin/catalog#32`（merge `146be91b`）が `main` に反映済みであること、`catalog#33`（`030f20ae`）が競合 0 でリベースできることを確認する。
3. `site/data/not-included.json` の控除、`tools/site/build_site.py` の件数整合、対応中一覧（`#1834` 参照）の更新を反映する。
4. `python3 tools/site/build_site.py` および `python3 tools/site/render_in_progress_candidate.py` を実行して EN/JA 静的 HTML を再生成する。
5. 下記「適用前チェック」を全件 PASS させる（公開安全性 grep 0 hits 必須）。
6. 承認済み `catalog` PR を反映・公開し、下記「適用後表示確認」を未ログインブラウザで完了させる。

## 5. 適用前チェック（既存静的テスト）

- `python3 tools/site/build_site.py --check`（exit 0・全生成物一致）
- `python3 tools/site/render_in_progress_candidate.py --check`（exit 0・EN/JA 対応中ページ一致）
- `python3 -m unittest discover -s tools/site -p "test_*.py" -v`（全件 PASS）
- 公開安全性 grep（`site/` に対して内部識別子・私的情報・ローカルパス・未確定マーカー **0 hits**）

## 6. 適用後表示確認項目（EN / JA・未ログイン表示）

1. **未ログイン HTTP 200**: シークレット／未ログインブラウザで `/en/not-included.html`, `/ja/not-included.html`, `/en/in-progress.html`, `/ja/in-progress.html`, `/en/index.html`, `/ja/index.html` が正常表示されること。
2. **言語分離・文字化けゼロ**: EN ページに日本語混入なし、JA ページに文字化け（`U+FFFD`）や未翻訳仮置きなし。
3. **件数一致**: `index.html` の非収録件数、4分類バッジ合計（$31 - k$）、対応中一覧件数（$10 - k_{	ext{in\_progress}}$）が EN/JA とも完全一致。
4. **公開安全性**: 内部 hold 詳細・私的情報・内部判断コードが公開画面に露出していないこと。
5. **リンク健全性**: `index` ↔ `not-included` ↔ `in-progress` 間の導線および全外部公式リンク（`https://`）が正常であること。

## 7. 切り戻し手順

1. `pgextwin/catalog` `main` 上の公開適用コミット SHA を特定する。
2. 新規リバートブランチで `git revert -m 1 <merge_commit_sha>`（単一コミット時は `git revert <commit_sha>`）を実行する（force-push・履歴書き換え禁止）。
3. `python3 tools/site/build_site.py --check` および `python3 -m unittest discover -s tools/site -p "test_*.py" -v` で旧状態の整合を確認する。
4. リバート PR をレビュー・反映し、未ログインブラウザで `/en/`・`/ja/` の復旧を確認する。
5. 原因修正および適用前チェック再 PASS まで、親項目 6・7 は `0/1` を維持する。
