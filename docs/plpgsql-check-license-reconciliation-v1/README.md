# plpgsql_check 2.12.1 fixed source / license metadata reconciliation (diagnostic only)

**診断296/296・修正待ち0・正式0/296を維持。** #591のplpgsql_check項目を原本に基づき独立照合した。旧F13のunsigned供給5版を実ZIPで検証したが、新build/dispatch/正式収録/公開/署名/mergeは行っていない。原LICENSE全文・README・SPDX原本・ZIP/DLLなどの転載はしない。本文とJSONは測定事実・メタデータ補正案のみ。

## 1. 実source pinとLICENSE

- `okbob/plpgsql_check` annotated tag **v2.12.1**, tag object `8496ea770fd235bf0d2c9a2970308d1ff7c2ff58` → exact commit `12c9e748218eac6c04a5dd57b4a6974826fbbf6d`。#456–459/#467の5個の診断pin、Run 50773243407 F13 producer manifest、旧供給5個のPACKAGE-INFO.json内のupstream tuple、本staging main宣言全て一致。SQL版2.12。
- upstream固定commitのLICENSE、staging `extensions/plpgsql_check/licenses/LICENSE`、F13 producer同pathは同一git blob `994f55c62ea0dfedfd915d1559f8f27d386d4989`、**1,333B SHA-256 `4a809aded5299bdab8903901a1a06bf1cafc6fec8bb4cd803b0389fc8333fe1f`**、元バイト一致。許諾本文はMIT形式の利用・改変・再配布許諾と著作権/許諾通知保持条件・無保証を含む。実README（59,479B SHA `8ac49e77a876e331da53be488942f29dfe4aae016094cb919ff6c56bd948e112`）にも同形式の許諾記載。
- 上流固定META.json（1,473B SHA `204e85cb92f7770cbf4a77e5268f2ba8b14bcfca43dcb3868d7fac77dc810126`）は `license: "bsd"` かつ provides.fileが旧SQL2.11。METAラベルは別のBSD-3-Clause許諾本文を提供していない。古い別フィールドもあることはラベル誤記の経緯/意図を断定するものではない。上流ソースsrc C/H 22ファイル全blobをpinと一致確認しlicense/copyright等の明示語を機械検索、別条件本文を示すヒット0。これは対象ファイルの限定的検査であり、全依存・法的権利の包括保証ではない。
- 現公開catalog main `69cebbe314d2f0ae44406d215c6184c30ded020b` の `identities/plpgsql_check.json` と `packages/plpgsql_check.json` 両方にMIT、既配布ポリシー distributionAllowed=true。これは既存識別情報であり、今回の正式配布承認を付与しない。
- 既存stagingおよび旧producerのmanifest（同blob）は `license.verifyAgainstUpstream=true`、LICENSE元パスを保持、zip memberにLICENSE/UPSTREAM-README.mdを宣言。root THIRD-PARTY-NOTICESは同LICENSEへリンク（元blob一致）。`verify-license-bytes.py` は固定sourceとpackaging元バイト一致を強制。別個のupstream NOTICEは宣言されていない。

## 2. 実package5/5比較

旧source supply Run 50773243407 attempt1 producer HEAD `9d1e1b28cca2c2acac199f08214824a9059f7bb1` のexact5版artifact metadataと、既存ローカルPG16/既承認public旧成果4版の原本実体を照合した。5/5 outer whole bytes+SHA+CRC、15/15 outer members、35/35 inner package membersの実hashをpinと突合し、SHA256SUMS 2/2×5、実DLL SHAとSPDX file checksum 5/5一致。計5個は供給archiveであり、#577 success-readback359には加算しない。新しく私的耐久保存済みとの主張もしない。

| PG | 元artifact ID | 実outer B/SHA先頭 | LICENSE・README | 実PACKAGE-INFO.txt | 実SBOM |
|---|---|---|---|---|---|
| 15 | 17425962586 | 131751 / 3dd0bb18a941c668… | 固定source元バイト一致 | BSD 3-Clause | SPDX software package/file NOASSERTION |
| 16 | 17424399363 | 132286 / a20d2d5cab85dfb2… | 固定source元バイト一致 | BSD 3-Clause | SPDX software package/file NOASSERTION |
| 17 | 17426001895 | 131804 / adfc3a7666710ebc… | 固定source元バイト一致 | BSD 3-Clause | SPDX software package/file NOASSERTION |
| 18 | 17425956316 | 132626 / 2a01ff216a26b42d… | 固定source元バイト一致 | BSD 3-Clause | SPDX software package/file NOASSERTION |
| 19 | 17426345642 | 133160 / bb5876ffbfe9d118… | 固定source元バイト一致 | BSD 3-Clause | SPDX software package/file NOASSERTION |

全5版のPACKAGE-INFO.txtは実際に **`License: BSD 3-Clause; see LICENSE`** と表示。これは元manifest `packaging.packageInfo[12]` の文言から来ている。PACKAGE-INFO.jsonはlicense/noticeフィールドをnested fieldにも持たず、upstream tupleは厳密に一致する。集計したmember一覧には独立NOTICEファイルが無く、LICENSE/UPSTREAM-README.mdの実許諾通知は5/5保持。実Syft1.54.1 SBOMは SPDX-2.3、software二packageの licenseConcluded/Declared とDLL file licenseConcluded/InfoInFiles はNOASSERTION。document dataLicense CC0-1.0 はSBOM文書のデータライセンスであり、拡張の許諾ではない。NOASSERTIONは未主張であって別の競合権利ではない。この5版の旧実SBOMは改変せず記録を保持する。全正確SHA/sizeは companion JSON。

## 3. 判定と実務閉鎖方針

**確認済み: ライセンス表示の不一致。別の実効BSD-3-Clause許諾本文を確認できない。現時点で新規owner前提質問を追加しない。** 固定LICENSE/READMEの明示許諾と既定catalog MITを維持する方向の実務補正候補を作る。これは専門的法的保証、authoritative upstream意図の確定、または正式配布許可ではない。

1. 最終候補rebase前に current manifest exact blob `f745bc047e13eaf82949e3c4b2cd5ce150b9d5e0` を照合。提案は `extensions/plpgsql_check/extension.json:/packaging/packageInfo/12` の BSD 3-Clause 表記のみ `License: MIT (see LICENSE)` に訂正し、別の説明文として upstream META.json の bsd label と LICENSE本文差を記録する。LICENSE/README原バイト、source/ref/commit/SQL、install三member、adapter/generator/診断期待値を変えない。上流META.jsonをこちらで変更しない。このPRではproduct manifestを変更せず、正確な値を提案記録にとどめた。
2. ZIP/包材metadata差のみなら同版実最終install roster・実SDK/依存が採用時と元バイト同一であることを確認して既診断へ結合。新しい正規ZIP・package metadata・checksums/新SBOMを作る段階でだけ正しい表記を検証する。既存過去artifactのSHA/包材/providerを置き換えず、同一性未証明ならHOLD。
3. SBOM generator `scripts/generate-sbom.ps1` は実ZIP Syft scanでSPDX2.3生成、ライセンス強制上書きなし。実scanのNOASSERTIONを推測でMITへ変えない。必要なら、レビュー済みのsource-level MIT結論と元LICENSE SHA・META差を別メタデータで明示し、正式SBOM enrichment契約を別途検討する。未証明のfile metadataを勝手に書換えない。CC0 document dataLicense不変。
4. THIRD-PARTY-NOTICESの元LICENSE参照、内包LICENSE/README bytesを元と照合。追加NOTICEを要する依存が確定した場合には該当由来と実memberを再照合し、包装者注記と upstream notice実文書を混同しない。
5. 上流に将来METAの意図したSPDX表記を確認する場合の質問準備のみ。連絡はしていない。権利者の明確な矛盾する許諾、新規実依存の異なる条件、または原本不一致が出れば当該5正式枠だけを止め、ownerに対応を確認する。単なる旧生成ラベルの誤記として進められる範囲は実務で処理し、Q3C採用方針の明示owner判断未確認（#591）とは区別する。

診断296/296・正式0/296、実診断変更なし。これ以上のCI/正式操作を本PRで求めない。
