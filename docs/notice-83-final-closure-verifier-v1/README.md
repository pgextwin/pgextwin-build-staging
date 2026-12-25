# NOTICE 最終閉包 83 枠 実検証器および既存保持パッケージ全数実測結果（NO-GO）

> **後継修正:** 本票にある実83枠の旧保持ZIP・参照閉包実測は #617 の歴史記録で変更しない。検証器の旧 `final-closure` 合否は訂正済み。実際の最終生成元・通常license検証未結合のまま正式閉包を計上しない。下記の新しい入力と結果区分を使用し、独立の [修正・再現票](CORRECTION.md) を参照。

**PASS_83_RETAINED_AUDIT_78_DIRECT_83_WITH_REPO_LICENSE_SUPPLEMENT_FINAL_0_OF_83_HOLD**。診断 **296/296 枠**・失敗修正待ち **0 枠**・正式結合 **0/296 枠** は不変。正式収録・公開・署名・マージ・dispatch は行わない。生の NOTICE 本文やバイナリ ZIP 本体はコミットせず、検証器スクリプト本体と実ファイル照合のハッシュ・件数・不足入力メタデータのみを収録する。

## 1. 検証器スクリプト本体

- **`scripts/verify-notice-final-closure.py`**（Python 3 標準ライブラリのみ・オフライン・読み取り専用・入力改変ゼロ検証付き）
- 3 モードを提供:
  1. `--self-test`: 明示fixture専用。25 component検証／7負例、実最終閉包は常に0。旧実測は下の歴史記録。
  2. `--mode retained-audit`: `#601` の `input-lock.json`（17 ベースライン `extension.json`・17 選択後 `extension.json`・33 固定デルタソース）と既存保持パッケージ実 ZIP（83 枠）および任意の repo 側 `license` 補完実ファイルを照合し、枠別の閉包実証範囲と具体的不足入力を出力。
  3. `--mode final-closure`: 将来の実候補ZIP/sidecarを固定旧参照にバイト比較し、NOTICE component一致のみ判定。sidecarは旗の有無にかかわらず必要。実最終生成元・正式採用・通常license照合は既存別工程なので、component一致でも実正式閉包0、CLI終了2 HOLD。両モードで正確な #601 input-lock と #617 slot-results-83.json を指定する。

### 再現コマンド

```bash
# 内蔵ユニットテスト
python3 scripts/verify-notice-final-closure.py --self-test

# 本番最終 ZIP 到着時の実閉包ゲート検証
python3 scripts/verify-notice-final-closure.py \
  --mode final-closure --require-sidecars \
  --spec <input-lock.json> \
  --retained-reference-index <exact-617-slot-results-83.json> \
  --baseline-dir <baseline_manifests/> \
  --selected-dir <selected_manifests/> \
  --source-dir <sources/> \
  --zip-dir <final_built_zips/> \
  --out-summary private-review-summary.json \
  --out-slots private-review-slots.json
```

## 2. 既存保持パッケージ全 83 枠の実測結果サマリ

`pgextwin/build` 公開リリースの既存保持パッケージ実 ZIP **83/83 枠**（合計 8,872,180 バイト・全件 CRC-32 検証通過）と、固定ベースライン 17 件・選択マニフェスト 17 件・選択デルタソース 33 件・`pglogical` 補完ライセンス 2 件（計 **152 実ファイル**、実行前後改変ゼロ）に対して実検証を実行した。

| 検証指標 | 実測値 | 意味・位置づけ |
|---|---:|---|
| ベースライン / 選択マニフェスト / 固定ソース照合 | **17/17・17/17・33/33** | 全件 SHA-256 / Git blob 一致・`install` 宣言不変 |
| 既存保持パッケージ実 ZIP CRC-32 検証 | **83/83 枠** | 全 17 拡張・全対象 PG 世代の実 ZIP を実測 |
| 既存保持 ZIP 単体での NOTICE 閉包済み | **0/83 枠** | デルタ 163 メンバー中 `MATCH: 0 / ABSENT: 153 / DIFFERENT: 10`（既存 ZIP の単純流用不可を全数実証） |
| 既存保持 ZIP 不変ベース＋33 選択ソースのみでのフル NOTICE 参照閉包 | **78/83 枠** | `#601` の 36/83 枠から **+42 枠前進**。残り 5 枠は `pglogical` PG15–19 |
| 上記＋staging 固定 `extensions/pglogical/licenses/` 2 実ファイル補完でのフル NOTICE 参照閉包 | **83/83 枠** | 全 83 枠で required 欠落 0・決定論的バイト再現を実ファイルで実証 |
| 4 種ネガティブテスト拒否（欠落・改変・未計画混入・大小文字衝突） | **332/332 件** | 全 83 枠 × 4 ケースすべて拒否を確認 |
| **本番最終 ZIP としての NOTICE 最終閉包** | **0/83 枠（HOLD）** | 最終ビルド済み新規 ZIP・新規 SBOM・新規 checksums・通常 upstream license 照合・オーナー最終承認が未供給 |

## 3. 拡張別 17 拡張・83 枠の実測内訳

| 拡張 | 対象枠 | 実 ZIP CRC | 既存 ZIP 単体閉包 | 保持 ZIP＋33 ソース参照閉包 | repo 補完込み参照閉包 | デルタ一致 / 欠落 / 差分 | 不変ベース required 欠落（旧 ZIP） | 本番最終閉包 |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| `h3` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 5 / 0` | 0 | 0/5 HOLD |
| `http` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `hypopg` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 20 / 0` | 0 | 0/5 HOLD |
| `odbc_fdw` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `orafce` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `pg_cron` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 15 / 0` | 0 | 0/5 HOLD |
| `pg_show_plans` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `pg_squeeze` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 5 / 0` | 0 | 0/5 HOLD |
| `pg_stat_monitor` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 5 / 0` | 0 | 0/5 HOLD |
| `pg_tle` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 20 / 0` | 0 | 0/5 HOLD |
| `pglogical` | 5 | 5/5 | 0 | **0/5** | 5/5 | `0 / 0 / 5` | **10**（2 件×5 枠） | 0/5 HOLD |
| `pgmq` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 0 / 5` | 0 | 0/5 HOLD |
| `pgq` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `pldebugger` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 5 / 0` | 0 | 0/5 HOLD |
| `roaringbitmap` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 10 / 0` | 0 | 0/5 HOLD |
| `set_user` | 5 | 5/5 | 0 | 5/5 | 5/5 | `0 / 15 / 0` | 0 | 0/5 HOLD |
| `pg_hint_plan` | 3 | 3/3 | 0 | 3/3 | 3/3 | `0 / 3 / 0` | 0 | 0/3 HOLD |
| **合計** | **83** | **83/83** | **0/83** | **78/83** | **83/83** | **`0 / 153 / 10`** | **10** | **0/83 HOLD** |

## 4. 実証できない枠・未閉包枠の不足入力の具体化

枠ごとの全明細は `slot-results-83.json` の `missingInputs` に機械可読で出力している。

1. **既存保持 ZIP＋33 選択ソースのみで参照閉包できなかった 5 枠（`pglogical` PG15–19）**:
   - 旧公開リリース ZIP（`pglogical/v2.4.8-windows.1`）に、staging `extension.json` が required 指定する不変ベース NOTICE 2 件が未収録:
     - `POSTGRESQL-COPYRIGHT`（staging `extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT`、ref `b7c02ec6a4229ca8c81264139fce437b9f0377df`、1,198B、SHA-256 `3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd`）
     - `POSTGRESQL-GETOPT-LONG-NOTICE`（staging `extensions/pglogical/licenses/POSTGRESQL-GETOPT-LONG-NOTICE`、ref `b7c02ec6a4229ca8c81264139fce437b9f0377df`、1,749B、SHA-256 `20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f`）
   - 上記 2 実ファイルを repo 補完入力として結合することで 5/5 枠の参照閉包を実証済み。
2. **既存保持 ZIP 単体で未閉包の全 83 枠（0/83）**:
   - **15 拡張 73 枠（153 メンバー）**: 選択デルタ NOTICE/LICENSE ファイルが旧公開リリース ZIP に未収録（`DELTA_ABSENT_IN_ZIP`）。
   - **2 拡張 10 枠（`pglogical` 5 枠・`pgmq` 5 枠、計 10 メンバー）**: `UPSTREAM-README.md` が旧公開リリース ZIP 内の内容とバイト不一致（`DELTA_DIFFERENT_IN_ZIP`）。
3. **本番最終閉包（0/83 HOLD）に向けて全 83 枠で共通して不足している最終入力**:
   - `FINAL_BUILT_PRODUCTION_ZIP_PENDING`: 選択後 `extension.json` および 33 固定ソース（＋`pglogical` の 2 ライセンス）を組み込んだ本番最終ビルド済み Windows ZIP
   - `FRESH_SBOM_AND_CHECKSUMS_PENDING`: 最終ビルド ZIP と同一 SHA-256 の新規 `.sha256` および新規 SPDX SBOM（`.spdx.json`）
   - `ORDINARY_UPSTREAM_LICENSE_VERIFY_PENDING`: 本番ビルド時の通常 upstream license 照合（`verifyAgainstUpstream: true`）
   - `FORMAL_CLEAN_REPO_AND_OWNER_APPROVAL_PENDING`: クリーン新リポジトリ実 ID 成立およびオーナー最終一括承認

## 5. 添付成果物

- `scripts/verify-notice-final-closure.py`: NOTICE 最終閉包 83 枠 実検証器本体
- `docs/notice-83-final-closure-verifier-v1/README.md`: 本ドキュメント
- `docs/notice-83-final-closure-verifier-v1/summary.json`: 全 83 枠・17 拡張集計サマリ（JSON）
- `docs/notice-83-final-closure-verifier-v1/slot-results-83.json`: 全 83 枠の個別実測・ハッシュ・不足入力一覧（JSON）
