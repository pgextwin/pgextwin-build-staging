# グループC1 3拡張（`pg_jieba`・`pg_tokenizer`・`zhparser`）NOTICE / `packageInfo` 正式表現案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルはグループC1 の `pg_jieba`・`pg_tokenizer`・`zhparser` の3拡張について、候補・診断段階の表現（`candidate`・`staging`・`rehearsal`・`probe` 等）を排除し、正式収録適用（C1 apply `0/3`）向けの `NOTICE` / `THIRD-PARTY-NOTICES.md` / `packageInfo` 文面（EN/JA）を整理した**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です（`unpublished: true`）。** 本PRは `pgextwin/pgextwin-build-staging` のドラフトのみであり、`pgextwin/build` および `pgextwin/catalog` への書き込みは行っていません。

## 1. 参照元（Read-Only・既存PRとの重複回避）

| 拡張 | 参照PR（HEAD） | 対応 PG | 主な前提・制約・置換対象 |
| --- | --- | --- | --- |
| `pg_jieba` | `#1930` (`55e89b7ab43f47641663812b17a46a5d6edfc6ad`) / `#1877` / `#1925` | PG15–19 | `THIRD-PARTY-NOTICES.md` の `candidate` / `staging repository` / `not yet a formal` 除去。`packageInfo` へライセンス（BSD-3-Clause + cppjieba/limonp/jieba MIT）・`share/tsearch_data/` 辞書配置・`jieba_lextype` パッチ・`shared_preload_libraries` 不要・`CREATE EXTENSION pg_jieba` を補完。 |
| `pg_tokenizer` | `#1900` (`a4d41ea9ad1eb555fb5c60bceb277abb26e72516`) / `#1890` (`50fbc88adc14e6d56971e663917cdbcff9310f7b`) / `#1925` | PG15–18（PG19 非対応） | `THIRD-PARTY-NOTICES.md` の `candidate` / `staging` / `not a formal` 除去。未定義だった `packageInfo` を新設し、`shared_preload_libraries = 'pg_tokenizer'` 必須（Windows `EXEC_BACKEND` パッチ）、PG19 非対応（上流 `pgrx =0.16.1`）、内蔵モデル `gemma2b` / `wiki_tocken` 除外（`bert_base_uncased` / `llmlingua2` 利用可）、`lindera-*` 辞書未同梱を EN/JA 明記。 |
| `zhparser` | `#1930` (`55e89b7ab43f47641663812b17a46a5d6edfc6ad`) / `#1891` / `#1925` | PG15–19 | `THIRD-PARTY-NOTICES.md` の `candidate` / `staging repository` / `not yet a formal` 除去。SCWS 1.2.3 静的リンク（BSD-3-Clause）＋ `libscws/lock.c` の PHP License v3.01 必須表示・UW 表示、`dict.utf8.xdb` / `rules.utf8.ini` 配置、`shared_preload_libraries` 不要、`CREATE EXTENSION zhparser` を EN/JA 明記。 |

---

## 2. `pg_jieba`（`jaiminpan/pg_jieba` `v2.0.1` / control `1.1.0` / PG15–19 Windows x64）

### 2-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 正式置換案 — Draft）

```text
# Third-party notices: pg_jieba

This package is an unofficial pgextwin Windows x64 build (not an official
upstream release).

## pg_jieba v2.0.1 (control version 1.1.0)

- Upstream: jaiminpan/pg_jieba, tag v2.0.1,
  commit 8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b,
  tree ca729479bf113976ca9636dfc66fc3006b29b3cb
- Copyright (c) 2015, Jaimin Pan
- License: BSD-3-Clause. The full license text is in `LICENSE` at the root
  of this package, byte-identical to the upstream `LICENSE` file.
- Build additions and patch by pgextwin:
  - `windows-compat.h` (MSVC / PostgreSQL header compatibility) and a
    generated linker `.def` export list.
  - `patches/0001-fix-jieba_lextype-palloc-size.patch`: changes
    `palloc(sizeof(LexDescr) * size)` to `palloc(sizeof(LexDescr) * (size + 1))`
    in `jieba_lextype()` (`pg_jieba.cpp`) so the trailing sentinel write
    `descr[size].lexid = 0` does not overflow the Windows heap allocation.

## Bundled components and dictionaries

- `cppjieba` v5.0.0 (`yanyiwu/cppjieba`, commit
  45809955f5a345886ec3d49cbed3ec68ced70b1c): Copyright (c) 2013 Yanyi Wu,
  MIT License (reproduced in `licenses/cppjieba-LICENSE`).
- `limonp` (`yanyiwu/limonp`, vendored headers in `libjieba/deps/limonp/`):
  Copyright (c) 2013 Yanyi Wu, MIT License (reproduced in
  `licenses/limonp-LICENSE`).
- `jieba` standard UTF-8 dictionary files bundled under `share/tsearch_data/`:
  MIT License (reproduced in `licenses/jieba-LICENSE`).
```

### 2-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
# 第三者ライセンス表記: pg_jieba

本パッケージは pgextwin による非公式 Windows x64 ビルドです（上流の公式リリースではありません）。

## pg_jieba v2.0.1（control バージョン 1.1.0）

- 上流リポジトリ: jaiminpan/pg_jieba、タグ v2.0.1、コミット 8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b、ツリー ca729479bf113976ca9636dfc66fc3006b29b3cb
- 著作権: Copyright (c) 2015, Jaimin Pan
- ライセンス: BSD-3-Clause。上流の `LICENSE` とバイト一致する全文を本パッケージ直下の `LICENSE` に同梱しています。
- pgextwin によるビルド追加物およびパッチ:
  - `windows-compat.h`（MSVC / PostgreSQL ヘッダ互換シム）および生成リンカ `.def` エクスポート一覧。
  - `patches/0001-fix-jieba_lextype-palloc-size.patch`: `jieba_lextype()`（`pg_jieba.cpp`）の `palloc(sizeof(LexDescr) * size)` を `palloc(sizeof(LexDescr) * (size + 1))` へ修正し、終端センチネル `descr[size].lexid = 0` 書き込みによる Windows ヒープ破損を防止しています。

## 同梱コンポーネントおよび辞書ファイル

- `cppjieba` v5.0.0（`yanyiwu/cppjieba`、コミット 45809955f5a345886ec3d49cbed3ec68ced70b1c）: Copyright (c) 2013 Yanyi Wu、MIT ライセンス（`licenses/cppjieba-LICENSE` に同梱）。
- `limonp`（`yanyiwu/limonp`、`libjieba/deps/limonp/` 内ヘッダ）: Copyright (c) 2013 Yanyi Wu、MIT ライセンス（`licenses/limonp-LICENSE` に同梱）。
- `jieba` 標準 UTF-8 辞書ファイル（`share/tsearch_data/` 配下に同梱）: MIT ライセンス（`licenses/jieba-LICENSE` に同梱）。
```

### 2-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_jieba {version} (control 1.1.0) Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18, 19",
  "Architecture: {architecture}",
  "License: BSD-3-Clause (pg_jieba) + MIT (cppjieba, limonp, jieba dictionaries); see LICENSE, licenses/*-LICENSE, and THIRD-PARTY-NOTICES.md",
  "Includes standard UTF-8 dictionary files under share/tsearch_data/ and the pgextwin jieba_lextype Windows heap allocation fix.",
  "No shared_preload_libraries required; install lib/, share/extension/, and share/tsearch_data/ files, then run CREATE EXTENSION pg_jieba.",
  "This is an unofficial pgextwin Windows package built from jaiminpan/pg_jieba."
]
```

### 2-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_jieba {version}（control 1.1.0）Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18, 19
アーキテクチャ: {architecture}
ライセンス: BSD-3-Clause（pg_jieba）＋ MIT（cppjieba、limonp、jieba 辞書）。同梱の LICENSE、licenses/*-LICENSE、THIRD-PARTY-NOTICES.md を参照。
share/tsearch_data/ 配下に標準 UTF-8 辞書ファイルを同梱し、pgextwin による jieba_lextype Windows ヒープ確保サイズ修正パッチを適用しています。
shared_preload_libraries 不要。lib/・share/extension/・share/tsearch_data/ のファイルを配置後、CREATE EXTENSION pg_jieba で有効化できます。
本パッケージは jaiminpan/pg_jieba からビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 3. `pg_tokenizer`（`supervc-stack/pg_tokenizer.rs` `0.1.1` / PG15–18 Windows x64）

### 3-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 正式置換案 — Draft）

```text
# Third-party notices: pg_tokenizer

This package is an unofficial pgextwin Windows x64 build (not an official
upstream release).

## 1. pg_tokenizer 0.1.1

- Upstream: supervc-stack/pg_tokenizer.rs (formerly tensorchord/pg_tokenizer.rs),
  tag 0.1.1, commit 2a3afc523353eff623b56aa8f911637476eabaf9,
  tree 239a33dba4b77d432d29a61d8c8ad6dc78989fb4.
- Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 is not supported
  upstream while pgrx =0.16.1 is pinned).
- License: Apache License, Version 2.0 (Apache-2.0). The full license text is
  reproduced byte-identically in `LICENSE` at the root of this package.
- Source modifications applied by pgextwin to the build copy:
  - `patches/win32-exec-backend-pg-init.patch`: checks
    `!process_shared_preload_libraries_in_progress` instead of `IsUnderPostmaster`
    in `_PG_init()` for Windows `EXEC_BACKEND` compatibility.
  - `patches/drop-gemma2b-wiki-tocken-models.patch`: removes the `gemma2b`
    (Gemma Terms of Use flow-down) and `wiki_tocken` (unconfirmed WikiText-103
    provenance) built-in models. Built-in models `bert_base_uncased`
    (Apache-2.0) and `llmlingua2` (MIT) remain available.

## 2. Runtime requirements and dictionary / model exclusions

- Requires `shared_preload_libraries = 'pg_tokenizer'` (and PostgreSQL server
  restart) before running `CREATE EXTENSION pg_tokenizer`.
- Built with `--no-default-features --features pg<major>` (15-18), excluding
  `lindera-ipadic`, `lindera-ipadic-neologd`, `lindera-unidic`,
  `lindera-ko-dic`, and `lindera-cc-cedict` (no embedded Lindera dictionaries;
  external Lindera dictionary paths remain supported).
- Bundled assets and Rust crates: `bert_base_uncased.json` (Apache-2.0),
  `llmlingua2.json` (MIT), `assets/stopwords` (Apache-2.0 / MIT),
  `jieba-rs` 0.7.2 (MIT), `lindera` 0.42.x without embedded dictionaries (MIT),
  `rust-stemmers` 1.2.0 (MIT OR BSD-3-Clause), and transitive Rust crates
  (Apache-2.0 / MIT / BSD-2-Clause; see `LIMITATIONS.md` and the full crate
  notice inventory in this file).
```

### 3-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
# 第三者ライセンス表記: pg_tokenizer

本パッケージは pgextwin による非公式 Windows x64 ビルドです（上流の公式リリースではありません）。

## 1. pg_tokenizer 0.1.1

- 上流リポジトリ: supervc-stack/pg_tokenizer.rs（旧 tensorchord/pg_tokenizer.rs）、タグ 0.1.1、コミット 2a3afc523353eff623b56aa8f911637476eabaf9、ツリー 239a33dba4b77d432d29a61d8c8ad6dc78989fb4
- 対応 PostgreSQL メジャー: 15, 16, 17, 18（上流が pgrx =0.16.1 固定のため PostgreSQL 19 は非対応）
- ライセンス: Apache License, Version 2.0（Apache-2.0）。上流とバイト一致する全文を本パッケージ直下の `LICENSE` に同梱しています。
- pgextwin によるビルドコピーへの適用パッチ:
  - `patches/win32-exec-backend-pg-init.patch`: Windows `EXEC_BACKEND` 環境での子バックエンド起動互換性のため、`_PG_init()` の判定を `IsUnderPostmaster` から `!process_shared_preload_libraries_in_progress` へ変更。
  - `patches/drop-gemma2b-wiki-tocken-models.patch`: 上流内蔵モデルのうち `gemma2b`（Gemma 利用規約フローダウン）および `wiki_tocken`（WikiText-103 来歴未確定）を除外。内蔵モデル `bert_base_uncased`（Apache-2.0）および `llmlingua2`（MIT）は利用可能です。

## 2. 実行前提および辞書・モデルの除外事項

- `CREATE EXTENSION pg_tokenizer` の実行前に `shared_preload_libraries = 'pg_tokenizer'` の設定と PostgreSQL サーバの再起動が必須です。
- `--no-default-features --features pg<major>`（15〜18）でビルドしており、`lindera-ipadic`・`lindera-ipadic-neologd`・`lindera-unidic`・`lindera-ko-dic`・`lindera-cc-cedict` の各内蔵辞書は除外しています（外部 Lindera 辞書パスの指定は利用可能です）。
- 同梱アセットおよび主要 Rust クレート: `bert_base_uncased.json`（Apache-2.0）、`llmlingua2.json`（MIT）、`assets/stopwords`（Apache-2.0 / MIT）、`jieba-rs` 0.7.2（MIT）、内蔵辞書なし `lindera` 0.42.x（MIT）、`rust-stemmers` 1.2.0（MIT OR BSD-3-Clause）、および依存 Rust クレート群（Apache-2.0 / MIT / BSD-2-Clause。詳細は同梱の `LIMITATIONS.md` および本ファイルのクレート一覧を参照してください）。
```

### 3-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_tokenizer {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 not supported upstream)",
  "Architecture: {architecture}",
  "License: Apache-2.0; see LICENSE, THIRD-PARTY-NOTICES.md, and LIMITATIONS.md",
  "Requires shared_preload_libraries = 'pg_tokenizer' (and server restart), then CREATE EXTENSION pg_tokenizer.",
  "Excluded built-in items: gemma2b and wiki_tocken models, and embedded lindera-* dictionaries (bert_base_uncased and llmlingua2 remain available; external Lindera dictionaries supported).",
  "This is an unofficial pgextwin Windows package built from supervc-stack/pg_tokenizer.rs with Windows EXEC_BACKEND compatibility."
]
```

### 3-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_tokenizer {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18（PostgreSQL 19 は上流非対応）
アーキテクチャ: {architecture}
ライセンス: Apache-2.0（同梱の LICENSE、THIRD-PARTY-NOTICES.md、LIMITATIONS.md を参照）
shared_preload_libraries = 'pg_tokenizer' の設定と PostgreSQL 再起動の後、CREATE EXTENSION pg_tokenizer を実行してください。
除外対象: 内蔵モデル gemma2b・wiki_tocken および内蔵 lindera-* 辞書（bert_base_uncased・llmlingua2 は利用可能、外部 Lindera 辞書指定に対応）。
本パッケージは supervc-stack/pg_tokenizer.rs に Windows EXEC_BACKEND 互換パッチを適用した pgextwin の非公式 Windows パッケージです。
```

---

## 4. `zhparser`（`amutu/zhparser` `v2.3` / PG15–19 Windows x64）

### 4-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 正式置換案 — Draft）

```text
# Third-party notices: zhparser

This package is an unofficial pgextwin Windows x64 build (not an official
upstream release).

## zhparser v2.3

- Upstream: amutu/zhparser, tag v2.3,
  commit dd292fd591edbcb7ebee79d3c3cdc969e9cddced,
  tree 6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81
- Copyright: Portions Copyright (c) 2012-2013, Jov (README.md lists 2012-2017)
- License: PostgreSQL License. The full license text is in `LICENSE` at the
  root of this package, byte-identical to the upstream `COPYRIGHT` file.
- No upstream source file was modified. Build additions by pgextwin:
  `compat/windows-compat.h` and a generated linker `.def` export list.

## SCWS 1.2.3 (statically linked into `zhparser.dll`)

- Upstream: hightman/scws, tag 1.2.3,
  commit a04ef5e655213eb6b07fb57761d0eac72c281ad4,
  tree 668fac3b12492fb0bfae5f432c856e4c6fa6565e
- Copyright: Copyright (C) 2007-2013, hightman (`COPYING`; `configure.ac`
  lists 2007-2016)
- License: BSD-3-Clause. The full upstream `COPYING` text is reproduced
  byte-identically in `licenses/scws-COPYING` in this package.
- This package builds `libscws` from unmodified upstream source files and
  statically links it into `zhparser.dll` using separate build shims only
  (`compat/scws-compat.h`, `compat/scws/unistd.h`, and generated `version.h`).

### Sub-components within SCWS 1.2.3 (`libscws`)

- `libscws/lock.c` and `libscws/lock.h`: PHP License v3.01 (Copyright (c)
  1997-2007 The PHP Group, Author: Sascha Schumann) and University of
  Washington notice in the `#elif defined(WIN32)` section.
- Required PHP License v3.01 acknowledgment:
  This product includes PHP software, freely available from
  <http://www.php.net/software/>.

## Bundled dictionary and rules (`share/tsearch_data/`)

- `dict.utf8.xdb` (SHA-256: `fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2`)
- `rules.utf8.ini` (SHA-256: `45395f794226581fb1cc02b44ae1481804152511fc59fa677e2f7b755440479c`)
```

### 4-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
# 第三者ライセンス表記: zhparser

本パッケージは pgextwin による非公式 Windows x64 ビルドです（上流の公式リリースではありません）。

## zhparser v2.3

- 上流リポジトリ: amutu/zhparser、タグ v2.3、コミット dd292fd591edbcb7ebee79d3c3cdc969e9cddced、ツリー 6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81
- 著作権: Portions Copyright (c) 2012-2013, Jov（README.md 記載は 2012-2017）
- ライセンス: PostgreSQL License。上流の `COPYRIGHT` とバイト一致する全文を本パッケージ直下の `LICENSE` に同梱しています。
- 上流ソースファイルは変更していません。pgextwin のビルド追加物は `compat/windows-compat.h` と生成リンカ `.def` エクスポート一覧のみです。

## SCWS 1.2.3（`zhparser.dll` へ静的リンク）

- 上流リポジトリ: hightman/scws、タグ 1.2.3、コミット a04ef5e655213eb6b07fb57761d0eac72c281ad4、ツリー 668fac3b12492fb0bfae5f432c856e4c6fa6565e
- 著作権: Copyright (C) 2007-2013, hightman（`COPYING`、`configure.ac` 記載は 2007-2016）
- ライセンス: BSD-3-Clause。上流の `COPYING` とバイト一致する全文を本パッケージ内の `licenses/scws-COPYING` に同梱しています。
- 本パッケージは未改変の上流ソースから `libscws` をビルドし、個別のビルドシム（`compat/scws-compat.h`、`compat/scws/unistd.h`、生成 `version.h`）のみを用いて `zhparser.dll` へ静的リンクしています。

### SCWS 1.2.3（`libscws`）内のサブコンポーネント

- `libscws/lock.c` および `libscws/lock.h`: PHP License v3.01（Copyright (c) 1997-2007 The PHP Group、Author: Sascha Schumann）および `#elif defined(WIN32)` 節内の University of Washington 表記を含みます。
- PHP License v3.01 必須表示:
  This product includes PHP software, freely available from <http://www.php.net/software/>.

## 同梱辞書・ルール（`share/tsearch_data/`）

- `dict.utf8.xdb`（SHA-256: `fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2`）
- `rules.utf8.ini`（SHA-256: `45395f794226581fb1cc02b44ae1481804152511fc59fa677e2f7b755440479c`）
```

### 4-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "zhparser {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "Upstream tree: 6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81",
  "SCWS dependency (statically linked): hightman/scws tag 1.2.3",
  "SCWS commit: a04ef5e655213eb6b07fb57761d0eac72c281ad4",
  "SCWS tree: 668fac3b12492fb0bfae5f432c856e4c6fa6565e",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18, 19",
  "Architecture: {architecture}",
  "License: PostgreSQL (zhparser) + BSD-3-Clause / PHP-3.01 & UW notices in libscws/lock.c; see LICENSE, licenses/scws-COPYING, and THIRD-PARTY-NOTICES.md",
  "dict.utf8.xdb sha256: fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2",
  "rules.utf8.ini sha256: 45395f794226581fb1cc02b44ae1481804152511fc59fa677e2f7b755440479c",
  "No shared_preload_libraries required. Install lib/zhparser.dll, share/extension/*, and share/tsearch_data/*, then run CREATE EXTENSION zhparser.",
  "This is an unofficial pgextwin Windows package built from amutu/zhparser with statically linked SCWS 1.2.3."
]
```

### 4-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
zhparser {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
上流ツリー: 6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81
静的リンク依存 SCWS: hightman/scws タグ 1.2.3
SCWS コミット: a04ef5e655213eb6b07fb57761d0eac72c281ad4
SCWS ツリー: 668fac3b12492fb0bfae5f432c856e4c6fa6565e
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18, 19
アーキテクチャ: {architecture}
ライセンス: PostgreSQL（zhparser）＋ BSD-3-Clause / libscws/lock.c 内 PHP-3.01 および UW 表記（同梱の LICENSE、licenses/scws-COPYING、THIRD-PARTY-NOTICES.md を参照）
dict.utf8.xdb sha256: fd76a689f996c4e68ce53325a6a24dc652a678b1e7f676e4c5ca76265609a3e2
rules.utf8.ini sha256: 45395f794226581fb1cc02b44ae1481804152511fc59fa677e2f7b755440479c
shared_preload_libraries 不要。lib/zhparser.dll・share/extension/*・share/tsearch_data/* を配置後、CREATE EXTENSION zhparser で有効化できます。
本パッケージは amutu/zhparser に SCWS 1.2.3 を静的リンクしてビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 5. 本番適用時の共通チェック手順（本番リポ未変更）

1. `pg_jieba`・`pg_tokenizer`・`zhparser` の各 `licenses/THIRD-PARTY-NOTICES.md` から `candidate` / `staging repository` / `not yet a formal` 表現を上記 EN 正式表現へ差し替え、`extension.json` 内 `license.files` の SHA-256 を再計算・更新する（`pg_tokenizer` は既存の依存 Rust クレート一覧セクション、`zhparser` は `libscws/lock.c` 内の UW 原文引用を保持する）。
2. 各拡張の `extension.json` 内 `packaging.packageInfo` を上記 EN 正式表現へ差し替える。
3. 日本語案内・カタログ補足・リリースノートへ反映する際は、各 JA 対訳から公開前ドラフト注記を外し、確定した公開日時・検証済みバージョンと整合させる。
