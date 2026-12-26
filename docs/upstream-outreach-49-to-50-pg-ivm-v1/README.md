# 上流連絡準備（HEAD非依存）49/79 → 50/79: `sraoss/pg_ivm`（`pg_ivm` v1.17）

## 1. 概要と位置づけ
- **対象拡張**: `pg_ivm`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `dll-sql` 拡張、Incremental View Maintenance）
- **上流リポジトリ**: `https://github.com/sraoss/pg_ivm`
- **対象バージョン / タグ / コミット**: `1.17` / `v1.17` / `678c37861080aa221b859cefaca98725646dbf7c`（公開最新リリース `v1.17` と一致、公開日 `2026-10-18T03:14:08Z`）
- **ライセンス**: PostgreSQL-style permissive（GitHub API上の `license.spdx_id` は `NOASSERTION` だが、上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `49/79 → 50/79`（`+1`件。着工前確認でdot担当ドラフトPR `#984` PERMISSION-06 が新規追加されていたため、基準 `#845` 25件＋オープンPR `#960`〜`#984` のうち bridge 用 `#965` 除外の24件＝実数49件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#984`、`#965` bridge除外）**: 重複なし（`#960` PERMISSION-31、`#961` file_textarray_fdw、`#962` sslutils、`#963` PERMISSION-47、`#964` pgroonga、`#966` PERMISSION-49、`#967` semver、`#968` PERMISSION-53、`#969` pldebugger、`#970` PERMISSION-23、`#971` hypopg、`#972` pg_cron、`#973` pg_partman、`#974` PERMISSION-25、`#975` pgaudit、`#976` PERMISSION-35、`#977` orafce、`#978` PERMISSION-10、`#979` pg_hint_plan、`#980` wal2json、`#981` PERMISSION-46、`#982` pgmq、`#983` pgvector、`#984` PERMISSION-06）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **第一候補（推奨）**: GitHub Discussions — `https://github.com/sraoss/pg_ivm/discussions`（公開APIで `has_discussions: true` を確認済み。バグ報告以外の非公式配布連絡・確認に適する）
- **第二候補（代替）**: GitHub Issues — `https://github.com/sraoss/pg_ivm/issues`（公開APIで `has_issues: true` を確認済み。Discussions 側に適切なカテゴリがない場合に使用）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: main`, `pushed_at: 2026-10-17T14:52:05Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 binaries for pg_ivm v1.17 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_ivm` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which builds and packages unofficial Windows x64 binaries for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 packages for `pg_ivm` `v1.17` (commit `678c37861080aa221b859cefaca98725646dbf7c`) targeting PostgreSQL 15–19, built with MSVC x64 and including `lib/pg_ivm.dll`, `pg_ivm.control`, and the upstream SQL migration scripts (`1.0` through `1.17`). In our packaging definition:
  > - The upstream `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the build is an unofficial `pgextwin` Windows x64 package and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows x64 binary redistribution under the upstream `LICENSE`.
  >
  > Thank you for maintaining `pg_ivm`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_ivm/extension.json`
- `https://github.com/sraoss/pg_ivm`
- `https://github.com/sraoss/pg_ivm/releases/tag/v1.17`
- `https://github.com/sraoss/pg_ivm/blob/main/LICENSE`
- `https://github.com/sraoss/pg_ivm/discussions`
- `https://github.com/sraoss/pg_ivm/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **GitHub API上のライセンス自動判定**: APIは `NOASSERTION` を返すため、上流 `LICENSE` 本文の最終確認（PostgreSQL-style permissive準拠）および同梱確認は維持する。
3. **メンテナの優先連絡窓口**: GitHub Discussions と GitHub Issues の双方が有効だが、どちらを優先すべきかは未確認。
4. **非公式バイナリ配布に関する上流固有の要望および実送信タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
