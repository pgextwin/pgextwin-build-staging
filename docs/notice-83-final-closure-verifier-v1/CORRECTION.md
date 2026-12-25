# NOTICE実閉包検証器の実欠陥修正（#617 stacked、NO-GO）

元PR #617 HEAD 532adb003a24ca4459cb31e83f87b0048dfe173c の既存83枠実測は歴史記録として保存（公開旧release83、78 direct＋5 pglogical補完＝83 reference slice、旧ZIP単体0/83）。今回の利用可能なCloudへ当該83 release ZIPを新規取得していない。#617の実旧ZIP参照・digest・補完証跡を固定し、旧ZIPと最終生成物を混同しない。

## 確認した旧実装の具体不備

旧コードのfixtureをmemory-onlyで実行し、(1) 任意1枠で83 retained PASS、(2) sidecar無しfinal1、(3) required unchanged LICENSE改変＋非連結SPDX＋無関係checksum名でもfinal1、(4) 空checksumでIndexError、(5) 重複slotを2枠計上、(6) 無pinの補完でreference1、(7) 旧ZIP欠落で83 retained PASS、(8–10) unsafe directory/case衝突/file-parent衝突受入、(11) duplicate JSON key受入を再現。旧自己test4 groupsはPASSでも、これらを見逃した。入力すべて合成fixture、実承認や正式状態には影響していない。

## 実修正（既存合否の正確化のみ、新gateなし）

- 83枠の固定 #601 input-lock と #617 exact slot-results-83 をGit blob＋元byte数＋SHA256で固定。17重複なしgroup、83 unique slot、33 unique delta source。旧release ZIP実測は、#617固定元ZIPのサイズ/SHA一致を別に計上。old metadata/status/欠落を無条件PASSにしない。
- 「unchanged」の required member は存在だけでなく実bytes同一性を照合。#617正確な既存旧ZIP（別入力 --retained-zip-dir）があれば各 memberを直接比較し、当時未収録pglogical補完2実ファイルは固定旧出所のsize/SHA/Git blobで照合する。旧ZIPが今手元になくても、全NOTICE sliceを以前の実#617 deterministic reference sliceと同一bytesで再現できた時だけそのcomponentの一致を認める。圧縮器実装差、optional欠落などでslice digestが異なる場合は旧実member証跡が必要なHOLD、製品失敗と断定しない。現actual outputが新しいためのproducer claimは作らない。optional元宣言に従い、旧実member直接比較時はoptional欠落を許す。補完は候補ZIPのrequired欠落を置換しない。
- 既存のsidecar契約を任意オプションにしない。checksumは完全なSHA256 1レコード、実ZIP hash、正規filename bound（単なるtransport aliasまたは実SPDX source basename、bare digest可）。SPDXは実ZIP SHA256が一致する唯一の記述source package、SPDX2.3/CC0/doc/root、既存Syft1.54.1、actual ZIPのPACKAGE-INFO extension/version/PG major/upstream commitと結合。旧中央validate-sbom.pyの同一ZIP/root契約を参照した部分検証であり、既存formal validatorを置換しない。新しい署名/外部通信条件なし。
- 重複JSON keys/nonfinite、不正ZIP member名・dir/file case/prefix collision・special/encrypted/CRC/サイズ境界を拒否。既存局所原本の補完は固定identity以外で閉鎖しない。input failure/HOLD機械exit2。retained modeは83 referenceが成立した場合だけ当該動作のexit0（正式は依然0）。final modeはcomponent全数一致しても **NOTICE_83_COMPONENTS_MATCHED_FINAL_PRODUCER_HOLD**, final mode exit2；実producer/recipe/licence/admissionの別既存証明がないのでfinalProductionZipClosedSlots=0。fixture-onlyは実数に数えない。
- 元 #617 summary.json と slot-results-83.json を改変しない。新たな正式採用行や owner判断、CI dispatch要件追加なし。

## 再現

Python 3.12.16、read-only環境。旧/new自己testの一時fixture FSだけをメモリ上で代替（ZIP actual test bytesもメモリ生成）。旧コード4 groups PASS、修正後25 component＋7負例＝32/32 PASS。旧誤受入11を独立再現。CLI production lockの83/17/33固定identityを実読戻し。実既保全 #601歴史36参照枠のうち、当Cloudで元outer+inner両SHA一致した17枠/52不変memberを実読込み比較17/17・52/52一致。残19は当Cloud未配置、#617の旧release83とは別証跡。**#617旧release83の再取得/実再照合0**、原報83はそのまま保持。既成果物の公開スライス再生成は行わない。

    python3 -B docs/notice-83-final-closure-verifier-v1/test-cross-regression.py \
      --old-verifier <absolute-original-617-script> \
      --input-lock <absolute-exact-601-input-lock.json> \
      --retained-reference-index <absolute-exact-617-slot-results-83.json>

旧script Git blob 8e1bb562b9bd7d608ad27e345d6a56b072258f46確認。memory FS以外は入力の読取のみ。補完sourceは#617原本記載2件のraw actual filesを用意する。新しい公開取得/私的ZIP転載なし。

実物到着時: 既存README revised commandで actual original spec/ref/manifest17+17/source33/必要な補完2/baseline ZIP群/actual final candidate83＋各SHA/linked SBOMを供給。最終83のactual producer/recipe/SDK/通常upstream license・私的実成果物の結合は引き続き既存手順。解消前に正式出力や公開・署名・マージ・dispatchをしない。診断296/296、修正待ち0、正式0/296、NOTICE実最終0/83。旧実原本83/83は前報歴史値、新actual final実測0、今回既歴史subset比較のみ。