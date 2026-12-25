# 供給到着時の受入receipt雛形と単一枠dispatch入力票（未記入、NO-GO）

#604の1枚順序票の受渡し形式だけを補う。既存#598受入/bridge検証器、#592 private frame/preparer、#603実件数管理を再実装しない。**現物承認・真正receipt・dispatch入力を生成しない。** 診断296/296・修正待ち0・正式0/296、実受入0/9・実判定0/45・実依存0/28。新規gate・CI・dispatch・正式収録・公開・署名・マージなし。

## 参照するexact正本

- [#592 89260da2：既存plan](https://github.com/pgextwin/pgextwin-build-staging/blob/89260da2c252a10462057d470e818f8e49f64816/docs/final-candidate-dispatch-preparation-v1/slot-plan.json) Git blob `829a4e2331f26d4f00a71cef145713c5495e11e5`（45行順序・scope・source/SDK/依存・workflow入力の正本）。
- [#598 a3faaea1：既存intake lock](https://github.com/pgextwin/pgextwin-build-staging/blob/a3faaea15c1f3f23712eda054bef3a9a62c7d0c6/docs/host-and-bridge-receipt-composition-v1/receipt-composition-lock.json) Git blob `780f28400f4ae306792a58fb8d53039edc85aeb8`（原本9固定値と既存#587/#590/#594 helper pin）。さらに[#598 利用手順](https://github.com/pgextwin/pgextwin-build-staging/blob/a3faaea15c1f3f23712eda054bef3a9a62c7d0c6/docs/host-and-bridge-receipt-composition-v1/README.md)のexact bridge lock/scriptsを用いる。
- [#603 a1861760](https://github.com/pgextwin/pgextwin-build-staging/pull/603) 実45/28、更新donor13、NOTICE/残HOLDの集計正本。[#604 4b7016df](https://github.com/pgextwin/pgextwin-build-staging/pull/604) 手番とdispatch順序。
- Git blob確認は既存ファイルから雛形を再現するためのpinであり、製品合否の新条件ではない。actual final候補/routeはまだ存在確認なし。旧public workflowを使用しない。

## 1. 9原本の受入receipt受渡し

`host-intake-tracking.template.json`は9個の期待原本と未記入の**tracking**票。実statusは全てHOLD、actual fieldsはnull。これは`pgextwin.static-local-original-receipt/v1`の実receiptではない。例えば生成する場合（既存approved private環境で、stdoutのみ）:

```
python3 -B scripts/render-final-handoff-forms.py --plan <EXACT_592_PLAN> --lock <EXACT_598_LOCK>
```

原本到着後のみ、信頼Windows host上で既存#598 `compose-host-and-bridge-receipts.py --mode intake --key <key> --file <actual absolute local original>` を、#598 READMEに記載済の `--lock` / `--bridge-lock` / `--existing-scripts` と共に実行する。外部GET・public原本転送なし。**既存helperそのものが出力したraw JSON**を私的に新規保存し、その保存された実bytes/ SHA-256を記録する。既存receiptは編集しない。原本そのもののSHAと、生成されたactual receipt raw JSONのSHAは別。

実receiptの形は既#598 `schema=pgextwin.static-local-original-receipt/v1`、対象`key`、成功時`status=EXACT_STATIC_LOCAL_BYTES_ONLY`、`actual`（archive/member等を実測）、`platformObserved`、既存host ACL/egress preflight別途必要、`executedOriginal=false`、actualRuntimeBound=false、formal0。実出力なしでこのstatusを手入力しない。nonzero/HOLDならtrackingにactual失敗理由を保全、元物は変更しない。同じ原本の再取得をslotごと要求しない。実host受入判断はstatic receiptのみで成立しない。

### 実receipt → #592 frame への対応（実値が得られた時のみ）

| #598実receiptから | #592 のactual field |
|---|---|
| SDKの`actual.archive.sha256/bytes`、`actual.entryCount`、原本正規供給/許可確認 | `sdk.sha256/bytes/entry_count/source`（sourceは真に承認済local originalの場合だけ`AUTHORIZED_PRIVATE_LOCAL_ORIGINAL`） |
| 実SDK receiptファイルraw SHA、同版selected SDK `actual.selectedMemberRosterSha256/Count`（#598 fieldは`selectedMemberRosterSha256`, `selectedMemberCount`） | `sdk.actual_intake_receipt_sha256`、該当pgfrの`selected_member_roster_sha256`, `selected_member_count`。PG19 selected0を8 edgeに含めない。 |
| WinFlex実`actual.archive.sha256/bytes`、`actual.member.sha256/bytes`（win_flex.exe）、receipt raw SHA | `host.winflex_archive_sha256/bytes`, `host.winflex_exe_sha256/bytes`, `host.winflex_host_intake_receipt_sha256`。実受入＋既存host trust確認に従いpositiveを判定、既私的再hashのみでは不可。 |
| curl実`actual.archive.sha256/bytes`、`actual.requiredMembers.COPYING.sha256`、実receipt raw SHAと実local wiring | build比較HTTPの`curl_source.sha256/bytes/copying_sha256/receipt_sha256/trusted_local_intake_wired`。hint PG15/16 core tarの実receiptはordinary candidateの実source/toolchain/recipeに結合、45行を増やさない。 |
| host/route実独立事実 | `host.windows_x64/private_transport_receipt_sha256/approved_isolation_preflight_sha256`、pg_tle/hint actual wiring。static receiptの`platformObserved`文字列だけで正規host承認にしない。 |

## 2. 単一枠の未記入入力票を用意する

```
python3 -B scripts/render-final-handoff-forms.py --plan <EXACT_592_PLAN> --lock <EXACT_598_LOCK> --slot 'pg_tle|17'
# 必要となった時だけBUILD_COMPARE行の後続:
python3 -B scripts/render-final-handoff-forms.py --plan <EXACT_592_PLAN> --lock <EXACT_598_LOCK> --slot 'pg_tle|17' --followup-runtime-witness
# seq38–45、own final package/provider受入後だけ:
python3 -B scripts/render-final-handoff-forms.py --plan <EXACT_592_PLAN> --lock <EXACT_598_LOCK> --slot 'pgfr_analyze|16'
```

生成結果は `HOLD_UNFILLED_NOT_APPROVAL`。同梱`single-slot-examples.template.json`はこのexact plan/lockから実生成した代表3枚（初回build、条件付きwitness、consumer bridge）。任意45行を動的に出せるので45枚/28辺の新たな台帳を作らない。37 followup例は**必要になった場合だけ**利用し、37回追加起動を意味しない。

- `expected`：既存rowの固定scope、同版SDK期待値、provider slot集合、build/witness条件。実検収を代用しない。
- `unfilledFrame`：既#592の`pgextwin.final-candidate-private-frame/v1` nested exact fieldに対応。実HEAD/recipe/receipts/SDK/host/route/live preflightをactual出所から確認した値だけで私的に完成させる。固定scope/slot/mode/source pinは静的選択値。欠損を推測しない。provider inputは同版実inner/install/producer readback/true approval rehash/privately preserved/normal cleanup、runtimeはown actual final output必須。bridge own package未着なら別途approved private材化から、bridgeをbuild-onlyにしない。
- `unissuedApprovalForm`：著者も承認も発行時刻も存在しない未記入欄。**approvedはnull**。実frameを確定後にMuseが本物の個別元票を発行し、実ファイルraw再hash・scope/slot/mode/HEAD/ref/repo ID・fresh epoch/attempt1を結合する。雛形のhashを真正票にしてはならない。承認を事前量産しない。
- `dispatchWorksheet`：既#592の15 typed inputsすべてを列挙。固定となる値は`expectedOnly`、actual値は全15 null。特に `extension` は実extension名そのものではなく当該scope、`pg_slot`は`pg17-12`等。 `expected_commit`、`candidate_input_manifest_sha256`、`sdk_preflight` capsuleをこのrendererから作らない。
- `unfilledRuntimeOuterIdentity598`：#598 `--identity`用の正確な鍵（Run/HEAD/attempt/outerBytes/outerSha256/expectedReadbackSha256）。実Run/artifactと独立readbackから埋め、artifact ID/expiryは`unfilledPrivateResultHandoff`へ別記。raw未許可取得なし。

**実preparerのみが候補入力値を出す。** 実値と実承認が整った時、#592既存の`prepare-final-candidate-frame.py --plan <EXACT_PLAN> --slot '<slot>' --private-frame <ACTUAL_FRAME_JSON> --genuine-approval-file <ACTUAL_OWNER_APPROVAL_JSON>`を実行（該当followupの既定フラグだけ追加）。frame/approvalのJSONは既存schemaを用いた別ファイル、worksheet全体を渡さない。 `PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED`になっても承認済み実行ではなく、Museが#604のfresh live preflightを別確認して単一枠起動。実fieldが空なら既存preparer自身がHOLDにする。固定実scope/HEAD/SDK/真票の不一致は本票で迂回しない。

## 3. 実結果を受け取る段階

#604のまま、実Run/HEAD/attempt/expiry/private ZIP実bytes、readback/true approval raw hash、actual inner/install/recipe、正常停止/task/workspace/egress cleanup、必要scopeを独立検収し、私的保全して行・辺の実状態だけを更新する。#598 `review-final`ではactual runtime frame/approval/SDK receipt/outer identity/consumer ZIP/same-PG provider ZIPを使う。HOLDはactual判定の理由として残す。raw/ private pathは公開PRへ載せない。新しい候補outputがすでに正確に供給されればbuild省略、必要なconditional witnessは別fresh frame。実判定後に次行へ。

## 4. offline実測と残HOLD

exact公開plan/lock Git blob2/2、9 host tracking、45 primary/37 conditional（82 worksheets）。**全82/82の未記入frameを実#592 `validate_future`が正しく拒否**、primary provider references20/selected SDK8一致、変更plan/lockとbridgeをbuild followupにする負例3/3拒否。例3枚と9 trackingはexact inputから実rendererで生成。実原本/実host/実承認等は一切にせものを作らず、actual dispatch input0、実行なし。実受入0/9・実判定0/45・実依存0/28・正式0/296は変化なし。雛形の準備だけ完了しているため、新規合否ゲート・重複CI・さらなる供給前の実行は不要。
