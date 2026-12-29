# `pg_similarity` NOTICE / `packageInfo` 正式表現置換案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルは `pg_similarity` の公開パッケージ向け `NOTICE.md` および `extension.json` 内 `packageInfo` について、既存の候補表現・staging 参照を正式表現へ置き換えるための**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です。** 本PRは `pgextwin/pgextwin-build-staging` のドラフトのみであり、`pgextwin/build` および `pgextwin/catalog` への書き込みは行っていません。

## 1. 参照元（Read-Only・既存入力との重複回避）

- **最新統合ビルド入力**: `pgextwin/pgextwin-build-staging#1926`（HEAD `995680cac34fd4b080bdd8cf2c9a33dfbe14fffa`、`candidate/group-a-approved-production-build-input/candidate.patch`）
- **個別ビルド入力**: `pgextwin/pgextwin-build-staging#1845`（HEAD `c624e387da0041494845b90a42db12fe492758cd`）
- **既存カタログ／リリース紹介文（重複作成せず整合参照のみ）**: `#1925`（HEAD `88ffe17aecc05cc26be5c993c52dca16287455ea`）、`#1824`（HEAD `4d16a5dcc3e6756c61b272e5132fe4ce3706aed9`）
- **上流固定情報**: `eulerto/pg_similarity` / ref `master`（`pg_similarity_1_0` タグではない） / commit `3a3ac5f5aaadce22d0dc303475f73ba90dfcd7a6` / tree `2e25284cff67a53c7a5c3b475c715cc4f7353640` / version `1.0` / SQL `default_version`: `1.0` / PostgreSQL `15`–`19` Windows x64 / License `BSD-3-Clause`（`COPYRIGHT`）

## 2. 検出した候補表現・最小差分一覧

| 対象 | 現行表現（`#1926` 時点） | 置換理由 | 正式表現への置換方針 |
| --- | --- | --- | --- |
| `NOTICE.md`（`adapter.ps1` および `licenses/NOTICE-pg15.md`〜`NOTICE-pg19.md`） | `see the patch header and README in the staging repository.` | 公開パッケージ内に内部 `staging repository` への言及が残存。さらに本番側には `README` が存在せず、パッチファイル先頭にも個別ヘッダ文はない。 | パッケージ同梱パッチのみで自己完結する表現（`see patches/0001-qgram-empty-short-and-gin-index-consistency.patch bundled in this package for full diff details.`）へ置換。 |
| `NOTICE.md`（同上） | `pgextwin patch applied on top of the pinned upstream tree:` | ビルド内部用語（`pinned upstream tree`）を自然な公開表現へ整理。 | `pgextwin patch applied on top of the upstream commit:` へ置換。 |
| `NOTICE.md`（同上） | `This build is shipped with this current behaviour documented as a limitation.` | 公開済みと誤認されやすい `shipped` 表現を避け、米国英語表記（`behavior`）へ統一。 | `This behavior is documented as a known limitation of this package.` へ置換。 |
| `extension.json` `packaging.packageInfo` | `License: BSD-3-Clause; see COPYRIGHT` / 末尾1行のみ（非公式注記・導入手順・制約要約なし） | 本番 `pgextwin/build` 規約（`pg_stat_kcache`・`pg_tle` 等）と揃えるため、非公式パッケージ明記・パッチ参照・`shared_preload_libraries` 不要・`REINDEX` および既知制約の要約を最小追記。 | 既存メタデータ行を保持したまま `License` 行に `NOTICE.md` 参照を補完し、非公式注記と導入・制約の要約 2 行を追加。 |
| `adapter.ps1` 内部コメント（付帯メモ） | `# ---- apply the pgextwin candidate patch` | 公開 ZIP には含まれないが、本番適用時に候補語を除去しておくと整合する。 | `# ---- apply the pgextwin patch` への最小修正を適用手順メモに記載。 |

## 3. `NOTICE.md` 正式表現置換案（EN / JA 公開前ドラフト）

### 3-1. English（`extensions/pg_similarity/adapter.ps1` および `licenses/NOTICE-pg{15..19}.md` 用テンプレート — Draft）

> **[DRAFT — Pre-Publication Release Text]** Do not treat this draft as already published or formally included. Replace `$Version`, `$ExpectedCommit`, `$ExpectedTree`, `$pgVersion`, `$PgMajor`, and `$PatchName` via `adapter.ps1` (and regenerate `licenses/NOTICE-pg15.md` through `licenses/NOTICE-pg19.md` plus their SHA-256 entries in `extension.json`) upon formal production build application.

```text
pg_similarity $Version - unofficial Windows x64 build by pgextwin
(not an official upstream release)

Upstream: eulerto/pg_similarity
Upstream ref: master (not the pg_similarity_1_0 tag)
Upstream commit: $ExpectedCommit
Upstream tree: $ExpectedTree
PostgreSQL: $pgVersion (major $PgMajor)
Architecture: Windows x64
License: BSD-3-Clause; see COPYRIGHT for the full text.

pgextwin patch applied on top of the upstream commit:
patches/$PatchName (also included in this ZIP). It fixes qgram on
empty/one-character strings and GIN index/sequential scan agreement;
see patches/$PatchName bundled in this package for full diff details.
Existing gin_similarity_ops indexes built with an unpatched build must
be REINDEXed.

Known limitation: Tokenization in this build is case-sensitive:
although the upstream README states that tokens are lowercase,
PGS_IGNORE_CASE never reaches tokenizer.c, so uppercase and lowercase
forms do not match each other (block('EULER', 'euler') = 0). By
upstream design, non-ASCII input is tokenized byte by byte (UTF-8),
where identical strings score 1 and qgram returns 0.4 for single
differing Japanese characters. This behavior is documented as a known
limitation of this package.
```

### 3-2. 日本語（日本語案内・カタログ補足・リリースノート向け対訳 — 公開前ドラフト）

> **【ドラフト — 公開前文面】** 本記述は公開前ドラフトであり、正式収録・公開済みを示すものではありません。

```text
pg_similarity 1.0 - pgextwin による非公式 Windows x64 パッケージ
（上流の公式リリースではありません）

上流リポジトリ: eulerto/pg_similarity
上流参照: master（pg_similarity_1_0 タグではありません）
上流コミット: 3a3ac5f5aaadce22d0dc303475f73ba90dfcd7a6
上流ツリー: 2e25284cff67a53c7a5c3b475c715cc4f7353640
対象 PostgreSQL: PostgreSQL 15〜19（Windows x64、各メジャー別パッケージを提供）
アーキテクチャ: Windows x64
ライセンス: BSD-3-Clause（全文は同梱の COPYRIGHT を参照してください）

上流コミットに対して適用している pgextwin パッチ:
patches/0001-qgram-empty-short-and-gin-index-consistency.patch（本 ZIP に同梱）。
空文字および 1 文字入力時の qgram 処理と、GIN インデックススキャンおよびシーケンシャルスキャンの結果一致を修正しています。差分の詳細は同梱の patches/0001-qgram-empty-short-and-gin-index-consistency.patch を参照してください。
未パッチ版で作成した既存の gin_similarity_ops インデックスは REINDEX が必要です。

既知の制約: 本パッケージのトークン化は大文字・小文字を区別します。上流 README にはトークンが小文字化されると記載されていますが、PGS_IGNORE_CASE が tokenizer.c に到達しないため、大文字と小文字は一致しません（block('EULER', 'euler') = 0）。また上流設計により、非 ASCII 文字列は UTF-8 バイト単位でトークン化され、同一文字列のスコアは 1、異なる日本語 1 文字同士の qgram は 0.4 となります。本動作は本パッケージの既知の制約として明記します。
```

## 4. `packageInfo` 正式表現置換案（EN / JA 公開前ドラフト）

### 4-1. English（`extensions/pg_similarity/extension.json` `packaging.packageInfo` 用 — Draft）

> **[DRAFT — Pre-Publication Release Text]** Placeholders `{upstreamRepository}`, `{upstreamRef}`, `{upstreamCommit}`, `{version}`, `{pgMajor}`, `{pgTested}`, and `{architecture}` are expanded by the production build pipeline.

```json
[
  "pg_similarity Windows x64 package",
  "==========================================",
  "",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref:        {upstreamRef}",
  "Upstream commit:     {upstreamCommit}",
  "pg_similarity version: {version}",
  "SQL default_version: 1.0",
  "PostgreSQL major:    {pgMajor}",
  "PostgreSQL tested:   {pgTested}",
  "Architecture:        {architecture}",
  "Compiler:            MSVC x64",
  "License:             BSD-3-Clause; see COPYRIGHT and NOTICE.md",
  "",
  "This is an unofficial pgextwin Windows package built from eulerto/pg_similarity with a pgextwin compatibility/bugfix patch (see NOTICE.md and patches/0001-qgram-empty-short-and-gin-index-consistency.patch).",
  "No shared_preload_libraries entry is required; run CREATE EXTENSION pg_similarity. Existing gin_similarity_ops indexes created with an unpatched build must be REINDEXed. Known limitations (case-sensitive tokenization and byte-wise UTF-8 n-grams) are documented in NOTICE.md."
]
```

### 4-2. 日本語（日本語案内・パッケージ情報対訳 — 公開前ドラフト）

> **【ドラフト — 公開前文面】** 本記述は公開前ドラフトであり、正式収録・公開済みを示すものではありません。

```text
pg_similarity Windows x64 パッケージ
==========================================

上流リポジトリ:      eulerto/pg_similarity
上流参照:            master
上流コミット:        3a3ac5f5aaadce22d0dc303475f73ba90dfcd7a6
pg_similarity バージョン: 1.0
SQL default_version: 1.0
対象 PostgreSQL:     {pgMajor}（検証済み: {pgTested}）
アーキテクチャ:      Windows x64
コンパイラ:          MSVC x64
ライセンス:          BSD-3-Clause（同梱の COPYRIGHT および NOTICE.md を参照）

本パッケージは eulerto/pg_similarity のソースに pgextwin の互換性・不具合修正パッチを適用した非公式 Windows x64 パッケージです（詳細は NOTICE.md および patches/0001-qgram-empty-short-and-gin-index-consistency.patch を参照してください）。
shared_preload_libraries への追加は不要で、CREATE EXTENSION pg_similarity で有効化できます。未パッチ版で作成した既存の gin_similarity_ops インデックスは REINDEX が必要です。既知の制約（大文字・小文字を区別するトークン化、および UTF-8 バイト単位の n-gram 処理）は NOTICE.md に記載しています。
```

## 5. 正式適用時の最小チェック手順（本番リポ未変更）

1. `extensions/pg_similarity/adapter.ps1` の `$notice` ブロックをセクション 3-1 へ置換し、あわせて内部コメント `# ---- apply the pgextwin candidate patch` を `# ---- apply the pgextwin patch` へ整理する。
2. `extensions/pg_similarity/licenses/NOTICE-pg15.md`〜`NOTICE-pg19.md`（各 PG バージョン行 `15.20` / `16.16` / `17.12` / `18.7` / `19.0`、LF 改行）をセクション 3-1 と一致させて更新し、5ファイルの SHA-256 を再計算して `extensions/pg_similarity/extension.json` の `license.perPostgresql.{15..19}[1].sha256` へ反映する。
3. `extensions/pg_similarity/extension.json` の `packaging.packageInfo` をセクション 4-1 へ置換する。
4. 日本語ページ／カタログ補足／リリースノートへ反映する際はセクション 3-2・4-2 の公開前ドラフトバナーを外し、確定した公開日時・検証済みバージョンと整合させる。
