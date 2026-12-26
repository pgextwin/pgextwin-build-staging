# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `cybertec-postgresql/pgfaceting` `v0.2.0`（71/79 → 72/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `pgfaceting`（`cybertec-postgresql/pgfaceting` `v0.2.0` / commit `753be8ee758c775af4c64e7794f8083a5d3960a5`）
- **進捗分子増分**: 実PR数ベース **`71/79 → 72/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1006`（bridge 用 `#965` を除く46件；前件 `#1006` `pg_dbms_metadata` を含む）＝ `71/79` → 本ドラフトPR追加で `72/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1006`（bridge `#965` 除外）**: `pgfaceting` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#771`/`#772` は HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pgfaceting/extension.json
- 上流リポジトリ: https://github.com/cybertec-postgresql/pgfaceting （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象タグ: https://github.com/cybertec-postgresql/pgfaceting/tree/v0.2.0 （`v0.2.0`, commit `753be8ee758c775af4c64e7794f8083a5d3960a5`）
- ライセンス: `BSD-3-Clause`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/cybertec-postgresql/pgfaceting/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `sql-only`（純粋な SQL/PLpgSQL 拡張、`faceting` スキーマ固定、`relocatable = false`, `superuser = false`、ネイティブ DLL およびプリロード不要）
- 実行時依存: `roaringbitmap`（`pg_roaringbitmap`、本パッケージには非同梱）が必要。対応する `pgextwin` `roaringbitmap` パッケージを先に導入し、`CREATE EXTENSION roaringbitmap; CREATE EXTENSION pgfaceting;` の順で有効化。
- 同梱対象: `pgfaceting.control`, `pgfaceting--0.2.0.sql`, `LICENSE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/cybertec-postgresql/pgfaceting/issues）
- **件名案**: `Notice & check: unofficial Windows x64 sql-only packages for pgfaceting v0.2.0 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`cybertec-postgresql/pgfaceting` `v0.2.0`（commit `753be8ee758c775af4c64e7794f8083a5d3960a5`）の非公式 Windows x64 `sql-only` パッケージ（PostgreSQL 15〜19 向け）を準備中であることを事前連絡。
  2. BSD-3-Clause ライセンスに従い、上流 `LICENSE` および `README.md` を原文同梱し、非公式ビルドである旨および `roaringbitmap` 依存（別パッケージ導入前提）を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. `roaringbitmap` 依存の案内表記や非公式パッケージ免責文言について、CYBERTEC メンテナ側の希望があるか（同一 org の `pg_permissions` 連絡方針との整合確認を含む）。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
