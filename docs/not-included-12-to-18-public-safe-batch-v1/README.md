# 非収録実表示 公開可能切り出し補完 12/29 → 18/29（+6件: `pldotnet` / `timescaledb_toolkit` / `pg_statsinfo` / `citus` / `pg_mooncake` / `pg_net`）

- **進捗増分**: **非収録実表示 `12/29 → 18/29`（`+6件`、残 11/29）**
- **公開可能フィールドのみ切り出し**: `id`, `displayName`（en/ja）, `reason`（en/ja）, `lastReviewed`（`2026-12-27`）, `officialUrl`, `officialLabel`（en/ja）のみを公開一次資料から作成。私的マスタの転記・捏造・個人メールアドレスの混入はなし。
- **重複確認**:
  - 現行 `pgextwin/catalog` `site/data/not-included.json`（`cli-unsupported` 8件 + `official-not-adopted-self-built` 5件 = 13件）: 重複 0 件
  - 既存 open PR `#1016`（`8/29 → 12/29`: `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids` および `pg_stat_kcache` 確定参照）: 重複 0 件
  - 既存 open PR `#627`, `#679`, `#681`, `#728`, `#813`（`oracle_fdw`, `pg_crash`, `pg_sphere`, `pg_trickle`, `pgrouting`, `postgis`, `hll`, `ip4r`, `pg_uuidv7`, `semver`, `pg_stat_kcache`, `documentdb`, `periods`）: 重複 0 件
  - `#907`（29件公開プロジェクション）と照合し、既表示 12/29 に含まれない6件を抽出。
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge `#1033` 接触はいずれも行わない。

## 1. 追加6件の公開表示サマリー（公開一次資料ベース）

| id | 表示名 | 宣言ライセンス | 最新公開タグ / リリース | 最終確認日 | 公式リンク | 非収録理由（要約） |
| --- | --- | --- | --- | --- | --- | --- |
| `pldotnet` | PL/.NET (`pldotnet`) | `PostgreSQL` | `tag-v0.99-rc1`（安定リリースなし） | `2026-12-27` | `https://github.com/Brick-Abode/pldotnet` | 安定版リリース未公開かつ .NET ランタイム組込の PGXS/Linux 構成で、Windows x64 MSVC ビルドおよび PG15–19 マトリクス未検証 |
| `timescaledb_toolkit` | TimescaleDB Toolkit (`timescaledb_toolkit`) | `Timescale License (TSL)` | `1.30.0`（`2026-12-02`） | `2026-12-27` | `https://github.com/timescale/timescaledb-toolkit/releases/tag/1.30.0` | Timescale License（TSL、非 OSI ソースアベイラブル）適用かつ公式 Windows バイナリ未提供のため、pgextwin 再配布範囲外 |
| `pg_statsinfo` | `pg_statsinfo` | `NOASSERTION`（`LICENSE` 同梱） | `18.0`（`2026-04-24`） | `2026-12-27` | `https://github.com/ossc-db/pg_statsinfo/releases/tag/18.0` | 公式リリース資産は RHEL 8/9/10 `x86_64` RPM のみ（agent/reporter 構成）で、Windows x64 バイナリおよび PG15–19 MSVC 移植未確立 |
| `citus` | Citus (`citus`) | `AGPL-3.0` | `v15.0.0`（`2026-12-16`） | `2026-12-27` | `https://github.com/citusdata/citus/releases/tag/v15.0.0` | `AGPL-3.0` 分散 PostgreSQL 拡張で、公式 Windows x64 バイナリ未提供かつ PG15–19 Windows MSVC ビルド・検証マトリクス未確立 |
| `pg_mooncake` | `pg_mooncake` | `MIT` | `v0.3`（`2026-11-29`） | `2026-12-27` | `https://github.com/Mooncake-Labs/pg_mooncake/releases/tag/v0.3` | Rust/C++ 複合構成（`Cargo.toml` / `duckdb_mooncake` / `moonlink` / `pg_duckdb`）で公式 Windows バイナリ未提供、PG15–19 Windows ビルド・依存閉包未検証 |
| `pg_net` | `pg_net` | `Apache-2.0` | `v0.20.5`（`2026-07-09`） | `2026-12-27` | `https://github.com/supabase/pg_net/releases/tag/v0.20.5` | 非同期 HTTP バックグラウンドワーカー（Linux/Nix・Makefile 構成）で公式 Windows バイナリ未提供、PG15–19 Windows MSVC 検証未確立 |

## 2. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-12-to-18-public-safe-batch-v1/test_not_included_12_to_18.py
```
