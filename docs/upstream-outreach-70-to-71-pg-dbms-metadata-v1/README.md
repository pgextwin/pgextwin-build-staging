# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `HexaCluster/pg_dbms_metadata` `v1.1.0`（70/79 → 71/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `pg_dbms_metadata`（`HexaCluster/pg_dbms_metadata` `v1.1.0` / commit `3f57d15f5df673f6bb9da732962865658ee606f2`）
- **進捗分子増分**: 実PR数ベース **`70/79 → 71/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1005`（bridge 用 `#965` を除く45件；dot 並行分 `#1003`・`#1004` および前件 `#1005` `pg_statviz` を含む）＝ `70/79` → 本ドラフトPR追加で `71/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1005`（bridge `#965` 除外）**: `pg_dbms_metadata` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#745` は HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pg_dbms_metadata/extension.json
- 上流リポジトリ: https://github.com/HexaCluster/pg_dbms_metadata （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`）
- 対象リリース / タグ: https://github.com/HexaCluster/pg_dbms_metadata/releases/tag/v1.1.0 （`v1.1.0`, commit `3f57d15f5df673f6bb9da732962865658ee606f2`, published `2026-11-10T08:35:44Z`）
- ライセンス: `PostgreSQL`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/HexaCluster/pg_dbms_metadata/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `sql-only`（純粋な SQL/PLpgSQL 拡張、`dbms_metadata` スキーマ固定、`relocatable = false`、ネイティブ DLL およびプリロード不要）
- 同梱対象: `pg_dbms_metadata.control`, `pg_dbms_metadata--1.1.0.sql`, `pg_dbms_metadata--1.0.0--1.1.0.sql`, `LICENSE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`
- 補足注記: `pg_dbms_metadata.control` に `module_pathname = '$libdir/pg_dbms_metadata'` が残っているが、上流ソースには C ソースおよび共有ライブラリは含まれない

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/HexaCluster/pg_dbms_metadata/issues）
- **件名案**: `Notice & check: unofficial Windows x64 sql-only packages for pg_dbms_metadata v1.1.0 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`HexaCluster/pg_dbms_metadata` `v1.1.0`（commit `3f57d15f5df673f6bb9da732962865658ee606f2`）の非公式 Windows x64 `sql-only` パッケージ（PostgreSQL 15〜19 向け）を準備中であることを事前連絡。
  2. PostgreSQL License に従い、上流 `LICENSE` および `README.md` を原文同梱し、非公式ビルドである旨と `dbms_metadata` スキーマ固定・DLL不要である旨を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. `pg_dbms_metadata.control` 内の `module_pathname` 記述について、非公式パッケージ案内文への補足方法にメンテナ側の要望があるか。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
