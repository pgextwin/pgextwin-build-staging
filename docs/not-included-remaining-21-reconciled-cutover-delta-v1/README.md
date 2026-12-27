# 非収録ページ実表示 未表示21件 EN/JA切替直接入力・最小差分補完パック（`8/29 → 29/29`, `+21件`）

## 目的と分子への影響
- **非収録実表示の切替直接入力**: **`8/29 → 29/29`（未表示21件分の最終照合・不足補完を完了）**
- **現行公開ページの実表示**: **`8/29` のまま維持**（正式収録・公開・署名・マージ・workflow dispatch・リポジトリ操作・上流送信は一切行わない）

## 既存正本・成果物の照合結果（重複パック非作成・最小差分方針）
既存の非収録29件正本および表示準備PRを突合し、既に揃っている成果物を重複作成せず、**不足・不整合のみを最小差分で補完**している。

| 既存正本 / PR | 役割・現状 | 本PRで補完した不足・不整合（最小差分） |
|---|---|---|
| `pgextwin/catalog-clean-candidate` (`0d3ccb8b`) `site/data/not-included.json` | 29件正本（既表示8件＋未表示21件、SHA-256: `9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c`）。5項目すべて完備 | 値・順序を1バイトも改変せず正本参照。`build_pages.py` 必須の `officialLabel.{en,ja}` のみ `#1381` と同一方式（`officialUrl` を設定）で補完 |
| `#1198` (`docs/display29/manifest.json`) | 29件正本（`9e39d003...`）の4面突合マニフェスト。HTML2面の「日付表示・URLリンク化」とREADME2面の「日付表示」を未完として記録 | 未表示21件分の4面描画済み断片（`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`）を `not-included-remaining-21-rendered-fragments.json` として補完 |
| `#1381` (`docs/live-eight/catalog.patch`) | 既表示8件のみを対象に `scripts/build_pages.py` の `lastReviewedOn` 描画対応と `officialLabel` 付与を実施（残り21件は意図的に範囲外） | `#1381` の描画契約（`lastReviewedOn` + `officialLabel` + `<time datetime="...">`）と完全互換な未表示21件JSON入力・HTML `<tr>` 断片を補完 |
| `#1100` (`not-included-remaining-21-catalog-apply-input.json`) | `#1186`/`#1198` より前に作成された21件入力。正本との間にドリフトあり（フィールド名 `lastReviewed` 21件、日付 21件、URL 17件、表示名 4件、EN/JA理由文 各21件） | 正本（`9e39d003...`）準拠の単一JSONへ再照合・統一。旧 `#1100` との差分件数を `reconciliationVsPr1100` に記録 |

## 未表示21件の内訳（正本 `9e39d003...` 順）
すべて公開可能な情報（`id`・表示名・理由・最終確認日・公式リンク・`officialLabel`）のみで構成し、私的マスタの転記・捏造は行っていない。

| # | `id` | 表示名（EN / JA） | 主な非収録区分 | 最終確認日 | 公式URL |
|---:|---|---|---|---|---|
| 1 | `semver` | semver / semver | Windows/MSVC上流修正待ち | 2026-12-21 | https://github.com/theory/pg-semver |
| 2 | `pg_uuidv7` | pg_uuidv7 / pg_uuidv7 | Windows配布物未検証 | 2026-12-21 | https://github.com/fboulnois/pg_uuidv7 |
| 3 | `hll` | postgresql-hll / postgresql-hll | Windowsビルド・同梱通知未照合 | 2026-12-21 | https://github.com/citusdata/postgresql-hll |
| 4 | `pg_jsonschema` | pg_jsonschema / pg_jsonschema | PG19構成未対応・Windows範囲未確定 | 2026-12-21 | https://github.com/supabase/pg_jsonschema |
| 5 | `periods` | periods / periods | Windows動作・PG19対応未確認 | 2026-12-21 | https://github.com/xocolatl/periods |
| 6 | `sqlite_fdw` | sqlite_fdw / sqlite_fdw | PG18/19未確定・SQLite来歴未検証 | 2026-12-21 | https://github.com/pgspider/sqlite_fdw |
| 7 | `icu_ext` | icu_ext / icu_ext | Windows ICU依存・通知・ABI未確認 | 2026-12-21 | https://github.com/dverite/icu_ext |
| 8 | `pg_hashids` | pg_hashids / pg_hashids | 未タグ1.3区別・MIT通知・Windows未確認 | 2026-12-21 | https://github.com/iCyberon/pg_hashids |
| 9 | `sslutils` | sslutils / sslutils | ルート/Cソース間ライセンス表記確認中 | 2026-12-21 | https://github.com/EnterpriseDB/sslutils |
| 10 | `file_textarray_fdw` | file_textarray_fdw / file_textarray_fdw | ライセンス本文確認待ち・Windows未検証 | 2026-12-21 | https://github.com/adunstan/file_text_array_fdw |
| 11 | `pldotnet` | PL/.NET / PL/.NET | 上流Linux向け・Windows未提供明記 | 2026-12-21 | https://github.com/Brick-Abode/pldotnet |
| 12 | `timescaledb_toolkit` | TimescaleDB Toolkit / TimescaleDB Toolkit | Timescale License 適用条件未確認 | 2026-12-21 | https://github.com/timescale/timescaledb-toolkit |
| 13 | `plpgsql_sec` | plpgsql_sec / plpgsql_sec | バイナリ適用条件・Community PG互換未確認 | 2026-12-21 | https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/ |
| 14 | `pg_statsinfo` | pg_statsinfo / pg_statsinfo（NTT） | Linux前提・Windows常駐/OS統計未検証 | 2026-12-21 | https://github.com/ossc-db/pg_statsinfo |
| 15 | `documentdb` | DocumentDB / DocumentDB | Linux/Docker前提・独立DLL ABI未実証 | 2026-12-21 | https://github.com/documentdb/documentdb |
| 16 | `citus` | Citus / Citus（Microsoft） | Linux/Docker前提・Windows分散構成未実証 | 2026-12-21 | https://github.com/citusdata/citus |
| 17 | `pg_similarity` | pg_similarity / pg_similarity | PG19未ビルド・上流HEAD回帰1/5失敗 | 2026-12-21 | https://github.com/eulerto/pg_similarity |
| 18 | `pg_mooncake` | pg_mooncake / pg_mooncake | Linuxコンテナ前提・Windows連携ABI未確認 | 2026-12-21 | https://github.com/Mooncake-Labs/pg_mooncake |
| 19 | `pgsodium` | pgsodium / pgsodium | Windows libsodium経路未確認・非推奨案内 | 2026-12-21 | https://github.com/michelp/pgsodium/blob/v3.1.11/LICENSE |
| 20 | `vectors` | pgvecto.rs (vectors) / pgvecto.rs（vectors） | ネイティブWindows非対応（Unixソケット等） | 2026-12-21 | https://github.com/tensorchord/pgvecto.rs |
| 21 | `pg_net` | pg_net / pg_net | ネイティブWindowsコンパイル停止（OS依存） | 2026-12-21 | https://github.com/supabase/pg_net |

### 既表示8件・別枠5件との非重複
- **既表示8件（変更対象外）**: `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools`
- **別枠5件（`official-not-adopted-self-built` / `official-watch.json`、変更対象外）**: `timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`

## 未確定・オーナー確認待ち事項（正本保持・捏造なし）
1. **`plpgsql_sec` JA理由文の表記**: 正本（`9e39d003...`）JA文に「対象バイト」（ENは `those binaries`）とある箇所は、勝手に書き換えず正本原文を保持。必要に応じオーナー承認で「対象バイナリ」へ修正。
2. **`pg_statsinfo` / `citus` の表示名表記**: 正本では JA のみ提供元括弧付き（`pg_statsinfo（NTT）`, `Citus（Microsoft）`）、EN は括弧なし（`pg_statsinfo`, `Citus`）。正本原文を保持し、EN/JA統一の要否はオーナー判断待ち。
3. **`pgsodium` の公式URL**: 正本では `https://github.com/michelp/pgsodium/blob/v3.1.11/LICENSE` を指している（他19件のGitHub項目はリポジトリルート）。正本原文を保持し、切替前のリンク先妥当性確認対象として明記。
4. **`lastReviewedOn`（`2026-12-21`）の保持**: 実上流ページの再確認を伴わない日付の前進（`#1100` の `2026-12-26`/`2026-12-27` 等）は行わず、正本確認日 `2026-12-21` を維持。
5. **実ページ切替・Phase B 承認**: 本PRは staging 側の切替直接入力補完のみ。clean切替・公開ページ反映・公式URL生疎通再確認はオーナー承認後の適用フェーズで実施。

## 収録ファイル（4ファイル・新規追加のみ）
1. `README.md`: 照合結果・21件内訳・未確定事項・適用手順
2. `not-included-remaining-21-reconciled-input.json`: 正本準拠の未表示21件JSON入力（`build_pages.py` + `#1381` 互換）
3. `not-included-remaining-21-rendered-fragments.json`: EN/JA 4面（HTML `<tr>` 21行×2面、README Markdown 21行×2面）の描画済み断片
4. `test_not_included_remaining_21_reconciled_delta.py`: オフライン整合性検証テスト（7件）

## 切替適用手順（オーナー承認後）
1. `#1381` の `scripts/build_pages.py`（`lastReviewedOn` 表示対応）および既表示8件更新を適用済みであることを確認する。
2. `not-included-remaining-21-reconciled-input.json` の `items`（21要素）を `site/data/not-included.json` の `cli-unsupported`（または clean 側 `items`）へ統合し、合計 `8 + 21 = 29` 件（別枠5件は分離維持）とする。
3. 静的サイト／README を再生成し、`not-included-remaining-21-rendered-fragments.json` と EN/JA 4面の出力一致を確認する。

## オフライン検証テスト
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-remaining-21-reconciled-cutover-delta-v1/test_not_included_remaining_21_reconciled_delta.py
```
