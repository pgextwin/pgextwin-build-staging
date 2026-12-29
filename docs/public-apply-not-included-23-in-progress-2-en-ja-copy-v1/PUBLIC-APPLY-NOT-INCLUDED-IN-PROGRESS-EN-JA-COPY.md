# Public-Apply Direct Input — Non-Included 4-Category Page & In-Progress List (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Counts and item lists are placeholders until formal inclusion is finalized.**
> **【ドラフト — 公開前直接入力】件数および項目一覧は正式収録確定後に差し替えるプレースホルダです。**

## Draft Guard, Non-Duplication & Scope

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Referenced existing inputs (not duplicated here)**:
  - `pgextwin/pgextwin-build-staging#1922` (`f7c966571a33af09069426e880895077814e62f2`) — count reconciliation baseline (`2/7/5/9=23` provisional Pattern 1) and unchanged item list
  - `pgextwin/catalog#33` (`030f20ae684f092b06c08577edd87559c50dc949`) — baseline `site/data/not-included.json` (18 unchanged items across `planned`, `ineligible-by-terms`, `out-of-scope`) and `site/data/in-progress-candidate.json`
  - `pgextwin/pgextwin-build-staging#1919` (`aee9985ab736befff79578e9ceea2347402225b3`) — deferred 7 technical disposition reference
- **Provisional post-inclusion expectation (unconfirmed until formal inclusion completes)**:
  - Non-included total: expected `23` (`2` in-progress / `7` planned / `5` ineligible-by-terms / `9` out-of-scope)
  - In-progress list: expected `2` (`wrappers`, `pgsodium`)

## Replaceable Placeholders (Substitute After Formal Inclusion Only)

- `{{CONFIRMED_NOT_INCLUDED_TOTAL}}`
- `{{CONFIRMED_IN_PROGRESS_COUNT}}`
- `{{CONFIRMED_PLANNED_COUNT}}`
- `{{CONFIRMED_INELIGIBLE_COUNT}}`
- `{{CONFIRMED_OUT_OF_SCOPE_COUNT}}`
- `{{CONFIRMED_IN_PROGRESS_IDS}}`
- `{{CONFIRMED_NOT_INCLUDED_ITEMS_REF}}`
- `{{LAST_CONFIRMED_DATE_UTC}}`
- `{{PUBLIC_NOT_INCLUDED_URL_EN}}`
- `{{PUBLIC_NOT_INCLUDED_URL_JA}}`
- `{{PUBLIC_IN_PROGRESS_URL_EN}}`
- `{{PUBLIC_IN_PROGRESS_URL_JA}}`

## 1. Non-Included 4-Category Page Copy (EN / JA)

### EN
- **Title**: `Non-included items — pgextwin`
- **Heading**: `Non-included items ({{CONFIRMED_NOT_INCLUDED_TOTAL}} items)`
- **Intro**: `Reviewed PostgreSQL extensions and related items not currently included in the pgextwin Windows x64 catalog ({{CONFIRMED_IN_PROGRESS_COUNT}} in progress, {{CONFIRMED_PLANNED_COUNT}} planned, {{CONFIRMED_INELIGIBLE_COUNT}} not eligible under current terms, {{CONFIRMED_OUT_OF_SCOPE_COUNT}} out of scope; last updated {{LAST_CONFIRMED_DATE_UTC}}). Item list source: {{CONFIRMED_NOT_INCLUDED_ITEMS_REF}}.`
- **Categories**:
  - `in-progress` — **In progress** (`{{CONFIRMED_IN_PROGRESS_COUNT}}`): Extensions currently under active investigation, Windows build verification, or packaging work.
  - `planned` — **Planned (awaiting upstream response or release)** (`{{CONFIRMED_PLANNED_COUNT}}`): Extensions awaiting upstream responses on licensing, Windows fixes, or upcoming releases before packaging can proceed.
  - `ineligible-by-terms` — **Not eligible under current terms** (`{{CONFIRMED_INELIGIBLE_COUNT}}`): Items that cannot be redistributed in the catalog under their current license or distribution terms.
  - `out-of-scope` — **Out of scope** (`{{CONFIRMED_OUT_OF_SCOPE_COUNT}}`): Items outside the scope of the pgextwin Windows extension catalog, such as non-extension products, archived repositories, or Linux-only architectures.

### JA
- **Title**: `非収録項目一覧 — pgextwin`
- **Heading**: `非収録項目一覧（{{CONFIRMED_NOT_INCLUDED_TOTAL}}件）`
- **Intro**: `現在 pgextwin の Windows x64 拡張機能カタログに収録していない審査済み項目の一覧です（対応中 {{CONFIRMED_IN_PROGRESS_COUNT}}件・対応予定 {{CONFIRMED_PLANNED_COUNT}}件・条件により収録不可 {{CONFIRMED_INELIGIBLE_COUNT}}件・対象外 {{CONFIRMED_OUT_OF_SCOPE_COUNT}}件、最終確認日 {{LAST_CONFIRMED_DATE_UTC}}）。一覧参照元: {{CONFIRMED_NOT_INCLUDED_ITEMS_REF}}。`
- **Categories**:
  - `in-progress` — **対応中**（`{{CONFIRMED_IN_PROGRESS_COUNT}}`）: Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
  - `planned` — **対応予定（返事・リリース待ち）**（`{{CONFIRMED_PLANNED_COUNT}}`）: ライセンス確認の回答待ちや、上流での Windows 修正・次期リリースを待ってから対応を進める予定の拡張機能です。
  - `ineligible-by-terms` — **条件により収録不可**（`{{CONFIRMED_INELIGIBLE_COUNT}}`）: 現在のライセンス条件や再配布条件のもとではカタログへ収録できない項目です。
  - `out-of-scope` — **対象外**（`{{CONFIRMED_OUT_OF_SCOPE_COUNT}}`）: 拡張機能以外の製品、アーカイブ済みリポジトリ、Linux 専用構成など、pgextwin の Windows 拡張機能カタログの対象外としている項目です。

## 2. In-Progress List Page Copy (EN / JA)

### EN
- **Title**: `Extensions in Progress — pgextwin`
- **Heading**: `Extensions in progress`
- **Intro**: `PostgreSQL extensions currently under active investigation or Windows packaging work, sourced from the reviewed non-included catalog records ({{CONFIRMED_IN_PROGRESS_COUNT}} items: {{CONFIRMED_IN_PROGRESS_IDS}}; last updated {{LAST_CONFIRMED_DATE_UTC}}).`

### JA
- **Title**: `対応中の拡張機能一覧 — pgextwin`
- **Heading**: `対応中の拡張機能`
- **Intro**: `審査済みの非収録項目データをもとに、Windows 向けパッケージ化や調査を進めている拡張機能をまとめた一覧です（{{CONFIRMED_IN_PROGRESS_COUNT}}件: {{CONFIRMED_IN_PROGRESS_IDS}}、最終確認日 {{LAST_CONFIRMED_DATE_UTC}}）。`

### Expected Remaining In-Progress Items (2: `wrappers`, `pgsodium`)

- **`wrappers`** (`Supabase Wrappers (wrappers)` / `Supabase Wrappers（wrappers）`, maintained as `in-progress`):
  - **EN**: A suite of foreign data wrapper extensions for PostgreSQL. Windows x64 build configuration and dependency verification are currently in progress.
  - **JA**: 複数の外部データラッパーを提供する拡張機能群です。Windows x64 向けのビルド構成および依存関係の検証を現在進めています。
- **`pgsodium`** (`pgsodium` / `pgsodium`, `in-progress`):
  - **EN**: Standard Windows packaging and release verification are in progress (the upstream v3.1.11 archive contains source only, and Supabase notes planned deprecation on its hosted platform).
  - **JA**: 標準 Windows 向けのパッケージ化および収録確認を進めています（上流 v3.1.11 の配布 ZIP はソースのみで、Supabase は同社環境で非推奨化予定と案内しています）。

## 3. Deferred 7 Items — Reason-Only Non-Included Copy (No Inclusion Promise)

- **`zombodb`** (`out-of-scope`, in `catalog#33` baseline):
  - **EN**: The official repository is archived (latest release v3000.2.8, 2025-03-01). Upstream supports PostgreSQL 12–15 only, and pgextwin does not include extensions limited solely to PostgreSQL 15.
  - **JA**: 公式リポジトリはアーカイブ済み（最新リリース v3000.2.8、2025-03-01）です。上流対応は PostgreSQL 12〜15 のみであり、pgextwin では PostgreSQL 15 限定での収録を行っていないため収録していません。
- **`parquet_fdw`** (`outside_catalog33_baseline`):
  - **EN**: Not included because MSVC Windows builds fail against current vcpkg Apache Arrow C++20 requirements (`std::span`).
  - **JA**: 現行の vcpkg Apache Arrow の C++20 要件（`std::span`）との組み合わせで MSVC 向け Windows ビルドが成立しないため収録していません。
- **`parquet_s3_fdw`** (`outside_catalog33_baseline`):
  - **EN**: Not included because native Windows MSVC build verification fails with its Arrow and S3 dependency stack.
  - **JA**: Apache Arrow および S3 関連依存を含む構成で Windows MSVC ビルドが成立しないため収録していません。
- **`pg_mooncake`** (`out-of-scope`, in `catalog#33` baseline):
  - **EN**: The official v0.3 distribution targets a Linux PostgreSQL 18 container path; native standard Windows binaries and ABI compatibility for Moonlink, pg_duckdb, and the DuckDB-side extension are not established.
  - **JA**: 公式 v0.3 は PostgreSQL 18 の Linux コンテナ経路を対象としており、Moonlink・pg_duckdb・DuckDB 側拡張が標準 Windows 上で連携するバイナリおよび ABI が確認できないため収録していません。
- **`citus`** (`ineligible-by-terms`, in `catalog#33` baseline):
  - **EN**: This distributed PostgreSQL extension is released under the AGPL-3.0 license (latest release v15.0.0), which does not match pgextwin's current catalog inclusion policy.
  - **JA**: 分散 PostgreSQL 拡張機能ですが、最新リリース v15.0.0 は AGPL-3.0 ライセンスで提供されており、pgextwin の現行カタログ収録方針と異なるため収録していません。
- **`documentdb`** (`out-of-scope`, in `catalog#33` baseline):
  - **EN**: The latest release (v1.3-0) is a multi-component stack consisting of pg_documentdb_core, pg_documentdb, and pg_documentdb_gw rather than a standalone PostgreSQL extension, so it is outside the catalog's scope.
  - **JA**: 最新リリース v1.3-0 は pg_documentdb_core・pg_documentdb・pg_documentdb_gw（ゲートウェイ）の 3 コンポーネントで構成されており、単一の拡張機能として収録できる形態ではないため収録していません。
- **`pg_net`** (`out-of-scope`, in `catalog#33` baseline):
  - **EN**: The latest release (v0.20.5) relies on Linux epoll (and kqueue on macOS/BSD) for event waiting and does not support native Windows.
  - **JA**: 最新リリース v0.20.5 はイベント待機に Linux の epoll（macOS・BSD 系では kqueue）を使用しており、ネイティブ Windows に非対応のため収録していません。
