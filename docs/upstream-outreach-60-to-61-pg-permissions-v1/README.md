# 上流連絡準備（HEAD非依存）60/79 → 61/79: `cybertec-postgresql/pg_permissions`（`pg_permissions` v1.6）

## 1. 概要と位置づけ
- **対象拡張**: `pg_permissions`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `sql-only` 拡張、権限一覧・検証ビュー提供、ネイティブDLL不要）
- **上流リポジトリ**: `https://github.com/cybertec-postgresql/pg_permissions`
- **対象バージョン / タグ / コミット**: `1.6` / `REL_1_6` / `bb0746ffc841e99396e912553be9e016b80ae264`（公開最新リリース `REL_1_6` と一致、公開日 `2026-11-20T13:23:26Z`）
- **ライセンス**: PostgreSQL-style（GitHub API上の `license.spdx_id` は `NOASSERTION` だが、上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `60/79 → 61/79`（`+1`件、基準 `#845` 25件＋オープンPR `#960`〜`#995` のうち bridge 用 `#965` 除外の35件＝60件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#995`、`#965` bridge除外）**: 重複なし（`#960`〜`#994` および `#995` PERMISSION-13）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/cybertec-postgresql/pg_permissions/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-11-20T13:23:12Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 sql-only packages for pg_permissions 1.6 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_permissions` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which prepares unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pg_permissions` `1.6` (`REL_1_6`, commit `bb0746ffc841e99396e912553be9e016b80ae264`) targeting PostgreSQL 15–19 (`pg_permissions.control` and the 12 upstream SQL files including `pg_permissions--1.6.sql`). In our packaging definition:
  > - The upstream `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows build, notes that `pg_permissions` is a pure SQL extension without a native DLL, and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows packaging under the upstream `LICENSE`.
  >
  > Thank you for maintaining `pg_permissions`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_permissions/extension.json`
- `https://github.com/cybertec-postgresql/pg_permissions`
- `https://github.com/cybertec-postgresql/pg_permissions/releases/tag/REL_1_6`
- `https://github.com/cybertec-postgresql/pg_permissions/blob/master/LICENSE`
- `https://github.com/cybertec-postgresql/pg_permissions/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **GitHub API上のライセンス自動判定**: APIは `NOASSERTION` を返すため、上流 `LICENSE` 本文の最終確認および同梱確認は維持する。
3. **非公式パッケージ配布に関する上流固有の要望**: 名称・免責表記・サポート分離等に関する追加要望の有無は未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
