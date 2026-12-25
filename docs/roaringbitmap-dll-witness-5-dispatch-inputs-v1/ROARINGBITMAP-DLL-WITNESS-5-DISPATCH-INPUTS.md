# Step 3 roaringbitmap Actual Loaded-DLL Witness — 5 Slots Direct Dispatch Inputs Pack (HOLD)

第3手「`roaringbitmap` 実DLL証跡5枠（PG 16, 15, 17, 18, 19；PR `#592` 優先順 `seq 24–28`）」について、次の手動 `workflow_dispatch`（`pgextwin/private-prep` `.github/workflows/single-slot-final.yml`, `mode=runtime_witness`, internal `BOUNDED_RUNTIME_WITNESS`）でそのまま使える直接入力を live 実測データのみで整理したパックです。未確定値はすべて `null` のまま保持し、推測・捏造は一切行っていません。

## 前提の live 実測再確認（HEAD 前進を実測値で更新済み）
- **live `candidate/final-296-v1` HEAD の前進（実測を正として更新）**:
  - PR `#723` 作成時 HEAD: `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`
  - **実測 live `pgextwin/private-prep` `candidate/final-296-v1` HEAD**: **`ddd12e633a0e1d19a044a8fa193f823a13da3688`**（PR `#722` `a0fbd12a0cc62cd0896dd806643a654869c935e2` 反映、`2026-12-25T17:44:23Z`；`seq6–10` same-Run 経路追加および全296枠 `effective_recipe_sha256` 再計算済み）
  - 本パックの `expected_commit` および全5枠の `effective_recipe_sha256` は最新 live HEAD `ddd12e633a0e1d19a044a8fa193f823a13da3688` の実測値を採用しています（dot による runtime witness driver / same-run 配線後は新 HEAD へ再ピン留め要）。
- **全体進捗（live 実測一致）**:
  - 診断済み: `296/296` 枠・失敗修正待ち: `0` 枠・正式結合: `0/296` 枠
  - 優先アクション実判定: **`5/45` 行**（`seq1 pg_tle|17` Run `51821159116`、`seq2 rum|16` Run `51821829707`、`seq3 pg_tle|19` Run `51822115375`、`seq4 rum|19` Run `51822554584`、`seq5 pg_tle|15` Run `51822819668`、全件 `completed/success`、Run 17 以降は未実行）
  - 直近同型パック: `plpgsql_check` 最終5枠 PR `#723`（HEAD `a43b9254a14d2b733b4056f7ac856ce2b81a4336`, `ready: 0/5`）
  - `roaringbitmap` 実DLL証跡: **`0/5` 枠**
- **live workflow / driver 実測結果**:
  - `slot`（`roaringbitmap|16,15,17,18,19`）は `slot-plan.json` `actions`（`seq 24–28`）に収録されており、live `single-slot-final.py:310-313` で **受理確認済み**。
  - `mode=runtime_witness` は live `single-slot-final.yml`（`options: [build_compare, runtime_witness]`）および `single-slot-final.py:319-323` で `BOUNDED_RUNTIME_WITNESS` として **受理確認済み**。
  - 一方、live `build/scripts/invoke-final-private-diagnostic.ps1:32` は `Need ($Mode -ceq 'BUILD_COMPARE') 'HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE'` で `BOUNDED_RUNTIME_WITNESS` を fail-closed 拒否し、live `single-slot-final.py:92-94,324-337` の `same_run` 経路も `fixed_ten`＋`q3c` の `BUILD_COMPARE` 限定です。
- **総合判定**: **`NO-GO / HOLD` (`ready: 0/5`)**
- **Workflow Dispatch 入力（6項目/枠 × 5枠 = 30項目）**:
  - **Fixed (`3/6` × 5 = `15`)**: `expected_commit` (`ddd12e633a0e1d19a044a8fa193f823a13da3688`), `slot` (`roaringbitmap|16,15,17,18,19`), `mode` (`runtime_witness`)
  - **`null` (`3/6` × 5 = `15`, 未捏造)**: `allow_pinned_get` (`Muse`), `sdk_preflight` (`Muse`), `private_input_envelope` (`Muse` / `dot`)
- **動的 receipt / 実DLL証跡 `null` 項目**: `10` 項目/枠 × 5枠 = **`50`** 項目
- **非重複確認**:
  - PR `#721`（生成差分29枠 `mode=build_compare`）は先行ビルド＋`#660` install 比較レーンであり、本パックはその後段である `mode=runtime_witness`（`BOUNDED_RUNTIME_WITNESS`、PR `#589`/`#668` 契約の実DLL証跡）のみを対象としています。
  - 既存 PR `#589`, `#668`, `#586`, `#721`, `#705`, `#707`, `#718`, `#720`, `#723`, `#530` および全ブランチを確認し、重複なし（0件）。dot 担当の NOTICE/bridge 領域および `extensions/`, `.github/workflows/`, `scripts/` には一切触れていません。

## 1. Ready判定（`ready: 0/5`）と判定基準

次の5条件をすべて満たした枠のみ `ready = true` と判定します。

1. `single-slot-final.yml` の全6入力（`expected_commit`, `slot`, `mode=runtime_witness`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）が非 `null` かつ live workflow / `single-slot-final.py` で受理されること。
2. dot が `build/scripts/invoke-final-private-diagnostic.ps1:32` の `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` を解消して PR `#589`/`#668` 契約の isolated `BOUNDED_RUNTIME_WITNESS` driver を実装し、`single-slot-final.py` へ `roaringbitmap` `runtime_witness` same-run 経路を配線したうえで `expected_commit` を新 HEAD へ再ピン留め済みであること。
3. 先行する `mode=build_compare`（PR `#721` `seq 24–28`）が完了し、`single-slot-final.py:152-156` の `actual_final_package` 5項目（`actual_inner_sha256`, `actual_install_roster_sha256`, `actual_producer_readback_sha256`, `true_producer_approval_rehash`, `privately_preserved=True`）および PR `#660` 比較判定（同一ペイロードなら targeted 32/64 probe、実質差分なら fixed 3/3 suite）が確定していること。
4. LocalService 非昇格 owned persistent backend 上で実ロードされた `roaringbitmap.dll` の SHA-256 / バイト数 / PID＋creation ticks が最終インストール DLL と一致し、正常停止・cleanup 完了（raw log・`regression.diffs` 非出力）が記録されていること。
5. 当該枠に未解消のブロッカーが残っていないこと。

現時点では全5枠で driver 未実装・same-run 未配線・3入力 `null`・前提 `build_compare` 未完了のため **`ready: 0/5`（`NO_GO_HOLD`）** です。

## 2. roaringbitmap 実DLL証跡 5枠 — 直接dispatch入力一覧（PR `#592` 順）

| # | seq | slot | PG | target runtime scope | live `effective_recipe_sha256` (`ddd12e63`) | SDK pin | WF Fixed/null | 動的null | Ready |
| :-: | :-: | :--- | :--- | :--- | :--- | :--- | :-: | :-: | :-: |
| 1 | 24 | `roaringbitmap|16` | PG 16.16 | `witness-final-roaringbitmap-pg16-16-bounded-v1` | `e7cee3cdc2553ea3…2713c43c` | `16.16-4` (`0e826c1a…`) | `3/6` / `3/6` | `10` | **NO** |
| 2 | 25 | `roaringbitmap|15` | PG 15.20 | `witness-final-roaringbitmap-pg15-20-bounded-v1` | `18a91a6b08ca4161…eb0155f6` | `15.20-4` (`7a46d344…`) | `3/6` / `3/6` | `10` | **NO** |
| 3 | 26 | `roaringbitmap|17` | PG 17.12 | `witness-final-roaringbitmap-pg17-12-bounded-v1` | `36ca50e19bafc805…d4d6e63e` | `17.12-4` (`a8cc32b7…`) | `3/6` / `3/6` | `10` | **NO** |
| 4 | 27 | `roaringbitmap|18` | PG 18.7 | `witness-final-roaringbitmap-pg18-7-bounded-v1` | `f8be1fe6c19ddde0…60f5b05b` | `18.7-4` (`c9bf7cec…`) | `3/6` / `3/6` | `10` | **NO** |
| 5 | 28 | `roaringbitmap|19` | PG 19.0 | `witness-final-roaringbitmap-pg19-0-bounded-v1` | `e070d0525adbf3fd…8cc50fdf` | `19.0-4` (`f46b3a4e…`) | `3/6` / `3/6` | `10` | **NO** |

## 3. 入力ファイル・前提条件・実行順序（追加調査なしで使える手順）

### 参照入力ファイル（一次資料）
- **本パック Manifest (JSON)**: `docs/roaringbitmap-dll-witness-5-dispatch-inputs-v1/roaringbitmap-dll-witness-5-dispatch-inputs.json`
- **本パック ブロッカー一覧 (JSON)**: `docs/roaringbitmap-dll-witness-5-dispatch-inputs-v1/roaringbitmap-dll-witness-5-blockers-and-owners.json`
- **live HEAD レシピ束縛**: `private-prep/metadata/final-private-prep/effective-recipes.json`（HEAD `ddd12e633a0e1d19a044a8fa193f823a13da3688`）
- **実DLL証跡ロック・テンプレート**: PR `#589` `docs/final-witness-recovery-v1/roaring-owned-module-witness-lock.json`（SHA-256 `03a4e9316eb84a04ad27f17eadc143a243d728617e1d9609a6a46218f44066b2`）＋ `templates/roaring-attest.ps1`
- **バイト同一性硬化フック**: PR `#668` `docs/final-witness-recovery-v1/templates/roaring-owned-module-witness.py`（HEAD `46fef5ec60c2abc793c8aaa1232b369d1e743022`）
- **先行 `build_compare` 入力パック**: PR `#721`（`seq 24–28`）および PR `#705`（`seq 24–25`）・PR `#707`（`seq 26–28`）

### 実行順序（1枠ずつ・no matrix）
1. **事前ゲート（dot）**: `DOT-RUNTIME-WITNESS-DRIVER-ROARINGBITMAP` と `DOT-RUNTIME-WITNESS-SAME-RUN-INTAKE-ROARINGBITMAP`（および先行 `build_compare` 用の PR `#721` `DOT-SAME-RUN-INTAKE-SEQ6-TO-SEQ37`）を解消し、新 `candidate/final-296-v1` HEAD を確定。
2. **先行 `build_compare` 完了（Muse・PR `#721`）**: `seq 24` (`roaringbitmap|16`) → `seq 25` (`15`) → `seq 26` (`17`) → `seq 27` (`18`) → `seq 28` (`19`) の順で `mode=build_compare` を実行し、`actual_final_package` 5項目と PR `#660` 比較判定（同一ペイロードなら targeted 32/64 probe、実質差分なら fixed 3/3 suite）を確定。
3. **実DLL証跡 手動 dispatch（Muse・PR `#592` 順）**: 同じ順序（`seq 24` → `25` → `26` → `27` → `28`）で `mode=runtime_witness` を 1枠ずつ手動 dispatch し、実ロード `roaringbitmap.dll` の SHA-256 / バイト数 / LocalService owned PID＋creation ticks / 正常停止・cleanup 証跡を記録。
4. **最終収録承認（Owner）**: 5枠完了後に `OWNER-FINAL-ADMISSION-SIGNOFF-ROARINGBITMAP` を判断。

### 手動 dispatch テンプレート（`null` 項目は Muse 確定後に置換）
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 \
  -f expected_commit=ddd12e633a0e1d19a044a8fa193f823a13da3688 \
  -f slot='<roaringbitmap|16|15|17|18|19>' \
  -f mode=runtime_witness \
  -f allow_pinned_get=<MUSE_CONFIRMED_BOOLEAN> \
  -f sdk_preflight='v1:<PLANNED_RUNTIME_SCOPE>:<ACTUAL_HEAD>:<MUSE_EPOCH>:<MUSE_RAW_APPROVAL_SHA256>:<SDK_SHA256>' \
  -f private_input_envelope='<MUSE_ASSEMBLED_BOUNDED_ENVELOPE_JSON_WITH_ACTUAL_FINAL_PACKAGE>'
```

## 4. ブロッカー担当別一覧（引き継ぎ入力のみ・他担当作業未実施）

| 担当 | Blocker ID | 内容 | 対象枠 | 状態 |
| :--- | :--- | :--- | :--- | :--- |
| Claude/Gemini側で解消可能 | — | 該当なし（0件） | — | `NONE` |
| dot担当 | `DOT-RUNTIME-WITNESS-DRIVER-ROARINGBITMAP` | `invoke-final-private-diagnostic.ps1:32` の `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` 解消と PR `#589`/`#668` owned LocalService 実DLL証跡ドライバ配線 | 全5枠 | `BLOCKED` |
| dot担当 | `DOT-RUNTIME-WITNESS-SAME-RUN-INTAKE-ROARINGBITMAP` | `single-slot-final.py:92-94,324-337` への `roaringbitmap` `runtime_witness` same-run 経路配線（`actual_final_package` 束縛含む）と新 HEAD 確定 | 全5枠 | `BLOCKED` |
| agy担当 | — | 該当なし（0件） | — | `NONE` |
| 手動dispatch担当 (Muse) | `MUSE-1-ALLOW-PINNED-GET` | per-Run `allow_pinned_get` 明示承認 | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-2-SDK-PREFLIGHT` | 15分窓内 fresh `sdk_preflight` カプセル発行（`witness-final-roaringbitmap-pg*-bounded-v1`） | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-3-PRIVATE-INPUT-ENVELOPE` | per-Run bounded `private_input_envelope`（`actual_final_package` 5項目含む）生成・投入 | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-4-PREREQUISITE-BUILD-COMPARE-AND-660-COMPARE` | 先行 `mode=build_compare`（PR `#721` `seq 24–28`）実行および PR `#660` 比較による witness スコープ確定 | 全5枠 | `PENDING_MUSE_PREREQ_BUILD_COMPARE` |
| 手動dispatch担当 (Muse) | `MUSE-5-EXECUTE-ROARING-DLL-WITNESS-5-SLOTS` | `seq 24–28` の 1枠ずつ `mode=runtime_witness` 手動 dispatch 実行と実DLL証跡・正常 cleanup 記録 | 全5枠 | `PENDING_MUSE_WITNESS_DISPATCH` |
| オーナー担当 | `OWNER-FINAL-ADMISSION-SIGNOFF-ROARINGBITMAP` | 5枠の実DLL証跡・通常検証完了後の最終収録・公開承認 | 全5枠 | `HOLD_PENDING_OWNER` |
| 上流・外部要因 | `UPSTREAM-EXTERNAL-PINNED-GET-AVAILABILITY` | `ChenHuajun/pg_roaringbitmap` `v1.3.0` (`9183dc7e…`) および EDB PG 15–19 SDK の pinned GET 可用性・SHA 不変性 | 全5枠 | `EXTERNAL_DEPENDENCY` |

## 5. Fixed / `null` 内訳サマリー
- **Workflow Dispatch 入力（6項目 × 5枠 = 30項目）**:
  - **Fixed (`15`項目 = `3/6`/枠)**: `expected_commit` (`ddd12e633a0e1d19a044a8fa193f823a13da3688`, 5枠), `slot` (`roaringbitmap|16,15,17,18,19`, 5枠), `mode` (`runtime_witness`, 5枠)
  - **`null` (`15`項目 = `3/6`/枠)**: `allow_pinned_get` (5枠, Muse), `sdk_preflight` (5枠, Muse), `private_input_envelope` (5枠, Muse/dot)
- **動的 receipt / 実DLL証跡 `null` 項目（10項目 × 5枠 = `50`項目）**:
  - 前提 `actual_final_package` 束縛 (`4`/枠 × 5 = `20`): `actual_inner_sha256`, `actual_install_roster_sha256`, `actual_producer_readback_sha256`, `true_producer_approval_rehash`
  - 実行時 receipt (`3`/枠 × 5 = `15`): `actual_source_archive_or_checkout_receipt_sha256`, `actual_notice_input_roster_sha256`, `approved_isolation_preflight_sha256`
  - 実DLL loaded-module 証跡 (`3`/枠 × 5 = `15`): `actual_loaded_dll_sha256`, `actual_loaded_dll_bytes`, `owned_backend_pid_creation_and_scope_verdict`
