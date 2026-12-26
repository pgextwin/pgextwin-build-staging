# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `HexaCluster/credcheck` `v6.0`（正本照合 55/79 → 56/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `credcheck`（`HexaCluster/credcheck` `v6.0` / pinned commit `ac9127dfe0892579a42bd2255638f9948074a151`）
- **進捗分子増分（正本照合ベース）**: **`55/79 → 56/79`**（+1件、未準備24件→23件）
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・検証器硬化・メタ集計・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1018`（bridge `#965`・dot 並行分 `#1017` `PERMISSION-17`・直近 `#1018` `pg_incremental` を含む全件）**: `credcheck` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#733`/`#804`/`#913` 等は診断・HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/credcheck/extension.json
- 上流リポジトリ: https://github.com/HexaCluster/credcheck （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`）
- 対象リリース / タグ: https://github.com/HexaCluster/credcheck/releases/tag/v6.0 （`v6.0`, commit `ac9127dfe0892579a42bd2255638f9948074a151`, published `2026-10-14T16:35:08Z`）
- ライセンス: `PostgreSQL`（`LICENSE`, `verifyAgainstUpstream: true`）
- 公式連絡経路: https://github.com/HexaCluster/credcheck/issues

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `15, 16, 17, 18, 19`（Windows x64）
- 配布形態: `dll-sql`（MSVC x64 ビルド、`cracklib` 無効、Win32 file-mapping 永続化パッチ適用、`shared_preload_libraries = 'credcheck'` およびサーバ再起動が必要）
- 同梱対象: `lib/credcheck.dll`, `share/extension/credcheck.control`, `share/extension/credcheck--6.0.0.sql`, アップグレード SQL 26本（`0.1.0--0.1.1` 〜 `5.1.0--6.0.0`）, `LICENSE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Issues（https://github.com/HexaCluster/credcheck/issues）
- **件名案**: `Notice & check: unofficial Windows x64 packages for credcheck v6.0 (PG 15-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`HexaCluster/credcheck` `v6.0`（commit `ac9127dfe0892579a42bd2255638f9948074a151`）の非公式 Windows x64 パッケージ（PostgreSQL 15〜19 向け、MSVC x64・`cracklib` 無効・Win32 file-mapping 永続化パッチ適用）を準備中であることを事前連絡。
  2. PostgreSQL License に従い、上流 `LICENSE` および `README.md` を原文同梱し、非公式ビルドである旨および Windows ビルド時の差異（`cracklib` 無効・Win32 パッチ）を明記する予定であることを共有。
  3. 公開前に名称表記・免責文言・案内リンク等（および Win32 永続化パッチの上流還元可否）についてメンテナ側の希望や懸念がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. Win32 file-mapping 永続化パッチの上流 PR 提案有無および同一 org の `HexaCluster/pg_dbms_metadata` 連絡方針との整合確認。
3. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
