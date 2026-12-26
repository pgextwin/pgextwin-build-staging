# 上流連絡準備（HEAD非依存）68/79 → 69/79: `vyruss/pg_statviz`（`pg_statviz` v1.3）

## 1. 概要と位置づけ
- **対象拡張**: `pg_statviz`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `sql-only` 拡張、内部統計時系列分析・可視化用SQL拡張本体のみ同梱。付随Python CLI `src/pg_statviz` は非同梱）
- **上流リポジトリ**: `https://github.com/vyruss/pg_statviz`
- **対象バージョン / タグ / コミット**: `1.3` / `v1.3` / `aae44a83701558d4edb2c8033150fbb873587af6`（上流最新タグ `v1.3` と一致）
- **ライセンス**: PostgreSQL License（GitHub API上の `license.spdx_id` は `NOASSERTION` だが、上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `68/79 → 69/79`（`+1`件。着工前確認でdot担当ドラフトPR `#1003` PERMISSION-30 を確認したため、基準 `#845` 25件＋オープンPR `#960`〜`#1003` のうち bridge 用 `#965` 除外の43件＝実数68件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#1003`、`#965` bridge除外）**: 重複なし（`#960`〜`#1002` および `#1003` PERMISSION-30）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/vyruss/pg_statviz/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-12-18T10:09:30Z`
- **個人情報配慮**: `META.json` 等に含まれる個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 sql-only packages for pg_statviz v1.3 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_statviz` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which prepares unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pg_statviz` `v1.3` (commit `aae44a83701558d4edb2c8033150fbb873587af6`) targeting PostgreSQL 15–19 (`pg_statviz.control` and the 20 upstream SQL files up to `1.3`). In our packaging definition:
  > - The upstream `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows build containing only the PostgreSQL SQL extension (with the companion Python CLI installable separately via pip), and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows SQL-extension packaging under the PostgreSQL License.
  >
  > Thank you for maintaining `pg_statviz`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_statviz/extension.json`
- `https://github.com/vyruss/pg_statviz`
- `https://github.com/vyruss/pg_statviz/tree/v1.3`
- `https://github.com/vyruss/pg_statviz/blob/master/LICENSE`
- `https://github.com/vyruss/pg_statviz/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **GitHub API上のライセンス自動判定**: APIは `NOASSERTION` を返すため、上流 `LICENSE` 本文の最終確認（PostgreSQL License準拠）および同梱確認は維持する。
3. **SQL拡張本体のみ同梱（Python CLI非同梱）に対する上流側の表記要望**: 案内文言に関する追加要望の有無は未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
