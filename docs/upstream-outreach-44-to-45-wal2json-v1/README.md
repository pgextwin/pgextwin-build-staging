# 上流連絡準備（HEAD非依存）44/79 → 45/79: `eulerto/wal2json`（`wal2json` v2.7）

## 1. 概要と位置づけ
- **対象拡張**: `wal2json`（PostgreSQL 15 / 16 / 17 / 18 / 19 向け Windows x64 論理デコーディング出力プラグイン・`dll-only`）
- **上流リポジトリ**: `https://github.com/eulerto/wal2json`
- **対象バージョン / タグ / コミット**: `2.7` / `wal2json_2_7` / `1fd8720d0145fba505822727c30cf0c5cc96f66f`（公開最新リリース `wal2json_2_7` と一致、公開日 `2026-10-09T14:24:21Z`）
- **ライセンス**: `BSD-3-Clause`（上流ルート `LICENSE` を `pgextwin/build` 側で `verifyAgainstUpstream: true` として照合・同梱）
- **79件母集団の行ID**: `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（公開一次情報のみから準備しているため、非公開マスタ上の行IDは推測・捏造せず未確認として明示）
- **上流連絡準備 分子増分**: `44/79 → 45/79`（`+1`件、既存オープンPR `#960`〜`#979` のうち bridge 用 `#965` を除いた19件＋基準 `#845` 25件＝44件からの増分）
- **HEAD非依存性**: `#930` 束縛NOTICE作業および特定リリース候補HEADに依存しない。

## 2. 重複確認結果
- **既存オープンPR（`#960`〜`#979`、`#965` bridge除外）**: 重複なし（`#960` PERMISSION-31、`#961` file_textarray_fdw、`#962` sslutils、`#963` PERMISSION-47、`#964` pgroonga、`#966` PERMISSION-49、`#967` semver、`#968` PERMISSION-53、`#969` pldebugger、`#970` PERMISSION-23、`#971` hypopg、`#972` pg_cron、`#973` pg_partman、`#974` PERMISSION-25、`#975` pgaudit、`#976` PERMISSION-35、`#977` orafce、`#978` PERMISSION-10、`#979` pg_hint_plan）。
- **既存上流連絡系PR（`#610`〜`#845` / `CONTRIBUTION-01..25`）**: 重複なし。
- **上流リポジトリ内の既存スレッド**: `pgextwin` / `ShutenOishi` による既存Issue・PRは未確認（0件）。参考として、Windows DLL ビルドに関する過去のコミュニティIssue `#277`（`Building dll for windows`、closed）が存在する。

## 3. 連絡経路の公開確認
- **第一候補（推奨）**: GitHub Discussions — `https://github.com/eulerto/wal2json/discussions`（公開APIで `has_discussions: true` を確認済み。バグ報告以外の非公式配布連絡・確認に適する）
- **第二候補（代替）**: GitHub Issues — `https://github.com/eulerto/wal2json/issues`（公開APIで `has_issues: true` を確認済み。Discussions 側に適切なカテゴリがない場合に使用）
- **リポジトリ稼働状態**: `archived: false`, `disabled: false`, `default_branch: master`, `pushed_at: 2026-10-09T14:59:45Z`
- **個人情報配慮**: 個人メールアドレスは公開ステージングに転記・公開しない。

## 4. 提案・連絡の下書き（英語・未送信）
- **想定件名**: `Notice & check: unofficial Windows x64 binaries for wal2json 2.7 (PG 15-19) via pgextwin`
- **本文下書き**:
  > Hello `wal2json` maintainers,
  >
  > I am reaching out from the `pgextwin` project, which builds and packages unofficial Windows x64 binaries for PostgreSQL extensions and output plugins.
  >
  > We are preparing unofficial Windows x64 packages for `wal2json` `2.7` (`wal2json_2_7`, commit `1fd8720d0145fba505822727c30cf0c5cc96f66f`) targeting PostgreSQL 15–19 as a `dll-only` logical decoding output plugin (`lib/wal2json.dll`). In our packaging definition:
  > - The upstream `BSD-3-Clause` `LICENSE` file and upstream `README.md` are bundled verbatim.
  > - Package metadata explicitly states that the build is an unofficial `pgextwin` Windows x64 package and directs Windows packaging issues to `pgextwin`, not upstream.
  > - Usage notes follow upstream documentation (output plugin installation without `CREATE EXTENSION`, `wal_level=logical`, and `output_plugin_libraries`).
  >
  > Before any formal publication, we would appreciate knowing if you have any preferences, naming/disclaimer requests, or concerns regarding unofficial Windows x64 binary redistribution under BSD-3-Clause.
  >
  > Thank you for maintaining `wal2json`.

## 5. 根拠リンク（公開一次資料）
- `https://github.com/pgextwin/build/blob/main/extensions/wal2json/extension.json`
- `https://github.com/eulerto/wal2json`
- `https://github.com/eulerto/wal2json/releases/tag/wal2json_2_7`
- `https://github.com/eulerto/wal2json/blob/master/LICENSE`
- `https://github.com/eulerto/wal2json/discussions`
- `https://github.com/eulerto/wal2json/issues`
- `https://github.com/eulerto/wal2json/issues/277`

## 6. 未確認事項
1. **79件母集団の非公開マスタ行ID**: 公開一次情報のみからは特定不可のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` とし、オーナー側の非公開マスタ照合が必要。
2. **メンテナの優先連絡窓口**: GitHub Discussions と GitHub Issues の双方が有効だが、どちらを優先すべきかは未確認。
3. **非公式バイナリ配布に関する上流固有の要望**: BSD-3-Clause 準拠の表記・免責・サポート分離以外に追加要望があるかは未確認。
4. **実送信の可否・タイミング**: 本PRは公開ステージング上の下書き準備のみであり、上流への実送信・正式収録・公開・署名は行わない。
