# 上流連絡準備（HEAD非依存）66/79 → 67/79: `tvondra/tdigest`（`tdigest` v1.4.7）

## 1. 概要と位置づけ
- **対象拡張**: `tdigest`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 `dll-sql` 拡張、t-digest パーセンタイル推定）
- **上流リポジトリ**: `https://github.com/tvondra/tdigest`
- **対象バージョン / タグ / コミット**: `1.4.7` / `v1.4.7` / `c0af713163e78fe7d7717559fd4862adcb8162d7`（公開最新リリース `v1.4.7` と一致、公開日 `2026-09-25T09:15:54Z`）
- **ライセンス**: `PostgreSQL`（上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `66/79 → 67/79`（`+1`件、基準 `#845` 25件＋オープンPR `#960`〜`#1001` のうち bridge 用 `#965` 除外の41件＝66件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#1001`、`#965` bridge除外）**: 重複なし（`#960`〜`#1000` および `#1001` pgbouncer_fdw）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは0件。

## 3. 連絡経路の公開確認
- **公開連絡経路**: GitHub Issues — `https://github.com/tvondra/tdigest/issues`（公開APIで `has_issues: true`, `has_discussions: false` を確認済み）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-12-23T22:32:45Z`
- **個人情報配慮**: `META.json` 等に含まれる個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 binaries for tdigest v1.4.7 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `tdigest` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which builds and packages unofficial Windows x64 binaries for PostgreSQL extensions.
  >
  > We are preparing unofficial Windows x64 packages for `tdigest` `v1.4.7` (commit `c0af713163e78fe7d7717559fd4862adcb8162d7`) targeting PostgreSQL 15–19 (`lib/tdigest.dll`, `tdigest.control`, and the upstream SQL migration scripts `1.0.0` through `1.4.7`). In our packaging definition:
  > - The upstream PostgreSQL `LICENSE` file is bundled verbatim.
  > - Package metadata explicitly states that the build is an unofficial `pgextwin` Windows x64 package and directs Windows packaging issues to `pgextwin`, not upstream.
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows x64 binary redistribution under the PostgreSQL License.
  >
  > Thank you for maintaining `tdigest`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/tdigest/extension.json`
- `https://github.com/tvondra/tdigest`
- `https://github.com/tvondra/tdigest/releases/tag/v1.4.7`
- `https://github.com/tvondra/tdigest/blob/master/LICENSE`
- `https://github.com/tvondra/tdigest/issues`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **上流 `README.md` の同梱要否**: 現行 `extension.json` では `LICENSE` と `PGEXTWIN-README.md` を同梱しており、`UPSTREAM-README.md` 同梱の希望有無は未確認。
3. **非公式バイナリ配布に関する上流固有の要望**: 名称・免責表記・サポート分離等に関する追加要望の有無は未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
