# 構成部品条件グループ B1（6 件）候補化着手 直接入力

- **進捗位置づけ**: `B1直接入力 6/6 件（1 束）`（実送信・投稿・正式収録・公開・マージ・dispatch は未実施）
- **厳守フラグ**: `sent: false` / `approved: false` / `published: false`
- **対象件数**: B1 **`6 件`**（構成部品条件グループ B `26 件` の先行確認分）
- **全体グループ件数（個別非開示）**: A `8 件` ／ B `26 件` ／ C `12 件` ／ D `2 件`（計 `48 件`）。本 B1 の 6 件以外の個別名・内容は一切掲載しません。

---

## 1. 候補ビルド検収へ進める推奨順序（6 件）

通知同梱物と追加検証条件の軽重に基づき、**低リスク・手順が単純なものから順**に着手する設計としています。

| 順 | 拡張名 | 公式リポジトリ | 固定タグ / commit SHA（2026-12-28 実測） | 本体ライセンス | 最初に試す 1 枠（対象 PG 版） | オーナー判断 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | **`pg_hashids`** | `iCyberon/pg_hashids` | `v1.2.1` / `16907249ccbc300b31c89c3eccd6042c5674505f` | `MIT` | **PG 17 x64**（1 枠先行） | **判断不要・着手可** |
| 2 | **`hll`** | `citusdata/postgresql-hll` | `v2.21` / `2ea763a879b129101eccd7a48639f8da7fbe2354` | `Apache-2.0` | **PG 17 x64**（1 枠先行） | **判断不要・着手可** |
| 3 | **`icu_ext`** | `dverite/icu_ext` | `v1.11.0` / `707adfc7b96cac212f37bc30aea655df22a66c6f` | `PostgreSQL`（`LICENSE.md`） | **PG 17 x64**（1 枠先行） | **判断不要・着手可** |
| 4 | **`pgauditlogtofile`** | `fmbiete/pgauditlogtofile` | `v1.8.7` / `1bdbf5a3f3c12f257a907670f52690e4fe6f8c91` | `PostgreSQL`（`LICENSE` / `COPYING`） | **PG 17 x64**（1 枠先行） | **要確認（下記 §2.4）** |
| 5 | **`pgextwlist`** | `dimitri/pgextwlist` | `v1.20` / `729f8bf99a38d43004750d8debfd28de2fca936d` | ルートに `LICENSE` なし（ヘッダ・README 確認要） | **PG 17 x64**（1 枠先行） | **要確認（下記 §2.5）** |
| 6 | **`sqlite_fdw`** | `pgspider/sqlite_fdw` | `v2.5.0` / `8c98f1e556cadb43eac994de5db23ce8f14eba80` | `License`（大文字表記・本文要確認） | **PG 17 x64**（1 枠先行） | **要確認（下記 §2.6）** |

---

## 2. 各件の詳細（同梱小部品の通知条件・追加条件・最初の 1 枠入力）

### 2.1 `pg_hashids`（順 1 — 判断不要・着手可）
- **固定対象**: `iCyberon/pg_hashids` タグ `v1.2.1`（`16907249ccbc300b31c89c3eccd6042c5674505f`）※GitHub Releases 未作成のためタグ固定
- **同梱小部品と通知条件**: リポジトリ直下の `hashids.c` / `hashids.h`（同梱 C 実装）。本体 `LICENSE`（MIT）に加え、`hashids.c` / `hashids.h` 冒頭の著作権表示を **`THIRD-PARTY-NOTICES.txt`** と ZIP 内 `LICENSE` へそのまま収録する。
- **追加条件**: なし（外部 DLL 依存なし）。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: `LICENSE`、`THIRD-PARTY-NOTICES.txt`（`hashids.c` 著作権記載）
  - 合否確認: `pg_hashids.dll` 生成、`CREATE EXTENSION pg_hashids;` → `id_encode(1)` / `id_decode(...)` 往復一致、`DROP EXTENSION pg_hashids;`
- **オーナー判断**: **判断不要・着手可**

### 2.2 `hll`（順 2 — 判断不要・着手可）
- **固定対象**: `citusdata/postgresql-hll` タグ `v2.21`（`2ea763a879b129101eccd7a48639f8da7fbe2354`）
- **同梱小部品と通知条件**: `src/` 配下の **`MurmurHash3`** 実装。本体 `LICENSE`（Apache-2.0）に加え、`MurmurHash3` のパブリックドメイン／著作権表示（該当ソース冒頭原文）を **`THIRD-PARTY-NOTICES.txt`** と ZIP 内へ必ず同梱する。
- **追加条件**: Apache-2.0 のため、`NOTICE` ファイルがある場合は併せて同梱し、改変がある場合は変更点の明記を行う。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: `LICENSE`（Apache-2.0）、`THIRD-PARTY-NOTICES.txt`（`MurmurHash3` 表記）
  - 合否確認: `hll.dll` 生成、`CREATE EXTENSION hll;` → `hll_empty()` / `hll_add` / `hll_cardinality` スモーク通過
- **オーナー判断**: **判断不要・着手可**

### 2.3 `icu_ext`（順 3 — 判断不要・着手可）
- **固定対象**: `dverite/icu_ext` タグ `v1.11.0`（`707adfc7b96cac212f37bc30aea655df22a66c6f`）
- **同梱小部品と通知条件**: **ICU（International Components for Unicode）** ライブラリを利用（原則 PostgreSQL 同梱 ICU DLL へ動的リンク）。独自に ICU DLL を再配布しない場合はその旨を `THIRD-PARTY-NOTICES.txt` に明記し、もし独自 ICU バイナリを同梱する場合に限り ICU License（Unicode-3.0 / ICU License 原文）を ZIP へ同梱する。本体は `LICENSE.md`（PostgreSQL License）を同梱する。
- **追加条件**: `dumpbin /dependents icu_ext.dll` でリンク先 ICU DLL 名・バージョンが PostgreSQL 17 x64 公式配布物と一致することを確認する。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: `LICENSE.md`、`THIRD-PARTY-NOTICES.txt`（ICU リンク方針明記）
  - 合否確認: `icu_ext.dll` 生成、想定外 ICU DLL 非混入、`CREATE EXTENSION icu_ext;` と ICU 関数スモーク通過
- **オーナー判断**: **判断不要・着手可**

### 2.4 `pgauditlogtofile`（順 4 — オーナー確認推奨）
- **固定対象**: `fmbiete/pgauditlogtofile` タグ `v1.8.7`（`1bdbf5a3f3c12f257a907670f52690e4fe6f8c91`）
- **同梱小部品と通知条件**: 本体 `LICENSE`（PostgreSQL License）および `COPYING` を ZIP へ同梱する。`pgaudit` 併用が前提の拡張であるため、パッケージ自体は `pgaudit` バイナリを同梱せず依存関係として案内する。
- **追加条件（必須）**: **ログ所有権・書き込み権限の確認** — Windows 上で `pgauditlogtofile` が作成する監査ログファイルの所有権（PostgreSQL サービス実行アカウント）と、ログローテーション・クローズ時のファイルロック挙動（Windows の排他ロック特性）を実測し、制限事項があれば README / カタログ注記へ書く。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: `LICENSE`、`COPYING`、`THIRD-PARTY-NOTICES.txt`
  - 合否確認: `pgauditlogtofile.dll` 生成、`shared_preload_libraries = 'pgaudit, pgauditlogtofile'` で起動・監査ログ出力・ログ所有権／ローテーション実測通過
- **オーナー判断（選択肢と推奨）**:
  - 選択肢 1（推奨）: Windows ログ所有権・ローテーション挙動を実測したうえで、結果を注記して候補化へ進む。
  - 選択肢 2: `pgaudit` との同時ロード検証が完了するまで後回しにする。

### 2.5 `pgextwlist`（順 5 — オーナー確認推奨）
- **固定対象**: `dimitri/pgextwlist` タグ `v1.20`（`729f8bf99a38d43004750d8debfd28de2fca936d`）
- **同梱小部品と通知条件**: リポジトリ直下に独立した `LICENSE` / `COPYRIGHT` ファイルが存在しない（API 上 `license: null`）。候補化前に `pgextwlist.c`・`README.md`・`pgextwlist.spec` 内のライセンス表記を照合し、抽出した原文を `THIRD-PARTY-NOTICES.txt` へ収録する（表記が不明確な場合は上流へ確認）。
- **追加条件（必須）**: **Windows ACL 実測** — `pgextwlist` が対象とする拡張インストール制御・カスタムスクリプト実行パスについて、Windows NTFS ACL（一般ユーザーからの書換不可・PostgreSQL サービスアカウントの読み取り許可）を実測し、安全境界を検証する。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: ライセンス原文抜粋を含む `THIRD-PARTY-NOTICES.txt`（原文確定後）
  - 合否確認: `pgextwlist.dll` 生成、`shared_preload_libraries = 'pgextwlist'` 起動、許可リスト動作確認、Windows ACL 実測通過
- **オーナー判断（選択肢と推奨）**:
  - 選択肢 1（推奨）: ソース内ライセンス表記の抽出・固定と Windows ACL 実測を先に済ませてから候補ビルドへ進める。
  - 選択肢 2: ライセンス表記が不十分な場合は上流へ確認して回答待ちとする。

### 2.6 `sqlite_fdw`（順 6 — オーナー確認推奨）
- **固定対象**: `pgspider/sqlite_fdw` タグ `v2.5.0`（`8c98f1e556cadb43eac994de5db23ce8f14eba80`）
- **同梱小部品と通知条件**: **SQLite（`sqlite3.dll` / パブリックドメイン）** を利用。本体 `License`（大文字始まり）を ZIP へ同梱し、SQLite を同梱する場合は固定バージョン・SHA-256・パブリックドメイン通知（`sqlite3` 公式ライセンス文）を `THIRD-PARTY-NOTICES.txt` へ記載する。
- **追加条件**: 既存の `sqlite_fdw.vcxproj` を確認し、動的リンク（`sqlite3.dll` 同梱）か静的リンクかを固定する。再配布する `sqlite3.dll` の取得元とハッシュを検証する。
- **最初の 1 枠直接入力（PG 17 x64）**:
  - 通知同梱物: `License`、`THIRD-PARTY-NOTICES.txt`（SQLite 固定版・出典・パブリックドメイン通知）
  - 合否確認: `sqlite_fdw.dll` 生成、`dumpbin /dependents` 確認、`CREATE EXTENSION sqlite_fdw;` → 一時 SQLite DB ファイルへの `FOREIGN TABLE` `SELECT` スモーク通過
- **オーナー判断（選択肢と推奨）**:
  - 選択肢 1（推奨）: 固定版 SQLite（公式 amalgamation またはピン留め DLL）を同梱し、版・ハッシュ・パブリックドメイン通知を明記して候補化する。
  - 選択肢 2: SQLite を同梱せず利用者側に配置を委ねる（導入手順が複雑になるため非推奨）。
