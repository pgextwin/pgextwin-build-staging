# NOTICE-83 Sidecar 直接入力パック (`0/83 → 15/83` READY)

`#837` で全 83/83 枠に到達したライブ `pgextwin/private-prep` artifact と `#829` sidecar pipeline（`scripts/notice-sidecar/notice_sidecar.py`）を突合し、全 83 枠のライブ `unsigned-inner.zip` 内 `PACKAGE-INFO.json` を `#829` 厳密契約で全件実測した上で、**Muse が追加調査なしに即適用できる sidecar 直接入力**を確定したパックです。

- **sidecar 直接入力 ready 分子**: **`0/83 → 15/83`（+15 件）**
  - **`READY_FOR_IMMEDIATE_SIDECAR_APPLY`**: **`15/83` 枠**（`orafce|15..19`、`pg_stat_monitor|15..19`、`h3|15..19` — いずれも `1c802371` でビルド済み・標準 `PACKAGE-INFO.json` 具備・対象 ZIP/SHA-256/bytes/`.zip.sha256` 期待本文・SHA-256・`.spdx.json` ルート SHA-256 契約が全項目確定）
  - **`NOT_READY_MISSING_STANDARD_PACKAGE_INFO`**: **`68/83` 枠**（`4dae85aa` 以前の 46 枠＋既存 22 枠。未確定の再実行後 ZIP/sidecar ハッシュは推測せず `null` とし分子計上外）
- **formal closure 実数**: **`0/83` 維持**（`formalBindingCount=0`, `sidecarActualClosure=0/83`, `workflowDispatched=false`, ドラフト PR のみ）
- **重複確認**: `#829`（`f103556e85`、4dae85aa 時点の配線＋オフライン証明であり `1c802371` ライブ 15 枠の Run/SHA 結合なし）・`#837`（実 ZIP delta 照合のみ）等と重複 **0 件**。

## 1. 即適用可能 15 枠（`READY_FOR_IMMEDIATE_SIDECAR_APPLY`）

| Slot | Live Run ID | Target ZIP | `targetZipSha256` | `.zip.sha256` | `.spdx.json` |
|---|---:|---|---|---|---|
| `h3|15` | `51881507963` | `h3-pg15.zip` | `107d1ddd876bf80f...` | `h3-pg15.zip.sha256` | `h3-pg15.spdx.json` |
| `h3|16` | `51881659664` | `h3-pg16.zip` | `2a7083064f11a389...` | `h3-pg16.zip.sha256` | `h3-pg16.spdx.json` |
| `h3|17` | `51881836791` | `h3-pg17.zip` | `c5fe0c84a41a4f60...` | `h3-pg17.zip.sha256` | `h3-pg17.spdx.json` |
| `h3|18` | `51881978469` | `h3-pg18.zip` | `9a8d3dfc6a67508a...` | `h3-pg18.zip.sha256` | `h3-pg18.spdx.json` |
| `h3|19` | `51882162485` | `h3-pg19.zip` | `a99d8b2524e4d715...` | `h3-pg19.zip.sha256` | `h3-pg19.spdx.json` |
| `orafce|15` | `51879952850` | `orafce-pg15.zip` | `21d638cd78267925...` | `orafce-pg15.zip.sha256` | `orafce-pg15.spdx.json` |
| `orafce|16` | `51880127296` | `orafce-pg16.zip` | `f1001fc810cc3bfc...` | `orafce-pg16.zip.sha256` | `orafce-pg16.spdx.json` |
| `orafce|17` | `51880294787` | `orafce-pg17.zip` | `e53d85dce9b838d6...` | `orafce-pg17.zip.sha256` | `orafce-pg17.spdx.json` |
| `orafce|18` | `51880436407` | `orafce-pg18.zip` | `833c50f44fc531d1...` | `orafce-pg18.zip.sha256` | `orafce-pg18.spdx.json` |
| `orafce|19` | `51880604631` | `orafce-pg19.zip` | `d0e0de7ea6e980e0...` | `orafce-pg19.zip.sha256` | `orafce-pg19.spdx.json` |
| `pg_stat_monitor|15` | `51880742589` | `pg_stat_monitor-pg15.zip` | `e57a17921158c5f9...` | `pg_stat_monitor-pg15.zip.sha256` | `pg_stat_monitor-pg15.spdx.json` |
| `pg_stat_monitor|16` | `51880877555` | `pg_stat_monitor-pg16.zip` | `5b5b1e2054fc0e56...` | `pg_stat_monitor-pg16.zip.sha256` | `pg_stat_monitor-pg16.spdx.json` |
| `pg_stat_monitor|17` | `51881046545` | `pg_stat_monitor-pg17.zip` | `3cb96bb68cb5f178...` | `pg_stat_monitor-pg17.zip.sha256` | `pg_stat_monitor-pg17.spdx.json` |
| `pg_stat_monitor|18` | `51881207557` | `pg_stat_monitor-pg18.zip` | `d32d01f81b720922...` | `pg_stat_monitor-pg18.zip.sha256` | `pg_stat_monitor-pg18.spdx.json` |
| `pg_stat_monitor|19` | `51881384740` | `pg_stat_monitor-pg19.zip` | `1bfc91016ba803ad...` | `pg_stat_monitor-pg19.zip.sha256` | `pg_stat_monitor-pg19.spdx.json` |

## 2. Muse 適用手順（実行順・確認方法）

### Phase 1: READY 15 枠の即時 sidecar 生成・検証（`orafce`, `pg_stat_monitor`, `h3`）
1. `notice-83-sidecar-direct-inputs.json` 記載の `liveArtifactId`（15 件）を `<downloaded-1c802371-artifacts>` へ配置する。
2. PR `#829` の `scripts/notice-sidecar/notice_sidecar.py` を拡張単位で実行する:
   ```bash
   for ext in orafce pg_stat_monitor h3; do
     python3 -B scripts/notice-sidecar/notice_sidecar.py generate \
       --extension "$ext" \
       --artifact-dir <downloaded-1c802371-artifacts> \
       --zip-dir <notice-83-work> \
       --syft <syft-1.54.1> \
       --workers 5
   done
   ```
3. 生成された各 `<notice-83-work>/<sha256SidecarName>` の SHA-256 が `expectedSha256SidecarSha256` と一致し、`<spdxSidecarName>` のルート SHA-256 が `spdxExpectedRootSha256`（＝`targetZipSha256`）と一致することを `notice_sidecar.py validate`（unchanged `validate-sbom.py` + unchanged `#664` `verify_checksum_and_spdx`）で確認する。

### Phase 2: 残り 68 枠（`NOT_READY_MISSING_STANDARD_PACKAGE_INFO`）の前提解消
- 以下 14 拡張（68 枠）を `pgextwin/private-prep` `candidate/final-296-v1`（`1c802371` 以上）で `batch-slot-final.yml`（`#824`）または `single-slot-final.yml` により再実行し、標準 `PACKAGE-INFO.json` を含む未改変 `unsigned-inner.zip` を取得後、Phase 1 と同様に `notice_sidecar.py generate` + `validate` を実行する。

| Extension | 残枠数 | 現行 `PACKAGE-INFO` 標準具備 | 不足入力 |
|---|---:|---|---|
| `http` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `hypopg` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `odbc_fdw` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pg_cron` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pg_hint_plan` | 3 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pg_show_plans` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pg_squeeze` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pg_tle` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pglogical` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pgmq` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pgq` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `pldebugger` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `roaringbitmap` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
| `set_user` | 5 | `false`（`1c802371` 以前の Run のため標準 `package`/`upstream` 欠落） | `1c802371` 以上で `BUILD_COMPARE` 再実行 |
