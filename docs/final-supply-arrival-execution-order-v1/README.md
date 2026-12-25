# 供給到着時・実行順序票（1枚、NO-GO）

既存手順を接続した運用索引。**診断296/296・修正待ち0・正式0/296**、実判定0/45・依存0/28・host受入0/9。新しいゲート・workflow・承認は追加していない。現時点でdispatch不可。

## 到着順に受け入れ → 1枠 → 実結果 → 次枠

| 手順・担当 | 成立と次への引渡し | 不成立時の差戻し |
|---|---|---|
| ① 原本9：Muse→信頼Windows host | [#595 固定原本](https://github.com/pgextwin/pgextwin-build-staging/blob/822b34bbb3f3af0c60cd038437ba8a18457a4533/docs/final-hold-handoff-594-v1/remaining-hold-inventory.json)、[#598 intake](https://github.com/pgextwin/pgextwin-build-staging/blob/a3faaea15c1f3f23712eda054bef3a9a62c7d0c6/docs/host-and-bridge-receipt-composition-v1/README.md)。同版SDK5、PG core tar2・curl1（source archive計3）、既私的再hash済WinFlexの移送1。到着分からread-only検証、実static receipt `EXACT_STATIC_LOCAL_BYTES_ONLY`・raw SHAを私的保存。既存local path/ACL/owned copyとpost-use確認は別。9は共有原本数でありslotごとの要求数ではない。 | 原本名・size・SHA・CRC・member・ACL違い→Muse/hostに対象物のみ返す。別版/GET/旧artifact/PATH/Chocolatey代用不可。既存共有host・WinFlex HOLD中は実build不可。 |
| ② 実private候補と入口：実務担当→Muse | [#596 積層・切戻し](https://github.com/pgextwin/pgextwin-build-staging/blob/41f8fa8f7f59ef0fd7c91bcab1db856abeb7c3be/docs/preformal-assembly-dry-run-v1/README.md)と[#603 最新donor補正](https://github.com/pgextwin/pgextwin-build-staging/blob/a18617601e8c1fef3e94ab1bee3d016d5b37b185/docs/priority-bridge-closure-cross-audit-v1/summary.json)。元4候補を保持、67選択source path等を実候補へ適用し、actual HEAD/recipe/source/patch/SDK/toolchain/NOTICEと実private one-slot workflow/ref/head/schema・isolationへ結合。#592に定めた将来入口の実体は未供給。 | preimage/anchor/route差→派生候補のみ隔離、元保持。旧vector-only/matrix/fixed-public-refで代用しない。Q3C標準2 path不在の1 controlも実本体待ち。 |
| ③ 行選択・実output：実務担当 | [#603 行実証](https://github.com/pgextwin/pgextwin-build-staging/blob/a18617601e8c1fef3e94ab1bee3d016d5b37b185/docs/priority-bridge-closure-cross-audit-v1/priority-actions-45.json)と[#592 固定45順](https://github.com/pgextwin/pgextwin-build-staging/blob/89260da2c252a10462057d470e818f8e49f64816/docs/final-candidate-dispatch-preparation-v1/single-slot-order.csv)の先頭eligible行。actual final package・install roster・recipe/SDK/依存・producer receiptが正しく揃えばbuild省略。なければ必要な同版package材化。consumerは同版provider先行。 | 旧成功Run/旧包材/manifest hashのみを実finalにしない。未結合→対象row/下流だけHOLD。seq38–45は既存preparer上BRIDGE_WITNESS限定でactual_final_package必須。own output未着なら別の正規private材化を先行、bridgeをbuild-onlyと偽らない。 |
| ④ 真正承認・1枠dispatch：Muse | [#592 実frame/approval field guide](https://github.com/pgextwin/pgextwin-build-staging/blob/89260da2c252a10462057d470e818f8e49f64816/docs/final-candidate-dispatch-preparation-v1/private-frame-field-guide.json)、[既存offline preparer](https://github.com/pgextwin/pgextwin-build-staging/blob/89260da2c252a10462057d470e818f8e49f64816/scripts/prepare-final-candidate-frame.py)。実原approval JSON raw再hash・scope/slot/ref/HEAD/attempt1・branchRun0・queue/active0・secrets/vars/env0・fresh≤900秒の既存条件を最終live確認。local/privateのみ、build-only/witness別frame。Museのみ単一枠dispatch→Run番号返却。 | 不足/期限切れ/guard拒否＝原本access前HOLD、製品失敗にしない。必要時のみ新ref/真票、旧Run再実行なし。実行可能と未検証入力を混同しない。 |
| ⑤ 実Run検収→次枠：Astra→Muse | 実Run/HEAD/attempt・outer ZIP size/SHA/expiry・true票・bounded readback・source/SDK/tool/recipe・inner/install map・正常stop/task/workspace/egress cleanupを独立検収し私的保全。必要な後続witnessは直後に別fresh frame。完了判定・cleanup・保全・queue0確認後のみ次枠へ。 | #586生成/ABI/recipe、#590/#598依存、#589/#592実runtime、#601等NOTICEへ原因別返却。cleanup/共有host問題は次もHOLD。局所問題は該当row/依存だけHOLD、独立行は既存条件と固定順で進行。expected変更・raw未許可取得なし。 |

## 45行の固定順（個別版・scopeは#592 CSVが正本）

| seq | 既存順序／条件分岐 |
|---|---|
| 1–10 | pg_tle17→RUM16→pg_tle19→RUM19→残版。実変更/既実証が新payloadに結合不能時だけ後続RUM35/35+51/51・pg_tle10/10+readiness/lifecycle。先行・PG19固有caseを先に。 |
| 11–23 | pg_cron4→pg_partman5→pgfr_record4。record4はprovider行内のsame-PG cron＋selected SDK actual witness（追加4行にしない）。 |
| 24–37 | roaring5→HTTP5→hint17/18/19→bigm15。roaring同一packageの実loaded DLL gap5、material差時のみ固定3/3。HTTP旧4原本私的照会/代替new local witness（外部TLS/URL/full suiteなし）、hint/curl local intake、bigm既存固定scope。 |
| 38–45 | pgfr_analyze4→timeseries4。own actual output＋same-PG provider両方。[#598 review-final](https://github.com/pgextwin/pgextwin-build-staging/blob/a3faaea15c1f3f23712eda054bef3a9a62c7d0c6/docs/host-and-bridge-receipt-composition-v1/README.md)で実provider/SDK・before/after・対象実module/cleanup照合。timeseries Policy A 1/3、ordinary SDK4は28辺外。 |

37 build比較（生成29＋追加provider8）＋追加consumer8＝45。20中央provider辺＋8 selected SDK辺＝28。既actual final outputの供給・差分・witness要否でRun数は変動する。優先外251は既診断/実効recipe/包材結合のみを基本とし、一律再診断しない。

## 結果の扱いと既存資料

- 保全 #577：359＋superseded不要1（#460未取得）・raw failure7別HOLD。#455保存済と実owned loaded DLLは別。HTTP4原本失効の代替は元ZIP recoveryでなく新真正証跡。
- [#601 NOTICE](https://github.com/pgextwin/pgextwin-build-staging/blob/48dcb41d52e9e5bd862f6594ccba088ebb61fb6c/docs/notice-final-zip-rehearsal-v1/README.md)準備済83/83（優先22/ordinary61）、実final0/83。[#599 plpgsql_check](https://github.com/pgextwin/pgextwin-build-staging/blob/b1430ff1be458f826c48d3262234172568b57316/docs/plpgsql-check-final-metadata-rehearsal-v1/README.md) metadata準備5/5・実final0/5。[#600 Q3C](https://github.com/pgextwin/pgextwin-build-staging/blob/ac892c756b8157aa775f3ab55d88ac9d42d98e30/docs/q3c-source-delivery-layout-rehearsal-v1/README.md)＋[#602 byte join](https://github.com/pgextwin/pgextwin-build-staging/blob/6b0c7f786a6da85c2b12d7a3aec85a08b19069e3/docs/q3c-same-build-source-byte-join-v1/README.md) private layout5/5、実同一build source0/5、標準route1control HOLD。Q3C GPL収録・source同梱方針承認済みで再質問不要。旧SBOM/SHA256SUMSを新ZIPに流用しない。
- 正式操作・clean IDs・署名・rollbackは#596/#597の従来整理と別担当のowner確認票へ。今回の「ゲート4件」は固有名未特定（件数のみ）、G0–G6から任意選択しない。No formal/merge/publish/sign/rename/visibility change/dispatch。

**読戻し:** #592 JSON・CSV、#595 CSV、#603 rowsのsequence+slot 45/45一致。実20 provider辺は全producer先行、8 SDK辺・9 host keys重複なし。#603の独立準備45/45・28/28を再計上しない（未準備0/0、新規閉鎖0）。実物は未供給のため実判定0/45、実依存0/28、host受入0/9維持。本索引のdispatch不要。
