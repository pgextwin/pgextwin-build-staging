# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `CrunchyData/pg_incremental` `v1.6.1`（正本照合 54/79 → 55/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `pg_incremental`（`CrunchyData/pg_incremental` `v1.6.1` / pinned commit `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`）
- **進捗分子増分（正本照合ベース）**: **`54/79 → 55/79`**（+1件、未準備25件→24件）
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・検証器硬化・メタ集計・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1016`（bridge `#965`、直近 `#1014` `pgfr_analyze`、dot 並行分 `#1015` `PERMISSION-14`、`#1016` 非収録補完を含む全件）**: `pg_incremental` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#748`/`#749`/`#910` 等は診断・HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/extension.json
- 上流リポジトリ: https://github.com/CrunchyData/pg_incremental （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象リリース / タグ: https://github.com/CrunchyData/pg_incremental/releases/tag/v1.6.1 （`v1.6.1`, commit `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`, published `2026-10-27T21:32:23Z`）
- ライセンス: `PostgreSQL`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/CrunchyData/pg_incremental/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `dll-sql`（MSVC x64 ビルド、最小限の Win32 MSVC 互換パッチ適用、`shared_preload_libraries` 不要、`CREATE EXTENSION pg_incremental;` で直接有効化可能）
- 任意連携: 定期スケジューリング利用時は `pg_cron` を併用（`schedule => NULL` で `CALL incremental.execute_pipeline(...)` による手動実行も可能）
- 同梱対象: `lib/pg_incremental.dll`, `share/extension/pg_incremental.control`, SQL/アップグレードスクリプト 7本（`1.0` 〜 `1.6`）, `LICENSE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/CrunchyData/pg_incremental/issues）
- **件名案**: `Notice & check: unofficial Windows x64 packages for pg_incremental v1.6.1 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`CrunchyData/pg_incremental` `v1.6.1`（commit `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`）の非公式 Windows x64 パッケージ（PostgreSQL 15〜19 向け、最小限の Win32 MSVC 互換パッチ適用）を準備中であることを事前連絡。
  2. PostgreSQL License に従い、上流 `LICENSE` および `README.md` を原文同梱し、非公式ビルドである旨と Win32 互換パッチ内容を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等（および Win32 互換パッチの上流還元可否）についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. Win32 MSVC 互換パッチを上流 PR として別途提案するか、事前連絡 Issue 内で共有するかの実運用方針（同一 org の `CrunchyData/pgbouncer_fdw` 連絡方針との整合確認を含む）。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
