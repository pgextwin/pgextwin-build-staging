# 上流連絡準備（HEAD非依存）57/79 → 58/79: `zubkov-andrei/pg_profile`（`pg_profile` v4.16）

## 1. 概要と位置づけ
- **対象拡張**: `pg_profile`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `sql-only` 拡張、履歴ワークロードレポート、`dblink`・`plpgsql` 依存）
- **上流リポジトリ**: `https://github.com/zubkov-andrei/pg_profile`
- **対象バージョン / タグ / コミット**: `4.16` / `4.16` / `0e80bd0251cf1603b72504dc693f78382563495f`（公開最新リリース `4.16` と一致、公開日 `2026-09-15T14:33:21Z`）
- **ライセンス**: PostgreSQL-style（GitHub API上の `license.spdx_id` は `NOASSERTION` だが、上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `57/79 → 58/79`（`+1`件。着工前確認でdot担当ドラフトPR `#992` PERMISSION-15 を確認したため、基準 `#845` 25件＋オープンPR `#960`〜`#992` のうち bridge 用 `#965` 除外の32件＝実数57件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#992`、`#965` bridge除外）**: 重複なし（`#960`〜`#991` および `#992` PERMISSION-15）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **第一候補（推奨）**: GitHub Discussions — `https://github.com/zubkov-andrei/pg_profile/discussions`（公開APIで `has_discussions: true` を確認済み。バグ報告以外の非公式配布連絡・確認に適する）
- **第二候補（代替）**: GitHub Issues — `https://github.com/zubkov-andrei/pg_profile/issues`（公開APIで `has_issues: true` を確認済み。Discussions 側に適切なカテゴリがない場合に使用）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-09-15T14:16:52Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 sql-only packages for pg_profile 4.16 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_profile` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which prepares unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pg_profile` `4.16` (commit `0e80bd0251cf1603b72504dc693f78382563495f`) targeting PostgreSQL 15–19 (`pg_profile.control`, `pg_profile--4.16.sql`, and `pg_profile--4.15--4.16.sql`). In our packaging definition:
  > - The upstream `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows build, notes that `pg_profile` is SQL-only and requires `dblink` and `plpgsql`, and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows packaging under the upstream `LICENSE`.
  >
  > Thank you for maintaining `pg_profile`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_profile/extension.json`
- `https://github.com/zubkov-andrei/pg_profile`
- `https://github.com/zubkov-andrei/pg_profile/releases/tag/4.16`
- `https://github.com/zubkov-andrei/pg_profile/blob/master/LICENSE`
- `https://github.com/zubkov-andrei/pg_profile/discussions`
- `https://github.com/zubkov-andrei/pg_profile/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **GitHub API上のライセンス自動判定**: APIは `NOASSERTION` を返すため、上流 `LICENSE` 本文の最終確認および同梱確認は維持する。
3. **メンテナの優先連絡窓口**: GitHub Discussions と GitHub Issues の双方が有効だが、どちらを優先すべきかは未確認。
4. **非公式パッケージ配布に関する上流固有の要望および実送信タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
