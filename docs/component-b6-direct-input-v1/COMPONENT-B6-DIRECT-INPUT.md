# 構成部品条件グループB（B6 4件）直接入力バンドル

- 対象: `citus` / `documentdb` / `pg_net` / `pgsodium`（4件）
- 進捗対象: `B直接入力 22/26 → 26/26`（B6: `0/4 → 4/4`、グループB全件の直接入力完了）
- 状態フラグ: `sent: false` / `approved: false` / `published: false` / `dispatched: false`
- グループ件数（個別名非開示）: A `8` / B `26` / C `12` / D `2` = 計 `48`（本資料で扱うのは B6 の 4 件のみ）
- 上流実測日: `2026-12-28`（GitHub API・各タグの `Makefile` / `configure.ac` / `LICENSE` / `src/event.c` 直接参照）

## 1. 一覧・固定バージョン・初回 dispatch 枠

| 拡張 | 上流リポジトリ | 固定タグ | 固定 commit SHA | ライセンス | 主依存・構成部品 | POSIX 移植規模 | 初回 dispatch 枠 | オーナー判断 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pgsodium` | `michelp/pgsodium` | `v3.1.11` | `a8b8a2739bab1f7a07445b1c911e2bd1abf67784` | PostgreSQL License | `libsodium`（ISC） | 小（MSVC ビルド定義＋鍵取得スクリプト確認） | `PG 17 x64` | 不要（着手可） |
| `pg_net` | `supabase/pg_net` | `v0.20.5` | `a8299b11182ea5c974f5e89ae83e70e9e44e9e8f` | Apache-2.0 | `libcurl` + `epoll`/`timerfd`・`kqueue` | 中〜大（イベントループ Windows 移植必須） | 即 dispatch 不可 | 要判断 |
| `citus` | `citusdata/citus` | `v15.0.0` | `28beb93f45d7d4df0853ef84dd54bb6805b122ac` | AGPL-3.0 | `lz4` / `zstd` / `libpq` / OpenSSL 等 | 大（autotools/PGXS 規模大） | 即 dispatch 不可 | 要判断（AGPL-3.0 配布方針含む） |
| `documentdb` | `documentdb/documentdb`（旧 `microsoft/documentdb`） | `v1.3-0` | `b8a87824538f5b3892d2ca4098fbf013f99a1e07` | MIT | 複数拡張・bash 生成系・`libbson` 等の複合構成 | 特大（Linux PGXS + 生成スクリプト群） | 即 dispatch 不可 | 要判断 |

## 2. 各件の Windows 単一枠判定入力

### 2.1 `pgsodium`（`michelp/pgsodium` `v3.1.11` / `a8b8a2739bab1f7a07445b1c911e2bd1abf67784`）

- **同梱構成部品**: `pgsodium.dll`、SQL/control ファイル、`libsodium`（vcpkg または公式 MSVC ビルド調達）。
- **リンク形態**: `Makefile` は `SHLIB_LINK = -lsodium`。Windows では `libsodium` の**静的リンクまたは `libsodium.dll` 動的同梱**のいずれも可（単一 DLL 完結の静的リンク推奨、ただしビルド・更新容易性の観点から動的も許容）。
- **notice 条件**: `LICENSE`（PostgreSQL License / Michel Pelletier and Contributors）に加え、`libsodium` の ISC License 著作権表示を `THIRD_PARTY_NOTICES.txt` として ZIP 同梱する。
- **POSIX 移植規模**: **小**。外部ランタイムや `epoll` 等の OS 固有イベントループ依存はなく、MSVC 向けビルド定義（`.def` / export 指定）と `getkey_script` 等の運用パス案内（Linux シェルスクリプト例から Windows 向け手順への補足）が主確認点。
- **初回 dispatch 可能枠**: `PG 17 x64`（B6 で最優先に着手可）。
- **オーナー判断**: **不要（着手可）**。

### 2.2 `pg_net`（`supabase/pg_net` `v0.20.5` / `a8299b11182ea5c974f5e89ae83e70e9e44e9e8f`）

- **同梱構成部品**: `pg_net.dll`、`libcurl`（Windows Schannel TLS 優先で EDB 既設 OpenSSL との二重同梱を回避）、SQL/control ファイル。
- **リンク形態**: `Makefile` は `SHLIB_LINK = -lcurl`。Windows 移植時は `libcurl`（Schannel）静的リンクを第一候補。
- **notice 条件**: Apache-2.0（`pg_net`）＋ `curl` ライセンス表示（および `NOTICE`）を ZIP 同梱。
- **POSIX 移植規模**: **中〜大（必須移植あり）**。`src/event.c` が Linux の **`WAIT_USE_EPOLL`（`epoll_create1` / `epoll_ctl` / `epoll_wait` / `timerfd`）** または BSD/macOS の **`kqueue()`** に直接依存しており、Windows 向けバックエンド（`WSAPoll` / IOCP / `curl_multi_poll` 等）が存在しない。`Makefile` も `uname -s` / `-std=c11` / `.so` 前提。
- **初回 dispatch 可能枠**: **即 dispatch 不可**。理由: 現行 `v0.20.5` の `src/event.c` が Windows でコンパイル不可。前提: イベントループ層の Windows 対応（上流 PR 追従または自前フォーク移植）が確定すること。
- **オーナー判断**: **要判断**（(a) 上流の Windows イベントループ対応待ち【推奨】 / (b) `curl_multi_poll` 等への小規模フォーク移植を検討）。

### 2.3 `citus`（`citusdata/citus` `v15.0.0` / `28beb93f45d7d4df0853ef84dd54bb6805b122ac`）

- **同梱構成部品**: `citus.dll`、`lz4`、`zstd`、および `libpq` / OpenSSL（EDB 既設動的リンク優先）。`configure.ac` 上で `--with-lz4` / `--with-zstd` が既定有効。
- **リンク形態**: 大規模 C 拡張（分散クエリエンジン）。圧縮系（`lz4` / `zstd`）は動的または静的、TLS / `libpq` は EDB 既設を動的参照して重複同梱を避ける。
- **notice 条件**: **`AGPL-3.0`**（強コピーレフト）。配布時は `LICENSE`・`NOTICE`・対応ソースコード提供義務（および依存 `lz4` / `zstd` BSD 系通知）を満たす配布条件設計が必須。
- **POSIX 移植規模**: **大**。`autogen.sh` / `configure.ac` / `Makefile.global.in` による autotools + PGXS ビルド前提で、上流の主検証プラットフォームは Linux。Windows MSVC 向けには大規模なビルド系整備と、プロセス管理・シグナル・分散コーディネータ/ワーカーの Windows 動作検証が必要。
- **初回 dispatch 可能枠**: **即 dispatch 不可**。理由: autotools/PGXS 規模が大きく、AGPL-3.0 配布ポリシーとビルド系方針が未確定。前提: AGPL-3.0 収録可否と Windows ビルド系方式（公式/コミュニティ Windows パッチ有無）の確定。
- **オーナー判断**: **要判断**（(a) AGPL-3.0 配布設計と大規模移植コストを踏まえ当面見送り【推奨】 / (b) AGPL-3.0 ソース提供フローを整備した上で Windows 移植調査へ着手）。

### 2.4 `documentdb`（`documentdb/documentdb` `v1.3-0` / `b8a87824538f5b3892d2ca4098fbf013f99a1e07`）

- **注記**: 旧 `microsoft/documentdb` から `documentdb/documentdb` へ移管（API リダイレクト確認済み）。
- **同梱構成部品**: 複数拡張（core / api 等）からなる複合リポジトリ。`Makefile.docdb` / `Makefile.global` / `Makefile.versions` に加え、`scripts/generate_extension_version.sh` 等の bash 生成スクリプト群、`libbson`・PCRE2 等の外部依存を持つ。
- **リンク形態**: 複合拡張構成。Windows 化時は依存ライブラリ（動的リンク推奨）と複数 `.dll` / `.control` / SQL の一括配置設計が必要。
- **notice 条件**: MIT License（`LICENSE` / `NOTICE`）に加え、同梱・リンクされる外部依存ライブラリ群の著作権表示を `THIRD_PARTY_NOTICES.txt` として集約。
- **POSIX 移植規模**: **特大**。ルートおよびサブディレクトリの Makefile 群が bash スクリプト・Linux PGXS ツールチェーン前提で組まれており、単一拡張の MSVC ビルド化より大幅に工数が大きい。
- **初回 dispatch 可能枠**: **即 dispatch 不可**。理由: 複合 Makefile と bash コード生成群が Linux 前提で、無改変での Windows 単枠ビルドは不可。前提: 上流 Windows 対応の進展または専用移植設計の承認。
- **オーナー判断**: **要判断**（(a) 上流 Windows 対応待ちで当面見送り【推奨】 / (b) サブ拡張単位での段階的 Windows 移植可否を別枠調査）。

## 3. 推奨着手順序と進捗

1. `pgsodium`（`PG 17 x64` 単枠検証・判断不要で即着手可）
2. `pg_net`（イベントループ移植方針の判断待ち）
3. `citus`（AGPL-3.0 配布方針および大規模ビルド系の判断待ち）
4. `documentdb`（複合構成の Windows 移植方針の判断待ち）

本バンドル提出でグループB全26件の直接入力（B1〜B6）が揃います（`B直接入力 22/26 → 26/26`）。
