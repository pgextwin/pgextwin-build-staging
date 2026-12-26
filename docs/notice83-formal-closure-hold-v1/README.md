# NOTICE 83枠の正式判定が保留の理由

83枠を分類した。手元の資料で正式に閉じられる枠は0、保留は83。全枠で不足するのは、**正式な生成元が最終ZIPを凍結版のレシピとライセンス検証結果に結び付けた記録**。選定済みの本文は全枠で確認できた。正式な配布物にその本文が入ったことを示す記録はまだない。

| 区分 | 枠数 | 次に必要な作業 |
|---|---:|---|
| NO_FROZEN_RECEIPT | 77 | 凍結版の同一実行の記録がない。#1084 の入力で既存実行の有無を確認し、正式生成が許可された時点で枠ごとの承認と実行用封筒を用意する。診断だけを先に繰り返す必要はない。 |
| DIAGNOSTIC_ONLY | 6 | pg_cron の16と orafce の15〜19。#1072 の承認・封筒・受領記録は診断用。既存実行を重複させず、正式生成元での結合に進む。診断の承認は転用しない。 |

両区分とも、正式生成の際に既存の手順で事前確認と枠別承認を行い、同じ実行の受領記録、HEAD、実効レシピ、最終ZIPを対応させる。そのZIPに対して #829 で SHA-256 と SPDX を作成・検証し、#664 で本文を照合する。生成元側でライセンス確認と合わせて記録する。#664 単体では全件一致しても終了値2で正式結合は行わない。凍結版の single-slot-final.yml は診断用で、正式生成の代用にはできない。

#1088 作成後にオーナー最終確認は完了（2026-12-27 00:46 JST、1/1）。今回の指示を反映した。枠別の実行承認とは別に扱う。orafce は4.17.3を維持。orafce と pg_stat_monitor の wheel 実測値は固定値から補わず、#1072 の pg_cron 依存関係・再試験の確認事項も残す。

## 枠ごとの根拠

determination.json の sourceSha256 に資料のパス、PRのコミットとファイルのハッシュを収録した。各行の slot を次の資料の同名キーに対応させる。missing は確認対象の資料に正式な証明がないことを表す。

- 凍結計画の actions と otherSlots 計296件を #1068 の対象一覧と照合し、notice-61-slot-manifest の61件と優先22件を確認した。#1084 の順番と effective-recipes の値も一致。欠落・重複・余分は各0。
- componentSpdx は #1078 が指す agy の spdx-sha256-manifest と spdx-validate-result に対応する。全83件の実ファイルとZIPを再ハッシュした。対象は当初の構成確認用 SPDX。後続の全ファイル版の採用は判断していない。
- componentMatch と selectedNoticeText は closure-83-slots の closureProof と actualZipAudit に対応する。変更163件はZIPから読み出し #1068 の宣言と照合した。うち pglogical と pgmq の上流 README 計10件は宣言のハッシュ、残る153件は凍結ツリーの原本も確認した。変更なし234件は保持バイトとの一致記録を確認した。
- productionFinalNoticeProof と formalProducerReceipt は同じ行の finalProductionZipClosed=false、formalBindingCount=0、missingInputs と凍結レシピの actual_final_runtime_recipe_sha256=null を参照。既存78件と orafce 差し替え5件の構成確認用ZIPは正式生成の証明にならない。
- diagnosticReceiptAndApproval と diagnosticRun は #1072 の determinedSlots.evidence（readbackJson、approvalRecord、envelope の各SHA-256）または undeterminedSlots と #1078 の未照合一覧を参照。formalApprovalEnvelope は #1084 の operatorSuppliedAtDispatch の封筒・SDK事前確認がともに空で、#1072 にも正式用の記録がない。非公開の原本は含めない。

このディレクトリで python3 test_hold.py を実行すると、公開用の判定表の整合性をオフラインで確認できる。原本の再検証や正式処理は行わない。
