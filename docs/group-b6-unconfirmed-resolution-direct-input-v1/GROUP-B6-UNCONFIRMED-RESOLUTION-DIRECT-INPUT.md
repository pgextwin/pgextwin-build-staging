# Group B6 残り3件（citus・documentdb・pg_net）未確定解消・直接入力（direct input v1）

- **対象拡張（B6 残り3件）**: `citus` / `documentdb` / `pg_net`
  - **特定根拠**: 既存 `staging PR #1772`（`rehearsal/component-b6-direct-input-v1`）の B6 全4件（`citus`・`documentdb`・`pg_net`・`pgsodium`）と `staging PR #1837`（グループB残り未完12件）を照合し、`pgsodium` が B6 完了済み `1/4`、残り未完 `3件` が `citus`・`documentdb`・`pg_net` であることを確認済み。
- **進捗増分**: Group B6 未確定解消・直接入力 `0/3 → 3/3`（各 `0/1 → 1/1`、+3）。正式なグループB候補数（`14/26`）および正式収録・公開（`0/3`）は不変。
- **既存PRとの非重複**:
  - 公開文面直接入力（`staging PR #1837`）
  - B6 構成部品・ビルド可否調査（`staging PR #1772`）
  - B3 未確定事項確定入力（`staging PR #1861`）・B4 未確定事項確定入力（`staging PR #1862`）・C1 未確定事項確定入力（`staging PR #1860`）
  - これら既存 PR の成果物を再入力せず、B6 残り3件の現行非収録維持・将来昇格条件・EN/JA 適用可能文言・`pgextwin/catalog` 適用手順・未確定事項（確定条件・確認先）を 1 バンドルに整理する。
- **状態フラグ**: `draftOnly: true` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 確定済み事実の一覧（公開情報・既存 staging PR・catalog 実測）

| 拡張 | 上流リポジトリ（公式URL） | 固定タグ / commit | ライセンス | 技術・移植前提（`#1772` 実測） | Windows プローブ状況 | `registry/current.json` | `site/data/not-included.json`（`main` / `PR #33`） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `citus` | `https://github.com/citusdata/citus` | `v15.0.0` / `28beb93f45d7d4df0853ef84dd54bb6805b122ac` | AGPL-3.0 | 大規模 autotools / PGXS 分散エンジン（`lz4`/`zstd`/`libpq`/OpenSSL 等）。AGPL-3.0 のため現行収録方針と相違、即 dispatch 不可 | 未実施（方針・ビルド系未確定） | 未収録 | **掲載あり**（`lastReviewedOn: 2026-12-28`, `PR #33` 分類 `ineligible-by-terms`）→ **据え置き維持** |
| `documentdb` | `https://github.com/documentdb/documentdb`（旧 `microsoft/documentdb` から移管） | `v1.3-0` / `b8a87824538f5b3892d2ca4098fbf013f99a1e07` | MIT | `pg_documentdb_core`・`pg_documentdb`・`pg_documentdb_gw` の3コンポーネント複合構成＋Linux PGXS Makefile・bash 生成系。即 dispatch 不可 | 未実施（複合構成・Windows 移植未確定） | 未収録 | **掲載あり**（`lastReviewedOn: 2026-12-28`, `PR #33` 分類 `out-of-scope`）→ **据え置き維持** |
| `pg_net` | `https://github.com/supabase/pg_net` | `v0.20.5` / `a8299b11182ea5c974f5e89ae83e70e9e44e9e8f` | Apache-2.0 | `libcurl` + `src/event.c` が Linux `epoll`/`timerfd` または BSD/macOS `kqueue` 依存。ネイティブ Windows バックエンド未実装のため即 dispatch 不可 | 未実施（イベントループ Windows 未対応） | 未収録 | **掲載あり**（`lastReviewedOn: 2026-12-28`, `PR #33` 分類 `out-of-scope`）→ **据え置き維持** |

---

## 2. 適用可能な確定文言（EN / JA）

### 2.1 `citus`
- **現行非収録（`ineligible-by-terms`）維持説明（EN）**:
  > `Citus` remains listed under `ineligible-by-terms` in `site/data/not-included.json` because the latest release (`v15.0.0`) is licensed under AGPL-3.0, which differs from pgextwin's current inclusion policy. Inclusion will be reconsidered only if upstream licensing terms change or pgextwin updates its policy for AGPL-3.0 distribution and corresponding-source delivery.
- **現行非収録（`ineligible-by-terms`）維持説明（JA）**:
  > `Citus（Microsoft）` は最新リリース（`v15.0.0`）が AGPL-3.0 ライセンスで提供されており、pgextwin の現行収録方針と異なるため、`site/data/not-included.json` の `ineligible-by-terms` として据え置きます。上流のライセンス条件変更、または AGPL-3.0 配布・対応ソースコード提供方針の改定が行われた場合のみ収録を再検討します。
- **将来昇格時のライセンス・ソース提供注記案（EN）**:
  > If formally included in the future under an approved AGPL-3.0 policy, `citus` packages must bundle the AGPL-3.0 `LICENSE` / `NOTICE`, third-party notices for `lz4` and `zstd`, and the verified corresponding-source offer.
- **将来昇格時のライセンス・ソース提供注記案（JA）**:
  > 将来 AGPL-3.0 配布方針の承認を経て正式収録する場合は、AGPL-3.0 の `LICENSE` / `NOTICE`、`lz4` / `zstd` 等のサードパーティ通知、および対応ソースコード提供手順をパッケージに同梱します。

### 2.2 `documentdb`
- **現行非収録（`out-of-scope`）維持説明（EN）**:
  > `DocumentDB` remains listed under `out-of-scope` in `site/data/not-included.json` because release `v1.3-0` is a multi-component stack (`pg_documentdb_core`, `pg_documentdb`, and `pg_documentdb_gw`) built with Linux PGXS Makefiles and bash generators rather than a single Windows-buildable PostgreSQL extension. Inclusion will be reconsidered if it becomes available as a single extension or if a multi-component Windows packaging policy is approved.
- **現行非収録（`out-of-scope`）維持説明（JA）**:
  > `DocumentDB` は `v1.3-0` が `pg_documentdb_core`・`pg_documentdb`・`pg_documentdb_gw` の3コンポーネント複合構成かつ Linux PGXS / bash 生成系前提であり、単一の Windows 向け PostgreSQL 拡張として収録できる形ではないため、`site/data/not-included.json` の `out-of-scope` として据え置きます。単一拡張化または複合構成の Windows パッケージング方針が承認された場合に収録を再検討します。
- **将来昇格時のライセンス注記案（EN）**:
  > If formally included in the future, `documentdb` packages must bundle the MIT `LICENSE` / `NOTICE` and `THIRD-PARTY-NOTICES.md` covering external dependencies such as `libbson` and PCRE2.
- **将来昇格時のライセンス注記案（JA）**:
  > 将来正式収録する場合は、MIT の `LICENSE` / `NOTICE` に加え、`libbson`・PCRE2 等の外部依存を網羅した `THIRD-PARTY-NOTICES.md` を同梱します。

### 2.3 `pg_net`
- **現行非収録（`out-of-scope`）維持説明（EN）**:
  > `pg_net` remains listed under `out-of-scope` in `site/data/not-included.json` because release `v0.20.5` (`src/event.c`) relies on Linux `epoll`/`timerfd` or macOS/BSD `kqueue` and has no native Windows event-loop backend. Inclusion will be reconsidered if upstream adds native Windows support or if an approved Windows port is established.
- **現行非収録（`out-of-scope`）維持説明（JA）**:
  > `pg_net` は最新リリース `v0.20.5`（`src/event.c`）が Linux の `epoll`/`timerfd` または macOS/BSD の `kqueue` に依存し、ネイティブ Windows 向けイベントループ実装を持たないため、`site/data/not-included.json` の `out-of-scope` として据え置きます。上流での Windows 対応追加または承認済み Windows 移植が成立した場合に収録を再検討します。
- **将来昇格時のライセンス・TLS 注記案（EN）**:
  > If formally included in the future after Windows event-loop support is verified, `pg_net` packages must bundle the Apache-2.0 `LICENSE` / `NOTICE` and `curl` license notices (preferring Windows Schannel TLS to avoid duplicate OpenSSL bundling).
- **将来昇格時のライセンス・TLS 注記案（JA）**:
  > 将来 Windows イベントループ対応の検証を経て正式収録する場合は、Apache-2.0 の `LICENSE` / `NOTICE` および `curl` のライセンス通知を同梱します（OpenSSL の二重同梱回避のため Windows Schannel TLS を優先）。

---

## 3. `pgextwin/catalog` 対象ファイルと適用手順（現行維持／将来昇格時）

1. **現行運用（即時適用可能な確定状態）**:
   - `registry/current.json`: 3件とも未収録のまま変更不要。
   - `site/data/not-included.json`: 3件とも `2026-12-28` 審査済みエントリが掲載済み（`citus`: `ineligible-by-terms`、`documentdb`: `out-of-scope`、`pg_net`: `out-of-scope`）。現行方針のまま据え置き維持する。
   - 候補ビルド workflow の即時 dispatch は 3件とも **不可**（下記未確定事項の解消とオーナー承認が前提）。
2. **将来昇格時（オーナー承認・前提解消・正式ビルド完了後）**:
   - `registry/current.json` へ正式ビルド・署名済みエントリを追加し、同一 PR で `site/data/not-included.json` から該当項目を削除する。
   - 必要に応じて `site/data/package-limitations.json` に Windows 固有制約・TLS 構成・コンポーネント構成を記載する。

---

## 4. 未確定事項（未確定・確定条件・確認先）

### 4.1 `citus`
1. **AGPL-3.0 収録方針の変更有無および対応ソースコード提供フローの採否**
   - 確定条件: 上流ライセンス条件の変更、またはオーナーによる AGPL-3.0 収録ポリシー改定と対応ソースコード提供手順の承認
   - 確認先: `https://github.com/citusdata/citus` 公式リリース・オーナー判断
2. **Windows MSVC ビルド系方式および分散コーディネータ／ワーカー動作検証の成立可否**
   - 確定条件: autotools / PGXS 構成に対する Windows ビルド方式の確定、および単枠 Windows x64 ビルド・スモーク検証 PASS
   - 確認先: 上流／移植調査 PR・CI レシート
3. **将来昇格する場合の採用版・PG メジャー範囲・依存通知・公開アセット一式**
   - 確定条件: 上記前提解消後の採用版・`packagingRevision`・PG 15–19 対応枠・`THIRD-PARTY-NOTICES.md`・正式署名・`not-included.json` 削除承認
   - 確認先: 将来の候補 PR・`pgextwin/build`・`pgextwin/catalog` オーナー承認

### 4.2 `documentdb`
1. **単一拡張化または複数コンポーネント（`pg_documentdb_core` / `pg_documentdb` / `pg_documentdb_gw`）収録方針の確定**
   - 確定条件: 上流による単一拡張提供、またはオーナーによる複合スタック収録・配布設計方針の承認
   - 確認先: `https://github.com/documentdb/documentdb` 公式リリース・オーナー判断
2. **Linux PGXS Makefile・bash 生成系および外部依存（`libbson`・PCRE2 等）の Windows 移植可否**
   - 確定条件: Windows ネイティブビルド手順の確立と単枠 Windows x64 ビルド・スモーク検証 PASS
   - 確認先: 上流 Windows 対応状況・将来の移植調査 PR・CI レシート
3. **将来昇格する場合の採用版・PG メジャー範囲・依存通知・公開アセット一式**
   - 確定条件: 上記前提解消後の採用版・`packagingRevision`・PG 15–19 対応枠・`THIRD-PARTY-NOTICES.md`・正式署名・`not-included.json` 削除承認
   - 確認先: 将来の候補 PR・`pgextwin/build`・`pgextwin/catalog` オーナー承認

### 4.3 `pg_net`
1. **Windows イベントループ対応方針の確定（上流対応待ち vs 自前フォーク移植）**
   - 確定条件: `src/event.c` の `epoll`/`timerfd`/`kqueue` 依存に対する Windows バックエンド（`WSAPoll` / IOCP / `curl_multi_poll` 等）の上流実装公開、またはオーナーによるフォーク移植方針の承認
   - 確認先: `https://github.com/supabase/pg_net` 公式リリース・オーナー判断
2. **Windows x64 候補ビルド・非同期 HTTP/HTTPS（Schannel TLS）スモーク検証完了**
   - 確定条件: Windows イベントループ実装後の単枠 Windows x64 ビルドおよびローカル HTTP スモーク検証 PASS
   - 確認先: 将来の候補ビルド PR・CI レシート
3. **将来昇格する場合の採用版・PG メジャー範囲・依存通知・公開アセット一式**
   - 確定条件: 上記前提解消後の採用版・`packagingRevision`・PG 15–19 対応枠・Apache-2.0 / `curl` 通知・`package-limitations.json` 要否・正式署名・`not-included.json` 削除承認
   - 確認先: 将来の候補 PR・`pgextwin/build`・`pgextwin/catalog` オーナー承認
