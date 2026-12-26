# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `timescale/pg_textsearch` `v1.6.1`（73/79 → 74/79）

## 位置づけ・ガバナンス
- **対象（+1件）**: `pg_textsearch`（`timescale/pg_textsearch` `v1.6.1` / pinned commit `857aa8e74cee744a7893a19d67281517011c64f8`）
- **進捗分子増分**: 実PR数ベース **`73/79 → 74/79`**（+1件）
  - 基準 `#845`（25/79）＋ 既存 open PR `#960`〜`#1008`（bridge 用 `#965` を除く48件；dot 並行分 `#1007` `PERMISSION-19` および前件 `#1008` `pgfaceting` を含む）＝ `73/79` → 本ドラフトPR追加で `74/79`
- **79件マスタ行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（非公開マスタ未参照のため行IDは捏造・推測せず未確認と明示）
- **非実施事項**: 正式収録・公開・署名・マージ・Ready化・workflow実行・上流への実送信・個人メールアドレス公開は一切行いません。`#930` 束縛 NOTICE バッチおよび bridge 統合には非接触です。

## 重複確認結果
- **既存 open PR `#960`〜`#1008`（bridge `#965` 除外）**: `pg_textsearch` と重複なし
- **ベースライン `#610`〜`#845`（`CONTRIBUTION-01..25`）**: 重複なし（過去の `#763` は HOLD ビルド入力パックであり上流連絡準備ではない）
- **上流 Issues 内の既存 pgextwin スレッド**: `0` 件

## 公開一次資料
- 定義ファイル: https://github.com/pgextwin/build/blob/main/extensions/pg_textsearch/extension.json
- 上流リポジトリ: https://github.com/timescale/pg_textsearch （`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: true`, `default_branch: main`）
- ピン留めリリース: https://github.com/timescale/pg_textsearch/releases/tag/v1.6.1 （`v1.6.1`, commit `857aa8e74cee744a7893a19d67281517011c64f8`, published `2026-12-05T01:10:24Z`）
- 上流最新リリース（参考）: https://github.com/timescale/pg_textsearch/releases/tag/v1.7.0 （`v1.7.0`, commit `25544c4f1f4d31a742b8fa85bf868470aa822ede`, published `2026-12-24T01:07:31Z`）
- ライセンス: `PostgreSQL`（`LICENSE` および `NOTICE`, `verifyAgainstUpstream: true`）
- 公式連絡経路:
  - 主経路（Issues）: https://github.com/timescale/pg_textsearch/issues
  - 補助経路（Discussions）: https://github.com/timescale/pg_textsearch/discussions

## パッケージ構成の要点（公開定義ベース）
- 対象 PostgreSQL メジャー: `17, 18, 19`（Windows x64；PG 15–16 は上流非対応）
- 配布形態: `dll-sql`（MSVC x64 ビルド、`pg_textsearch.dll` + `pg_textsearch.control` + SQL/アップグレードスクリプト群、`shared_preload_libraries` への追加が必要）
- 同梱対象: `lib/pg_textsearch.dll`, `share/extension/pg_textsearch.control`, `share/extension/pg_textsearch--1.6.1.sql`, アップグレード SQL 24本, `LICENSE`（原文検証）, `NOTICE`（原文検証）, `UPSTREAM-README.md`, `PGEXTWIN-README.md`
- 非公式表記: `"This is not an official Tiger Data / Timescale release."` をパッケージ案内文に明記

## 上流連絡ドラフト（未送信・参考案）
- **状態**: `DRAFT_NOT_SENT`
- **連絡先チャネル**: GitHub Discussions または Issues（https://github.com/timescale/pg_textsearch/discussions / https://github.com/timescale/pg_textsearch/issues）
- **件名案**: `Notice & check: unofficial Windows x64 packages for pg_textsearch v1.6.1 (PG 17-19) via pgextwin`
- **骨子**:
  1. `pgextwin` プロジェクトにおいて、`timescale/pg_textsearch` `v1.6.1`（commit `857aa8e74cee744a7893a19d67281517011c64f8`）の非公式 Windows x64 バイナリパッケージ（PostgreSQL 17〜19 向け）を準備中であることを事前連絡（上流最新 `v1.7.0` の存在も把握している旨を補足）。
  2. PostgreSQL License に従い、上流 `LICENSE`・`NOTICE`・`README.md` を原文同梱し、Tiger Data / Timescale の公式リリースではない旨を明記する予定であることを共有。
  3. 公開前に名称表記・商標／免責文言・案内リンク・Issues/Discussions の希望経路についてメンテナ側の要望がないか確認する。

## 未確認事項（オーナー確認待ち）
1. 79件非公開マスタ上の正確な行ID（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. 上流に新しい `v1.7.0`（2026-12-24 公開）が存在するため、ピン留め中の `v1.6.1` で連絡するか `v1.7.0` 追従後に連絡するかの方針。
3. 連絡先として GitHub Issues と Discussions のどちらを優先するか（いずれも有効）。
4. オーナー承認（`0/79`）および実送信可否・実施タイミング（本PRはドラフト準備のみ、実送信なし）。
