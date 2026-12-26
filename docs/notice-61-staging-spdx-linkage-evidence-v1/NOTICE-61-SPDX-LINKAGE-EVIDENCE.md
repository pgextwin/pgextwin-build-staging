# NOTICE残り61枠 SPDX linkage 証跡・直接適用入力パック（0/61 → 61/61）

- **作成時刻**: `2026-12-26 10:02:07 JST`
- **ステータス**: Draft evidence only / **NO DISPATCH** / **HOLD**（正式 NOTICE 閉包 **0/83**・正式結合 **0/296** 維持）
- **到達分子**:
  - 本パック（残り61枠 SPDX linkage 直接入力）: **0/61 → 61/61（+61枠）**
  - PR `#822`（診断22枠）との合算: **22/83 → 83/83（全83枠の SPDX linkage 直接入力が完結）**
  - 未改変 PR `#664` `verify_checksum_and_spdx` 実物検証（staging 実 ZIP + producer SPDX）: **61/61 PASS**
  - private `BUILD_COMPARE` `readback.json`（`readbackSha256`）: **0/61（`null`・staging 由来のため未取得）**

## 重複確認
- PR `#810`・`#815`・`#817`・`#819`・`#820`・`#821`・`#822` および既存ブランチを確認し、61枠分の SPDX linkage 直接入力パック（`package` / `upstream` 標準 object・SPDX root linkage 契約・未改変 `#664` 検証の直接入力 JSON）の重複はありません。
- PR `#815`（`6d60d56d`）は staging 61枠の delta メンバー一致と sidecar 結果概要を記録しており、本パックは各実 ZIP 内 `PACKAGE-INFO.json`・producer `.spdx.json` を直接照合して PR `#822` と同一構造の直接適用入力を 61/61 確定する補完成果物です。

## 検証サマリ（実物61枠）
- 61/61 枠すべての GitHub Actions artifact（`fleet-rehearsal.yml`・`STAGING_PACKAGE_ONLY`）を取得し、`artifactSha256`・`packageSha256`・`packageBytes`・`spdxSha256`・`producerSha256SumsHash`・`zipSha256FileHash` が PR `#815` `staging-61.json` と **61/61 バイト完全一致**することを確認。
- 61/61 枠すべての実 ZIP 内 `PACKAGE-INFO.json`（`schemaVersion: 1`, `buildMode: "normal"`）から、標準 `package`（`name`, `platform: "windows"`, `architecture: "x64"`）・`upstream`（`repository`, `ref`, `version`, `commit`）・`postgresql.major` を捏造なしで確定。
- 61/61 枠すべての producer `.spdx.json`（`SPDX-2.3` / `CC0-1.0` / `Tool: syft-1.54.1` / `supplier: "Organization: pgextwin"`）の `DESCRIBES` root package SHA-256 が同一 `packageSha256` に一意結合していることを確認。
- 未改変 PR `#664` `scripts/verify-notice-final-closure.py`（commit `78309f856ce370e66b0a1954cd7e22b887f13122`）の `verify_checksum_and_spdx` を実 ZIP・実 producer SPDX に対してオフライン実行し、**61/61 PASS**（`sha256SidecarOk: true`, `sbomSidecarLinked: true`）。

## 拡張別内訳（13拡張・61枠）

| Extension | PG Majors | Slots | Upstream Version | Upstream Commit (short) | Unmodified `#664` | `readbackSha256` |
|---|---|---:|---|---|---|---|
| `h3` | 15–19 | 5 | `4.2.3` | `04227cb6` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `hypopg` | 15–19 | 5 | `1.4.6` | `32e0f751` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `odbc_fdw` | 15–19 | 5 | `0.5.2.3` | `dfb157db` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `orafce` | 15–19 | 5 | `4.17.3` | `c03eefe5` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pg_cron` | 19 | 1 | `1.6.8` | `5cedfa47` | PASS (1/1) | `null` (STAGING_PACKAGE_ONLY) |
| `pg_show_plans` | 15–19 | 5 | `2.1.8` | `92ecb21f` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pg_squeeze` | 15–19 | 5 | `1.9.6` | `778d1707` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pg_stat_monitor` | 15–19 | 5 | `2.4.1` | `33eeadf2` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pglogical` | 15–19 | 5 | `2.4.8` | `9a0e1827` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pgmq` | 15–19 | 5 | `1.13.2` | `51468f6b` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pgq` | 15–19 | 5 | `3.5.3` | `77055f82` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `pldebugger` | 15–19 | 5 | `1.11` | `03e01d79` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |
| `set_user` | 15–19 | 5 | `4.3.0` | `45fc481d` | PASS (5/5) | `null` (STAGING_PACKAGE_ONLY) |

## 残不足入力（private BUILD_COMPARE pair / 正式 NOTICE 閉包向け）
1. **`SUP-SPDX61-1`（dot 担当 / `HOLD-IMPL-03`・Muse 単独供給不可）**: `pgextwin/private-prep` での ordinary 61枠配線（`#817` 参照）。現時点では61枠すべて `STAGING_PACKAGE_ONLY` のため `readbackSha256` は `null`。
2. **`SUP-SPDX61-2`（Muse 供給可能・`SUP-SPDX61-1` 適用＋オーナー承認後）**: 61枠の private `BUILD_COMPARE` pair（`unsigned-inner.zip` + 同一 Run `readback.json`）および最終 producer ZIP + `.zip.sha256` + `.spdx.json` の回収。

## 収録ファイル
- `notice-61-spdx-linkage-inputs.json`: 全61枠の検証済み標準 `package`/`upstream` object・同一 ZIP SHA-256・SPDX root 結合情報・未改変 `#664` 実行結果
- `notice-61-spdx-linkage-remaining-inputs.json`: private pair / 正式閉包に向けた残不足入力（`SUP-SPDX61-1`, `SUP-SPDX61-2`）と61枠別状態
