# 上流連絡準備（HEAD非依存）62/79 → 63/79: `rjuju/pg_track_settings`（`pg_track_settings` v2.1.2）

## 1. 概要と位置づけ
- **対象拡張**: `pg_track_settings`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `sql-only` 拡張、設定変更履歴の追跡、ネイティブDLL不要）
- **上流リポジトリ**: `https://github.com/rjuju/pg_track_settings`
- **対象バージョン / タグ / コミット**: `2.1.2` / `2.1.2` / `36a23f3c6d684c40140da1a24b1c3ee0e707b77a`（公開最新リリース `2.1.2` と一致、公開日 `2023-05-13T07:55:06Z`）
- **ライセンス**: `PostgreSQL`（上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `62/79 → 63/79`（`+1`件、基準 `#845` 25件＋オープンPR `#960`〜`#997` のうち bridge 用 `#965` 除外の37件＝62件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#997`、`#965` bridge除外）**: 重複なし（`#960`〜`#996` および `#997` PERMISSION-07）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/rjuju/pg_track_settings/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2025-12-21T15:18:56Z`
- **個人情報配慮**: `META.json` 等に含まれる個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 sql-only packages for pg_track_settings 2.1.2 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `pg_track_settings` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which prepares unofficial Windows x64 packages for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 `sql-only` packages for `pg_track_settings` `2.1.2` (commit `36a23f3c6d684c40140da1a24b1c3ee0e707b77a`) targeting PostgreSQL 15–19 (`pg_track_settings.control` and the 12 upstream SQL files including `pg_track_settings--2.1.2.sql`). In our packaging definition:
  > - The upstream PostgreSQL `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the package is an unofficial `pgextwin` Windows build, notes that `pg_track_settings` is a pure SQL extension without a native DLL, and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows packaging under the PostgreSQL License.
  >
  > Thank you for maintaining `pg_track_settings`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/pg_track_settings/extension.json`
- `https://github.com/rjuju/pg_track_settings`
- `https://github.com/rjuju/pg_track_settings/releases/tag/2.1.2`
- `https://github.com/rjuju/pg_track_settings/blob/master/LICENSE`
- `https://github.com/rjuju/pg_track_settings/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **同一メンテナ系（`HypoPG/hypopg` `#971` 等）との連絡調整**: 個別リポジトリ単位で連絡するか、タイミングを揃えるかはオーナー判断が必要。
3. **非公式パッケージ配布に関する上流固有の要望**: 名称・免責表記・サポート分離等に関する追加要望の有無は未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
