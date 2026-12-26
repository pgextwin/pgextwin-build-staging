# 上流連絡準備（HEAD非依存）46/79 → 47/79: `pgmq/pgmq`（`pgmq` v1.13.2）

## 1. 概要と位置づけ
- **対象拡張**: `pgmq`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 純粋SQL/PLpgSQL拡張・`sql-only`）
- **上流リポジトリ**: `https://github.com/pgmq/pgmq`
- **対象バージョン / タグ / コミット**: `1.13.2` / `v1.13.2` / `51468f6ba2afeb4a4a9a67e9a532f37b590a0929`（公開最新リリース `v1.13.2` と一致、公開日 `2026-11-18T04:21:51Z`）
- **ライセンス**: `PostgreSQL`（上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `46/79 → 47/79`（`+1`件。着工前確認でdot担当ドラフトPR `#981` PERMISSION-46 が新規追加されていたため、基準 `#845` 25件＋オープンPR `#960`〜`#981` のうち bridge 用 `#965` 除外の21件＝実数46件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#981`、`#965` bridge除外）**: 重複なし（`#960` PERMISSION-31、`#961` file_textarray_fdw、`#962` sslutils、`#963` PERMISSION-47、`#964` pgroonga、`#966` PERMISSION-49、`#967` semver、`#968` PERMISSION-53、`#969` pldebugger、`#970` PERMISSION-23、`#971` hypopg、`#972` pg_cron、`#973` pg_partman、`#974` PERMISSION-25、`#975` pgaudit、`#976` PERMISSION-35、`#977` orafce、`#978` PERMISSION-10、`#979` pg_hint_plan、`#980` wal2json、`#981` PERMISSION-46）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **第一候補（推奨）**: GitHub Discussions — `https://github.com/pgmq/pgmq/discussions`（公開APIで `has_discussions: true` を確認済み。バグ報告以外の非公式配布連絡・確認に適する）
- **第二候補（代替）**: GitHub Issues — `https://github.com/pgmq/pgmq/issues`（公開APIで `has_issues: true` を確認済み。Discussions 側に適切なカテゴリがない場合に使用）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: main`, `pushed_at: 2026-12-24T00:40:06Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 packages for pgmq v1.13.2 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pgmq` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which prepares unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pgmq` `v1.13.2` (commit `51468f6ba2afeb4a4a9a67e9a532f37b590a0929`) targeting PostgreSQL 15–19 (`pgmq.control`, `pgmq--1.13.2.sql`, and upgrade SQL scripts). In our packaging definition:
  > - The upstream PostgreSQL `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows build, notes that `pgmq` is pure SQL/PLpgSQL without a native DLL, and directs Windows packaging issues to `pgextwin` rather than upstream.
  > - Usage notes mention installing `pg_partman` separately when partitioned queues (`pgmq.create_partitioned`) are needed.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows packaging under the PostgreSQL License.
  >
  > Thank you for maintaining `pgmq`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pgmq/extension.json`
- `https://github.com/pgmq/pgmq`
- `https://github.com/pgmq/pgmq/releases/tag/v1.13.2`
- `https://github.com/pgmq/pgmq/blob/main/LICENSE`
- `https://github.com/pgmq/pgmq/discussions`
- `https://github.com/pgmq/pgmq/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **メンテナの優先連絡窓口**: GitHub Discussions と GitHub Issues の双方が有効だが、どちらを優先すべきかは未確認。
3. **非公式パッケージ配布に関する上流固有の要望**: PostgreSQL License 準拠の表記・免責・サポート分離以外に追加要望があるかは未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
