# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `ChuckHend/pg_timeseries` `v0.2.1`（74/79 → 75/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `timeseries`（`ChuckHend/pg_timeseries` `v0.2.1` / pinned commit `b2ea4cf7289b39df1874cc13a671eb7e0c7e4f1b`）
- **進捗分子増分**: 実PR数ベース **`74/79 → 75/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1009`（bridge 用 `#965` を除く49件；前件 `#1009` `pg_textsearch` を含む）＝ `74/79` → 本ドラフトPR追加で `75/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1009`（bridge `#965` 除外）**: `timeseries`（`pg_timeseries`）と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#701`/`#711`/`#797`/`#842` 等は診断・bridge・HOLD 入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/timeseries/extension.json
- 上流リポジトリ: https://github.com/ChuckHend/pg_timeseries （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象リリース / タグ: https://github.com/ChuckHend/pg_timeseries/releases/tag/v0.2.1 （`v0.2.1`, commit `b2ea4cf7289b39df1874cc13a671eb7e0c7e4f1b`, published `2026-06-15T17:28:15Z`）
- ライセンス: `PostgreSQL`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/ChuckHend/pg_timeseries/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18`（Windows x64；PG19 は定義対象外）
- 配布形態: `sql-only`（純粋な SQL/PLpgSQL 拡張、ネイティブ DLL 不要）
- 実行時依存: `pg_cron`（`shared_preload_libraries = 'pg_cron'`）および `pg_partman` が必要。対応する `pgextwin` `pg_cron` / `pg_partman` パッケージを先に導入し、`CREATE EXTENSION pg_partman; CREATE EXTENSION pg_cron; CREATE EXTENSION timeseries;` の順で有効化。
- 同梱対象: `timeseries.control`, `timeseries--0.2.1.sql`, アップグレード SQL 9本, `LICENSE`（原文検証）, `UPSTREAM-README.md`（`doc/timeseries.md`, optional）, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/ChuckHend/pg_timeseries/issues）
- **件名案**: `Notice & check: unofficial Windows x64 sql-only packages for pg_timeseries (timeseries) v0.2.1 (PG 15-18) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`ChuckHend/pg_timeseries`（拡張名 `timeseries`）`v0.2.1`（commit `b2ea4cf7289b39df1874cc13a671eb7e0c7e4f1b`）の非公式 Windows x64 `sql-only` パッケージ（PostgreSQL 15〜18 向け）を準備中であることを事前連絡。
  2. PostgreSQL License に従い、上流 `LICENSE` およびドキュメントを同梱し、非公式ビルドである旨および `pg_cron`・`pg_partman` 実行時依存を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. `pg_cron` / `pg_partman` 依存および PG15–18 対象範囲の案内表記についてメンテナ側の要望があるか。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
