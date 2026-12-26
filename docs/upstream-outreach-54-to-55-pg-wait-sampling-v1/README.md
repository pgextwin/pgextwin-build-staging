# 上流連絡準備（HEAD非依存）54/79 → 55/79: `postgrespro/pg_wait_sampling`（`pg_wait_sampling` v1.1.11）

## 1. 概要と位置づけ
- **対象拡張**: `pg_wait_sampling`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `dll-sql` 拡張、待機イベント統計サンプリング、`shared_preload_libraries=pg_wait_sampling` 必要）
- **上流リポジトリ**: `https://github.com/postgrespro/pg_wait_sampling`
- **対象バージョン / タグ / コミット**: `1.1.11` / `v1.1.11` / `7e3a5fc937393596c0a51c5881dd63d7208408d1`（公開最新リリース `v1.1.11` と一致、公開日 `2026-07-13T09:45:12Z`）
- **ライセンス**: PostgreSQL License（GitHub API上の `license.spdx_id` は `NOASSERTION` だが、上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `54/79 → 55/79`（`+1`件、基準 `#845` 25件＋オープンPR `#960`〜`#989` のうち bridge 用 `#965` 除外の29件＝54件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#989`、`#965` bridge除外）**: 重複なし（`#960` PERMISSION-31、`#961` file_textarray_fdw、`#962` sslutils、`#963` PERMISSION-47、`#964` pgroonga、`#966` PERMISSION-49、`#967` semver、`#968` PERMISSION-53、`#969` pldebugger、`#970` PERMISSION-23、`#971` hypopg、`#972` pg_cron、`#973` pg_partman、`#974` PERMISSION-25、`#975` pgaudit、`#976` PERMISSION-35、`#977` orafce、`#978` PERMISSION-10、`#979` pg_hint_plan、`#980` wal2json、`#981` PERMISSION-46、`#982` pgmq、`#983` pgvector、`#984` PERMISSION-06、`#985` pg_ivm、`#986` pg_bigm、`#987` PERMISSION-42、`#988` PERMISSION-37、`#989` pgtap）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/postgrespro/pg_wait_sampling/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-08-21T05:59:02Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 binaries for pg_wait_sampling v1.1.11 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_wait_sampling` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which builds and packages unofficial Windows x64 binaries for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 packages for `pg_wait_sampling` `v1.1.11` (commit `7e3a5fc937393596c0a51c5881dd63d7208408d1`) targeting PostgreSQL 15–19, built with MSVC x64 and including `lib/pg_wait_sampling.dll`, `pg_wait_sampling.control`, and SQL scripts (`pg_wait_sampling--1.1.sql`, `pg_wait_sampling--1.0--1.1.sql`). In our packaging definition:
  > - The upstream `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the build is an unofficial `pgextwin` Windows x64 package, notes `shared_preload_libraries=pg_wait_sampling`, and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows x64 binary redistribution under the PostgreSQL License.
  >
  > Thank you for maintaining `pg_wait_sampling`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_wait_sampling/extension.json`
- `https://github.com/postgrespro/pg_wait_sampling`
- `https://github.com/postgrespro/pg_wait_sampling/releases/tag/v1.1.11`
- `https://github.com/postgrespro/pg_wait_sampling/blob/master/LICENSE`
- `https://github.com/postgrespro/pg_wait_sampling/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **GitHub API上のライセンス自動判定**: APIは `NOASSERTION` を返すため、上流 `LICENSE` 本文の最終確認（PostgreSQL License準拠）および同梱確認は維持する。
3. **非公式バイナリ配布に関する上流固有の要望**: 名称・免責表記・サポート分離等に関する追加要望の有無は未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
