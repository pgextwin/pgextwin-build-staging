# 最終正式操作のオーナー確認票（準備のみ・現時点 NO-GO）

**診断296/296、修正待ち0、正式結合0/296。** #595 残HOLD と #596 私的source dry-runを基に、正式repo/署名/配布の供給非依存部分を独立・read-only検証した。公開中の旧release/candidateの識別の整合を調べただけで、署名検証・正式配布・新repo作成/改名/visibility変更・merge・dispatch・削除・課金を行わない。最後のowner判断は実結果成立後に提示する一件であり、今すぐ承認を求めたり先取りしたりしない。私的原本や署名鍵、private tree/credentialは公開しない。

## 1. 現存公開repoと新repo IDの分離（実API）

| 公開中repo | 現ID | 現main HEAD | 意味 |
|---|---:|---|---|
| build | 1405931353 | `a58cd085a5cce82def87c232a51aadd900b5d687` | 既存旧公開系、今回の新IDではない |
| catalog | 1405939279 | `69cebbe314d2f0ae44406d215c6184c30ded020b` | 既存旧公開系、今回の新IDではない |
| pgextwin-build-staging | 1504524330 | `33e169ccceb5b2b73b289deba6874a5f6eaa44ab` | 歴史診断staging、正式new ID代用不可 |
| .github | 1405881132 | `5067228d3ea55e7c665d2ba1015420ab048c3e15` | 旧公開profile/site側 |
| pgextwin.github.io | 1496445857 | `6530fac17fa632a6b65079c54777f0b79a6d3aaf` | 旧公開profile/site側 |

新正式build/catalog IDは **未確定2件**。以前のarchive先候補・私的stagingのlookupは現権限で404、先方の不存在や名前利用可能を断定しない。管理権限のある正規の読取り確認が先。ownerの従前方針「新clean repos（新ID、staging実験履歴なし）、旧系を保全」は継続するが、実repo作成・改名・private/public化・削除等をここで実行しない。公開中の旧repo IDを新repo IDと混同しない。

## 2. 旧配布基準の実metadata整合（今回独立照合）

- 旧build manifest53と旧catalog indexの配布extension名53、集合一致53/53。旧catalog identity64は配布名53と別集合。各53 latest package ledger Git blobを現公開commit exactで取得し、旧latest releaseをGitHub build ID・releaseID・tag・published timestamp・draft=falseで独立API照合 **53/53**。
- 旧current 255 PG slot全件の ZIP asset ID+名+SHA metadata 一致 **255/255**、SBOM名+SHA **255/255**。SLSA provenance bundle名、SBOM signature bundle名存在各255/255、SHA256SUMS名53/53。合計 **1,073一意public asset metadata rows**（4×255+53）、1,073/1,073 positive size・sha256 digest有。 `old-public-publication-assets.csv` に旧repo ID/ReleaseID/tag/版/Asset ID/size/digestを正確に固定。これはメタデータtuple、原本byte再hash・署名/attestation暗号検証を行った数は0。特に旧53 releaseのGitHub `immutable=false` を実観測した。tag名やdigestがあるだけで旧発行物を不変・rollback可能と宣言しない。実際の旧bytesと署名を将来別途検証し私的保全する。
- 新候補63/296 と旧公開53/255のslot key交差 **250**。旧だけ5（sslutils PG15–19）、新だけ46（11拡張）で、250+46=296。旧公開のsslutils許諾・収録状態を変更しないし、新中央へ復活させない。旧歴史版を新中央の候補へ追加しない。これは現公開ledgerとAPI metadataの照合であり、**旧latest feed JSONの実payload件数や正式new asset数を推定しない**。
- #596 noteのstatic in-memory 67 path、Build↔Catalog 2368/2368、296 manifest rows、90 digest refresh rowsはsource層計画合格。実正式asset SHA/recipe/署名/実new repo/新CLI/site投影はまだ0。正式割合を推定しない。

### 正式切替時に失わない旧public pointer

| 対象 | exact現metadata |
|---|---|
| 旧catalog latest feed | release ID 496783065, tag `catalog-feed-5afd8cdade44b8c0fabb75f9d3aaac6d5740a994` → actual commit `5afd8cdade44b8c0fabb75f9d3aaac6d5740a994`（現catalog mainとは別）。published 2026-12-25T01:01:24Z |
| 旧feed | asset 937688164, 264834B, `sha256:caed94ac25ab44abe89495a4ab360eb14c659edfeda7e3f69d01da9cdedd8863` |
| 旧feed attestation bundle | asset 937688172, 10904B, `sha256:bb12523aa02d2995ef78976b08beaad309c0e9b73ffc15303996c05581b7b91b` |
| 旧CLI 0.8.2 | release ID 488710635, tag `cli-v0.8.2` → commit `5d909a6b0d92fc67667cc33db0d59a67b9266200`, executable asset 904085314, 10241536B, `sha256:540e53863567bddcd24cf5a64ce5f385b53bfa6f94c3d2ff21406e56d27caa56`＋同release残4付属asset exact metadataをJSONに固定 |
| 旧build latest | release ID 488841215, tag `pg_statviz/v1.3-windows.1` → `6409381944abd79f41359b91939bf2c169883f21`。255旧package表に既含む |

これらは取得先の公開メタデータであり、署名検証済みとの主張ではない。既リリースはimmutable属性false。旧tag/repo nameやURLだけをrollback根拠にしない。新旧両routeの実取得可能性・実byte署名・権限を確かめてから切替できる。切替前に旧既適用tupleを固定し、不成立なら中止。失効/取得不可の旧bytesを捏造しない。

## 3. ID・署名・feed・site 結合の現状

実公開旧Catalog source `dotnet/src/PgExtWin.Releases/ReleasePins.cs` (blob `fe53b05c2384b205a7fc32eb667b3f40602f3d2f` lines48–49/73) は CentralRepository=pgextwin/build、ID1405931353を検証。旧 `SignedPublicCatalogFeed.cs` (blob `baa44ceb8e79bac5fdee3eeac2ec324b9092e73a` lines20/22/27/105) は`pgextwin-signed-catalog-feed/v4`、signer workflow `pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml@refs/heads/main`、source repo ID1405939279を検証し、latest JSONを取得→実tag固定bundle取得というrouteを保持。旧producerも exact v4 schema/signerを使用。元の署名検証要件を新IDへ単純緩和しない。

- **新clean IDs 2件・最終信頼root/鍵/署名workflowの正式binding未確定**。旧公開系ID、staging historical ID、既存local-auth/private signerなどを自動数字置換しない。新schema/release/asset/signature/provenanceの所有repo ID、exact tag/commit/workflow identityとsigned root/epochを実際の新repo作成後の動的事実で固定する。repo名・URL redirect・偽IDが一致しない場合fail closed。
- 既公開site root `index.html` (blob `7595ddb645b724ec0c7d286ba257e0ac5d78d6f4`) はcatalog Pages rootへ向かい、既公開profile `profile/README.md` (blob `39f4975ec781a0f63f8face759540a99c0adbfe9`) は旧build/releases、catalog、日英CLI/siteへ向かう。current route参照点は照合。新registry-v1/CLI1.0 list/download/verify/統一JSON+exitコードとsite/profile actual emitted projectionは**未生成/未検収**。既ユーザーの「1.0から破壊的変更可」の方針を理由に旧clientの新ID自動信頼を認めない。旧0.8.2とは別trust boundary。install plan/apply未検証機能を1.0実装と主張しない。
- 新final ZIP/manifest+recipe/source+SDK+provider/NOTICE/attestation/SPDX/assetSHA/assetID/packagingRevision/範囲注記を唯一のapproved registry rowに結合し、signed feed/CLI/site/profileが同じsource epochであることを検証。非収録29・別pending54・external provider路線を中央296へ混ぜない。正式結合0/296、実新repo ID2/2 pending、新root/signature/feed/CLI native Windows/website projectionも未証明。#595 45 priority＋251 ordinary、28 edges、9 shared originalsの技術不足は据え置く。

## 4. 最後のオーナー確認1件（将来提示用、回答は今不要）

**問い:** 実行可能な全枠の元物・正しい最終ID・署名feed/実CLI・復旧tupleが正式intentに特定された時、旧系を保全し、新clean repositoryへ正式に切り替える対象・操作範囲をどう決めるか。

| 選択 | 内容 | 影響 |
|---|---|---|
| A（推奨：全根拠が成立した時のみ） | 正式admission可能な全中央候補を一括切替。実repo ID・release/asset/署名identity・公開順・旧系保管・禁止操作を最終intentに固定し、対象操作を明示承認 | 正式全296成立時に新全体公開可能。診断の版別限定と公表scopeは残す。旧0.8.2の信頼互換を推定しない。 |
| B | 不足枠を明示保留し、証明できた部分のみ正式化する限定切替 | 正式slot set/版別route/registry/feed/siteを承認範囲に変更し再parity。296を計上せず未証明枠は未公開。旧系継続・影響を明示。 |
| C | 前提が揃うまで延期、旧公開をそのまま維持 | 新正式結合0/296のまま、可逆な私的準備のみ継続。現状の推奨状態。 |

提示前にownerが見て判断できる **1つの exact intent sheet** が必要：旧新repo名前/ID/ref/visibility・作成/改名/visibility等の実操作と対象、正式adopted slot roster・各ZIP内容/assetId/hash/署名/NOTICE・GPL対応source identity・説明、署名新root/workflow/source/epoch・feed/CLI1.0/site/profile identity/actual verification、切替順と旧実byte/署名verify/旧route/provider復旧tuple。料金・削除・不可逆操作はこの選択肢から自動承認とせず、該当操作の明示許可がなければしない。

Q3Cは16:08 JSTのowner方針決定により採用方針済で、GPL対応sourceの実装/実packageと正式配布承認は別。plpgsql_check実source/旧比較は#593、実final package確認の不足は実務で閉じ、ownerへの不要な再質問はしない。外部TLS/外部fixture範囲拡張、失敗raw7は今の決裁範囲外。診断済296の技術的事実を正式権限に変換しない。実正式source・SDK/依存・witnessの供給不足が残る現時点では、回答の要求も正式作業開始も行わない。

## 5. 保全／手戻りを減らす実務

旧public metadata tuple1,073 + feed2 + CLI5は今回の独立読取り記録、旧latest build assetは1,073内。将来（別許可）actual bytes・old signature trust pathを私的保全/verifyし、現在の旧release閲覧可という事実を切戻し成功と混同しない。repo切替前には最新公配布tupleを再取得し、旧repo名/redirectが新別IDへ解決後も旧CLIが安全に失敗することを含めて、旧配布を破壊しない方針を確認する。署名を新bytesへ移植しない。actual旧復旧tupleが未確定なら公開switchしない。

このPRは読取り実測と最後の決裁票だけ。実検証元本未供給、最終asset/正式ID/署名/実投影未達をHOLDに残す。
