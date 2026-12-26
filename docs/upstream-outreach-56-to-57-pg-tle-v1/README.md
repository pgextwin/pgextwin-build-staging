# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `aws/pg_tle` `v1.5.3`（正本照合 56/79 → 57/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `pg_tle`（`aws/pg_tle` `v1.5.3` / pinned commit `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`）
- **進捗分子増分（正本照合ベース）**: **`56/79 → 57/79`**（+1件；直近 dot 並行分 `#1019` 含む合算ベースでは `57/79 → 58/79`）
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・検証器硬化・メタ集計・課金・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1020`（bridge `#965`・`#1016` 非収録補完・dot 並行分 `#1019` `PERMISSION-08`・直近 `#1020` `credcheck` を含む全件）**: `pg_tle` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#866`/`#870` 等は NOTICE 診断バッチであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pg_tle/extension.json
- 上流リポジトリ: https://github.com/aws/pg_tle （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`）
- 対象リリース / タグ: https://github.com/aws/pg_tle/releases/tag/v1.5.3 （`v1.5.3`, commit `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`, published `2026-10-08T22:16:36Z`）
- ライセンス: `Apache-2.0`（`LICENSE` および `NOTICE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/aws/pg_tle/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `dll-sql`（MSVC x64 ビルド、`win_flex` + 最小限の Win32 MSVC 互換パッチ適用、`shared_preload_libraries = 'pg_tle'` およびサーバ再起動が必要）
- 同梱対象: `lib/pg_tle.dll`, `share/extension/pg_tle.control`, SQL/アップグレードスクリプト 15本（`1.0.0` 〜 `1.5.3`）, `LICENSE`（原文検証）, `NOTICE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/aws/pg_tle/issues）
- **件名案**: `Notice & check: unofficial Windows x64 packages for pg_tle v1.5.3 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`aws/pg_tle` `v1.5.3`（commit `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`）の非公式 Windows x64 パッケージ（PostgreSQL 15〜19 向け、最小限の Win32 MSVC 互換パッチ適用）を準備中であることを事前連絡。
  2. Apache-2.0 ライセンスに従い、上流 `LICENSE`・`NOTICE`・`README.md` を原文同梱し、AWS 公式リリースではない旨と Win32 互換パッチ内容を明記する予定であることを共有。
  3. 公開前に名称表記・商標／免責文言・案内リンク等（および Win32 互換パッチの上流還元可否）についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. AWS 商標・非公式表記の免責文言および Win32 MSVC 互換パッチの上流 PR 提案有無。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
