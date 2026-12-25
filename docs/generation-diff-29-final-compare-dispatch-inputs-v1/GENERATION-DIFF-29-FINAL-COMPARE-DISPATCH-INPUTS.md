# Step 3 Generation-Difference Final Compare — 29 Slots Direct Dispatch Inputs Pack (HOLD)

第3手「生成差分最終比較29枠」について、次の手動 `workflow_dispatch`（`pgextwin/private-prep` `.github/workflows/single-slot-final.yml`, `mode=build_compare`）および実行後の `#660` オフライン比較（`scripts/compare-final-install-roster.py` vs `retained-install-lock.json`）でそのまま使える直接入力を実データのみで整理したパックです。未確定値はすべて `null` のまま保持し、推測・捏造は一切行っていません。

## 前提と live HEAD の区別（更新反映済み）
- **当初前提 HEAD**: `903325c333a273ed59e407c27d45efd23453bb31`（`seq1` `pg_tle|17` Run `51821159116` 成功、artifact `17862666783` [`90,028` bytes, 期限 `2026-12-28T17:22:53Z`]）
- **実測 live `candidate/final-296-v1` HEAD**: `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`（PR `#717` 反映により前進済み。`seq2` `rum|16` Run `51821829707` 成功、artifact `17862198292` [`99,495` bytes, 期限 `2026-12-28T17:28:10Z`]）
  - 古い HEAD（`903325c3`）を固定前提として断定せず、新規 dispatch の `expected_commit` 基準値には実測 live HEAD `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e` を記載し、dispatch 実行直前に最新 HEAD を再確認する運用とします。
- **全体進捗スナップショット**: 優先アクション実判定 `2/45` 行（`seq1 pg_tle|17`・`seq2 rum|16`）、診断済み `296/296` 枠、失敗修正待ち `0` 枠、正式結合 `0/296` 枠、生成差分最終比較 `0/29` 枠（オフライン比較未記録）
- **対象母集団**: `29` 枠（`pg_tle` 5 / `rum` 5 / `pg_partman` 5 / `roaringbitmap` 5 / `http` 5 / `pg_hint_plan` 3 / `pg_bigm` 1；ロック済み `851` install members / `1,050` inner members）
- **総合判定**: **`NO-GO / HOLD` (`ready: 0/29`)**
- **Workflow Dispatch 入力（6項目/枠）**:
  - **Fixed (`3/6` × 29 = `87`)**: `expected_commit` (`c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`), `slot` (29枠確定キー), `mode` (`build_compare` — live `single-slot-final.yml` & `single-slot-final.py:319-322` 受理確認済み)
  - **`null` (`3/6` × 29 = `87`)**: `allow_pinned_get` (Muse), `sdk_preflight` (Muse), `private_input_envelope` (Muse；`seq6–seq37` 24枠は dot の same-run 配線待ちも重複)
- **動的 receipt / 比較結果 `null` 項目**: 合計 **`195`** 項目（全29枠共通 6項目 × 29 = 174 ＋ `winflex` 8枠 × 1 ＋ `curl` 5枠 × 1 ＋ `http|15,17,18` 履歴再ハッシュ 3枠 × 1 ＋ `roaringbitmap` 5枠 × 1）
- **dot 担当領域との非重複**: `seq2–seq5`（`rum|16`, `pg_tle|19`, `rum|19`, `pg_tle|15`）および `#708`/`#717` 領域は本PRでは一切変更・重複作業せず、引き継ぎ境界として参照記録するに留めています。
- **重複確認**: 既存PR `#586`, `#648`, `#660`, `#686`, `#702`–`#710`, `#713`, `#714`, `#716`, `#717`, `#718`, `#720` を全件確認し、生成差分最終比較29枠の direct dispatch 入力パックと重複する成果物は **0件**（重複なし）。

---

## 1. Ready判定（`ready: 0/29`）と判定基準

次の5条件をすべて満たした枠のみ `ready = true` と判定します。

1. `single-slot-final.yml` の全6入力（`expected_commit`, `slot`, `mode=build_compare`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）が非 `null` かつ live workflow / `single-slot-final.py` で受理されること。
2. `expected_commit` が dispatch 時点の live `candidate/final-296-v1` HEAD と一致していること（`seq1` の旧HEAD `903325c3` 実績の受容または再実行判断が確定していること）。
3. `seq6–seq37`（24枠）について、dot が `single-slot-final.py` の same-run `private_input_envelope` 経路（`pg_hint_plan` の WinFlex 別経路・`http` の `curl-8.24.0.tar.gz` 経路を含む）を配線済みであること。
4. ビルド成果物 `unsigned-inner.zip` に対し、PR `#660` `scripts/compare-final-install-roster.py` とピン留め済み `retained-install-lock.json`（SHA-256 `a5ef5122bc7d4f71a1b2894a0b7ebb17c198b80f8a501821dc1229f893a846ab`）によるオフライン比較判定が記録されていること。
5. 当該枠に未解消のブロッカーが残っていないこと（`http|15,17,18` の履歴 approval rehash 確認、`roaringbitmap|15..19` の `samePackageBindingPending` 判定を含む）。

現時点では全29枠で `allow_pinned_get`, `sdk_preflight`, `private_input_envelope` およびオフライン比較結果が `null` のため **`ready: 0/29`（`NO_GO_HOLD`）** です。
なお、`seq1`（`pg_tle|17`）と `seq2`（`rum|16`）は `build_compare` Run 自体は成功済み（2/29）ですが、オフライン `#660` 比較判定が未記録かつ新規 dispatch 入力が `null` のため `ready=false` と区別して計上しています。

---

## 2. 生成差分最終比較 29枠 — 直接dispatch入力一覧

| # | seq | slot | PG | Lock (inst/inr) | 追加ツール | same-run状態 | 既存成功Run実績 | WF Fixed/null | 動的null | Ready |
| :-: | :-: | :--- | :--- | :-: | :--- | :--- | :--- | :-: | :-: | :-: |
| 1 | 1 | `pg_tle|17` | PG 17.12 | `17` / `27` | winflex | LIVE | Run `51821159116` (`903325c3` / art `17862666783`) | `3/6` / `3/6` | `7` | **NO** |
| 2 | 2 | `rum|16` | PG 16.16 | `6` / `11` | — | LIVE (dot領域) | Run `51821829707` (`c7d9c8d8` / art `17862198292`) | `3/6` / `3/6` | `6` | **NO** |
| 3 | 3 | `pg_tle|19` | PG 19.0 | `17` / `27` | winflex | LIVE (dot領域) | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 4 | 4 | `rum|19` | PG 19.0 | `6` / `11` | — | LIVE (dot領域) | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 5 | 5 | `pg_tle|15` | PG 15.20 | `17` / `27` | winflex | LIVE (dot領域) | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 6 | 6 | `pg_tle|16` | PG 16.16 | `17` / `27` | winflex | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 7 | 7 | `pg_tle|18` | PG 18.7 | `17` / `27` | winflex | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 8 | 8 | `rum|15` | PG 15.20 | `6` / `11` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 9 | 9 | `rum|17` | PG 17.12 | `6` / `11` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 10 | 10 | `rum|18` | PG 18.7 | `6` / `11` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 11 | 15 | `pg_partman|16` | PG 16.16 | `104` / `109` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 12 | 16 | `pg_partman|15` | PG 15.20 | `104` / `109` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 13 | 17 | `pg_partman|17` | PG 17.12 | `104` / `109` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 14 | 18 | `pg_partman|18` | PG 18.7 | `104` / `109` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 15 | 19 | `pg_partman|19` | PG 19.0 | `104` / `109` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |
| 16 | 24 | `roaringbitmap|16` | PG 16.16 | `12` / `19` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 17 | 25 | `roaringbitmap|15` | PG 15.20 | `12` / `19` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 18 | 26 | `roaringbitmap|17` | PG 17.12 | `12` / `19` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 19 | 27 | `roaringbitmap|18` | PG 18.7 | `12` / `19` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 20 | 28 | `roaringbitmap|19` | PG 19.0 | `12` / `19` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 21 | 29 | `http|16` | PG 16.16 | `10` / `18` | curl | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 22 | 30 | `http|15` | PG 15.20 | `10` / `18` | curl | dot待ち | `null` (未実行) | `3/6` / `3/6` | `8` | **NO** |
| 23 | 31 | `http|17` | PG 17.12 | `10` / `18` | curl | dot待ち | `null` (未実行) | `3/6` / `3/6` | `8` | **NO** |
| 24 | 32 | `http|18` | PG 18.7 | `10` / `18` | curl | dot待ち | `null` (未実行) | `3/6` / `3/6` | `8` | **NO** |
| 25 | 33 | `http|19` | PG 19.0 | `10` / `18` | curl | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 26 | 34 | `pg_hint_plan|17` | PG 17.12 | `32` / `38` | winflex | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 27 | 35 | `pg_hint_plan|18` | PG 18.7 | `34` / `40` | winflex | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 28 | 36 | `pg_hint_plan|19` | PG 19.0 | `35` / `41` | winflex | dot待ち | `null` (未実行) | `3/6` / `3/6` | `7` | **NO** |
| 29 | 37 | `pg_bigm|15` | PG 15.20 | `5` / `11` | — | dot待ち | `null` (未実行) | `3/6` / `3/6` | `6` | **NO** |

---

## 3. 入力ファイル・前提条件・実行順序（追加調査なしで使える手順）

### 参照入力ファイル（一次資料）
- **本パック Manifest (JSON)**: `docs/generation-diff-29-final-compare-dispatch-inputs-v1/generation-diff-29-final-compare-dispatch-inputs.json`
- **本パック ブロッカー一覧 (JSON)**: `docs/generation-diff-29-final-compare-dispatch-inputs-v1/generation-diff-29-final-compare-blockers-and-owners.json`
- **29枠ロック台帳**: PR `#586` `docs/stage1-output-comparison-v1/retained-install-lock.json`（`162,098` bytes, SHA-256 `a5ef5122bc7d4f71a1b2894a0b7ebb17c198b80f8a501821dc1229f893a846ab`, Git blob `3d3fbd527fae6b44f0fc2dfac21379ef918795a0`）
- **オフライン比較器（最新硬化版）**: PR `#660` `scripts/compare-final-install-roster.py`（HEAD `b080627850cfe52ecf12f15a53d2b3f313d41718`、親 PR `#648` reviewed-root 固定込み）
- **優先45枠順序計画**: `private-prep/metadata/final-private-prep/slot-plan.json`（PR `#592`, `308,663` bytes, SHA-256 `bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa`）
- **live HEAD レシピ束縛**: `private-prep/metadata/final-private-prep/effective-recipes.json`（HEAD `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`）
- **固定入力パリティ参照（`seq6–seq37`）**: PR `#702` (`seq6–10`), `#703` (`seq15`), `#704` (`seq16–19`), `#705` (`seq24–25`), `#707` (`seq26–30`), `#709` (`seq31–35`), `#710` (`seq36–37`)
- **HTTP履歴リカバリ索引**: PR `#586` `docs/stage1-output-comparison-v1/http-private-recovery-index.json`

### 実行順序（1枠ずつ・no matrix）
1. **既存成功Runのオフライン比較（Muse・即実行可能）**:
   - `seq1 pg_tle|17`: artifact `17862666783`（Run `51821159116`, HEAD `903325c3`, 期限 `2026-12-28T17:22:53Z`）を `#660` 比較器で検証し、旧HEAD受容か `c7d9c8d8` 再実行かを判断。
   - `seq2 rum|16`: artifact `17862198292`（Run `51821829707`, HEAD `c7d9c8d8`, 期限 `2026-12-28T17:28:10Z`）を `#660` 比較器で検証。
2. **dot `seq2–seq5` / `#708`/`#717` 領域の残り3枠（Muse・live same-run配線済み）**:
   - `seq3 pg_tle|19` → `seq4 rum|19` → `seq5 pg_tle|15` の順で `mode=build_compare` を1枠ずつ手動 dispatch し、取得した `unsigned-inner.zip` を `#660` 比較器で検証。
3. **事前ゲート（dot）**:
   - `DOT-SAME-RUN-INTAKE-SEQ6-TO-SEQ37`、`DOT-PG-HINT-PLAN-WINFLEX-SEPARATE-INTAKE`、`DOT-HTTP-CURL-LOCAL-INTAKE-WIRING` を解消し、新 `candidate/final-296-v1` HEAD を確定。
4. **残り24枠の手動 dispatch とオフライン比較（Muse・PR `#592` 固定順）**:
   - `seq6–10` (`pg_tle|16,18`, `rum|15,17,18`) → `seq15–19` (`pg_partman|16,15,17,18,19`) → `seq24–28` (`roaringbitmap|16,15,17,18,19` + `samePackageBindingPending` 判定) → `seq29–33` (`http|16,15,17,18,19` + PG15/17/18 履歴 approval rehash 確認) → `seq34–36` (`pg_hint_plan|17,18,19`) → `seq37` (`pg_bigm|15`)。

### 手動 dispatch テンプレート（`null` 項目は Muse が確定後に置換）
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 \
  -f expected_commit=c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e \
  -f slot='<TARGET_SLOT_FROM_29>' \
  -f mode=build_compare \
  -f allow_pinned_get=<MUSE_CONFIRMED_BOOLEAN> \
  -f sdk_preflight='v1:<PLANNED_SCOPE>:<ACTUAL_HEAD>:<MUSE_EPOCH>:<MUSE_RAW_APPROVAL_SHA256>:<SDK_SHA256>' \
  -f private_input_envelope='<MUSE_ASSEMBLED_BOUNDED_ENVELOPE_JSON>'
```

### オフライン比較コマンドテンプレート（PR `#660` 硬化版・読取専用）
```bash
python3 scripts/compare-final-install-roster.py \
  --lock docs/stage1-output-comparison-v1/retained-install-lock.json \
  --slot '<TARGET_SLOT_FROM_29>' \
  --candidate-zip '<LOCAL_ACTUAL_UNSIGNED_INNER_ZIP>'
```

---

## 4. ブロッカー担当別一覧（引き継ぎ入力のみ・他担当作業未実施）

| 担当 | Blocker ID | 内容 | 対象枠 | 状態 |
| :--- | :--- | :--- | :--- | :--- |
| Claude/Gemini側で解消可能 | — | 該当なし（0件） | — | `NONE` |
| dot担当 | `DOT-SAME-RUN-INTAKE-SEQ6-TO-SEQ37` | `single-slot-final.py` の same-run event intake を `seq6–seq37`（24枠、PR `#702`–`#710` 固定入力参照）へ拡張 | 24枠 (`seq6–37`) | `BLOCKED` |
| dot担当 | `DOT-PG-HINT-PLAN-WINFLEX-SEPARATE-INTAKE` | `pg_hint_plan|17..19` の WinFlex (`flex 2.6.4`) 別経路 local intake 配線 | 3枠 (`seq34–36`) | `BLOCKED` |
| dot担当 | `DOT-HTTP-CURL-LOCAL-INTAKE-WIRING` | `http|15..19` の `curl-8.24.0.tar.gz` trusted local intake 配線 | 5枠 (`seq29–33`) | `BLOCKED` |
| dot担当 | `DOT-SEQ2-TO-SEQ5-AREA-BOUNDARY-HANDOFF` | dot の `seq2–seq5` / `#708`/`#717` 担当領域境界（重複作業なし・参照記録のみ） | 4枠 (`seq2–5`) | `HANDOFF_BOUNDARY_NO_OVERLAP` |
| agy担当 | — | 該当なし（0件） | — | `NONE` |
| 手動dispatch担当 (Muse) | `MUSE-1-ALLOW-PINNED-GET` | per-Run `allow_pinned_get` 承認 | 全29枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-2-SDK-PREFLIGHT` | 15分窓内 fresh `sdk_preflight` カプセル発行 | 全29枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-3-PRIVATE-INPUT-ENVELOPE` | per-Run `private_input_envelope` 生成・投入 | 全29枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-4-OFFLINE-COMPARE-SEQ1-SEQ2-EXISTING-ARTIFACTS` | 既存成功Run（`seq1` `51821159116`, `seq2` `51821829707`）の `#660` オフライン比較と `seq1` 旧HEAD判断 | 2枠 (`seq1–2`) | `PENDING_MUSE_OFFLINE_COMPARE` |
| 手動dispatch担当 (Muse) | `MUSE-5-OFFLINE-COMPARE-REMAINING-27-SLOTS` | 残り27枠の手動 `build_compare` dispatch と `#660` オフライン比較 | 27枠 (`seq3–37`) | `PENDING_MUSE_DISPATCH_AND_COMPARE` |
| 手動dispatch担当 (Muse) | `MUSE-6-HTTP-HISTORICAL-APPROVAL-REHASH` | `http|15,17,18`（staging API 404）の private 保存 true approval rehash 確認 | 3枠 (`seq30–32`) | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-7-ROARINGBITMAP-SAME-PACKAGE-WITNESS-GATE` | `roaringbitmap|15..19` の `samePackageBindingPending` 判定と必要最小限 witness 判断 | 5枠 (`seq24–28`) | `NULL_PENDING_MUSE` |
| 上流・外部要因 | `UPSTREAM-EXTERNAL-PINNED-GET-AVAILABILITY` | EDB SDK / 7上流repo / WinFlex / curl の pinned GET 可用性・SHA不変性および `seq1`/`seq2` artifact 期限 (`2026-12-28` UTC) | 全29枠 | `EXTERNAL_DEPENDENCY` |

---

## 5. Fixed / `null` 内訳サマリー
- **Workflow Dispatch 入力（6項目 × 29枠 = 174項目）**:
  - **Fixed (`87`項目 = `3/6`/枠)**: `expected_commit` (`c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`), `slot` (29枠), `mode` (`build_compare`)
  - **`null` (`87`項目 = `3/6`/枠)**: `allow_pinned_get` (29), `sdk_preflight` (29), `private_input_envelope` (29)
- **動的 receipt / 最終比較 `null` 項目（合計 `195`項目）**:
  - 全29枠共通 (`174`項目 = `6`/枠): `actual_source_archive_or_checkout_receipt_sha256`, `actual_notice_input_roster_sha256`, `approved_isolation_preflight_sha256`, `actual_final_unsigned_inner_zip_sha256`, `actual_final_install_roster_sha256`, `final_install_comparison_verdict`
  - 条件付き (`21`項目): `winflex_host_intake_receipt_sha256` (8枠: `pg_tle|15..19`, `pg_hint_plan|17..19`), `curl_source_receipt_sha256` (5枠: `http|15..19`), `historical_true_approval_rehash_status` (3枠: `http|15,17,18`), `same_package_loaded_module_witness_sha256` (5枠: `roaringbitmap|15..19`)
