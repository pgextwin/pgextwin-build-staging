# pgsodium v3.1.11 正式収録判断材料（PG15–19 全5枠集約）

- **位置づけ**: 候補・判断材料のみ（`candidateOnly=true` / `formalInclusionAuthorized=false` / 署名・公開・正式収録・上流送信なし）
- **新規ゲート・分母・未完了項目の追加**: なし
- **実測確認時刻 (UTC)**: `2027-01-01T00:45:35Z`
- **実測確定状況**: **5/5 枠確定（PG15・PG16・PG17・PG18・PG19 すべて `completed` / `success`、receipt artifact 取得・検証済み、未確定枠 0 件）**

## 1. 各枠の Windows 鍵管理・TCE 実測結果集約表

| 枠 | 候補PR / HEAD | Run ID | 状態 | Receipt Artifact ID | EDB SDK | 鍵管理 / TCE / RootKeyログ / no-OpenSSL | 構成数 (install / zip / K4) | Candidate ZIP SHA256 (先頭16桁) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PG15 | `#2129` / `1bf26ed6` | `53063663006` | `success`（確定） | `18370787036` | `15.20-1` | 全て `true` | 28 / 31 / K4=2 | `61ca5568b286befd` |
| PG16 | `#2129` / `1bf26ed6` | `53064042763` | `success`（確定） | `18371505119` | `16.16-1` | 全て `true` | 28 / 31 / K4=2 | `147049690c1c579a` |
| PG17 | `#2113` / `f197fffa` | `53051477163` | `success`（確定） | `18365890560` | `17.12-4` | 全て `true` | 28 / 31 / K4=2 | `dadb27493b651003` |
| PG18 | `#2129` / `1bf26ed6` | `53064055061` | `success`（確定） | `18370960875` | `18.7-4` | 全て `true` | 28 / 31 / K4=2 | `a92f19a94619e1e7` |
| PG19 | `#2129` / `1bf26ed6` | `53064067564` | `success`（確定） | `18370447345` | `19.0-1` | 全て `true` | 28 / 31 / K4=2 | `8e6618f712a9b6d3` |

全5枠共通で以下を実測確認済み（各 receipt JSON の実測値）：
- `centralAdapterBoundary=true`、`centralSmokeBoundary=true`、`centralResolverUsed=true`、`existingK4=true`
- `shared_preload_libraries='pgsodium'` + Windows no-OpenSSL `pgsodium_getkey.cmd` によるサーバー起動時の `pgsodium primary server secret key loaded` ログ観測（`serverRootKeyLoadedLogObserved=true`、`getkeyScriptNoOpenssl=true`）
- サーバー鍵管理（`pgsodium.create_key`、`get_key_by_name`、UUID鍵による `crypto_aead_det_encrypt` / `decrypt` 往復、`keyManagementTested=true`）
- TCE（`SECURITY LABEL FOR pgsodium ON COLUMN` による復号ビュー自動生成、`INSERT` / `UPDATE` 暗号化・復号往復、`tceTested=true`）
- `candidateOnly=true`、`formalRedistribution=false`、`originalUpload=false`

## 2. ライセンス同梱確認（K4検証済み）

全5枠で `Invoke-PackageLicenseVerification`（既存 K4 検証）を通過し、ZIP 内に2件のライセンス全文が同梱されます。

| 対象 | SPDX | ZIP内パス | サイズ | SHA256 | Git Blob |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `pgsodium` (`michelp/pgsodium` `v3.1.11` / `a8b8a273`) | `PostgreSQL` | `licenses/pgsodium-LICENSE` | 3,504 B | `52accd0d33754ea0f2091ca0e195895f41bd6bd3df39d4bec3685acff6387a17` | `9194033f9614bfc0ed35bf1798c87268398caca8` |
| `libsodium` (`jedisct1/libsodium` `1.0.23-RELEASE` / `b31e1600`, 静的リンク) | `ISC` | `licenses/libsodium-LICENSE` | 823 B | `508a76d186356c0dd807a670ef510964f8724557024796a2c426c6c0e19ab683` | `95c22fbadfa457cd7898ebe96aaa05147589b655` |

- `dumpbin /DEPENDENTS` により `pgsodium.dll` が外部 `libsodium.dll` へ動的依存しないことを各枠ビルド時に確認済み。
- パッケージ構成: `install` 28件（`lib/pgsodium.dll` 1 + `.control` 1 + `.sql` 26）、`zip` 31件（上記28 + ライセンス2 + `PACKAGE-INFO.txt` 1）。

## 3. 既存 pgsodium 収録可否の判断材料

1. **既存 catalog 記録（`pgextwin/catalog` `ea8a8715` `site/data/not-included.json`）**:
   - 現在 `category: "in-progress"`（非収録23件中の対応中2件の1つ、最終確認 `2026-12-21`）。
   - 従来の未収録理由: 「v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。」
   - 技術的未確認部分（標準Windowsモジュール・静的libsodium ABI・鍵管理・TCE）は、今回 PG15–19 全5枠の実測 `success` により解消済み。
2. **既存のオーナー判断論点（`#2117` `handoff.json` 記録済み項目のみ、新規追加なし）**:
   - **依存ライブラリ正式版承認**: `libsodium` 候補 `1.0.23-RELEASE`（`b31e1600`、静的リンク）の正式採用可否（`dependencyApprovedFormalVersion: null`）。
   - **本番運用時の鍵供給ガイド**: 実測は runner scratch の no-OpenSSL `pgsodium_getkey.cmd` を使用（`formalOperatorKeyProvisioning: null`）。本番ユーザー向け運用案内の方針確認。
   - **上流位置づけ（Supabase 非推奨化案内）**: 上記背景を踏まえたうえで Windows PG15–19 向けに `v3.1.11` を収録するかのオーナー判断。
   - **既存直列適用案（`#2117` / `#2124`）との整合**: `#2117` は PG17 単枠（1枠）前提で記述されているため、PG15–19 全5枠収録を採択する場合は正式適用時の対象枠を PG15–19 へ反映して進める（正式ビルド・署名・catalog 反映はオーナー判断後）。
## 4. 判断後に即適用できる直列適用入力（`serial-apply-input/`）

オーナーの正式収録判断（`pgsodium` PG15–19 採用・`libsodium` `1.0.23-RELEASE` 承認）が確定した時点で、`#2117` / `#2124` の既存直列適用順序へそのまま接続できる適用入力一式を同梱しています（いずれも `candidateOnly=true` / `formalInclusion=false` / `authorization.pgsodium=null` の fail-closed 状態）。

- `serial-apply-input/build-overlay/extensions/pgsodium/`（11ファイル）:
  - `#2117` の本番 `pgextwin/build` 形式オーバーレイをベースに、`extension.json`（`postgresql.majors: [15, 16, 17, 18, 19]`）、`adapter.ps1`、`tests/smoke-test.ps1`、`tests/smoke-client.ps1` を PG15–19 全5枠へ拡張。
  - `scripts/validate-test-contract.py` v2 検証通過済み。
- `serial-apply-input/catalog-input.pending.json`:
  - `pgMajors: [15, 16, 17, 18, 19]`・5枠アセット（`pgsodium-v3.1.11-pg{15,16,17,18,19}-windows-x64.zip`）の catalog 入力。本番リリースアセット実測値が入るまで全アセット識別子・ハッシュは `null`、`approval.status: "pending"`、`authorization.pgsodium: null` で fail-closed。
- `serial-apply-input/prepare-catalog-input.py`:
  - `#2117` と同一の catalog 入力生成スクリプト（未承認状態では `No owner-authorized production input` で停止することをテスト済み）。
- `serial-apply-input/handoff.json`:
  - PG15–19 全5枠の staging receipt（`53063663006` / `53064042763` / `53051477163` / `53064055061` / `53064067564`）を固定参照し、オーナー判断後の `pgextwin/build`（`pg_majors: "15,16,17,18,19"`）→ 本番証跡確認 → `pgextwin/catalog` 反映 → 既存 `validate.yml` / grant+feed 再発行 / CLI E2E / Pages の直列手順を記録。
