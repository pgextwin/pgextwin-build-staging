# PGPORT 動的除外範囲（49152–65535）ガード スモークバリデータおよび実測結果（NO-GO）

**PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED / REPOSITORY_GUARD_READINESS: HOLD_NOT_YET_APPLIED**。診断 **296/296 枠**・失敗修正待ち **0 枠**・正式結合 **0/296 枠** は不変。実コードへの本番適用（`testPort` 実反映等）、実 Windows ホスト観測（`netsh` / bind / startup）、正式収録・公開・署名・マージ・dispatch は一切行わない。

## 1. バリデータ本体と用途

- **`scripts/validate-pgport-smoke-guard.py`**（Python 3 標準ライブラリのみ・オフライン・読み取り専用・入力改変ゼロ検証付き）
- `#609` の純粋ポート数値判定（`scripts/check-pgport-policy.py`）とは独立に、**リポジトリ内の実ファイル（`metadata/postgresql.json`・`extensions/*/tests/*.ps1`・`scripts/*.ps1`）を直接スキャンして機械判定**するスモークバリデータ。
- 検出対象:
  1. `metadata/postgresql.json` の `testPort` が Windows 動的 TCP 既定範囲 `49152–65535` に入っていないか（PG15–19 中央対象と PG14 非中央 archive 行を区別しつつ全行判定）
  2. smoke スクリプト内の **exact `55432` ガード未同期**（`$PgPort -ne 55432` 等）
  3. smoke スクリプト内の **局所 fallback 実装**（`if ($PgPort -ge 49152 -and $PgPort -le 65535) { ... $PgPort = 15432 }` 等）
  4. smoke スクリプト内の動的範囲ハードコードポート代入/指定（SQL の `generate_series(1, 50000)` や `statement_timeout = 60000` 等の非ポート数値は誤検知しない）
  5. `scripts/*.ps1` の `$TestPort` 入口スクリプトにおける `49152–65535` 拒否ガードの有無

### 再現コマンド

```bash
# 内蔵自己テスト（8 ケース）
python3 scripts/validate-pgport-smoke-guard.py --self-test

# リポジトリ実スキャン
python3 scripts/validate-pgport-smoke-guard.py \
  --repo-root . \
  --out-summary docs/pgport-smoke-guard-validator-v1/summary.json \
  --out-details docs/pgport-smoke-guard-validator-v1/scan-results.json
```

## 2. 自己テスト結果（8/8 PASS）

- 範囲内ポート拒否: `49152`, `55432`, `65535` → **`REJECT_DYNAMIC_EXCLUSION_RANGE`**（全件拒否）
- 範囲外静的候補通過: `1024`, `15432`, `49151` → **`PASS_STATIC_CANDIDATE`**（全件通過）
- 不正値拒否: `0`, `1023`, `65536`, `True`, `"55432"` → **`INVALID_PORT_RANGE`**（全件拒否）
- 合成リポジトリ検証: `metadata/postgresql.json` の `55432` 拒否 / `15432` 通過、exact `$PgPort -ne 55432` ガード検出、局所 fallback 検出、直接ハードコード `$PgPort = 55432` 検出（SQL `60000` 非誤検知）、入口スクリプトのガード欠落検出をすべて実証。

## 3. 実リポジトリ（staging `main` `33e169cc`）スキャン実測結果

実測対象 **65 実ファイル**（`metadata/postgresql.json` 1 件、`extensions/*/tests/*.ps1` 53 件、`scripts/*.ps1` 11 件、実行前後改変ゼロ）に対する機械判定結果:

| 検証区分 | 対象数 | 合格 | 検出 / 不合格 | 具体明細 |
|---|---:|---:|---:|---|
| 候補ポート単体判定 | 2 | 1 | 1 | `55432`: **REJECT**（`49152–65535` 内）／`15432`: **PASS**（静的候補のみ） |
| `metadata/postgresql.json` | 6 行 | 0 | **6 行** | PG14（非中央 archive）＋PG15–19（中央 5 行）の全 6 行が `testPort: 55432` で **REJECT** |
| `extensions/*/tests/*.ps1`（`$PgPort` 参照） | 53 件 | 53 | 0 | 全 53 件で `$PgPort` 参照を確認 |
| `extensions/*/tests/*.ps1`（クリーン通過 / 検出） | 53 件 | 50 | **3 件** | **局所 fallback 検出 3 件**: `pg_qualstats`（L37/L39）、`pg_store_plans`（L68/L70）、`pg_variables`（L18）。exact `55432` ガード検出: **0 件**（公開 `main` 範囲）。ハードコード動的ポート: **0 件** |
| `scripts/*.ps1`（PGPORT / TestPort 関連） | 4 件 | 2 | **2 件** | **入口ガード欠落 2 件**: `scripts/install-postgresql-component-only.ps1`（L6/L65/L69）、`scripts/install-postgresql.ps1`（L13/L164/L168）。呼出側 2 件（`invoke-central-build.ps1` L170、`invoke-windows-package.ps1` L46）はアンカー確認済み |
| **リポジトリ全体の本番ガード適用状態** | — | — | **HOLD** | 未適用項目が残存（本 PR では実コード変更を行わない） |

## 4. 未確認・不足入力（推測・捏造なし）

1. **`WINDOWS_HOST_DYNAMIC_AND_EXCLUDED_PORT_RANGE_UNOBSERVED`**: 実 Windows ホストでの `netsh interface ipv4 show dynamicport tcp` / `excludedportrange` および実使用中ローカルポートの観測が未実施（`15432` の静的通過は実ホストでの空き・未予約を証明しない）。
2. **`METADATA_TESTPORT_PRODUCTION_UPDATE_PENDING`**: `metadata/postgresql.json` の PG15–19 `testPort: 55432 → 15432` 実反映は未実施（公開後フェーズ順序に従い保留）。
3. **`INSTALL_SCRIPT_DYNAMIC_RANGE_GUARD_PENDING`**: `scripts/install-postgresql-component-only.ps1`・`scripts/install-postgresql.ps1` への `49152–65535` 拒否ガード実挿入は未実施。
4. **`SMOKE_LOCAL_FALLBACK_REMOVAL_PENDING`**: `pg_qualstats` / `pg_store_plans` / `pg_variables` の 3 ファイルにおける局所 fallback 廃止は未実施。
5. **`PRIVATE_CANDIDATE_ONLY_SMOKE_FILES_UNOBSERVED_IN_PUBLIC_STAGING`**: `#609` で参照された private 候補 64 ファイルのうち、公開 staging `main`（53 ファイル）に未配置の 11 ファイル（exact `55432` ガード報告対象の `ip4r` / `pguint` / `q3c` を含む）は公開 `main` からは未観測のため推測・捏造せず未確認として記録。private 候補ツリー供給時に本バリデータを直接再実行して検証可能。

## 5. 添付成果物

- `scripts/validate-pgport-smoke-guard.py`: PGPORT 動的除外範囲ガード スモークバリデータ本体
- `docs/pgport-smoke-guard-validator-v1/README.md`: 本ドキュメント
- `docs/pgport-smoke-guard-validator-v1/summary.json`: 実測集計・検出一覧・不足入力サマリ（JSON）
- `docs/pgport-smoke-guard-validator-v1/scan-results.json`: 全 65 ファイルの個別スキャン明細（JSON）
