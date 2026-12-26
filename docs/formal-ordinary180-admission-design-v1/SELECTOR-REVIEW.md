# 通常180枠・一意selector採用用レビュー入口（#1085追加差分）

**Draft only / NO DISPATCH / NO FROZEN HEAD CHANGE / NO FORMAL / NO SIGN / NO PUBLISH / DO NOT MERGE / NO #930 RESTART.**

既存 [#1085](https://github.com/pgextwin/pgextwin-build-staging/pull/1085) の design.json と静的フレーム試験（凍結ファイル179/180、PL/Luaは別再現）を再作成しない。本差分は未実装だった「#923/#925両枝を一つの枠指定から矛盾なく解決する採用レビュー用selector入口」を追加する。実行系、producer、候補側guardに接続していない。

| 項目 | 今回の判定 |
|---|---:|
| #1085 selector設計対応 | 180/180（既存、不変） |
| 新単一枠lookupによる両枝の実route/fields対照 | **0/180 → 180/180（+180、採用前レビュー用）** |
| 実historical route/fields 呼出 | 254/254（#923 146、#925 108） |
| 共通74枠の同一route＋envelope fields | 74/74実一致（74件の二重採用なし） |
| 過去helper正本の固定Git blobと採用枝の同一性 | 41組、全参照先一致 |
| 固定候補の全レシピ静的検証 | 179/180（従来#1085、今回は再実施せず） |
| PL/Lua PG16 | #1080の一時copyのみ正規splice再現済み、実adopt時の再seal HOLD |
| 実凍結selector / 正式採用 | **0/180 / 0/296** |

#1076 の公開180行そのもの（388,940 B、SHA-256 `5ab33e02ddd4caa90865b303e66941a7189caef2e53a06fb0c2939294656ed28`）、#1085 design実byte、歴史#923/#925の実selectorとhelper 61個の固定Git blobを照合した。実原本・genuine approvalは一切使わない。52ファイルは手元の歴史固定byte、9ファイルは同一公開済みGit blobから一時配置。新規上流取得/Windows実行は無し。全254件で元の `route()`, `fields_for()` を実関数呼出し、source/SDK pin・scope資料・envelope fields と一致。共通74枠は双方実戻り値が完全一致した時だけ、固定選択順（#923優先、#925のみの34枠は#925）で一つのhelper参照を返す。別slotへのfallbackはない。既path・grantの追加を許可しない。

## 実entrypoint（オフラインレビュー専用）

信頼済みローカル歴史コードを `H/923/scripts/final-private-prep/`, `H/925/scripts/final-private-prep/` に展開する。必要ファイルと正確なGit blobは selector-review-lock.json。I は #1076 固定HEAD `b38b4e871638f4263c343ac38c48ba6ab6bf066d` の普通180行JSONL。#1085のdesign.jsonと同じ場所で実行する。

```
python3 -B selector-review.py --history "$H" --inputs "$I" --slot 'anon|15' --mode build_compare
python3 -B selector-review.py --history "$H" --inputs "$I" --slot 'index_advisor|15' --mode build_compare
python3 -B selector-review.py --history "$H" --inputs "$I" --slot 'pllua|16' --mode build_compare
python3 -B test_selector_review.py "$H" "$I"
```

この入口は1枠の採用予定歴史selector PR/HEAD、helper PR/HEAD/path/blob、実route pin、envelope file names、実scope、必要なgrantキーと固定公開pinを返す。PG15/16 hintにはcore URL/bytes/SHA、PL/Lua PG16には正規Lua archive pinを期待値として明記する（genuine approvalは発行せず、入力はnull）。出力の `actualFrozenSelectorAdmitted=false`, `dispatchReady=false`, `formalBindingCount=0` は常に不変。歴史コードの `approved`、取得関数、pack、workflowは実行しない。これを凍結候補のselector代替として呼び出さない。

### PL/Lua例外

#1080の確認どおり、凍結adapter 7579B SHA `e093c4af0b8e1e66fba50aeb25293a29d79a7f9aa2183b205537bd6023a65f17` に対して #923 の正規local-original splice後は8194B SHA `d3af9793b13d1026dcc0c7062ebae14112e1e8806ecaff485b248f53c67524a4`。同一の凍結レシピで両byteを満たすことはできない。歴史lookup対応は唯一のPG16を正しく識別するが、`HOLD_PLLUA_ADAPTER_RESEAL_REQUIRED` を返す。PG15/17/18/19は当初から対象外。既 #1080 の一時splice検査を重複して実施せず、private原本を変更しない。

### 残る実採用条件

凍結HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` は変更しない。dot手元にその実private index原本（a0fafbec…）は無く、旧ローカルindexはd61087dd…、よって3つの実selector file/driverへの意味適用を横断確認できない。将来、新候補の明示採用許可で (1) #1085に列挙する `prepare-seq1-dispatch.py`, `seq1-same-run-intake.py`, `single-slot-final.py` の実preimageから局所接続、(2) 元helperのexact `route/fields_for/approved/source_reference/notice_reference/acquire`、driver実比較、PGCORE/Lua特別条件を保持、(3) PL/Lua上記splice含め候補全296recipe/source/manifestを再seal、(4) 実候補/CI/真正票/原receipt/正式producerを再照合。既 #1033 のbridge、NOTICE、Q3C、plpgsql、cleanup/SDK/guardを過去枝で上書きしない。実GET・dispatch・formal/repo操作はいずれも別確認。

新テストの実結果：180/180 distinct、254実route/fields比較、74/74共通一致、41組/61固定file pins、CLI 3/3、範囲外8/8拒否、PL/Lua将来reseal HOLD、実凍結0/180、formal0/296。既 #1085 の静的179や #1080 のsplice試験を新増分として再計上しない。
