# 旧主要28資産の復旧 manifest と独立署名検証入力

**復旧 manifest の直接入力 0/28 → 28/28（+28、実行0件）**。#1106 HEAD `54455be84a80911ef0fe53de262051e352c543ac` の実原物再hashを28件すべて再確認し、旧リポID・release ID・tag commit・asset ID・配布ファイル名・実際の長さ・SHA・公式locator・付随する署名入力を結んだ。原物は非公開保全のままとし、公開PRは manifest と手順だけ。凍結候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` は変更しない。

| 実証項目 | 結果 |
|---|---:|
| 復旧対象 manifest 行（独立再hash・同じ旧releaseの今のmetadata一致） | 28/28 |
| 旧repo ID/main HEAD、旧release ID/tag commitの再確認 | 2/2、3/3 |
| 旧Build SHA256SUMS、CLI SHA256SUMSの実原物との完全一致 | 20/20、4/4 |
| pg_statviz PG15–19の正味ZIP CRC・PACKAGE-INFO source/signer/run pin | 5/5 |
| 保存済みSigstore bundleのDSSE subject 名・実原物SHA-256 | 11/11（6異なるsubject） |
| bundle同梱されている未信頼leaf公開鍵でECDSA/SHA-256 DSSE署名の数学検算 | 11/11（改変した同payloadは11/11拒否） |
| SPDX predicateと別置きSPDX原物のJSON意味一致 | 5/5 |
| 未信頼証明書内のissuer/SAN/Signer/Source Git digest/repo numeric ID/ref/runner/buildConfig/run invocationの期待値一致 | 11/11 |
| 独立した真正な信頼根＋透明性ログ＋時刻・署名検証済み原物 | **0/28** |
| 全rollbackの実行・実証 | **0** |

最後の2行は上の部分検算の成功に置き換えない。証明書の公開鍵自体が信頼できることはまだ未証明。ローカル `gh 2.46.0` は `attestation` が unknown command、信頼rootも未供給。数学検算は既存 cryptography 50.0.0 の標準署名検証で行ったが、Fulcio chain、Rekor、trusted timestamp、WebPKI/TUFは未検証。11 bundleのtlog記録が存在する事実も信頼証明ではない。署名を新規発行しない。

署名対象の内訳は、5 ZIPのSLSAとSPDX（ZIPをsubjectとする2種ずつ）、1 feed SLSAで、**11検証入力・6異なる直接署名subject資産**。SPDXの5つの別ファイルは署名されたSPDX predicateとの比較対象であり、独立したファイル署名ではない。11 bundle自体も別の署名済みsubjectとして二重計上しない。CLI EXEはPE certificate directoryなし・この28件の中にCLI用Sigstore bundleなし。旧公開tagの実 `cli-release.yml` は、そのEXEの `cli-candidate.yml` によるattestationを検証してから公開する契約。すなわちCLIは**別途同じEXE digest用の真正attestation原本が必要**（ないと断定しない）。5 ancillary/checksum資産（Build checksum1、CLI license2/SPDX1/checksum1）はchecksum関係であり独立署名ではない。

## Muse向け：11保存済みbundleの検証入力、1 CLI別原本待ち

`manifest.json` の `museLocalBundleVerificationInputs` の11行はそのままコマンド引数の配列。公式asset IDs, 期待SHA, 期待predicate, owner/repo, exact signer workflow/digest, source ref/digest, issuer, numeric ID, run/attemptが行ごとに固定されている。保存済み原本から `<private-original:ID>` を同じ長さ・SHAで再hashしたprivate file pathに置換し、original filenameも保持する。原本・private path・proof原文は公開repoに転記しない。ZIP/EXEを実行しない。

Museの実測 `gh 2.108.0` で、事前に独立したTUF検証を経た真正なGitHub/Sigstore trust-rootを非公開で用意し、信頼できるルート由来のSHAと照合してから `<independently-authenticated-root-file>` に置換（旧 #605 のassetやbundle自体をtrust rootにしない）。`--custom-trusted-root` を省略しない。11行を順番に別々に実行して、終了値0の実JSON結果を保存。例（最初の1行、PG15とは別のfeed）:

```
gh attestation verify "<private-original:937688164>" --repo pgextwin/catalog --bundle "<private-original:937688172>" --custom-trusted-root "<independently-authenticated-root-file>" --signer-workflow pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml --signer-digest 5afd8cdade44b8c0fabb75f9d3aaac6d5740a994 --source-ref refs/heads/main --source-digest 5afd8cdade44b8c0fabb75f9d3aaac6d5740a994 --cert-oidc-issuer https://token.actions.githubusercontent.com --deny-self-hosted-runners --predicate-type https://slsa.dev/provenance/v1 --format json
```

Build 10行の source digest は `6409381944abd79f41359b91939bf2c169883f21`、signer digestは別の `01c62a8f2c4ef29354641733c11bea5a4072a805`。既存 [central verifier](https://github.com/pgextwin/build/blob/a58cd085a5cce82def87c232a51aadd900b5d687/scripts/verify-central-attestation-claims.py) と [SPDX比較器](https://github.com/pgextwin/build/blob/a58cd085a5cce82def87c232a51aadd900b5d687/scripts/verify-sbom-attestation.py) の正規post-cryptographic比較を緩めず、公式run metadata（50450283007 attempt1 success / 51698264157 attempt1 success）と実JSONの `verificationResult.statement`・証明書claimsを照合する。数値repo IDのみでなくissuer、signer SAN/URI/digest、source repo/digest/ref、GitHub-hosted、config URI/digest、run invocation、predicateとsubjectの実SHA、tlog/時刻検証が成立してからacceptedと扱う。Feedは [正規C# verifier](https://github.com/pgextwin/catalog/blob/69cebbe314d2f0ae44406d215c6184c30ded020b/dotnet/src/PgExtWin.Releases/SignedPublicCatalogFeed.cs) が要求する独立trust・固定SAN/issuer/repoID/ref・source digest・検証時刻・claim-only境界を保持し、feed署名を拡張ZIP全体の署名に代用しない。CLI別bundleは `museCliSeparateBundleVerificationInput` の exact EXE SHA と source tag、[旧公開契約](https://github.com/pgextwin/catalog/blob/5d909a6b0d92fc67667cc33db0d59a67b9266200/.github/workflows/cli-release.yml) に基づく。新規artifact bundle取得はMuseの別の正規供給手番、dot側では未取得。署名入力やproofの実値がない行は保留。

各返却receiptは、対象subject/bundle asset ID（CLI別bundleは原本SHAと取得元）、root SHA・独立確認の根拠、gh version、終了値、公式issuer/repo numeric ID/source/signer/workflow/run/attempt/predicate/subject SHAの一致、SPDX意味一致（該当時）、検証結果JSON SHAのみ。エラーは失敗/不足を区別し、実物不明を成功にしない。5 ZIPについては両predicateが真正verifyされて初めて1 subjectと数える。feed1とCLI1を別に扱う。

## 復旧手順の直接入力（未実行）

1. `oldRepositories` の旧数値ID/main HEAD（build 1405931353 / catalog 1405939279）と可視性、各 `releases` のexact tag commit、metadata全28行を実行直前に公式APIで再照合。3旧releaseは**immutable=false**。名前や転送、過去のhashだけでは現物を保証できない。差異があれば停止・個別審査。
2. 各assetは `assets` のcanonical filename, expected bytes/SHA, release/asset numeric ID, locatorへ結合して、保全原本を独立再hashする。上書き・再梱包・再署名・別物による代理・EXE実行はしない。旧Build/CLIのchecksumの順序と対象集合、SLSA/SPDX bundle対応、旧feedと同tag bundleを保持する。署名検証は上記別工程。旧全体1,080のうちこの28のみで、残り必須最小集合の別確認と所有者決裁を待つ。
3. 既存 [#1090](https://github.com/pgextwin/pgextwin-build-staging/pull/1090) の旧設定・保護・権限・Pagesと旧経路復旧手順、および [#844](https://github.com/pgextwin/pgextwin-build-staging/pull/844) の操作別承認・復旧担当／日時を事前に確認。個別許可の前にリポ操作、release再生成・署名・公開・上書きをしない。既存旧資産は保持されている限り変更しない。
4. 旧公開状態を変える別承認済み作業が実際に失敗し、復旧が必要になった時だけ、旧IDの既存repository・release/tag・assetsが元の経路で提供されることを上記manifestで独立readbackする。原本欠落やID違いは代理復旧せずSTOP。復旧後の真正署名、anonymous GET、旧CLI/feed/site route、設定の正規確認が全部そろって初めてその復旧結果を別receiptへ固定する。**今回実行なし・復旧成功なし**。

HOLD-OWN-01の5/6は維持（復旧manifest有形入力 +28のみ、信頼検証、全必須原本、復旧/操作別承認・A/B/C、Policy A正式採否、採用範囲、SPDX採否の明示が別）。正式0/296、NOTICE正式0/83、候補不変。変化した分子を他の分母に転用しない。
