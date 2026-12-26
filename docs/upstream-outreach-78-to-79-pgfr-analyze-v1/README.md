# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `neptunestation-com/pg_flight_recorder`（`pgfr_analyze`）`v2.32.1`（78/79 → 79/79）

## 位置づけ・ガバナンス
- **対象（+1件・79/79到達単位）**: `pgfr_analyze`（`neptunestation-com/pg_flight_recorder` `v2.32.1` / pinned commit `9510407846835cf38152fc5abc93485c006aeb9d`）
- **進捗分子増分**: 実PR数ベース **`78/79 → 79/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1013`（bridge 用 `#965` を除く53件；前件 `#1013` `index_advisor` を含む）＝ `78/79` → 本ドラフトPR追加で `79/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1013`（bridge `#965` 除外）**: `pgfr_analyze`（`pg_flight_recorder`）と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#682`/`#699`/`#710`/`#795` 等は診断・bridge・HOLD 入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pgfr_analyze/extension.json
- 上流リポジトリ: https://github.com/neptunestation-com/pg_flight_recorder （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象リリース / タグ: https://github.com/neptunestation-com/pg_flight_recorder/releases/tag/v2.32.1 （`v2.32.1`, commit `9510407846835cf38152fc5abc93485c006aeb9d`, published `2026-08-09T23:35:23Z`）
- ライセンス: `Apache-2.0`（`LICENSE` および `NOTICE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/neptunestation-com/pg_flight_recorder/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18`（Windows x64；PG19 は定義対象外）
- 配布形態: `sql-only`（純粋な SQL/PLpgSQL レポート・分析拡張、ネイティブ DLL 不要、`pgfr_analyze/install.sql` および `pgfr_analyze/sql/*.sql` から生成）
- 実行時依存: `pgfr_record`（および推移的に `pg_cron`）が必要。対応する `pgextwin` `pg_cron` / `pgfr_record` パッケージを先に導入し、`CREATE EXTENSION pg_cron; CREATE EXTENSION pgfr_record; CREATE EXTENSION pgfr_analyze;` の順で有効化。
- 同梱対象: `pgfr_analyze.control`, `pgfr_analyze--2.32.1.sql`, `LICENSE`（原文検証）, `NOTICE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/neptunestation-com/pg_flight_recorder/issues）
- **件名案**: `Notice & check: unofficial Windows x64 sql-only packages for pgfr_analyze (pg_flight_recorder) v2.32.1 (PG 15-18) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`neptunestation-com/pg_flight_recorder`（拡張名 `pgfr_analyze`）`v2.32.1`（commit `9510407846835cf38152fc5abc93485c006aeb9d`）の非公式 Windows x64 `sql-only` パッケージ（PostgreSQL 15〜18 向け）を準備中であることを事前連絡。
  2. Apache-2.0 ライセンスに従い、上流 `LICENSE`・`NOTICE`・`README.md` を原文同梱し、非公式ビルドである旨および `pgfr_record` / `pg_cron` 実行時依存を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等（同一リポジトリ由来 `pgfr_record` との一体案内可否を含む）についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. 同一リポジトリ `neptunestation-com/pg_flight_recorder` に属する `pgfr_record` と 1 スレッドでまとめて連絡するか、分離して連絡するかの実送信方針。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
