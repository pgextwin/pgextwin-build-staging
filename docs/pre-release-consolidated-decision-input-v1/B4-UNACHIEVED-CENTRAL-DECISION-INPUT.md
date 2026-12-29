# グループ B4 中央実測未達成（`wrappers` / `vectorscale`）正式収録判断用 直接入力

- **作成・最終実測同期日**: `2026-12-29`（`12:33 JST` `#1895` HEAD `0dac7ad3`・`vectorscale` Run `52439587391` 最終整合反映済み）
- **位置づけ**: 公開直前一括判断入力のうち、中央実測が未達成のまま残っている `wrappers`・`vectorscale`（2件）について、**未達成のまま正確に扱い、正式収録判断時にオーナーが選択・即適用できる直接入力**を整備したもの（未達成を正確に判断可能にした件数: **`2` 件**。**達成件数・成功件数には一切数えない**）。
- **dot 担当作業との非重複**: dot 側で継続中の `pg_jsonschema` `#1896` 配線・`wrappers`（PR `#1897`）・`vectorscale`（PR `#1898`）修正、`pg_statsinfo` `#1857` 緑化、C1 機能保証とは重複せず、コード修正・再実行（`workflow_dispatch`）は行わない。なお `pg_graphql`（PR `#1888` HEAD `ee4a4248`）は Run `52436396402`（Artifact `18110121322`）で `completed/success` を確認済み（候補アダプタ境界まで計上可、`formalPackageReady=false` のため親分子不変）。
- **ステータス**: ドラフト（**未正式収録・未公開・未署名・未マージ・上流未送信・未 dispatch**）。親分子（グループB `14/26`・B4 `0/5`・B4 中央実測達成 `2/4`・`pg_statsinfo` `0/1`・C1 `0/3`・グループA `0/3`・`odbc_fdw` `0/1`・非収録ページ分類 `0/1`・対応中一覧 `0/1`）はいずれも不変。`pgagent` の `out-of-scope` 移行要否は正式収録確定後の一括反映時の確認事項のまま変更しない。

---

## 1. `wrappers`（未達成・判断待ち）

### (1) 何が未達成か
- **PG18 中央アダプタ実測および完全中央パッケージ検証が未達成**（`adapterConnectionPassed=false`, `completeCentralPackageVerified=false`）。
- 過去中央アダプタ Run 3件（`52429660963`/`52431690297`/`52433925898`）が `completed / failure`。後続 PR `#1897` Run `52436587459`（HEAD `0b2930e0`）は指示時 `in_progress` → `12:07:29 JST` 実測で `completed / success`（Artifact `18110825533`、`adapterConnectionPassed=true`）となったが、**`completeCentralPackageVerified=false`・`adapter.centralRuntimeReady=false`・`aggregateNoticeOriginalSupplied=false`** のため完全中央パッケージ検証は未達成のまま。
- あわせて、正式収録対象の feature スコープ選択（`formalFeatureScopeSelected=false`）および包括集約 NOTICE 原本の供給（`aggregateNoticeOriginalSupplied=false`）も未確定。

### (2) 失敗の実測根拠（確認済み範囲）
- **失敗 Run #1**: Run `52429660963`（job `162185688697` `probe`、`status=completed` / `conclusion=failure`）
  - Workflow: `wrappers Windows candidate probe (PG18 x64)`
  - Branch / HEAD: `candidate/wrappers-pg18-central-adapter-v1` / `d035f043d2593a7123950a1773d590b0c9598216`
  - 実行時刻（UTC）: `2026-12-29T02:00:46Z` ～ `2026-12-29T02:02:15Z`
  - 失敗ステップ: Step 4 `Execute one PG18 Auth0 central adapter diagnostic`（`failure`）
  - Artifact: `18107190603`（`wrappers-pg18-central-receipt`, `622` B, sha256 `277b7f1f3ce3695e0918e16fa1aa70c4a55b395614768fd32637e852c4fec4e9`）→ `wrappers-central-receipt.json`（`767` B）
  - Receipt 実測値: `stage="K4-source-verify"`, `failure="python exit 1"`, `adapterConnectionPassed=false`, `completeCentralPackageVerified=false`, `aggregateNoticeOriginalSupplied=false`, `cleanup=true`, `pgVersion="PostgreSQL 18.7"`, `feature="auth0_fdw"`, `sourceCommit="1f5b3f6905bd5b2c5d0299957c374994297cf373"`, `buildHead="93f49fe5102a19fe524049d520467feab73571eb"`
- **失敗 Run #2（後続失敗）**: Run `52431690297`（job `162192522651` `probe`、`status=completed` / `conclusion=failure`）
  - Branch / HEAD: `candidate/wrappers-pg18-central-adapter-v1` / `e42e49ecf77d4df7b94d8e74cd0db3a112cc60ce`
  - 失敗ステップ: Step 4 `Execute one PG18 Auth0 central adapter diagnostic`（`failure`）
  - Artifact: `18107048451`（`wrappers-pg18-central-receipt`, `631` B, sha256 `00680365bfc415c8c4ce2bb06f4cc3bf09dfa8e6bdfcbefab1609c9977459794`）→ `wrappers-central-receipt.json`（`792` B）
  - Receipt 実測値: `k4SourceLicenses=3` 通過後に `stage="central-adapter"`, `failure="python exit 1"`, `adapterConnectionPassed=false`, `completeCentralPackageVerified=false`, `aggregateNoticeOriginalSupplied=false`, `cleanup=true`
- **失敗 Run #3（最新確定・PR `#1897`）**: Run `52433925898`（job `162200100602` `probe`、`status=completed` / `conclusion=failure`、`2026-12-29T02:49:08Z` 完了）
  - Branch / HEAD: `candidate/wrappers-pg18-central-adapter-v1` / `ecb2cbb1cfd8cd161d39a1b7200d4829b9d3663c`
  - 失敗ステップ: Step 4 `Execute one PG18 Auth0 central adapter diagnostic`（`failure`）
  - Artifact: `18107399309`（`wrappers-pg18-central-receipt`, `632` B, sha256 `eb9c1939b6059c3d5b869e7fd05079496882ac9de33a94dfda3deefd31a778e3`）→ `wrappers-central-receipt.json`
  - Receipt 実測値: `k4SourceLicenses=3` 通過後に `stage="central-adapter"`, `failure="python exit 1"`, `adapterConnectionPassed=false`, `completeCentralPackageVerified=false`, `aggregateNoticeOriginalSupplied=false`, `cleanup=true`。未達成のまま記録し、達成に数えない。
- **未確認項目（推測で埋めない）**:
  - Run `52429660963`・`52431690297`・`52433925898` の `python exit 1` の詳細トレースバックおよび根本原因（dot 側修正担当領域のため未確認）。

### (3) 達成扱いにできない理由
- 既存の緑 Run（`#1876` Run `52418443528` PG18 `auth0_fdw` 機能プローブ 21/21 PASS、`#1884` PG15 Run `52374616587`・PG16 Run `52374610474` 基本プローブ PASS および静的中央契約）は個別プローブ／静的契約であり、中央ビルド経路を通した PG18 中央アダプタ実測（`adapterConnectionPassed=true`）と完全パッケージ検証（`completeCentralPackageVerified=true`）の代替にはならない。
- 完了済み中央アダプタ Run 3件（`52429660963`・`52431690297`・`52433925898`）がいずれも `completed / failure` であり、検収済み中央実測 receipt が存在しない。
- さらに、`formalFeatureScopeSelected=false`・`aggregateNoticeOriginalSupplied=false` が未解消である。

### (4) 正式収録判断時にオーナーが選べる選択肢と影響

| 選択肢 | 判断内容 | 公開バッチ・件数・他作業への影響 |
|---|---|---|
| **選択肢 A: 見送り（今回公開バッチ対象外）** | 今回バッチの正式収録を見送り、未収録のまま維持する | 今回公開バッチのスケジュールをブロックしない。`wrappers` は `not-included.json` 30件外の候補のため、非収録30件の4分類・対応中一覧件数は不変。グループB 正式収録分子にも加算しない。 |
| **選択肢 B: 再実測待ち（公開直前バッチ内で結果確定待ち）** | dot `#1897`（Run `52433925898` 等）の緑化・receipt 検収を待ってから今回バッチでの収録可否を再判断する | 検収完了まで `wrappers` の収録判断が保留となり、公開一括確定を待つ場合は公開時刻が後ろ倒しになる。緑化後も `formalFeatureScopeSelected` と NOTICE 原本の確定が別途必要。 |
| **選択肢 C: 条件付き保留（次バッチ送り）** | 今回公開バッチは先行確定し、「中央アダプタ緑化（`adapterConnectionPassed=true`）＋feature スコープ確定＋NOTICE 原本供給」を条件に次バッチ候補として保留する | 今回公開バッチは遅延しない。未収録のまま維持し、非収録30件・対応中一覧件数は不変（オーナーが明示指定しない限り `not-included.json` へ自動追加しない）。 |

### (5) 判断後に即適用できる入力（反映先・文言案・確認手順）
- **反映先**:
  - 判断台帳: `pgextwin/pgextwin-build-staging#1889` 内 `docs/pre-release-consolidated-decision-input-v1/OWNER-DECISION-SUMMARY.md` および `owner-decision-summary-integrated.json` の `wrappers` 判断欄。
  - `pgextwin/catalog` 側: 選択肢 A/B/C いずれも未収録維持のため、`registry/current.json`・`site/data/not-included.json`・`site/data/in-progress-candidate.json` の変更不要（オーナーが明示的に非収録一覧への新規掲載を指示した場合のみ個別追加）。
- **判断記録用文言案（選択に応じて1つを採用）**:
  - 選択肢 A: `wrappers: 今回公開バッチは見送り（PG18 中央アダプタ実測未達成: Run 52429660963 / 52431690297 / 52433925898 いずれも completed/failure、feature スコープ・包括集約 NOTICE 未確定）。非収録30件外のまま維持。`
  - 選択肢 B: `wrappers: 再実測待ち（dot #1897 Run 52433925898 等の緑化・receipt 検収、および feature スコープ・NOTICE 原本確定後に再判断）。現時点は未達成・未収録。`
  - 選択肢 C: `wrappers: 条件付き保留（今回バッチは未収録で先行。中央アダプタ緑化 receipt 検収・feature スコープ確定・NOTICE 原本供給を次バッチ昇格条件として記録）。`
- **適用後の確認手順**:
  1. `python3 docs/pre-release-consolidated-decision-input-v1/verify_b4_decision_evidence_delta.py`
  2. `python3 docs/pre-release-consolidated-decision-input-v1/verify_owner_decision_summary_integrated.py`
  3. `python3 docs/pre-release-consolidated-decision-input-v1/test_pre_release_consolidated_decision_input.py`
  4. `wrappers` が未達成のまま成功件数へ混入していないこと、および `catalog` 側 `central=63`・`nonIncluded=30` に意図しない差分がないことを確認する。

---

## 2. `vectorscale`（未達成・判断待ち）

### (1) 何が未達成か
- **PG18 中央ネイティブ実測（中央アダプタ経路での `success=true` かつ receipt 検収）が未達成**。
- 過去中央ネイティブ Run 2件（`52429666400` および PR `#1898` 旧 Run `52433379047` HEAD `a8af302a`）は `completed / failure`。後続 PR `#1898` HEAD `4c9ec1ecc00baa52e461fb0871833e390fe07158` の新 Run **`52439587391`**（job `162219043218`, `2026-12-29T03:29:12Z` 完了）が **`completed / success`**（Artifact `18109704988`）となり、候補中央 probe・`#1859` lock 一致・機能保証 `19/19`・`centralResolverUsed=true`（`72/72` install / `95/95` zip）を通過。**ただし `candidateOnly=true`・`formalInclusion=false`・`signature=false`・`centralContract.formalPackageReady=false`・`persistentAggregateSupplied=false`・`historicalAggregateNoticeMatch=false`・`distributedClosureApproved=false`・`notices.candidatePolicyOnly=true`、かつ `#1895`（HEAD `0dac7ad3`）へ未反映のため、親分子には計上しない（`counted_in_parent_numerator=false`、親分子 B `14/26`・B4 `0/5`・`#1895` 検収 `2/4` は不変）**。

### (2) 失敗の実測根拠（確認済み範囲）
- **失敗 Run**: Run `52429666400`（job `162194762093` `probe`、`status=completed` / `conclusion=failure`）
  - Workflow: `vectorscale Windows candidate probe (PG18 x64)`
  - Branch / HEAD: `candidate/vectorscale-central-native-pg18-v1` / `6d4674796abec9371fdb5d04061059dde59c24af`
  - 実行時刻（UTC）: `2026-12-29T02:00:49Z` ～ `2026-12-29T02:21:52Z`
  - 失敗ステップ: Step 4 `Execute one PG18 x64 candidate frame`（`failure`）
  - Artifact: `18107223297`（`vectorscale-pg18-receipt`, `438` B, sha256 `4cab1cc7c91a543c17482187d7fc3bbaa18e940bfab9987549073bf6bcc31546`）→ `candidate-probe-receipt.json`（`437` B）
  - Receipt 実測値: `stage="central-adapter"`, `success=false`, `failure="python.exe exit 1"`, `formalInclusion=false`, `signature=false`, `zip=null`, `cleanup=true`, `pgVersion="PostgreSQL 18.7"`, `sourceCommit="9d9851ce9966f01cdbbdc80e510d4938e3cd26bf"`
- **失敗 Run #2（最新確定・PR `#1898`）**: Run `52433379047`（job `162208713125` `probe`、`status=completed` / `conclusion=failure`、`2026-12-29T03:04:39Z` 完了）
  - Branch / HEAD: `candidate/vectorscale-central-native-pg18-v1` / `a8af302aef0c4e24c78f1a5112a0d0d2583b0311`
  - 失敗ステップ: Step 4 `Execute one PG18 x64 candidate frame`（`failure`）
  - Artifact: `18110595492`（`vectorscale-pg18-receipt`, `464` B, sha256 `784e315b89d48a177142ff02f0456bca3c337ddf7a1304a889c25ab1b62eb224`）→ `candidate-probe-receipt.json`（`480` B）
  - Receipt 実測値: `stage="central-adapter"`, `success=false`, `failure="generated lock differs from exact historical #1859 inventory"`, `zip=null`, `cleanup=true`。未達成のまま記録し、達成に数えない。
- **原因切り分け（Run `52433379047` 一次証拠照合・内部入力 `0/1 → 1/1`、`counted_in_parent_numerator=false` 維持）**:
  - **失敗箇所（実測）**: `candidate/vectorscale-central-win32/adapter.ps1:85`（`stage="central-adapter"`、内部 `dependency-resolution` 段階。`stage="build"`・配置・スモーク段階には未到達）。
  - **期待値（historical `#1859` inventory, HEAD `e0bed2e866a51560229e01d9149b02e7950dc4aa`, `inventoryBlob: f7975f6e9a70c32baac502809122a3575d77fe15`）vs 実行ログ**:
    - `adapter-input.json` は `lockMode="generate-and-freeze-in-run"` で実行時に `cargo generate-lockfile` を実行（ログ: `Locking 304 packages to latest compatible versions`、ワークスペース内 2 件を含め `[[package]]` 計 `306` 件）。
    - **`adapter.ps1:84` のパッケージ総数チェック（`expectedLockPackages=306`）は通過**した一方、**`adapter.ps1:85` の SHA-256（期待 `d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e`）またはバイト長（期待 `72935` B）の完全一致チェックで例外送出**。
  - **差分の種類（実測範囲）**: パッケージ数不一致や配置差・ビルド失敗ではなく、**動的生成 `Cargo.lock` の SHA-256／バイト長不一致**。生成された `Cargo.lock` 本体の実測 SHA-256・バイト長および個別クレート版差・改行差はログ・receipt に未出力（スクラッチ削除、`zip=null`）のため**未確認**。
  - **論点切り分け**:
    - **dot 側の実装修正で解消すべき論点（`#1898` 側、本作業は非介入）**: `generate-and-freeze-in-run` による crates.io 動的解決と `#1859` 固定ハッシュ完全一致要求の矛盾解消（固定 `Cargo.lock` 持込または生成 lock＋NOTICE 棚卸しの同期、不一致時の実測値出力）。
    - **判断入力側で未達として保持すべき論点（`#1889` 側）**: `vectorscale` は未達成のまま維持し、`counted_in_parent_numerator=false`・`countedAsSuccess=false` を保持（親分子 グループB候補 `14/26`・B4 `0/5`・B4 中央実測 `2/4` は不変）。仮に再実測が緑化しても、固定 `Cargo.lock` 正式運用方針と恒久集約 NOTICE（`persistentAggregateSupplied=false`）のオーナー承認が別途必要。
- **未確認項目（推測で埋めない）**:
  - Run `52429666400` の `python.exe exit 1` の詳細トレースバック（dot 側修正担当領域のため未確認）。
  - Run `52433379047` で生成された `Cargo.lock` の実測 SHA-256・バイト長・個別クレート差分（スクラッチ削除・未出力のため未確認）。

### (3) 達成扱いにできない理由
- 既存の緑 Run（`#1874` Run `52412324972` PG18 機能プローブ 19/19 PASS および `#1887` 静的中央契約）は個別機能プローブ／静的契約であり、中央アダプタ経路を通した PG18 ネイティブ実測（`stage="central-adapter"` 通過・`success=true`）の代替にはならない。
- 完了済み中央実測 Run 2件（`52429666400`・`52433379047`）がいずれも `completed / failure`（`success=false`, `zip=null`）であり、検収済み中央実測 receipt が存在しない。

### (4) 正式収録判断時にオーナーが選べる選択肢と影響

| 選択肢 | 判断内容 | 公開バッチ・件数・他作業への影響 |
|---|---|---|
| **選択肢 A: 見送り（今回公開バッチ対象外）** | 今回バッチの正式収録を見送り、未収録のまま維持する | 今回公開バッチのスケジュールをブロックしない。`vectorscale` は `not-included.json` 30件外の候補のため、非収録30件の4分類・対応中一覧件数は不変。グループB 正式収録分子にも加算しない。 |
| **選択肢 B: 再実測待ち（公開直前バッチ内で結果確定待ち）** | dot `#1898`（Run `52433379047` 等）の緑化・receipt 検収を待ってから今回バッチでの収録可否を再判断する | 検収完了まで `vectorscale` の収録判断が保留となり、公開一括確定を待つ場合は公開時刻が後ろ倒しになる。 |
| **選択肢 C: 条件付き保留（次バッチ送り）** | 今回公開バッチは先行確定し、「PG18 中央アダプタ経路の緑化（`success=true`）＋receipt 検収」を条件に次バッチ候補として保留する | 今回公開バッチは遅延しない。未収録のまま維持し、非収録30件・対応中一覧件数は不変（オーナーが明示指定しない限り `not-included.json` へ自動追加しない）。 |

### (5) 判断後に即適用できる入力（反映先・文言案・確認手順）
- **反映先**:
  - 判断台帳: `pgextwin/pgextwin-build-staging#1889` 内 `docs/pre-release-consolidated-decision-input-v1/OWNER-DECISION-SUMMARY.md` および `owner-decision-summary-integrated.json` の `vectorscale` 判断欄。
  - `pgextwin/catalog` 側: 選択肢 A/B/C いずれも未収録維持のため、`registry/current.json`・`site/data/not-included.json`・`site/data/in-progress-candidate.json` の変更不要（オーナーが明示的に非収録一覧への新規掲載を指示した場合のみ個別追加）。
- **判断記録用文言案（選択に応じて1つを採用）**:
  - 選択肢 A: `vectorscale: 今回公開バッチは見送り（PG18 中央ネイティブ実測未達成: Run 52429666400 failure、Run 52433379047 queued で結果未確定）。非収録30件外のまま維持。`
  - 選択肢 B: `vectorscale: 再実測待ち（dot #1898 Run 52433379047 等の緑化・receipt 検収後に再判断）。現時点は未達成・未収録。`
  - 選択肢 C: `vectorscale: 条件付き保留（今回バッチは未収録で先行。PG18 中央アダプタ緑化および receipt 検収を次バッチ昇格条件として記録）。`
- **適用後の確認手順**:
  1. `python3 docs/pre-release-consolidated-decision-input-v1/verify_b4_decision_evidence_delta.py`
  2. `python3 docs/pre-release-consolidated-decision-input-v1/verify_owner_decision_summary_integrated.py`
  3. `python3 docs/pre-release-consolidated-decision-input-v1/test_pre_release_consolidated_decision_input.py`
  4. `vectorscale` が未達成のまま成功件数へ混入していないこと、および `catalog` 側 `central=63`・`nonIncluded=30` に意図しない差分がないことを確認する。
