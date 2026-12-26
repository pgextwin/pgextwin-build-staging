# 上流連絡準備（HEAD非依存）52/79 → 53/79: `theory/pgtap`（`pgtap` v1.3.4）

## 1. 概要と位置づけ
- **対象拡張**: `pgtap`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `sql-only` 拡張、PostgreSQL Unit Testing Suite）
- **上流リポジトリ**: `https://github.com/theory/pgtap`
- **対象バージョン / タグ / コミット**: `1.3.4` / `v1.3.4` / `968eb53a33114e83042b3bdb0c664b5b80cf8bdf`（公開最新リリース `v1.3.4` と一致、公開日 `2025-10-04T17:39:23Z`）
- **ライセンス表記状況**: GitHub API上の `license` は `null`、リポジトリルートに独立した `LICENSE` ファイルは未配置。`pgextwin/build` では上流 `README.md` の `Copyright (c)` 以降を `verifyAgainstUpstream: true` で照合して `LICENSE` として同梱し、`UPSTREAM-README.md` も同梱する構成。
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `52/79 → 53/79`（`+1`件。着工前確認でdot担当ドラフトPR `#987` PERMISSION-42 が新規追加されていたため、基準 `#845` 25件＋オープンPR `#960`〜`#987` のうち bridge 用 `#965` 除外の27件＝実数52件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#987`、`#965` bridge除外）**: 重複なし（`#960` PERMISSION-31、`#961` file_textarray_fdw、`#962` sslutils、`#963` PERMISSION-47、`#964` pgroonga、`#966` PERMISSION-49、`#967` semver ※同一 `theory` org だが別リポジトリ `theory/pg-semver`、`#968` PERMISSION-53、`#969` pldebugger、`#970` PERMISSION-23、`#971` hypopg、`#972` pg_cron、`#973` pg_partman、`#974` PERMISSION-25、`#975` pgaudit、`#976` PERMISSION-35、`#977` orafce、`#978` PERMISSION-10、`#979` pg_hint_plan、`#980` wal2json、`#981` PERMISSION-46、`#982` pgmq、`#983` pgvector、`#984` PERMISSION-06、`#985` pg_ivm、`#986` pg_bigm、`#987` PERMISSION-42）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/theory/pgtap/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: main`, `pushed_at: 2026-12-25T18:10:13Z`
- **個人情報配慮**: `META.json` 等に含まれる個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 sql-only packages for pgtap v1.3.4 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pgtap` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which builds and packages unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pgtap` `v1.3.4` (commit `968eb53a33114e83042b3bdb0c664b5b80cf8bdf`) targeting PostgreSQL 15–19 (`pgtap.control` and `pgtap--1.3.4.sql`). In our packaging definition:
  > - Because there is no standalone root `LICENSE` file in the repository, we currently extract and verify the `Copyright (c)` license section from `README.md` into `LICENSE` and also bundle the full upstream `README.md` as `UPSTREAM-README.md`.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows x64 package and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences regarding:
  > 1. Unofficial Windows x64 packaging attribution or disclaimers, and
  > 2. Bundling the `README.md` license section as `LICENSE` (or whether a standalone `LICENSE` file is planned upstream).
  >
  > Thank you for maintaining `pgtap`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pgtap/extension.json`
- `https://github.com/theory/pgtap`
- `https://github.com/theory/pgtap/releases/tag/v1.3.4`
- `https://github.com/theory/pgtap/blob/main/README.md`
- `https://github.com/theory/pgtap/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **独立 `LICENSE` ファイルの配置予定および `README.md` 抜粋同梱の適否**: 上流に独立 `LICENSE` が未配置であり、メンテナ側の希望方針は未確認。
3. **同一 `theory` org の他拡張（`theory/pg-semver` `#967`）との連絡調整**: 個別リポジトリ単位で連絡するか、タイミングを揃えるかはオーナー判断が必要。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
