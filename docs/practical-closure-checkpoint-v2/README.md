# 実務閉鎖 checkpoint v2 — 固定上流README、20中央依存辺、残14比較基準

**診断296/296・失敗修正待ち0・正式結合0/296維持。dispatch不要。**
[#580](https://github.com/pgextwin/pgextwin-build-staging/pull/580) HEAD `6a27fbea045f19bb05a51d3e49ea7663589fa1b4` の不足を、Muse供給報告と正規GitHub原本で閉じた。#578の106重点一意枠、全296枠は変わらない。正式ビルド／recipe実装／権利判断／公開／署名／マージ／既存PR変更は行わない。原本ZIP・readback本文・承認JSON・README/NOTICE本文・DLL/SQL内容は公PRに入れず、digest・member path・件数・scopeのメタデータのみ。

## NOTICE source identity 73/83 → **83/83**

`notice-upstream-member-resolution.csv` に追加2 source path（対象5版ずつ）を固定。Museの明示許可範囲で正規upstream GitHubの exact commit を読み、tagが同commitを指すことも独立照合した。connector base64原本をraw byteに戻してGit blob SHA-1およびSHA-256を再計算。

| 拡張 | 固定版／member | raw bytes | SHA-256 |
|---|---|---:|---|
| pglogical | REL2_4_8 / `9a0e182745885ad0152ea387988c95a483396a81` / [docs/README.md](https://github.com/2ndQuadrant/pglogical/blob/9a0e182745885ad0152ea387988c95a483396a81/docs/README.md) | 47673 | `83eb6d280c78a738b4724a64c8e1de4c49c65b48b0992d6a0f999248fd86ce02` |
| pgmq | v1.13.2 / `51468f6ba2afeb4a4a9a67e9a532f37b590a0929` / [pgmq-extension/README.md](https://github.com/pgmq/pgmq/blob/51468f6ba2afeb4a4a9a67e9a532f37b590a0929/pgmq-extension/README.md) | 12108 | `b89d754a34225d57fb2637f8151d6c4a502351f40f71d11e25d881b02d1002eb` |

両方の固定commit上のCOPYRIGHT/LICENSEも原本読み、Git blob/現候補license bytes一致、本文はPostgreSQL型の許諾文。正式法的判断・文面の改変なし。pgmq optional指定を保持、存在確認済みのexact memberを `UPSTREAM-README.md` へ。よって#580の31固定public blob＋この2固定upstream path、延べ163版別source参照全SOURCE identity解決（83/83）。#580で明示SHA21/21・未明示10候補SHAという区分は維持。最終manifest選択・実ZIP member・rights clearanceは別。

今回の実世代比較14旧packageからも#530追加notice byte一致23/23（HTTP2×5、pg_hint_plan1×3、roaringbitmap2×5）、#580の32に加え **55 actual package notice witness**。最終ZIP完成や正式再配布許可に代用しない。

## Bridge中央元原本 16/20 → **20/20**

Muse保全4件はprefix/sizeだけでなく、既存Pin・live GitHub artifact metadata（全Run50734262852 HEAD `93cb3209e65dfe31a2d7bf05c1d1e85e4f1051e4`）と一致。正規connectorで同じ4実原本を取得し、私的workspaceでouter＋全inner memberを再hash。 `bridge-pgfr-record-original-byte-evidence.csv` **56/56**（14 checks×4）、CRC/一意member、SHA256SUMS、full member map / SDK pin、`PGCRON-DEPENDENCY.json` の元bytes・lock SHA・exact same-PG旧cron artifact/10 member SHA・非配布を照合。binary実行なし。

| PG | artifact ID | bytes | SHA-256 |
|---|---|---:|---|
| 15 | 17409826256 | 116528 | `cfa8dace74e05ab94fec8de6ff06901da75231c509306a4c1ad5a3b1d0f9458d` |
| 16 | 17409971864 | 116521 | `5ffc7b6c590f9059dc93e39685783c316af14829ba13e8b5bd925e64a1144950` |
| 17 | 17409793013 | 116523 | `aa71d178602f944b355d60bd2d97a3119663812aabe06cef5c50d841e1be460d` |
| 18 | 17410111300 | 116518 | `8968afd4a1b7c4a9409f44998326ca3990418d48580d434a7cec8b872996b47d` |

各原本の実install memberは control146B＋SQL513027B、全4版同一canonical roster `80b82877293a31729694e3253ebc72b6d590e63a839a97820245377e4906e856`。元cronの同PG bin/SQL/controlは#580の実provider4原本とexact pin＋readbackの一致を維持し、recordにcronを同梱しない。 `bridge-central-edge-resolution.csv` にcron4・partman4・record4の計12 provider originals、20中央辺全てconsumer/provider exact SHA/全manifest/元byte一致。追加のpgfr供給は不要。

残るSDK8辺は#580のexact whole SDK pin/required membersまで（実SDK原本未新GET）。最終共通入口のproduction-candidate bridgeと実consumerのdep closureはまだ未実行。**20/20は既存のprovider original bytes同一性だけ**であり、formal bridge/consumer acceptanceの新規実行ではない。

## G残14 — 実比較対象を全て固定

`generation-comparison-targets.csv` 14行、`generation-expected-install-members.csv` 216行（相対path/bytes/raw SHA-256）。既存の成功原本のライブartifact metadata／public exact runtime pinから対象を確定。正常packageのみ（upload範囲 dist ZIP/SPDX/SHA256SUMS または同じ固定inner roster、raw失敗diffなし）を取得して、selected old originals14/14 rehash済み。CRC/一意member、外装/内装map、install path set、AMD64 PE machine、hash list **111/111 PASS**、全315 inner/216 install members。13はexact runtime pinと直接全member一致、残pg_bigm PG15は#523 actual smoke成功packageを直接ハッシュ・PE export確認。

| 比較対象 | 実package install数 | 実loader/execution証拠 | 最終候補が守る差分 |
|---|---|---|---|
| roaringbitmap PG15–19 | 12×5=60 | #530 Run51704203011 exact rebuilt supplies と #455/#172/#449/#450/#451 の実success readback9枠内5件、実stage/before/after全同一、各3/3（roaringbitmap, roaringbitmap64, roaringbitmap_upgrade）。 | #528/#530 patch SHA `3911cb0edc59ed7b7fa04f235198da8113699d8cec7ba148bf33c2bcbb453923`、LLP64 parser、32/64bit両系、upgrade。実旧PE各272 export名の正規roster、SDK／pgfacetingへの同PG依存。 |
| HTTP PG15–19 | 10×5=50 | PG16 #468 実local9request、TLS/外部なし、実同owner backend DLL; PG15/17/18/19 #41/#40/#39/#42 successだが現在live receipt list 0（実old package/pinは確認済み、既存保全receipt照会）。 | #530 adapter blob `378bb1cb02b36ca938783c3081a5698a1ba7f35c`、curl 8.24.0 exact source tar SHA `879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4`、Schannel-only actual CMakeCache、static curl/link/NOTICE、native PE actual imports/exports。 |
| pg_hint_plan PG17/18/19 | 32+34+35=101 | #388/#389/#390 actual retained 3 plansずつ、同一owned postmaster DLL before/after、実install map一致。 | #530 adapter blob `740473bc36f823102d75590022f3ad5f3aaedc2e`、WinFlexBison2.5.24 exact archive SHA `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505`、Flex2.6.4、exact版別 `query_scan.l` → `query_scan.c`、actual generator binary/input/output SHA、実SDK/link。PG15/16へ適用しない。 |
| pg_bigm PG15 | 5 | #523 Run51688784671 artifact17810143287 actual package、機能smoke step・PE check成功、当該raw DLLにAMD64/_PG_init/24 exports実測。 | #523 .def SHA `90207987f9078741827628d39243b81b62a3987c25a313ef866d7e438e2f788b`。当時workflow Chocolatey PostgreSQL 15.20.1→実server/SDK whole SHA未結合なので版文字列だけでEDBと同一とせず、最終server/SDK/ABI/出力/依存を比較。他PGへの共通def波及は実出力差だけ再検証。 |

注記：`generation-runtime-receipt-join.csv` はupload pathが readback.json 単独と確認できたsuccess9件のみ、CRC/ZIP sole member/actual Run/HEAD/attempt、exact original artifact hash/SDK、stage/before/after全member、cleanup、固定/代表scope **90/90**。計171 install member同一、HTTP PG16＋hint3のactual owned module before/after、PID/作成時刻・LocalService非昇格まで4/4一致。roaring5は3/3だがrunner resultの `samePackageBindingPending=true` を保存し、physical loaded DLL witnessや正式同一性の証明へ昇格しない。全9のapproval pointerは実JSON再hash供給と区別する。pg_hint_plan 17/18/19の正しいfixed upstream=REL17_1_7_2/REL18_1_8_1/REL19_1_9_0。他方、候補pinの歴史説明にはPG16/1.6.3古い固定文言が残るため、実slot/HEAD/manifest/SDK/statusを根拠とし正式注記を正しい版に直す（このdraftで期待値やsourceを変えない）。

## 次の判定手順（最終出力未build）

1. #528/#530/#523から実必要差分だけ選択し、固定source commit/raw tar・順序付きpatch/def SHA・既存SDK・arch・compiler/linker・generator release/exe SHA・元/generated byte SHA・CMakeCacheを同slotで記録する。HTTPは `BUILD_STATIC_LIBS/CURL_USE_SCHANNEL/USE_WIN32_IDN=ON`、shared/他TLS backend・代替SSH/DNS等は#530の実 `curlOff` の通りOFFを確認。PE importsの比較はcache/実runtimeの代用ではない。hint PG17–19のみ `win_flex.exe --outfile=query_scan.c query_scan.l` の生成原本hashと出力・同版SQLを確認。既存固定archive原本供給がなければ必要path/commit/semantic条件のままHOLD、新規上流/SDK取得なし。
2. 最終package install manifestを正規 `lib/*.dll`・`share/extension/*.sql/control`・必要CLIでraw SHA/bytesにし、CSVの期待path全216 memberのうち同slotの集合と突合。余剰/欠落/他PG転用・元byte変更の理由を残し、canonical path→[bytes,SHA]のSHAを比較。PE machine、全export名の順序非依存roster hash、実import module/dependency files、SDKの元byte identityを確認。artifact outer ZIPとNOTICEは別閉包。
3. 実member・実dep・SDK/runtime前提・採用scope等が同値で必要なreceipt/approval結合済みなら既診断再利用。変化/不足が確定した版だけ従来の固定scopeで改めて検証（roaring 3/3両系、HTTP local-only、hint代表plan、bigm PG15機能smoke/PE）。単なる変更候補14という理由で14件起動しない。scope拡張は別承認、期待値改変なし。真票実ファイル再hashが必要な行のみMuseへ照合依頼。
4. 既存provider/consumer依存の元byte比較は20/20解決済みだが実最終dep closureは別。roaringblobの実payload差がある同PGのみpgfacetingに波及。NOTICE83/83はsource inputsなので実ZIP member/rights照合を実施。q3c GPL配布判断・plpgsql_check矛盾等のowner gateは#578/#579維持し、今は判断依頼なし。

以上によりpriority generation29/29の**既存retained comparison target**が確立（#580 15、今回14）。最終recipe/最終output/最終dep/最終notice/最終ZIPの正式結合は0/296のまま。新CIは起動せず、次の実build候補は別stageでMuseへ条件付き提示。