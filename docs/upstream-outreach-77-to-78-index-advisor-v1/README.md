# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `supabase/index_advisor` `v0.2.1`（77/79 → 78/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `index_advisor`（`supabase/index_advisor` `v0.2.1` / pinned commit `b41d1f5f42f8909091edd6752d1f5006d6535db3`）
- **進捗分子増分**: 実PR数ベース **`77/79 → 78/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1012`（bridge 用 `#965` を除く52件；前件 `#1011` `timeseries` および着工前確認時の dot 並行分 `#1012` `PERMISSION-32` を含む）＝ `77/79` → 本ドラフトPR追加で `78/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1012`（bridge `#965` 除外）**: `index_advisor` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#738` は HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/index_advisor/extension.json
- 上流リポジトリ: https://github.com/supabase/index_advisor （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象リリース / タグ: https://github.com/supabase/index_advisor/releases/tag/v0.2.1 （`v0.2.1`, commit `b41d1f5f42f8909091edd6752d1f5006d6535db3`, published `2026-10-22T11:25:56Z`）
- ライセンス: `PostgreSQL`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/supabase/index_advisor/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `sql-only`（純粋な SQL/PLpgSQL 拡張、ネイティブ DLL およびプリロード不要）
- 実行時依存: `hypopg` が必要。対応する `pgextwin` `hypopg` パッケージを先に導入し、`CREATE EXTENSION index_advisor CASCADE;` で有効化。
- 同梱対象: `index_advisor.control`, SQL/アップグレードスクリプト 5本（`0.1.0` 〜 `0.2.1`）, `LICENSE`（原文検証）, `UPSTREAM-README.md`（optional）

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/supabase/index_advisor/issues）
- **件名案**: `Notice & check: unofficial Windows x64 sql-only packages for index_advisor v0.2.1 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`supabase/index_advisor` `v0.2.1`（commit `b41d1f5f42f8909091edd6752d1f5006d6535db3`）の非公式 Windows x64 `sql-only` パッケージ（PostgreSQL 15〜19 向け）を準備中であることを事前連絡。
  2. PostgreSQL License に従い、上流 `LICENSE` および `README.md` を原文同梱し、非公式ビルドである旨および `hypopg` 実行時依存を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. `hypopg` 依存の案内表記および Supabase 名称に関する非公式免責文言についてメンテナ側の要望があるか。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
