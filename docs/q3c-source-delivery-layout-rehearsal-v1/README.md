# Q3C 2.0.6 GPL corresponding-source delivery — private layout rehearsal

**診断296/296、修正待ち0、正式0/296。** Muse確認のowner 2026-12-25 16:08 JST「GPL条件を満たして収録（除外しない）、各ZIPへの対応source同梱方向承認」を反映。#582案Aの技術準備。正式収録・公開・署名・マージ・dispatch・改名等の承認ではない。私的原本、実ZIP、DLL/SQL/source bytes、SDK、秘密・承認票を公開しない。

## 実測結果

- **旧実製品5/5版**：#415 PG15／#420 PG16／#417 PG17／#414 PG18／#416 PG19 exact pin Git blob照合、旧Run 50877053095 attempt1のouter/inner/対応source exact bytes/SHA/CRC/member roster、元source対応。旧対応source全5同じ1,531,236B SHA fd31cf75c1e7c9899f222e1199a9b329a06adfa80f8cb5d43f0992f766aefb57、104 member（69 upstream＋32 historical build controls＋3 generated）。520 member observations、unique104。原COPYING一致、source pin固定。
- **#582訂正**：旧実ZIPと現private manifestのinstall rosterは **20 SQL + control1 + DLL1 = 22 members**（18 SQLは誤記）。全5版110 install member observations、SQL100 observations。22 SQL-callable functions確認。元69 files/expectedを変更しない。
- **新private layout 5/5**：実old generated入力から別v3 helperがq3c.c/dump.cに2 dated GPL modification commentsを追加、旧コンパイラ入力へ可逆照合（22 exports・dump data/raw LF hash・version不変）。実private候補からATTR/NOTICE/manifest/new adapter sourceのin-memory変更、source packをメモリだけで生成/再生成し、同一bytes・epoch1980・safe roster/CRC、69 upstream＋3 generated＋31 available candidate controls＋2 notices/rebuild=105 entriesを検証。候補source ZIP1,520,959 B、展開11,100,401 B。旧DLLを維持した非配布layout ZIP各版1,671,214〜1,671,687 B、28 entries、22 install member全部same bytes。実new DLLはbuildしていない。新source packを旧DLLの実対応sourceとは扱わない。新正式Asset SHA/IDは発行しない。
- **v3 post-finalize pure checker 5/5**：別v3 helperの実独立inspect_final coreがprivate production-shape bytesのnested exact archive／root LICENSE/NOTICE／全20 SQL/control一致を検証。actual host hook/production profile admissionは未実施。異常系7/7拒否（wrong source/NOTICE、missing source、changed generated C、missing route、historical profile、post-finalize不一致）。
- **feed/CLI無改修の包材形状検証**：現private feed-v1.schemaに対するactual in-memory bytesのassetName/SHA/bytes/zipProfile実scalar validation **20/20** 、現compile_feed.pyの実matches/integer/standard profile checks **15/15**。実C# ExternalOriginalZipIntegrityのstandard上限64MiB compressed・64MiB/member、256MiB expanded、1000 entriesとCRC/path契約を読み、Python相当検査5/5（実ZIP28 entries・expanded約4.65MB・最大entry2,165,248 B）。CheckNoExtrasはdownload directoryの外側1 assetとproofを照合し、nested source ZIPは1 asset内部のbytes。Optional installの既targetはlib/share/extensionだけ、SOURCES/NOTICEはzip-only。**feed schema/CLIソース変更0**。.NET unavailable、signed feed/actual CLI download/verifyの実行なし。schema scalar checksを新しい正式release recordや署名検証成立と混同しない。仮のrepo ID/asset ID/署名は一切作らない。

## 六controlの予行結果・残HOLD

| #582 control | 私的予行 | 実運用HOLD |
|---|---|---|
| 1 literal Git bytes | .gitattributes候補Q3C経路/new helper/-text rules in-memory準備 | actual clean repo checkout byte確認 |
| 2 std workflow route | **未閉鎖**。実private candidateにhistorical fleet-rehearsalのみ、std build-extension.yml / central-extension-attested.yml 2 paths不存在 | actual new clean route・call closure。同一歴史workflowの転用禁止 |
| 3 source NOTICE | exact root Q3C row/provenance＋packaging-generated NOTICE候補、5/5 zip-only実layout確認 | actual final NOTICE/包材closure |
| 4 adapter/manifest | 別v3 helperの明示manifest/approved control-lock/digestへ5 anchors in memory、compile flags不変・22 install declarations、NOTICE zip-only | actual owned control input extra-values/approved source profile配線・actual compile |
| 5 host post-finalize | private runnerのexact finalizer anchorと依存HOLD温存、new v3 pure checker 5/5＋否定 | exact host hookの実配線＆実同一build outer確認 |
| 6 generator | 別v3実コード＋旧入力の可逆proof、GPL dated headers before compile、epoch1980、source/outer verification、歴史profile拒否 | actual reviewed control lock、実MSVC/generated C/H/bundle/DLL同build結合 |

**5/6 controlはsource/static/pure候補を準備、1/6標準route欠落。actual運用closureは未実測。private layout 5/5は完了、actual new corresponding-source pack5版は0/5。** 進行中件数からlayout予行を除外してよいが、実新source/DLL閉包5版を減算しない。正式0。

## 再現（私的領域のみ）

rehearsal-lock.jsonは5件fixed public pin/old ZIP member hashes/69 source hashesだけ。production-profile-template.jsonは33 planned controls（31 available・2 missing）のmetadataで、complete final control rosterの確定を意味しない。実new routeで依存を再精査し、actual raw SHA lockを既存 #592 reviewed frameと結合する。新しいowner権限や旧profile SHAの代替ではない。

python3 -B scripts/q3c-source-delivery-layout-rehearsal.py --candidate-root <PRIVATE_FOUR_CANDIDATE_ROOT> --retained-root <PRIVATE_Q3C_ORIGINAL_ROOT> --lock docs/q3c-source-delivery-layout-rehearsal-v1/rehearsal-lock.json --notice docs/q3c-source-delivery-layout-rehearsal-v1/NOTICE.proposed.txt --source-notice docs/q3c-source-delivery-layout-rehearsal-v1/WINDOWS-MODIFICATIONS-NOTICE.layout.txt --rebuild-notes docs/q3c-source-delivery-layout-rehearsal-v1/REBUILD-WINDOWS.layout.md --production-helper scripts/q3c-corresponding-source-v3.py

出力はstdout計測JSONのみ。actual testはこのcore関数へ固定public lockと実private bytesを供給し、メモリ上で新source/outer layoutを生成・独立検査した。diskへ新ZIP/候補ファイル/commit/assetを残さない。失敗も元候補を変更せずメモリ破棄だけ。

control-transplant-plan.jsonは別v3 helperの実装と、actual private adapter/manifest/root notice/runner anchorの正確な移植設計。実shared runnerにhookを組み込む前に #587/#594 exact局所anchor・private DEPENDENCY_RUNTIME_HOLD維持。helperのcheck-controlsはactual reviewed manifestと既approval frameでboundされたcontrol-lock digest、actual standard route filesを要求。historical manifestの利用禁止。actual host/recipe配線が未成立なのでここでは本番entry pointとして有効化しない。

## 次に必要な供給・判断

- 実clean/private std workflow2とactual call closure、実HEAD/control receipt raw SHA・actual host trusted approved scope、SDK/MSVC/toolchain正規供給（#595/#598）。実control roster/date/noticeを確定し、v3 normalize/prepare-cは実compileの**前**にGPL headers付きC/Hを生成、bundleは同じactual compiler source bytesを格納し、trusted post-finalizerがそのactual ZIPと同包材を独立照合。
- 実5版新DLLと対応source/ZIP/NOTICE/SPDX/provenance/同一Run真正票を結合、actual CLI build/positive offline verify・正式feed/new IDs（別担当/別承認）。owner採用方針の再確認は不要。正式操作は別承認待ち。

No active workflow. **NO DISPATCH / NO MERGE / NO FORMAL / NO PUBLISH / NO SIGN.**
