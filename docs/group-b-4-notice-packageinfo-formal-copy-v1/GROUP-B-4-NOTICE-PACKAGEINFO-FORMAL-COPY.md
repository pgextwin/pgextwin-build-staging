# グループB 4拡張（`icu_ext`・`hll`・`pg_hashids`・`sqlite_fdw`）NOTICE / `packageInfo` 正式表現置換案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルは `icu_ext`・`hll`・`pg_hashids`・`sqlite_fdw` の4拡張について、候補ビルド由来の `NOTICE.md` / `THIRD-PARTY-NOTICES.md` および `extension.json` 内 `packaging.packageInfo` の候補表現・staging 参照を正式収録向け表現へ置換するための**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です。** 本PRは `pgextwin/pgextwin-build-staging` のドラフトのみであり、`pgextwin/build` および `pgextwin/catalog` への書き込みは行っていません。

## 1. 参照元（Read-Only・既存PRとの重複回避）

| 拡張 | 参照PR（HEAD） | 置換対象ファイル | 検出した主な候補・staging 表現 |
| --- | --- | --- | --- |
| `icu_ext` | `#1914` (`0e4971d1b346772bb3577cab25ebe3e27e799aa7`) | `licenses/NOTICE.md`, `licenses/THIRD-PARTY-NOTICES.md`, `extension.json` (`packageInfo`) | `candidate build`, `not yet a formal pgextwin inclusion`, `Windows x64 candidate`, `in the staging repository`, `candidate ZIP` |
| `hll` | `#1911` (`078bedd25a501e8e83d2ca571aee9cfc9bb3143f`) / `#1758` (`9ec4a5892e728adf0f83439eed8d0c61fec56887`) | `licenses/THIRD-PARTY-NOTICES.md`, `extension.json` (`packageInfo`) | `hll candidate`, `This candidate ZIP`, `not yet a formal pgextwin inclusion`, `in the staging repository`, `Windows x64 candidate` |
| `pg_hashids` | `#1913` (`d7cbe98fa0565bf58e26f408c15398b8f6d0bb5a`) / `#1759` (`e23484a597232e76838276a26481aec7379935d4`) | `licenses/THIRD-PARTY-NOTICES.md`, `extension.json` (`packageInfo`) | `pg_hashids candidate`, `This candidate ZIP`, `not yet a formal pgextwin inclusion`, `in the staging repository`（2箇所）, `pinned upstream tree`, `Windows x64 candidate` |
| `sqlite_fdw` | `#1916` (`9456db345ccf345615de77f85f9a1e59d535d99e`) | `licenses/THIRD-PARTY-NOTICES.md`, `extension.json` (`packageInfo`) | `candidate build`, `not yet a formal pgextwin inclusion`, `pinned amalgamation zip`, `Windows x64 candidate` |

- 既存のカタログ／サイト紹介文（`#1925` HEAD `88ffe17aecc05cc26be5c993c52dca16287455ea`）および判断入力（`#1919` / `#1921`）とは重複させず、パッケージ内 `NOTICE.md` / `THIRD-PARTY-NOTICES.md` / `packageInfo` の最小差分置換のみを扱います。

---

## 2. `icu_ext`（`dverite/icu_ext` `v1.11.0` / PG18 Windows x64）

### 2-1. `licenses/NOTICE.md`（EN 置換案 — Draft）

```text
icu_ext 1.11.0 - unofficial Windows x64 build by pgextwin
(not an official upstream release)

Upstream: dverite/icu_ext
Upstream tag: v1.11.0
Upstream commit: 707adfc7b96cac212f37bc30aea655df22a66c6f
Upstream tree: 42b115c459334314351cf2899531ff1260bed772
PostgreSQL: PostgreSQL 18.7 (major 18)
Architecture: Windows x64
License: PostgreSQL License; see LICENSE.md for the full text and the
copyright notice (Daniel Verite), which must appear in all copies.

Upstream source files are unmodified. The only build inputs added by
pgextwin are this packaging and the ICU 77.1 headers/import
libraries used at build time; see THIRD-PARTY-NOTICES.md.
```

### 2-2. `licenses/NOTICE.md`（JA 対訳 — 公開前ドラフト）

```text
icu_ext 1.11.0 - pgextwin による非公式 Windows x64 パッケージ
（上流の公式リリースではありません）

上流リポジトリ: dverite/icu_ext
上流タグ: v1.11.0
上流コミット: 707adfc7b96cac212f37bc30aea655df22a66c6f
上流ツリー: 42b115c459334314351cf2899531ff1260bed772
対象 PostgreSQL: PostgreSQL 18.7（メジャー 18）
アーキテクチャ: Windows x64
ライセンス: PostgreSQL License（全文およびすべての複製物に含める必要がある著作権表示 Daniel Verite は同梱の LICENSE.md を参照してください）

上流のソースファイルは変更していません。pgextwin が追加しているのは本パッケージ定義とビルド時に使用した ICU 77.1 のヘッダおよびインポートライブラリのみです。詳細は THIRD-PARTY-NOTICES.md を参照してください。
```

### 2-3. `licenses/THIRD-PARTY-NOTICES.md`（EN 置換案 — Draft）

```text
Third-party notices for the icu_ext 1.11.0 Windows x64 package

1. icu_ext (dverite/icu_ext v1.11.0, commit 707adfc7b96cac212f37bc30aea655df22a66c6f)
   Copyright (c) 2018-2025, Daniel Verite. PostgreSQL License; the
   verbatim text is in LICENSE.md at the root of this package.

2. ICU (International Components for Unicode) 77.1
   NOT redistributed in this ZIP. icu_ext.dll links icuuc77.dll
   and icuin77.dll by name and uses the copies bundled with the
   PostgreSQL Windows installation (bin directory) at runtime, i.e.
   the same ICU the PostgreSQL server itself uses. ICU 77.1
   headers and import libraries from the official ICU4C Win64 MSVC2022
   release archive (unicode-org/icu) were used at build
   time only.
   Copyright and permission notice: Unicode License v3,
   Copyright (c) 2016-2025 Unicode, Inc. The verbatim license text
   from the ICU4C 77.1 archive is reproduced in this package as
   ICU-LICENSE.txt, satisfying the condition that the copyright
   and permission notice appear with copies or in associated
   documentation.
```

### 2-4. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
icu_ext 1.11.0 Windows x64 パッケージ 第三者ライセンス表記

1. icu_ext（dverite/icu_ext v1.11.0、コミット 707adfc7b96cac212f37bc30aea655df22a66c6f）
   Copyright (c) 2018-2025, Daniel Verite. PostgreSQL License。原文は本パッケージ直下の LICENSE.md に同梱しています。

2. ICU (International Components for Unicode) 77.1
   本 ZIP には再配布していません。icu_ext.dll は実行時に icuuc77.dll および icuin77.dll を名前でリンクし、PostgreSQL Windows インストール（bin ディレクトリ）に同梱された ICU（PostgreSQL サーバ本体と同一の ICU）を使用します。公式 ICU4C Win64 MSVC2022 リリースアーカイブ（unicode-org/icu）由来の ICU 77.1 ヘッダおよびインポートライブラリはビルド時にのみ使用しています。
   著作権・許諾表示: Unicode License v3, Copyright (c) 2016-2025 Unicode, Inc.。ICU4C 77.1 アーカイブ由来のライセンス原文を本パッケージ内の ICU-LICENSE.txt に同梱し、複製物または関連文書への著作権・許諾表示条件を満たしています。
```

### 2-5. `packageInfo`（EN 置換案 — Draft）

```json
[
  "icu_ext {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: PostgreSQL License; see LICENSE.md, ICU-LICENSE.txt, NOTICE.md, and THIRD-PARTY-NOTICES.md",
  "Runtime: PostgreSQL-bundled ICU (no ICU DLL redistribution); no shared_preload_libraries required; run CREATE EXTENSION icu_ext.",
  "This is an unofficial pgextwin Windows package built from unmodified dverite/icu_ext source."
]
```

### 2-6. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
icu_ext {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: PostgreSQL License（同梱の LICENSE.md、ICU-LICENSE.txt、NOTICE.md、THIRD-PARTY-NOTICES.md を参照）
実行環境: PostgreSQL 同梱 ICU を利用（ICU DLL の再配布なし）。shared_preload_libraries 不要。CREATE EXTENSION icu_ext で有効化できます。
本パッケージは未改変の dverite/icu_ext ソースからビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 3. `hll`（`citusdata/postgresql-hll` `v2.21` / PG18 Windows x64）

### 3-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 置換案 — Draft）

```text
# Third-party notices: hll

This package is an unofficial pgextwin Windows x64 build (not an official
upstream release).

## hll (postgresql-hll) 2.21

- Upstream: citusdata/postgresql-hll, tag v2.21,
  commit 2ea763a879b129101eccd7a48639f8da7fbe2354
- Copyright 2013 Aggregate Knowledge, Inc. (per-file notices in the
  upstream source)
- License: Apache License, Version 2.0 (Apache-2.0). The full license text
  is in `LICENSE` at the root of this ZIP, byte-identical to the upstream
  `LICENSE` file.
- The upstream distribution contains no `NOTICE` file, so Apache-2.0
  section 4(d) attribution reproduction does not apply.
- No upstream source file was modified. Windows build additions by
  pgextwin (not part of upstream): `windows-shim/byteswap.h`,
  `windows-shim/MurmurHash3.h` (declaration restatement for MSVC/stdint),
  `windows-shim/windows-compat.h` (__builtin_ctzll/__builtin_offsetof
  mappings), a generated linker .def export list, and the mechanical
  IFPARALLEL expansion of `hll--2.14--2.15.sql` for PostgreSQL >= 10
  (the same expansion the upstream Makefile's cpp step performs).

## MurmurHash3 (bundled in upstream)

- Files: `src/MurmurHash3.cpp`, `include/MurmurHash3.h` in the upstream tree
- MurmurHash3 was written by Austin Appleby and is placed in the public
  domain; the author disclaims copyright to that source code (notice in the
  upstream files themselves).
```

### 3-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
# 第三者ライセンス表記: hll

本パッケージは pgextwin による非公式 Windows x64 ビルドです（上流の公式リリースではありません）。

## hll (postgresql-hll) 2.21

- 上流リポジトリ: citusdata/postgresql-hll、タグ v2.21、コミット 2ea763a879b129101eccd7a48639f8da7fbe2354
- 著作権: Copyright 2013 Aggregate Knowledge, Inc.（上流ソース各ファイルの表記に準拠）
- ライセンス: Apache License, Version 2.0（Apache-2.0）。上流の `LICENSE` とバイト一致する全文を本 ZIP 直下の `LICENSE` に同梱しています。
- 上流配布物に `NOTICE` ファイルは存在しないため、Apache-2.0 第 4(d) 項の NOTICE 複製義務は該当しません。
- 上流ソースファイルは改変していません。pgextwin による Windows ビルド用追加物（上流外）は、`windows-shim/byteswap.h`、`windows-shim/MurmurHash3.h`（MSVC/stdint 向け宣言再記述）、`windows-shim/windows-compat.h`（__builtin_ctzll/__builtin_offsetof マッピング）、生成リンカ `.def` エクスポート一覧、および PostgreSQL 10 以降向けの `hll--2.14--2.15.sql` IFPARALLEL 機械展開（上流 Makefile の cpp 処理と同一）です。

## MurmurHash3（上流に同梱）

- 対象ファイル: 上流ツリー内の `src/MurmurHash3.cpp`、`include/MurmurHash3.h`
- MurmurHash3 は Austin Appleby によりパブリックドメインに置かれており、著作者が著作権を放棄しています（上流ソース内表記に準拠）。
```

### 3-3. `packageInfo`（EN 置換案 — Draft）

```json
[
  "hll {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: Apache-2.0; see LICENSE and THIRD-PARTY-NOTICES.md",
  "No shared_preload_libraries required; run CREATE EXTENSION hll.",
  "This is an unofficial pgextwin Windows package built from unmodified citusdata/postgresql-hll source."
]
```

### 3-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
hll {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: Apache-2.0（同梱の LICENSE および THIRD-PARTY-NOTICES.md を参照）
shared_preload_libraries 不要。CREATE EXTENSION hll で有効化できます。
本パッケージは未改変の citusdata/postgresql-hll ソースからビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 4. `pg_hashids`（`iCyberon/pg_hashids` `v1.2.1` / PG18 Windows x64）

### 4-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 置換案 — Draft）

```text
# Third-party notices: pg_hashids

This package is an unofficial pgextwin Windows x64 build (not an official
upstream release).

## pg_hashids 1.2.1

- Upstream: iCyberon/pg_hashids, tag v1.2.1,
  commit 16907249ccbc300b31c89c3eccd6042c5674505f
- Copyright (c) 2013 Magnus Persson
- License: MIT. The full license text is in `LICENSE` at the root of this
  ZIP, byte-identical to the upstream `LICENSE` file. The MIT condition is
  to include the copyright notice and permission notice in all copies or
  substantial portions of the software; both are reproduced in that
  `LICENSE` file.
- Modification by pgextwin (disclosed): the build applies one patch to a
  copy of upstream `pg_hashids.c` -- `palloc(bytes_encoded)` becomes
  `palloc(bytes_encoded + VARHDRSZ)` at both encode sites, fixing an
  under-allocation by VARHDRSZ that corrupts the heap on Windows. The
  upstream source tree itself is not modified. Other build additions:
  `windows-compat.h`/`hashids-compat.h` (force-included PGDLLEXPORT
  declarations and ssize_t typedef) and a generated linker .def export
  list.

## hashids.c 1.1.3 (bundled in upstream)

- Files: `hashids.c`, `hashids.h` in the upstream pg_hashids tree
  (HASHIDS_VERSION "1.1.3"); upstream README states it uses
  tzvetkoff/hashids.c.
- Copyright (C) 2014 Latchezar Tzvetkoff
- License: MIT. The bundled copies carry no copyright header and the
  upstream pg_hashids `LICENSE` does not mention hashids.c, so the
  hashids.c MIT license text (from tzvetkoff/hashids.c) is reproduced in
  `licenses/hashids.c-LICENSE` in this ZIP to satisfy the MIT
  notice-inclusion condition for the bundled component.
```

### 4-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
# 第三者ライセンス表記: pg_hashids

本パッケージは pgextwin による非公式 Windows x64 ビルドです（上流の公式リリースではありません）。

## pg_hashids 1.2.1

- 上流リポジトリ: iCyberon/pg_hashids、タグ v1.2.1、コミット 16907249ccbc300b31c89c3eccd6042c5674505f
- 著作権: Copyright (c) 2013 Magnus Persson
- ライセンス: MIT。上流の `LICENSE` とバイト一致する全文を本 ZIP 直下の `LICENSE` に同梱しています。MIT ライセンスの著作権表示および許諾表示の添付条件を満たしています。
- pgextwin による修正（開示）: ビルド時に上流 `pg_hashids.c` のコピーへ 1 件のパッチを適用し、2箇所のエンコード処理で `palloc(bytes_encoded)` を `palloc(bytes_encoded + VARHDRSZ)` へ修正しています（Windows でヒープ破損の原因となる VARHDRSZ 分の確保不足を修正）。上流ソースツリー自体は変更していません。その他のビルド追加物は `windows-compat.h`/`hashids-compat.h`（PGDLLEXPORT 宣言および ssize_t 型定義の強制インクルード）と生成リンカ `.def` エクスポート一覧です。

## hashids.c 1.1.3（上流に同梱）

- 対象ファイル: 上流 pg_hashids ツリー内の `hashids.c`、`hashids.h`（HASHIDS_VERSION "1.1.3"）。上流 README によれば tzvetkoff/hashids.c を使用しています。
- 著作権: Copyright (C) 2014 Latchezar Tzvetkoff
- ライセンス: MIT。同梱コピーに著作権ヘッダがなく上流 pg_hashids の `LICENSE` にも hashids.c の記載がないため、同梱コンポーネントの MIT 表示条件を満たす目的で tzvetkoff/hashids.c 由来の MIT ライセンス全文を本 ZIP 内の `licenses/hashids.c-LICENSE` に同梱しています。
```

### 4-3. `packageInfo`（EN 置換案 — Draft）

```json
[
  "pg_hashids {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: MIT; see LICENSE, licenses/hashids.c-LICENSE, and THIRD-PARTY-NOTICES.md",
  "No shared_preload_libraries required; run CREATE EXTENSION pg_hashids.",
  "This is an unofficial pgextwin Windows package built from iCyberon/pg_hashids with a Windows VARHDRSZ allocation fix (see THIRD-PARTY-NOTICES.md)."
]
```

### 4-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_hashids {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: MIT（同梱の LICENSE、licenses/hashids.c-LICENSE、THIRD-PARTY-NOTICES.md を参照）
shared_preload_libraries 不要。CREATE EXTENSION pg_hashids で有効化できます。
本パッケージは iCyberon/pg_hashids に Windows 向け VARHDRSZ 確保サイズ修正パッチを適用した pgextwin の非公式 Windows パッケージです（詳細は THIRD-PARTY-NOTICES.md を参照）。
```

---

## 5. `sqlite_fdw`（`pgspider/sqlite_fdw` `v2.5.0` / PG18 Windows x64）

### 5-1. `licenses/THIRD-PARTY-NOTICES.md`（EN 置換案 — Draft）

```text
sqlite_fdw 2.5.0 - unofficial Windows x64 build by pgextwin
(not an official upstream release)

Upstream: pgspider/sqlite_fdw, tag v2.5.0
Upstream commit: 8c98f1e556cadb43eac994de5db23ce8f14eba80
Upstream tree: 5ab764539ea71cf154040e892a8f6e2d1b22b1ad
PostgreSQL: PostgreSQL 18.7 (major 18), Windows x64
License: PostgreSQL-style license; see License (Copyright (c) 2018
TOSHIBA CORPORATION; Copyright (c) 2011-2016 EnterpriseDB Corporation).
Upstream v2.5.0 lists PG13-17 in its Makefile PGXS gate. The only
source modification is patches/pg18-api.patch (PostgreSQL 18 API
adaptation: PathKey pk_cmptype/CompareType, width argument of
create_foreignscan/join/upper_path, MSVC list_make4 hoist), applied
at build time to a copy and included in the embedded source ZIP
under pgextwin/patches/.

Bundled component: SQLite 3.46.0 amalgamation, statically
linked into sqlite_fdw.dll (no runtime sqlite3.dll dependency).
SQLite is in the public domain; see licenses/SQLite-PUBLIC-DOMAIN.txt.
Amalgamation source: https://www.sqlite.org/2024/sqlite-amalgamation-3460000.zip
Amalgamation zip SHA-256: 712a7d09d2a22652fb06a49af516e051979a3984adb067da86760e60ed51a7f5
The SQLite 3.46.0 amalgamation zip is embedded under source/ in this ZIP.
Corresponding sqlite_fdw source: source/sqlite_fdw-2.5.0-source.zip.
Install: copy lib/sqlite_fdw.dll to the PostgreSQL lib directory and
share/extension files to share/extension, then CREATE EXTENSION sqlite_fdw.
```

### 5-2. `licenses/THIRD-PARTY-NOTICES.md`（JA 対訳 — 公開前ドラフト）

```text
sqlite_fdw 2.5.0 - pgextwin による非公式 Windows x64 パッケージ
（上流の公式リリースではありません）

上流リポジトリ: pgspider/sqlite_fdw、タグ v2.5.0
上流コミット: 8c98f1e556cadb43eac994de5db23ce8f14eba80
上流ツリー: 5ab764539ea71cf154040e892a8f6e2d1b22b1ad
対象 PostgreSQL: PostgreSQL 18.7（メジャー 18）、Windows x64
ライセンス: PostgreSQL 互換ライセンス（同梱の License を参照。Copyright (c) 2018 TOSHIBA CORPORATION; Copyright (c) 2011-2016 EnterpriseDB Corporation）
上流 v2.5.0 の Makefile PGXS 判定は PG13〜17 を記載しています。ソース変更は patches/pg18-api.patch（PostgreSQL 18 API 対応: PathKey の pk_cmptype/CompareType、create_foreignscan/join/upper_path の width 引数、MSVC 向け list_make4 引き上げ）のみで、ビルド時にコピーへ適用し、同梱ソース ZIP 内の pgextwin/patches/ にも収録しています。

同梱コンポーネント: SQLite 3.46.0 アマルガメーションを sqlite_fdw.dll へ静的リンクしています（実行時の sqlite3.dll 依存なし）。SQLite はパブリックドメインです（licenses/SQLite-PUBLIC-DOMAIN.txt を参照）。
アマルガメーション取得元: https://www.sqlite.org/2024/sqlite-amalgamation-3460000.zip
アマルガメーション ZIP SHA-256: 712a7d09d2a22652fb06a49af516e051979a3984adb067da86760e60ed51a7f5
SQLite 3.46.0 アマルガメーション ZIP は本 ZIP 内の source/ に同梱しています。
対応する sqlite_fdw ソース: source/sqlite_fdw-2.5.0-source.zip。
導入手順: lib/sqlite_fdw.dll を PostgreSQL の lib ディレクトリへ、share/extension 配下を share/extension へ配置したうえで CREATE EXTENSION sqlite_fdw を実行してください。
```

### 5-3. `packageInfo`（EN 置換案 — Draft）

```json
[
  "sqlite_fdw {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: PostgreSQL; see License, licenses/SQLite-PUBLIC-DOMAIN.txt, and THIRD-PARTY-NOTICES.md",
  "Static SQLite amalgamation: 3.46.0 (no runtime sqlite3.dll dependency); source/ archives bundled.",
  "No shared_preload_libraries required; run CREATE EXTENSION sqlite_fdw. This is an unofficial pgextwin Windows package built from pgspider/sqlite_fdw with a PostgreSQL 18 API compatibility patch (see THIRD-PARTY-NOTICES.md)."
]
```

### 5-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
sqlite_fdw {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: PostgreSQL（同梱の License、licenses/SQLite-PUBLIC-DOMAIN.txt、THIRD-PARTY-NOTICES.md を参照）
静的 SQLite アマルガメーション: 3.46.0（実行時の sqlite3.dll 依存なし）。source/ 配下にソースアーカイブを同梱しています。
shared_preload_libraries 不要。CREATE EXTENSION sqlite_fdw で有効化できます。本パッケージは pgspider/sqlite_fdw に PostgreSQL 18 API 互換パッチを適用した pgextwin の非公式 Windows パッケージです（詳細は THIRD-PARTY-NOTICES.md を参照）。
```

---

## 6. 本番適用時の共通チェック手順（本番リポ未変更）

1. 各拡張の `licenses/NOTICE.md`（`icu_ext`）および `licenses/THIRD-PARTY-NOTICES.md`（全4拡張）を上記 EN 正式表現へ差し替える。
2. 4拡張すべてで `extension.json` の `license.files`（`origin: "build"`）にある `NOTICE.md` / `THIRD-PARTY-NOTICES.md` の SHA-256 を、置換後ファイルの実測値へ再計算・更新する。
3. 各拡張の `extension.json` 内 `packaging.packageInfo` を上記 EN 正式表現へ差し替える。
4. 日本語案内・カタログ補足・リリースノートへ反映する際は、各 JA 対訳から本ファイルの公開前ドラフト注記を外し、確定した公開日時・検証済みバージョンと整合させる。
