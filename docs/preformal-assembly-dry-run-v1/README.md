# Private formal integration dry-run — source-only, NO-GO for formal binding

**診断296/296・失敗修正待ち0・正式0/296。** このPRは、供給到着前に実行可能な、既存私的4候補の実ソース積層と切戻し検証。実buildやworkflowを作成・dispatchせず、private原本／候補tree／資格情報／生成pkg／raw failure本文は公開しない。#592の45単一枠dispatch入力準備と役割が異なる。正式main、feed、assets、署名、公開、マージ、改名、visibility変更、課金を行わない。

## 1. 事前予行の実測

既存private build/catalog/site/profileのtracked sourceをread-onlyで扱った。実tracked fileは483/68/6/2＝559件。Git index/working treeのsource候補を読み、HEADだけでprivate候補を代用しない。buildの親HEADは公開stagingの固定歴史base（新正式repo IDではない）。選択した公開donorは実Git blob、raw SHA-256、byte size再照合72/72。

| 層 | donor HEAD（完全値は lock） | 実選択数 | 手順 |
|---|---|---:|---|
| #584 | b7c02ec6 | 53 | 53/53現private preimageと一致。原本選択を適用 |
| #585 | 1142e11c | 8 | RUM / pg_tle 2 adapter、各patch/lock、共通helper |
| #587 | d9b28da6 | 4 | #585の上にstack。pg_tleの#584 manifestにtoolchain追加後の正本を選択。共有runnerはprivateの5 exact anchorsのみ |
| #594 | a530099f | 7 | #587の上にstack。HTTP/hintの4 pathは#584選択後のlocal-intake版を選択、共有runnerは追加5 exact anchorsのみ、2 helperを追加 |
| #593 | ee4fe9a6 | 1 | `plpgsql_check/extension.json`のpackaging.packageInfo[12]の旧ラベル1箇所のみ元blob同一・可逆補正。元LICENSE/README、API、SQL、source pin、old SBOMを改変しない |

72 donor observations − 6重複 = **66 unique source paths** + #593のmetadata candidate 1 = **67 unique**。67/67実bytesをメモリ上のworking copyにのみ反映し、実disk changes=0。共有runnerはpublic sourceの前後像も2/2照合（計10 anchorsと逆差分）、private `DEPENDENCY_RUNTIME_HOLD` と既存license gateを温存。#584または各historical diagnostic branchの一括mergeはしない。#586, #589, #590の比較・回収補助scriptと他文書はinstall memberではない。#577の診断採用台帳や保全記録自体をruntime/正式包材として追加しない。

- Build/catalogの実296 slot keys × 各8共通fields（PG major/version、source/host、version/ref/commit、recipe kind）＝**2,368/2,368**一致。63 extension keys、PG15–19=59/61/61/62/53、重複0。実manifest source pin/major/arch/recipe kindの296/296も照合。
- 旧rosterの296/296 manifest digest一致に着目し、67 path積層後の新manifest SHAを全296 rowでメモリ上再計算。**90 rowは旧digestから変化**（manifest identityの再固定が必要）。90はbuildやruntimeの追加件数ではない。manifest SHAは実効recipe SHAではなく、最終生成物/SDK/依存/NOTICEとの実結合はまだ0。
- 既存catalogはreleaseEligible=false、296/296 assetSHA256=null。旧sourceMatrixSHA256は別の歴史的入力証跡のpin、現roster hashと同一と仮定しない。変更後のfinal catalog/CLI/site/profileを生成したと主張しない。
- 負例4/4拒否（donor欠落、異なる実donor bytes、shared anchor drift、metadata旧値drift）。正例1件と負例4件で、各処理前後のprivate四worktreeの全559 tracked filesのdigest roster同一。**メモリだけを破棄**し、reset/restore/rm、worktree checkout、Git index mutation、pushは一切なし。これはソース積層手段の成立のみであり、Windows build/ACL/network/cleanup、release rollback実測ではない。

### Slot identity component correction (stacked, existing scope only)

The original dry-run `validate_rosters` counted 296 slot keys and compared the eight common fields but could also accept malformed private schemas/lanes, numerically coerced majors, grouped catalog package duplicates or empty package groups, equal but wrong PG minors, non-integer/duplicate manifest majors, non-string pins and non-finite JSON. These 15 incorrect static-acceptance cases were reproduced against in-memory copies of the actual existing 296-slot private source plan and catalog. The review now binds the existing private schema/lane, exact integer-major and string-pin wire types, one nonempty catalog package per existing extension ID, exact PG minor from the existing Build PG metadata, and the existing exact manifest major set membership (with unique integer entries). The archive-only metadata row remains untouched; package/target order need not match; existing PG15 pgsentinel variant and all 296 normal slots remain accepted. No new approval, release, runtime or external prerequisite is introduced. Source selection lock, the 72 donor/pinned preimage inputs, shared runner anchors, materialization, and rollback semantics are unchanged.

New read-only regression `python3 -B docs/preformal-assembly-dry-run-v1/test-assembly-rosters.py --candidate-root <PRIVATE_FOUR_SOURCE_ROOT>` checks 15 corrected rejections + 10 previous rejection cases + 3 normal roster cases + exact four-worktree invariance. Add `--prior-script <EXACT_596_SCRIPT>` to reproduce the old 15/15 false static PASS and unchanged normal/negative behavior; add `--layer-source-root <PRIVATE_EXACT_PUBLIC_DONOR_EXPORT>` for the existing real source-overlay replay. Executed with the actual retained four candidates (559 tracked files) and all 72 exact previously selected public donor blobs (508,195 bytes, raw identity rechecked). Old/new full summary matched: 67 selected source paths, 296 slot keys / 63 extensions, 2,368 common fields, 296 manifest rows, 90 manifest digest changes; four worktrees unchanged. Fixed total 30/30, old reproduction/regression 29/29 (including 15 actual false static PASS). This is an assembly-component correction for HOLD-IMPL-03 / HOLD-DATA-02, not closure of any true blocker. Actual final outputs, host, integration/adoption and formal binding remain zero; all six true blockers still HOLD.

## 2. 再現用 dry-run（私的ホスト、無変更）

`assembly-source-lock.json` は実公開donorのlayer別 exact head / relative path / git blob / raw SHA-256 / bytes / 先行preimage、共有runnerの公開exact anchors、および#593の旧ラベル補正条件を固定。実private candidate bytesやtree全roster/資格情報は含めない。実host pathは供給時に決まる。#594までを一括mergeするためのpatchではない。

1. 許可済み私的4候補 directory（`build/`, `catalog/`, `site/`, `profile/`）を読取権限のみにして、その元treeは触らない。別のアクセス制限されたlocal directoryに、既に認められている公開staging donorの**exact blob**を `<PR番号>/<relative path>` の形で置く。古い実行結果原本やprivate treeをpublic repoへ転送しない。
2. 実donor HEAD・lock自身のSHA/出所を確認した後、次を実行（実pathはprivateのみ）。スクリプトはGitのread-only ls-files/show/rev-parseと通常ファイルのread以外の操作をせず、write/checkout/commit/dispatch機能を持たない。

   `python3 -B scripts/verify-private-formal-assembly-dry-run.py --candidate-root <PRIVATE_FOUR_SOURCE_ROOT> --layer-source-root <PRIVATE_EXACT_PUBLIC_DONOR_EXPORT> --lock docs/preformal-assembly-dry-run-v1/assembly-source-lock.json`

3. `STATIC_ASSEMBLY_PLAN_PASS_FORMAL_HOLD` はsource layerの正しい積層とcatalog key整合の意味のみ。合格でも正式GOではない。元private candidateのcheckoutが既作業により変化しているなら、expected preimage mismatchで停止し、その変更の出所と決裁を再確認する。旧hashを書換えて通さない。元4tree実digestは前後同一を確認する。
4. 失敗時 `HOLD_NOT_RUN`。着手済みのメモリ候補を破棄、元branch/asset/registry/署名は変更しない。個別の原因を直した後に新しいcandidateとして最初から検証。任意の既存fileを削除したりresetする手順は不要。今回actual testは上記のcore関数へ実公開donor bytesを供給した同じroutineで行い、filesystem上の導出candidateは作成していない。

## 3. 読取り予行が合格しても残る正式結合ゲート

| Gate | 根拠・判定 | 合格しないときの切戻し |
|---|---|---|
| G0 保存・採用証拠の固定 | #577最新4bb7483f：期限cohort360=359保全+1 superseded不要・未取得（#460）、fail raw7別HOLD。採用は実PR/HEAD/Run/attempt/receipt digest/真正票/実diag範囲/除外/extension+slot付きで296行、latest successだけでは不可。#455旧installed SHAと実owned loaded DLLは別。 | 元診断数量は下げず、欠落または不整合行だけの正式joinをHOLD。破棄不要・raw GETなし。 |
| G1 実source候補 | 今回source layer 67/67、catalog 296 keys、pin照合合格。ただしprivate実物化・effective recipe SHAの再計算・全SDK/toolchain/member/依存/NOTICE/source closureは未確定。#594のtrusted host actual local inputは未入場。Q3C六controlは次段。 | 元private sourceを固定して派生候補を隔離。共有runnerはanchorのみ、別lane変更の競合は再レビュー。final authority IDs/clean repo source historyまだ未確定。 |
| G2 実供給・単一枠生成 | #592 45 priority frames、実build-first候補37＋consumer8。29生成差分、20 central provider edges/8 selected SDK edges、83 NOTICE source closureは単位が不同。正しいprivate path・真正SDK/toolchain・固定原本・信頼Windows hostと隔離、owner/Museの各fresh実票を受けて別承認diagnostic実行。正式packageの生成・署名ではない。 | fresh Capsule invalid、host/SDK/元版不一致、dependency/runtime guardは前段でHOLD、scope同一証跡がなければ新Run要求ゼロ。既補完/陰性対照を新成功にしない。 |
| G3 実出力同一性 | #586 final実出力29枠比較0/29、#590 final edges0/28、#589 roaring actual owned loaded DLL witness0/5/旧HTTP4原本未回復。実DLL/SQL/control roster、provider payload/SDK byte+actual use、source/notice/patch/recipe、package+runtime evidenceを正しい同版で結合。material changeのときだけ既承認bounded recheck。旧HTTP失効原本代替は新真正証跡であり旧artifact recuperationではない。 | 変化・欠落slotと伝播するconsumerのみ隔離。#592条件で必要な同版実診断を別承認、広範な別版rerun不要。 |
| G4 LICENSE/NOTICE包材 | Q3C: Muse報告のowner 2026-12-25 16:08 JST「GPL条件を満たして収録、対応ソース方式agy設計」。**採用方針の承認待ち解消**。#582の条件付き対応ソース設計（案A）で技術準備を進めるが、六controlの実装・各PGの実SOURCES ZIP／生成元／再build説明／LICENSE/NOTICE／署名feed整合は未証明。#593 plpgsql_checkの元LICENSE/README保持＋旧label correction、実Syft scanのNOASSERTIONも推測MIT上書きしない。正式包材/SBOM/notice一致を検収。 | Q3C5版の実対応ソース不足・新権利矛盾またはplpgsql_check5版の正式包材不一致は該当正式枠だけHOLD。owner採用方針を再質問しないが正式公開承認は別。 |
| G5 四候補投影 | 実新clean build/catalog IDs、actual formal package closure・adopted Asset ID/hash/size/SBOM/provenance/license/packagingRevision・版別scope注記が一致してからregistry-v1→CLI/website/profile同一projection。既定external routeとnoncatalog29/pending54を中央296へ混入しない。CLI v1 list/download/verifyの契約と実検証、install plan/applyを未検証に正式昇格しない。 | 新候補は無配布・public feed不変更。map/parity不整合を直し、exact final source/manifestを再固定。旧署名済みfeedと旧assetを改変しない。 |
| G6 最終承認・署名・公開 | 明示の別承認を受けた後だけ。正式main/new IDs/asset ZIP/payload・署名/attestation・feed/fixed-root・catalog/CLI/siteを真正で一致させる。現在は承認なし、正式0/296。 | 許可前は一切実行なし。将来許可された時も旧known-good repository/immutable signed feed+root+asset tupleを保全し、切替前に候補の整合を完了。 |

Q3C六controlの実作業は#582に記載：literal bytes gitattributes、正式route workflow、root notice、adapter/manifest、trusted host postfinalize hook、corresponding-source generator。**このPRではどれも実装済み・正式GOと扱わない**。既private runnerの依存HOLDを消すこともない。#593の旧Q3C未確認記載と#591の旧WinFlex限定/旧判断時点は今回の訂正で正規化し、過去PR・証拠を変更しない。

## 4. 将来の切替前 rollback 予行（まだ未実施／別承認）

正式releaseを始める前に、読み取り専用のbaseline record（旧公開状態、旧repo ID/ref、旧immutable release assetとraw SHA、既有効署名feed/root/key ID、旧CLI/site route）を私的に固定。新clean repositoriesと発行物は前半で相互に無配布のcandidateとして準備し、release/rename/visibility変更/delete/料金操作は承認なしに行わない。配布開始前に新候補全体とrollback tupleの整合を静的に確認する。

- **切替前の失敗:** 旧状態に外部変更がないため実rollback不要。失敗したderived candidateの採用を止め、隔離保存して再作成。生成/署名物の再利用は全raw identityが同一の場合のみ。
- **将来の承認済切替中の失敗:** 事前に記録した旧完全tupleが今も取得・署名verify可能で、切替担当者の権限・手順が明確な場合のみ、別途承認されたatomic/CASに相当する公開pointerの切戻しを検討。古い署名を新bytesへ付け替えたり、release assetsを削除・置換・force-pushしない。単一の無署名fallbackや混在epochを出さない。旧tupleが不完全なら人手介入HOLD、公開を続けない。新旧両経路でidentity/canonical feed/CLI verify/site projectionを独立読戻しした記録を残す。
- **対象別保持:** build/catalog-new-ID、profile/site、CLI Release/PGXN 等はそれぞれ別の実外部状態を持つ。rollback可能性は実操作ごとの権限・整合で証明する。今回のin-memory rollback成功を外部切替の実測と混同しない。

本PRは予行ソース・実測集計・供給後の手順のみ。新しいCI workflowを用意しない。dispatchは不要かつ禁止。
