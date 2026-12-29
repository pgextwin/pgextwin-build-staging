# `pg_graphql`・`pg_jsonschema`・`vectorscale`・`pg_parquet` NOTICE / `packageInfo` 正式表現案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルは正式収録承認済み 16 件のうち `pg_graphql`・`pg_jsonschema`・`vectorscale`・`pg_parquet` の 4 拡張について、候補・診断段階の表現（`candidate`・`probe`・`staging` 等）を排除し、正式収録向けの `NOTICE` / `packageInfo` 文面（EN/JA）を整理した**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です（`unpublished: true`）。**
> - **`vectorscale` 公開前必須条件**: 恒久集約 NOTICE（`THIRD_PARTY_NOTICES.txt`）の完成が公開前条件です。条件未達のまま公開済みと記載・公開してはなりません。
> - **`pg_parquet` 公開前必須条件**: 再配布 NOTICE（再配布閉包 `THIRD-PARTY-NOTICES`）の完成が公開前条件です。条件未達のまま公開済みと記載・公開してはなりません。

## 1. 参照元（Read-Only・既存PRとの重複回避）

| 拡張 | 参照PR（HEAD） | 対応 PG（確認済み） | 公開前条件 | 主な整備内容 |
| --- | --- | --- | --- | --- |
| `pg_graphql` | `#1872` (`00b6c5d257740bdcedadae74474edb1315127cbe`) / `#1888` (`ee4a424872d8625ebfd20a40782be5dc676cad16`) / `#1925` | PG15–18 | なし（通常本番ビルド適用） | 最小5行だった `packageInfo` へ非公式注記・ライセンス・導入手順を補完し、EN/JA `NOTICE` 概要と対訳を整備。 |
| `pg_jsonschema` | `#1885` (`df9be53da48bc4ff7492ddae03519de20975011a`) / `#1893` (`df5c8b8d03`) / `#1925` | PG15–18（PG19 は上流 `pgrx =0.16.1` により非対応） | なし（通常本番ビルド適用） | `candidateOnly: true` 由来・`packageInfo` 未定義状態から正式 EN/JA `NOTICE` および `packageInfo` を整備。 |
| `vectorscale` | `#1898` (`ddfef60faf4a4bba96783b02c40a101bf1034354`) / `#1887` (`134dda25a3`) / `#1925` | PG15–18（PG19 は上流 `pgrx =0.16.1` により非対応） | **恒久集約 NOTICE 完成が公開前条件（未了）** | 上流 Tiger Data `NOTICE` を保持しつつ、非公式注記・`pgvector` 前提・**恒久集約 NOTICE 公開前条件**を EN/JA で明記。 |
| `pg_parquet` | `#1875` (`c4b86244d912d11f7e065e961f8fdc3619a98f23`) / `#1925` | PG18（検証済み範囲。他メジャーは正式ビルド確定まで保留） | **再配布 NOTICE 完成が公開前条件（未了）** | 診断プローブ表記を排除し、PostgreSQL License 表記および**再配布 NOTICE 公開前条件**を EN/JA で明記。 |

---

## 2. `pg_graphql`（`supabase/pg_graphql` `v1.6.3` / PG15–18 Windows x64）

### 2-1. `NOTICE`（EN 正式案 — Draft）

```text
pg_graphql 1.6.3 - unofficial Windows x64 build by pgextwin
(not an official Supabase release)

Upstream: supabase/pg_graphql
Upstream tag: v1.6.3
Upstream commit: b0f17eb181ada671a6902a429796a7cee5c49d1d
Supported PostgreSQL majors: 15, 16, 17, 18
Architecture: Windows x64 (MSVC / pgrx 0.19.2, Rust 1.96.0)
License: Apache-2.0; see UPSTREAM-LICENSE (LICENSE) and THIRD_PARTY_NOTICES.txt.

This package bundles third-party Rust dependency license notices in
THIRD_PARTY_NOTICES.txt. No shared_preload_libraries entry is required;
install the extension files and run CREATE EXTENSION pg_graphql.
```

### 2-2. `NOTICE`（JA 対訳 — 公開前ドラフト）

```text
pg_graphql 1.6.3 - pgextwin による非公式 Windows x64 パッケージ
（Supabase による公式リリースではありません）

上流リポジトリ: supabase/pg_graphql
上流タグ: v1.6.3
上流コミット: b0f17eb181ada671a6902a429796a7cee5c49d1d
対応 PostgreSQL メジャー: 15, 16, 17, 18
アーキテクチャ: Windows x64（MSVC / pgrx 0.19.2、Rust 1.96.0）
ライセンス: Apache-2.0（同梱の UPSTREAM-LICENSE / LICENSE および THIRD_PARTY_NOTICES.txt を参照してください）

本パッケージには Rust 依存クレートの第三者ライセンス表記を THIRD_PARTY_NOTICES.txt に同梱しています。shared_preload_libraries の設定は不要で、ファイル配置後に CREATE EXTENSION pg_graphql で有効化できます。
```

### 2-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_graphql {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18",
  "Architecture: {architecture}",
  "License: Apache-2.0; see LICENSE and THIRD_PARTY_NOTICES.txt",
  "No shared_preload_libraries required; run CREATE EXTENSION pg_graphql.",
  "This is an unofficial pgextwin Windows package built from supabase/pg_graphql."
]
```

### 2-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_graphql {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18
アーキテクチャ: {architecture}
ライセンス: Apache-2.0（同梱の LICENSE および THIRD_PARTY_NOTICES.txt を参照）
shared_preload_libraries 不要。CREATE EXTENSION pg_graphql で有効化できます。
本パッケージは supabase/pg_graphql からビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 3. `pg_jsonschema`（`supabase/pg_jsonschema` `v0.3.4` / PG15–18 Windows x64）

### 3-1. `NOTICE`（EN 正式案 — Draft）

```text
pg_jsonschema 0.3.4 - unofficial Windows x64 build by pgextwin
(not an official Supabase release)

Upstream: supabase/pg_jsonschema
Upstream tag: v0.3.4
Upstream commit: cbe74b570d38aa0c4d42914e7a118bcb3adaee7a
Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 is not supported upstream while pgrx 0.16.1 is pinned)
Architecture: Windows x64 (MSVC / pgrx 0.16.1, Rust 1.96.0)
License: Apache-2.0; see LICENSE and THIRD-PARTY-NOTICES.md.

Upstream source files are unmodified. Third-party Rust dependency notices
are provided in THIRD-PARTY-NOTICES.md. No shared_preload_libraries entry
is required; run CREATE EXTENSION pg_jsonschema.
```

### 3-2. `NOTICE`（JA 対訳 — 公開前ドラフト）

```text
pg_jsonschema 0.3.4 - pgextwin による非公式 Windows x64 パッケージ
（Supabase による公式リリースではありません）

上流リポジトリ: supabase/pg_jsonschema
上流タグ: v0.3.4
上流コミット: cbe74b570d38aa0c4d42914e7a118bcb3adaee7a
対応 PostgreSQL メジャー: 15, 16, 17, 18（上流が pgrx 0.16.1 固定のため PostgreSQL 19 は非対応）
アーキテクチャ: Windows x64（MSVC / pgrx 0.16.1、Rust 1.96.0）
ライセンス: Apache-2.0（同梱の LICENSE および THIRD-PARTY-NOTICES.md を参照してください）

上流のソースファイルは変更していません。Rust 依存クレートの第三者ライセンス表記は THIRD-PARTY-NOTICES.md に収録しています。shared_preload_libraries の設定は不要で、CREATE EXTENSION pg_jsonschema で有効化できます。
```

### 3-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_jsonschema {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 not supported upstream)",
  "Architecture: {architecture}",
  "License: Apache-2.0; see LICENSE and THIRD-PARTY-NOTICES.md",
  "No shared_preload_libraries required; run CREATE EXTENSION pg_jsonschema.",
  "This is an unofficial pgextwin Windows package built from unmodified supabase/pg_jsonschema source."
]
```

### 3-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_jsonschema {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18（PostgreSQL 19 は上流非対応）
アーキテクチャ: {architecture}
ライセンス: Apache-2.0（同梱の LICENSE および THIRD-PARTY-NOTICES.md を参照）
shared_preload_libraries 不要。CREATE EXTENSION pg_jsonschema で有効化できます。
本パッケージは未改変の supabase/pg_jsonschema ソースからビルドした pgextwin の非公式 Windows パッケージです。
```

---

## 4. `vectorscale`（`timescale/pgvectorscale` `0.9.1` / PG15–18 Windows x64 — 公開前条件あり）

### 4-1. `NOTICE` 補足文面（EN 正式案 — Pre-Publication Draft / 公開前条件明記）

> 上流 `NOTICE`（`pgvectorscale by Tiger Data (TM)`, `Copyright (c) 2023-2026 Timescale, Inc. d/b/a Tiger Data. All Rights Reserved.`）は改変せずそのまま同梱します。以下は pgextwin 配布パッケージ向けの補足 NOTICE ドラフトです。

```text
vectorscale 0.9.1 - unofficial Windows x64 build by pgextwin
(not an official Tiger Data / Timescale release)

Upstream: timescale/pgvectorscale
Upstream tag: 0.9.1
Upstream commit: 9d9851ce9966f01cdbbdc80e510d4938e3cd26bf
Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 is not supported upstream while pgrx 0.16.1 is pinned)
Architecture: Windows x64 (MSVC / pgrx 0.16.1, Rust 1.96.0)
License: PostgreSQL License; see LICENSE, upstream NOTICE, and THIRD_PARTY_NOTICES.txt.

Runtime prerequisite: requires pgvector (extension 'vector') installed on
the target PostgreSQL instance; run CREATE EXTENSION vectorscale CASCADE.
No shared_preload_libraries entry is required.

Pre-publication condition (gate): completion of the permanent aggregate
third-party NOTICE (THIRD_PARTY_NOTICES.txt) is required before public
release. Do not treat or announce this package as publicly released until
that permanent aggregate NOTICE is complete and verified.
```

### 4-2. `NOTICE` 補足文面（JA 対訳 — 公開前ドラフト / 公開前条件明記）

```text
vectorscale 0.9.1 - pgextwin による非公式 Windows x64 パッケージ
（Tiger Data / Timescale による公式リリースではありません）

上流リポジトリ: timescale/pgvectorscale
上流タグ: 0.9.1
上流コミット: 9d9851ce9966f01cdbbdc80e510d4938e3cd26bf
対応 PostgreSQL メジャー: 15, 16, 17, 18（上流が pgrx 0.16.1 固定のため PostgreSQL 19 は非対応）
アーキテクチャ: Windows x64（MSVC / pgrx 0.16.1、Rust 1.96.0）
ライセンス: PostgreSQL License（同梱の LICENSE、上流 NOTICE、および THIRD_PARTY_NOTICES.txt を参照してください）

実行時前提: 対象 PostgreSQL インスタンスに pgvector（vector 拡張）が導入されている必要があります。shared_preload_libraries は不要で、CREATE EXTENSION vectorscale CASCADE; で有効化できます。

公開前必須条件: 本パッケージの公開には恒久集約 NOTICE（THIRD_PARTY_NOTICES.txt）の完成が必須条件です。恒久集約 NOTICE が完成・検証されるまで、本パッケージを公開済みとして扱わないでください。
```

### 4-3. `packageInfo`（EN 正式案 — Pre-Publication Draft / 公開前条件明記）

```json
[
  "vectorscale {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Supported PostgreSQL majors: 15, 16, 17, 18 (PostgreSQL 19 not supported upstream)",
  "Architecture: {architecture}",
  "License: PostgreSQL License; see LICENSE, NOTICE, and THIRD_PARTY_NOTICES.txt",
  "Prerequisite: pgvector ('vector') must be installed; no shared_preload_libraries required; run CREATE EXTENSION vectorscale CASCADE.",
  "Pre-publication condition: completion of permanent aggregate NOTICE (THIRD_PARTY_NOTICES.txt) is required before public release.",
  "This is an unofficial pgextwin Windows package (not an official Tiger Data / Timescale release)."
]
```

### 4-4. `packageInfo`（JA 対訳 — 公開前ドラフト / 公開前条件明記）

```text
vectorscale {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 15, 16, 17, 18（PostgreSQL 19 は上流非対応）
アーキテクチャ: {architecture}
ライセンス: PostgreSQL License（同梱の LICENSE、NOTICE、および THIRD_PARTY_NOTICES.txt を参照）
前提: pgvector（vector 拡張）の導入が必要。shared_preload_libraries 不要。CREATE EXTENSION vectorscale CASCADE; で有効化できます。
公開前必須条件: 公開前に恒久集約 NOTICE（THIRD_PARTY_NOTICES.txt）の完成が必要です。
本パッケージは pgextwin による非公式 Windows パッケージです（Tiger Data / Timescale の公式リリースではありません）。
```

---

## 5. `pg_parquet`（`CrunchyData/pg_parquet` `v0.6.2` / PG18 検証済み Windows x64 — 公開前条件あり）

### 5-1. `NOTICE`（EN 正式案 — Pre-Publication Draft / 公開前条件明記）

```text
pg_parquet 0.6.2 - unofficial Windows x64 build by pgextwin
(not an official Crunchy Data release)

Upstream: CrunchyData/pg_parquet
Upstream tag: v0.6.2
Upstream commit: 65c5cef62a63c67a0852352f6cf78a9837320ea3
Verified PostgreSQL major: 18 (additional majors pending formal build verification)
Architecture: Windows x64
License: PostgreSQL License (Copyright (c) 2024, Crunchy Data Solutions, Inc.);
see LICENSE and THIRD-PARTY-NOTICES.md.

Pre-publication condition (gate): completion of the redistribution
third-party NOTICE closure (THIRD-PARTY-NOTICES.md) is required before
public release. Do not treat or announce this package as publicly released
until that redistribution NOTICE is complete and verified.
```

### 5-2. `NOTICE`（JA 対訳 — 公開前ドラフト / 公開前条件明記）

```text
pg_parquet 0.6.2 - pgextwin による非公式 Windows x64 パッケージ
（Crunchy Data による公式リリースではありません）

上流リポジトリ: CrunchyData/pg_parquet
上流タグ: v0.6.2
上流コミット: 65c5cef62a63c67a0852352f6cf78a9837320ea3
検証済み PostgreSQL メジャー: 18（その他のメジャーは正式ビルド検証待ち）
アーキテクチャ: Windows x64
ライセンス: PostgreSQL License（Copyright (c) 2024, Crunchy Data Solutions, Inc.。同梱の LICENSE および THIRD-PARTY-NOTICES.md を参照してください）

公開前必須条件: 本パッケージの公開には再配布 NOTICE（再配布閉包 THIRD-PARTY-NOTICES.md）の完成が必須条件です。再配布 NOTICE が完成・検証されるまで、本パッケージを公開済みとして扱わないでください。
```

### 5-3. `packageInfo`（EN 正式案 — Pre-Publication Draft / 公開前条件明記）

```json
[
  "pg_parquet {version} Windows x64 package",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: PostgreSQL License; see LICENSE and THIRD-PARTY-NOTICES.md",
  "Pre-publication condition: completion of redistribution NOTICE (THIRD-PARTY-NOTICES.md) is required before public release.",
  "This is an unofficial pgextwin Windows package built from CrunchyData/pg_parquet (not an official Crunchy Data release)."
]
```

### 5-4. `packageInfo`（JA 対訳 — 公開前ドラフト / 公開前条件明記）

```text
pg_parquet {version} Windows x64 パッケージ
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: PostgreSQL License（同梱の LICENSE および THIRD-PARTY-NOTICES.md を参照）
公開前必須条件: 公開前に再配布 NOTICE（THIRD-PARTY-NOTICES.md）の完成が必要です。
本パッケージは CrunchyData/pg_parquet からビルドした pgextwin の非公式 Windows パッケージです（Crunchy Data の公式リリースではありません）。
```

---

## 6. 本番適用・公開前ゲート確認手順（本番リポ未変更）

1. `pg_graphql`・`pg_jsonschema`: 本番 `pgextwin/build` 側の `extension.json`（`packaging.packageInfo`）および NOTICE / `THIRD-PARTY-NOTICES` へ反映し、SHA-256 を確定する。
2. `vectorscale`: 恒久集約 `THIRD_PARTY_NOTICES.txt` の完成・検証完了後に初めて公開前条件注記を外し、正式公開へ進む。
3. `pg_parquet`: 再配布閉包 `THIRD-PARTY-NOTICES.md` の完成・検証完了後に初めて公開前条件注記を外し、確定した対応 PG メジャー範囲と整合させて正式公開へ進む。
