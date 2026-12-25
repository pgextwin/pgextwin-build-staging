<!-- v2 live-HEAD refresh superseding Draft PR #726 (prior candidate HEAD: ddd12e633a0e1d19a044a8fa193f823a13da3688) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#726` (`rehearsal/http-alternative-witness-4-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `ddd12e633a0e1d19a044a8fa193f823a13da3688`) and refreshes all 4 `http` alternative-witness slots (`http|15, 17, 18, 19`, `seq 30–33`) to live `candidate/final-296-v1` HEAD `f84d8728a100ebd0836a56b957f2184d2e438bc6` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `45/65` success). `single-slot-final.py` now enables `BUILD_COMPARE` (`fixed_same_run=True`), while `invoke-final-private-diagnostic.ps1:32` still enforces `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` for `BOUNDED_RUNTIME_WITNESS` (`ready 0/4`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45` or Draft PR `#800`.

# Step 3 HTTP Alternative Witness — 4 Versions Direct Dispatch Inputs Pack (HOLD)

第3手「HTTP alternative witness 4版（PG 15, 17, 18, 19；PR `#592` 優先順 `seq 30–33`、履歴原本 API 404 対象；PG 16 `seq 29` は対象外）」について、次の手動 `workflow_dispatch`（`pgextwin/private-prep` `.github/workflows/single-slot-final.yml`, `mode=runtime_witness`, internal `BOUNDED_RUNTIME_WITNESS`）でそのまま使える直接入力を live 実測データのみで整理したパックです。未確定値はすべて `null` のまま保持し、推測・捏造は一切行っていません。

## 前提の live 実測再確認
- **live `pgextwin/private-prep` `candidate/final-296-v1` HEAD**: **`f84d8728a100ebd0836a56b957f2184d2e438bc6`**（PR `#722` 反映、`2026-12-25T17:44:23Z`；全296枠 `effective_recipe_sha256` 再計算済み）
- **live Actions 実測（進捗前進を確認）**:
  - `single-slot-final.yml` の `completed/success` Run は **計7件（優先アクション実判定 `7/45`）** に前進：Run 12–16（`51821159116`, `51821829707`, `51822115375`, `51822554584`, `51822819668`）に加え、`f84d8728` 上で Run 17（`51824406802`, `2026-12-25T17:48:31Z`）と Run 18（`51824663732`, `2026-12-25T17:50:39Z`）も `completed/success` を実測確認。
  - 診断済み `296/296` 枠・失敗修正待ち `0` 枠・正式結合 `0/296` 枠・HTTP alternative witness `0/4` 枠。
- **対象4版の特定根拠（一次資料完全一致）**:
  - PR `#589` `docs/final-witness-recovery-v1/http-original-and-replacement-lock.json` `historicalReceipts`（exact 4 slots: `http|15` [PR `#41`, art `17735064388`], `http|17` [PR `#40`, art `17735951275`], `http|18` [PR `#39`, art `17734113157`], `http|19` [PR `#42`, art `17737465801`] — すべて API 404）。
  - `slot-plan.json` `actions` の `seq 30–33`（`runtime_policy: IF_OLD_ORIGINAL_NOT_RECOVERED_NEW_FINAL_LOCAL_WITNESS`；`seq 29` `http|16` は `IF_MATERIAL_DIFFERENCE_OR_PRIOR_PROOF_NOT_BOUND` のため対象外）。
- **live workflow / driver 実測結果**:
  - `slot`（`http|15, 17, 18, 19`）および `mode=runtime_witness`（internal `BOUNDED_RUNTIME_WITNESS`）は live `single-slot-final.yml` & `single-slot-final.py:310-323` で **受理確認済み**。
  - 一方、live `build/scripts/invoke-final-private-diagnostic.ps1:32` は `BOUNDED_RUNTIME_WITNESS` を `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` で fail-closed 拒否し、`single-slot-final.py:92-94,324-337` の `same_run` も `fixed_ten`＋`q3c` `BUILD_COMPARE` 限定です。
- **総合判定**: **`NO-GO / HOLD` (`ready: 0/4`)**
- **Workflow Dispatch 入力（6項目/枠 × 4枠 = 24項目）**:
  - **Fixed (`3/6` × 4 = `12`)**: `expected_commit` (`f84d8728a100ebd0836a56b957f2184d2e438bc6`), `slot` (`http|15, 17, 18, 19`), `mode` (`runtime_witness`)
  - **`null` (`3/6` × 4 = `12`, 未捏造)**: `allow_pinned_get` (`Muse`), `sdk_preflight` (`Muse`), `private_input_envelope` (`Muse` / `dot`)
- **動的 receipt / 代替 witness `null` 項目**: 合計 **`43`** 項目（全4枠共通 `10`項目 × 4 = `40` ＋ 条件付き `http|15,17,18` 履歴 approval rehash/喪失確定 `3`項目；`http|19` は `historical-Muse-rehash-confirmed` 済み）
- **非重複確認**: 既存 PR `#589`, `#672`, `#586`, `#594`, `#721`（先行 `build_compare` レーン）, `#707`, `#709`, `#718`, `#720`, `#723`, `#725` および全ブランチを確認し、重複なし（0件）。dot 担当の NOTICE/bridge 領域（`#714`/`#718`/`#720`/`#724`）および `extensions/`, `.github/workflows/`, `scripts/` には一切触れていません。

## 1. Ready判定（`ready: 0/4`）と判定基準

次の5条件をすべて満たした枠のみ `ready = true` と判定します。

1. `single-slot-final.yml` の全6入力（`expected_commit`, `slot`, `mode=runtime_witness`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）が非 `null` かつ live workflow / `single-slot-final.py` で受理されること。
2. dot が `invoke-final-private-diagnostic.ps1:32` の `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` を解消して `http` local API＋loaded `http.dll` 証跡ドライバを配線し、`single-slot-final.py` の `runtime_witness` same-run 経路を追加したうえで `expected_commit` を新 HEAD へ再ピン留め済みであること。
3. Muse が PR `#589`/`#672` locator で private vault を確認し（PG 15/17/18 の履歴 approval rehash または恒久喪失判断を確定）、先行 `mode=build_compare`（PR `#721` `seq 30–33`）から `single-slot-final.py:152-156` の `actual_final_package` 5項目を確定済みであること。
4. LocalService 非昇格 worker 上の 127.0.0.1 loopback で 11 public API checks + 9 ordered requests（`GET /status/202`, `GET /headers`, `GET /echo`, `POST /echo`, `PUT /echo`, `PATCH /echo`, `DELETE /echo`, `HEAD /headers`, `GET /echo`）＋実ロード `http.dll` 証跡＋前後 full install roster＋正常 cleanup が完了していること（TLS/外部URL/上流 full suite は `false` のまま維持）。
5. 当該枠に未解消のブロッカーが残っていないこと。

現時点では全4枠で driver 未実装・same-run 未配線・3入力 `null`・前提 `build_compare` 未完了のため **`ready: 0/4`（`NO_GO_HOLD`）** です。

## 2. HTTP alternative witness 4版 — 直接dispatch入力一覧（PR `#592` 順）

| # | seq | slot | PG | target runtime scope | 履歴 API 404 art (PR) | 履歴 approval 状態 | live `effective_recipe_sha256` (`f84d8728`) | WF Fixed/null | 動的null | Ready |
| :-: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: | :-: | :-: |
| 1 | 30 | `http|15` | PG 15.20 | `witness-final-http-pg15-20-bounded-v1` | `17735064388` (`#41`) | `pointer-only` (rehash待ち) | `4b810db7f54ad834…07974ed14` | `3/6` / `3/6` | `11` | **NO** |
| 2 | 31 | `http|17` | PG 17.12 | `witness-final-http-pg17-12-bounded-v1` | `17735951275` (`#40`) | `pointer-only` (rehash待ち) | `615afc8c4a7c7b65…df1b41ca` | `3/6` / `3/6` | `11` | **NO** |
| 3 | 32 | `http|18` | PG 18.7 | `witness-final-http-pg18-7-bounded-v1` | `17734113157` (`#39`) | `pointer-only` (rehash待ち) | `9c6e13fed1f900a3…fa73f6b2` | `3/6` / `3/6` | `11` | **NO** |
| 4 | 33 | `http|19` | PG 19.0 | `witness-final-http-pg19-0-bounded-v1` | `17737465801` (`#42`) | `Muse rehash 確認済` | `9fb23c491c8407d7…1d400ec0` | `3/6` / `3/6` | `10` | **NO** |

## 3. 入力ファイル・前提条件・実行順序（追加調査なしで使える手順）

### 参照入力ファイル（一次資料）
- **本パック Manifest (JSON)**: `docs/http-alternative-witness-4-dispatch-inputs-v2/http-alternative-witness-4-dispatch-inputs.json`
- **本パック ブロッカー一覧 (JSON)**: `docs/http-alternative-witness-4-dispatch-inputs-v2/http-alternative-witness-4-blockers-and-owners.json`
- **live HEAD レシピ束縛**: `private-prep/metadata/final-private-prep/effective-recipes.json`（HEAD `f84d8728a100ebd0836a56b957f2184d2e438bc6`）
- **HTTP4 回収・代替 witness ロック**: PR `#589` `docs/final-witness-recovery-v1/http-original-and-replacement-lock.json`（SHA-256 `96e88204c5a27de56d40fa240b393829677738e22da489cc5493e5656bbbcc57`）および PR `#672` `scripts/recover-http-private-originals.py`
- **先行 `build_compare` 入力パック**: PR `#721`（`seq 30–33`）および PR `#707`（`seq 30`）・PR `#709`（`seq 31–33`）

### 実行順序（1枠ずつ・no matrix）
1. **事前ゲート（dot）**: `DOT-RUNTIME-WITNESS-DRIVER-HTTP-LOCAL-API` と `DOT-RUNTIME-WITNESS-SAME-RUN-INTAKE-HTTP`（および先行 `build_compare` 側の PR `#721` `DOT-HTTP-CURL-LOCAL-INTAKE-WIRING` / `DOT-SAME-RUN-INTAKE-SEQ6-TO-SEQ37`）を解消し、新 `candidate/final-296-v1` HEAD を確定。
2. **private vault 回収確認・先行 `build_compare`（Muse）**: PR `#589`/`#672` locator で原本確認（および PG 15/17/18 の approval rehash または恒久喪失確定）を行い、先行 `mode=build_compare`（`seq 30–33`）で `actual_final_package` 5項目を確定。
3. **代替 witness 手動 dispatch（Muse・PR `#592` 順）**: `seq 30` (`http|15`) → `seq 31` (`http|17`) → `seq 32` (`http|18`) → `seq 33` (`http|19`) の順で 1枠ずつ `mode=runtime_witness` を手動 dispatch し、11 API + 9 loopback requests + loaded `http.dll` + 前後 full install roster + 正常 cleanup を記録（旧原本ハッシュの置換・上書きは禁止）。
4. **最終収録承認（Owner）**: 4枠完了後に `OWNER-FINAL-ADMISSION-SIGNOFF-HTTP-4` を判断（TLS/外部URL/上流 full suite は HOLD 維持）。

### 手動 dispatch テンプレート（`null` 項目は Muse 確定後に置換）
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 \
  -f expected_commit=f84d8728a100ebd0836a56b957f2184d2e438bc6 \
  -f slot='<http|15|17|18|19>' \
  -f mode=runtime_witness \
  -f allow_pinned_get=<MUSE_CONFIRMED_BOOLEAN> \
  -f sdk_preflight='v1:<PLANNED_RUNTIME_SCOPE>:<ACTUAL_HEAD>:<MUSE_EPOCH>:<MUSE_RAW_APPROVAL_SHA256>:<SDK_SHA256>' \
  -f private_input_envelope='<MUSE_ASSEMBLED_BOUNDED_ENVELOPE_JSON_WITH_ACTUAL_FINAL_PACKAGE>'
```

## 4. ブロッカー担当別一覧（引き継ぎ入力のみ・他担当作業未実施）

| 担当 | Blocker ID | 内容 | 対象枠 | 状態 |
| :--- | :--- | :--- | :--- | :--- |
| Claude/Gemini側で解消可能 | — | 該当なし（0件） | — | `NONE` |
| dot担当 | `DOT-RUNTIME-WITNESS-DRIVER-HTTP-LOCAL-API` | `invoke-final-private-diagnostic.ps1:32` の `HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE` 解消と `http` local API＋loaded `http.dll` 証跡ドライバ配線 | 全4枠 | `BLOCKED` |
| dot担当 | `DOT-RUNTIME-WITNESS-SAME-RUN-INTAKE-HTTP` | `single-slot-final.py:92-94,324-337` への `http` `runtime_witness` same-run 経路配線（`actual_final_package` 束縛含む）と新 HEAD 確定 | 全4枠 | `BLOCKED` |
| agy担当 | — | 該当なし（0件） | — | `NONE` |
| 手動dispatch担当 (Muse) | `MUSE-1-ALLOW-PINNED-GET` | per-Run `allow_pinned_get` 明示承認 | 全4枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-2-SDK-PREFLIGHT` | 15分窓内 fresh `sdk_preflight` カプセル発行（`witness-final-http-pg*-bounded-v1`） | 全4枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-3-PRIVATE-INPUT-ENVELOPE` | per-Run bounded `private_input_envelope`（`actual_final_package` 5項目含む）生成・投入 | 全4枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-4-PRIVATE-VAULT-RECOVERY-OR-PERMANENT-LOSS-DECISION` | private vault 原本確認（PR `#589`/`#672`）および PG 15/17/18 の履歴 approval rehash 確認または恒久喪失判断 | 全4枠 (rehash: 3枠) | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-5-PREREQUISITE-BUILD-COMPARE-HTTP-4-SLOTS` | 先行 `mode=build_compare`（PR `#721` `seq 30–33`）実行による `actual_final_package` 5項目確定 | 全4枠 | `PENDING_MUSE_PREREQ_BUILD_COMPARE` |
| 手動dispatch担当 (Muse) | `MUSE-6-EXECUTE-HTTP-ALT-WITNESS-4-SLOTS` | `seq 30–33` の 1枠ずつ `mode=runtime_witness` 手動 dispatch 実行と代替 witness 記録 | 全4枠 | `PENDING_MUSE_ALT_WITNESS_DISPATCH` |
| オーナー担当 | `OWNER-FINAL-ADMISSION-SIGNOFF-HTTP-4` | 4枠の代替 witness・通常検証完了後の最終収録・公開承認（TLS/外部/full suite は HOLD） | 全4枠 | `HOLD_PENDING_OWNER` |
| 上流・外部要因 | `UPSTREAM-EXTERNAL-PINNED-GET-AVAILABILITY` | `pramsey/pgsql-http` `v1.7.2` (`ee52345b…`) および EDB PG 15/17/18/19 SDK の pinned GET 可用性・SHA 不変性 | 全4枠 | `EXTERNAL_DEPENDENCY` |

## 5. Fixed / `null` 内訳サマリー
- **Workflow Dispatch 入力（6項目 × 4枠 = 24項目）**:
  - **Fixed (`12`項目 = `3/6`/枠)**: `expected_commit` (`f84d8728a100ebd0836a56b957f2184d2e438bc6`, 4枠), `slot` (`http|15, 17, 18, 19`, 4枠), `mode` (`runtime_witness`, 4枠)
  - **`null` (`12`項目 = `3/6`/枠)**: `allow_pinned_get` (4枠, Muse), `sdk_preflight` (4枠, Muse), `private_input_envelope` (4枠, Muse/dot)
- **動的 receipt / 代替 witness `null` 項目（合計 `43`項目）**:
  - 全4枠共通 (`10`/枠 × 4 = `40`項目):
    - 前提 `actual_final_package` 束縛 (`4`/枠 × 4 = `16`): `actual_inner_sha256`, `actual_install_roster_sha256`, `actual_producer_readback_sha256`, `true_producer_approval_rehash`
    - 実行時 receipt (`3`/枠 × 4 = `12`): `actual_source_archive_or_checkout_receipt_sha256`, `actual_notice_input_roster_sha256`, `approved_isolation_preflight_sha256`
    - 代替 witness 実測結果 (`3`/枠 × 4 = `12`): `actual_loaded_http_dll_sha256`, `actual_final_install_roster_before_after_sha256`, `local_loopback_nine_requests_and_cleanup_verdict`
  - 条件付き (`3`項目 — `http|15, 17, 18` の3枠のみ): `historical_true_approval_rehash_or_loss_disposition`
