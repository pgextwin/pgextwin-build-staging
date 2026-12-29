# 公開直前一括判断 オーナー提示用サマリー（最終統合版・1回判断用）

- 作成・最終統合日: `2026-12-29`
- 対象パック: `pre-release-consolidated-decision-input-v1`（staging ドラフトPR `#1889`）
- 統合反映元: `pg_statsinfo` delta・C1 delta・B3 delta・B4 delta・`#1895`（最新観測 HEAD `0dac7ad302b380c0708f50b5a9fbec351980c79c`：`pg_jsonschema` Run `52438320423` receipt 検収反映済み、`vectorscale` Run `52439587391` は `#1895` 反映前）・第6手即時適用最終照合（`STEP6-IMMEDIATE-APPLY-FINAL-VERIFICATION.md`）・B4未達直接入力（`B4-UNACHIEVED-CENTRAL-DECISION-INPUT.md`）・第5手上流連絡再統合入力（`STEP5-UPSTREAM-OUTREACH-REINTEGRATION-INPUT.md` / `step5-upstream-outreach-reintegration-input.json`）
- 今回の進捗: **一括判断入力整理 `0/1 → 1/1`**／**最終サマリー統合 `0/1 → 1/1`**／**最終証拠整合 `0/1 → 1/1`**（判断そのもの・正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` は未実施）
- 親分子・正式分子（すべて不変）: `pg_statsinfo` `0/1`・グループC1 `0/3`・グループB候補 `14/26`（B4 `0/5`）・グループA `0/3`・`odbc_fdw` `0/1`・非収録ページ分類 `0/1`・対応中一覧 `0/1`・上流承認 `24/79`／実送信 `24/79`（新規分母・新規ゲート・新規未完了項目の追加なし）

## 全対象マトリクス（probe／機能保証実測／中央接続ready／判断の現在値）

| 区分・対象 | probe 成功 | 機能保証実測（Run緑＋receipt検収） | 中央接続 ready（stagingドラフトPR＋静的テストPASS） | 最新中央実測・残確認事項 | 正式収録判断 |
|---|---|---|---|---|---|
| **`pg_statsinfo`** | **PASS**（PG18 `52392486265`／PG19実験 `52352963762`） | **PASS**（PG18 `-r Summary` 2スナップショット差分 PASS・再dispatch不要、`#1879` 完了） | **READY（実測裏付けあり）**（`#1858`・`#1879`） | **残る技術実測**: dot 担当 `#1857` Catalog/CLI Windows ネイティブ実測 **`0/1`** のみ（PG19 Run `52352963762` は実験枠分離） | **判断待ち `0/1`** |
| **C1 3件**（`pg_jieba`・`pg_tokenizer`・`zhparser`） | **`3/3`**（`pg_jieba`/`zhparser` PG15–19、`pg_tokenizer` PG15–18） | **`3/3`**（`#1880`/`#1892`, `#1882`/`#1890`, `#1881`/`#1891`） | **`3/3`**（完了済み非表示・証拠記録のみ） | `pg_tokenizer`: `centralCandidatePackageMeasured=null`, `fullTransitiveNoticeClosure=false`, **PG19 現状不可（`pgrx =0.16.1` 固定）** | **判断待ち `0/3`** |
| **B3 対象3件**（`pg_parquet`・`parquet_fdw`・`parquet_s3_fdw`） | **`1/3`**（`pg_parquet` のみ） | **`1/3`**（`pg_parquet` Run `52419530924` / Artifact `18104311785` のみ） | **`2/3`**（`#1886`＋`#1883`、実測裏付けあり `1/3`） | `parquet_fdw`（`52408785312`/`52412643080` fail）・`parquet_s3_fdw`（`52412060440` fail）は深追いせず据え置き退避（`pg_graphql` は B4） | **判断待ち**（B 親 `14/26` 不変） |
| **B4 対象4件**（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`） | **`4/4`**（既存プローブ） | **既存プローブ `4/4`**／**中央実測 `2/4`** | **`4/4`**（`#1872`/`#1888`, `#1885`, `#1887`, `#1884`） | 候補中央PASS（`#1895` 検収済み `2/4`）: `pg_jsonschema`（`#1896` HEAD `3b0c7b3e` Run `52438320423`、`#1895` `0dac7ad3` 反映済）・`pg_graphql`（`#1888` HEAD `ee4a4248` Run **`52436396402` success** / Artifact `18110121322`、`formalPackageReady=false`）。**`vectorscale` 最新実測（`#1898` HEAD `4c9ec1ec` Run `52439587391` `completed/success` / Artifact `18109704988`）**: 候補中央 probe・`19/19` 機能保証・`#1859` lock一致・`72/72` install/`95/95` zip 通過も、`formalPackageReady=false`・`persistentAggregateSupplied=false`・`#1895` 未反映のため **`counted_in_parent_numerator=false`（親分子・`#1895` 検収 `2/4` 不変）**。**未達成**: `wrappers`（`#1897` Run `52436587459` `completeCentralPackageVerified=false`/`centralRuntimeReady=false`） | **判断待ち `0/5`**（`zombodb` 含む） |
| **据え置き 5件**（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`） | 対象外 | 対象外 | 対象外 | 新規準備なし（`pg_mooncake` `0/1`・`zombodb` `0/1` 含む `out-of-scope` 維持確認） | **判断待ち** |
| **グループA 3件**（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`） | 既存実測済み | 既存実測済み | 既存準備済み（新規準備なし） | 追加準備なし（`pg_uuidv7` MPL-2.0 ソース確認含む） | **判断待ち `0/3`** |
| **`odbc_fdw` 1件** | 既存実測済み（PG15–19） | 既存実測済み（Run `52308418807`） | 既存準備済み（新規準備なし） | 追加準備なし（5 パッケージ＋5 NOTICE ZIP 検証済み） | **判断待ち `0/1`** |

- 厳密には **据え置き判断のみではない**（`pg_statsinfo` の dot `#1857` Catalog/CLI Windows ネイティブ実測 `0/1`、B4 の失敗 2 件［`wrappers` Run `52429660963`・`vectorscale` Run `52429666400`、原因未確定］、および `wrappers` の `formalFeatureScopeSelected: false` が未確定のまま残存）。

## クイック判断一覧（D1〜D7）

| 判断ID | 対象 | 推奨 | 性質 |
|---|---|---|---|
| **D1** | `pg_statsinfo`（PG18 監視セット単枠） | **A: 条件付き正式収録**（dot `#1857` Catalog/CLI 実測 PASS + 承認後） | Catalog/CLI 実測 `0/1` 待ち |
| **D2** | グループC1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`） | **A: 3件まとめて正式収録**（`pg_tokenizer` は PG15–18・PG19 非対応注記付き） | 判断待ち（`0/3`） |
| **D3** | グループB4対象4件（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`） | **dot 実測待ち**（中央実測 `2/4` PASS・失敗 2 件原因未確定） | 中央実測 `2/4`・失敗 2 件未確定 |
| **D4** | グループB3（`pg_parquet`・B既完了14件・`parquet_fdw`/`parquet_s3_fdw`） | **A: `pg_parquet`＋既完了14件を正式収録** ＋ **C: parquet系2件は据え置き退避確定** | B3 機能保証 `1/3`・据え置き確定 |
| **D5** | 据え置き 5件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`） | **A: 5件すべて据え置き（`out-of-scope` 維持）確定** | 据え置き確認のみ |
| **D6** | グループA 3件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`） | **A: 3件まとめて正式収録** | 新規準備なし・判断待ち（`0/3`） |
| **D7** | `odbc_fdw` 1件（PG15–19 正式収録更新） | **A: 正式収録更新を承認** | 新規準備なし・判断待ち（`0/1`） |
| **第6手** | 非収録ページ分類（`0/1`）→ 対応中一覧（`0/1`） | **正式収録確定後に `catalog` `#32`→`#33` 即適用**（`pgagent` 分類は適用時に最終確認） | 競合0・validate PASS 確認済み |
| **第5手** | 上流連絡 承認（`24/79`）→ 実送信（`24/79`） | **残55件（`defer 0/1`・`watch 0/6`・`hold 0/48`）を判断3結果で再統合**（`ready 24/24` 再送除外・送信未実施） | 既存文面 `79/79` 参照のみ |

## D1. `pg_statsinfo`（PG18 監視セット単枠）

- **何を決めるのか**: PG18 単枠先行での条件付き正式収録を認めるか（dot 担当 `#1857` の Catalog/CLI Windows ネイティブ実測 PASS とライセンス/NOTICE 承認を前提とするか）、PG19 実験枠（Run `52352963762`）の扱いを含め今回バッチを見送るか。
- **選択肢**:
  - **A（推奨）**: 条件付き正式収録（dot 担当 `#1857` の Catalog/CLI Windows ネイティブ実測 PASS 確認、ライセンス/NOTICE・正式公開アセット承認を条件に PG18 単枠先行で収録。PG19 実験枠は対象外維持）
  - **B**: 今回は見送り（次バッチへ繰越）
- **根拠となる実測・証跡**:
  - `#1858`（HEAD `5bdcb426ade9f920ac276d709fb6594115174be8`、Run `52392486265` PASS、Artifact `18090283787`）: PG18 監視セット（6 メンバー・18 配置検証）および **`-r Summary` 2 スナップショット差分実測 PASS 済み**（`nativeSummary.status=PASS`, `snapshotIds=[1,2]`, `summaryFieldsMatched=10`, `reporterListRowsMatched=2`, `reporterExit=0`）
  - `#1879`（HEAD `db353003fd45e8a15b736cf6a04c9e7aa1cc768a`）: `-r Summary` dispatch-ready 契約完了済み（既存成功 Run があるため再 dispatch 不要）
  - `#1790`（HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`、Run `52352963762` PASS、Artifact `18073578763`）: **PG19 実験枠として分離**（`upstreamDeclaredSupport=false`）
  - `#1857`（HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`、dot 担当）: ローカル静的検証は完了済みだが **`dotnetCompile=NOT_RUN`, `windowsNative=NOT_RUN`** のため **Catalog/CLI Windows ネイティブ実測は `0/1`（未完了）**
- **推奨とその理由**: **選択肢 A**。PG18 監視セット本体と `-r Summary` 2 スナップショット差分は Run `52392486265` で既に PASS 済みであり、残る技術実測は dot 担当 `#1857` の Catalog/CLI Windows ネイティブ実測 `0/1` のみのため、その PASS を条件に PG18 単枠先行で判断できる。
- **判断を保留した場合の影響**: `pg_statsinfo`（移植 `0/1`）の採否と非収録ページ「対応中」一覧（`#1850`）からの切替が決まらず、今回公開バッチから外れるか公開判断自体が後ろ倒しになる。

## D2. グループC1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`）

- **何を決めるのか**: probe 成功 `3/3`・機能保証実測 `3/3`・中央接続 ready `3/3`（完了済み非表示）まで到達した C1 3 件を今回公開バッチで正式収録するか（同梱辞書・SCWS の NOTICE、`pg_tokenizer` の PG19 現状不可注記・`gemma2b`/`wiki_tocken` 除外維持・`fullTransitiveNoticeClosure=false` の扱いを含む）。
- **選択肢**:
  - **A（推奨）**: 3 件まとめて正式収録（`pg_jieba` PG15–19、`pg_tokenizer` PG15–18［PG19 非対応注記付き］、`zhparser` PG15–19）
  - **B**: 個別に選別して一部のみ正式収録（例: `pg_jieba`・`zhparser` のみ先行、`pg_tokenizer` は閉包 NOTICE 確認後）
  - **C**: 3 件とも今回は見送り
- **根拠となる実測・証跡**:
  - `pg_jieba`（`2.0.1`, BSD-3-Clause）: PG15–19 全5枠 probe PASS（`52336549909` / `52337383733` / `52338113759` / `52316716307` / `52338420411`、`#1780`/`#1792`）、`#1880` Run `52416175467`（Artifact `18099364830`）＋`#1892` Run `52424621310` / `52427035054`（Artifact `18105845585`, `centralInstall=8`, `centralZipMembers=14`, 静的参照5件）、中央契約 `#1877`
  - `pg_tokenizer`（`0.1.1`, Apache-2.0）: PG15–18 probe PASS（`#1781` Run `52327763873` / `52318186039`）、`#1882` Run `52416187266`（Artifact `18100058862`）＋`#1890` Run `52424611795`（Artifact `18105216490`, `excludedModels=[gemma2b, wiki_tocken]`）、中央契約 `#1878`。**未提供・制約事項**: **`centralCandidatePackageMeasured=null`**、**`fullTransitiveNoticeClosure=false`**、**PG19 現状不可（上流 `pgrx =0.16.1` 固定）**
  - `zhparser`（`2.3`, PostgreSQL + SCWS `1.2.3` static）: PG15–19 全5枠 probe PASS（`52335680827` / `52336542555` / `52337376566` / `52310653249` / `52338106660`、`#1782`/`#1791`）、`#1881` Run `52420854177`（Artifact `18103420013`）＋`#1891` Run `52424616553` / `52427030368`（Artifact `18105103846`, `centralInstall=13`, `centralZipMembers=17`, 静的参照3件）、中央契約 `#1877`
- **推奨とその理由**: **選択肢 A**（`pg_tokenizer` の閉包 NOTICE を厳格条件にする場合は選択肢 B）。3 件とも機能保証実測と中央契約まで揃っており、`pg_jieba`・`zhparser` は中央 ZIP メンバー実測まで完了済み。`pg_tokenizer` は PG19 非対応（`pgrx =0.16.1` 固定）・`centralCandidatePackageMeasured=null`・`fullTransitiveNoticeClosure=false` の制約を明示した上で判断できる。
- **判断を保留した場合の影響**: 全文検索系 3 件（C1 正式 `0/3`）が今回公開に含まれず、非収録ページ「対応中」に滞留したままとなる。

## D3. グループB4対象4件（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`）— 中央実測 `2/4`・失敗 2 件未確定

- **何を決めるのか**: 中央実測 PASS 済みの 2 件（`pg_graphql`・`pg_jsonschema`）と、最新 dot 中央 Run が失敗した 2 件（`wrappers` Run `52429660963`・`vectorscale` Run `52429666400`、いずれも原因未確定・成功扱いしない）の正式収録可否・順序、`pg_jsonschema` の `site/data/not-included.json` 同時削除、`wrappers` の採用 FDW feature 範囲（`formalFeatureScopeSelected: false`）を決める。
- **選択肢**:
  - **A**: 中央実測 PASS 済み 2 件（`pg_graphql`・`pg_jsonschema`）を先行収録判断し、失敗 2 件（`wrappers`・`vectorscale`）は原因確認・再実測後または次バッチへ分離
  - **B**: B4 対象 4 件すべてを dot 実測待ちのまま保留し、失敗 2 件の原因確定後にまとめて判断
- **根拠となる実測・証跡**:
  - **B4 確定集計**: 既存機能保証プローブ `4/4`・中央接続 ready（静的ドラフトPR＋静的テストPASS）`4/4`・**最新 dot 中央接続実測 `2/4`**（`pg_graphql`・`pg_jsonschema` のみ PASS；失敗 2 件は成功に数えない）
  - `pg_graphql`（B4 所属）: `#1888` HEAD `ee4a4248` **Run `52436396402` `completed/success`**（Artifact `18110121322`, `stage=complete`, `functionalScenarios=3`, `smokePassed=true`, `exactZipPlacements=17`, `adapterBoundaryUsed=true`）。**根拠付き計上判定**: probe成功・機能保証（候補PG18範囲）・中央接続ready（候補アダプタ境界まで）は計上可、**正式パッケージ ready / 恒久集約 NOTICE / 本番SDK / 正式収録は未充足（`formalPackageReady=false`, `persistentAggregateSupplied=false`, `actualFinalizerExecuted=false`）のため計上不可・親分子 B `14/26` 不変**（オーナー正式収録判断時の更新提案対象として明記）
  - `pg_jsonschema`: 既存 `#1871` Run `52409062714`・`#1896` Run `52429655004` PASS に加え、**`#1896` 最新 HEAD `3b0c7b3e` Run `52438320423` `completed/success`（Artifact `18111151832`, `30/30 passed`, `functionalScenarios=5`, `isolatedCentralAdapter=true`, `adapterOutputExact=3`, `exactZipPlacements=17`）**。probe・機能保証（候補PG18）・中央接続ready（隔離アダプタ境界まで）は計上可、**`formalPackageReady=false`・`persistentAggregateSupplied=false`・`formalInclusion=false` のため正式パッケージ／親分子には計上不可**（`#1895` HEAD `0dac7ad3` へ検収反映済み）
  - `wrappers`: 既存 `#1876` Run `52418443528` PASS（PG18 `auth0_fdw` 21/21、`formalFeatureScopeSelected: false`）＋ `#1884`（HEAD `7958e011`）＋ dot PR `#1897` 過去3 Run（`52429660963`/`52431690297`/`52433925898`）`failure`、最新 Run **`52436587459`**（HEAD `0b2930e0`, Artifact `18110825533`）は指示時 `in_progress` → `12:07:29 JST` `completed/success`（`adapterConnectionPassed=true`, `21/21`）も **`completeCentralPackageVerified=false`・`centralRuntimeReady=false`・`aggregateNoticeOriginalSupplied=false` のため未達成（達成件数に計上しない）**
  - `vectorscale`: 既存 `#1874` Run `52412324972` PASS ＋ `#1887` ＋ 旧失敗 Run `52429666400`・`52433379047`（HEAD `a8af302a`, Artifact `18110595492`, 動的生成 `Cargo.lock` 不一致切り分け保持）の後、**最新 PR `#1898` HEAD `4c9ec1ec` Run `52439587391`（job `162219043218`, `completed/success`, Artifact `18109704988`）で候補中央 probe・`lock.historicalMatch=true`・機能保証 `19/19`・`centralResolverUsed=true`・`exactInstallPlacements=72/72`・`exactZipPlacements=95/95` を確認**。**計上判定**: `candidateOnly=true`・`formalInclusion=false`・`signature=false`・`formalPackageReady=false`・`persistentAggregateSupplied=false`・`historicalAggregateNoticeMatch=false`・`distributedClosureApproved=false`・`#1895`（HEAD `0dac7ad3`）未反映のため **`counted_in_parent_numerator=false`（親分子 B `14/26`・B4 `0/5`・`#1895` 検収 `2/4` は不変）**
- **推奨とその理由**: **選択肢 A または B（現時点は失敗 2 件の原因未確定・dot 実測待ち）**。`pg_graphql`・`pg_jsonschema` は中央実測まで検収済みである一方、`wrappers`（Run `52429660963`）と `vectorscale`（Run `52429666400`）は失敗・原因未確定のため成功扱いせず、分離判断または再確認待ちとするのが安全。
- **B4 未達2件（`wrappers`・`vectorscale`）の直接判断入力・dot 進行中参照**:
  - 未達成2件は成功に数えず（B4 中央実測 `2/4`・親分子グループB候補 `14/26`・B4 `0/5` 不変）、`B4-UNACHIEVED-CENTRAL-DECISION-INPUT.md` に **(A) 今回見送り / (B) 再実測待ち / (C) 条件付き保留（次バッチ送り）** の選択肢・影響・判断後即適用入力を整備済み。
  - 最新 Run 照合（`12:33 JST`）: `pg_jsonschema` Run `52438320423` は `#1895` HEAD `0dac7ad3` へ検収反映済み、`pg_graphql` Run `52436396402` は `completed/success`（候補アダプタ境界まで計上可、`formalPackageReady=false` のため親分子不変）、`vectorscale` Run `52439587391`（HEAD `4c9ec1ec`, Artifact `18109704988`）は旧 Run `52433379047` 失敗を解消し `completed/success`（`19/19`, `centralResolverUsed=true`）も `formalPackageReady=false`・`persistentAggregateSupplied=false`・`#1895` 未反映のため `counted_in_parent_numerator=false` 維持、`wrappers` Run `52436587459` は `completeCentralPackageVerified=false`/`centralRuntimeReady=false` のため未達維持（dot 継続作業の重複修正は行わない）。
- **判断を保留した場合の影響**: B4 正式 `0/5` の確定および `pg_jsonschema` の `not-included.json` 同時削除・非収録ページ件数確定（`#1850`）が後ろ倒しとなる。

## D4. グループB3（`pg_parquet`・`parquet_fdw`・`parquet_s3_fdw`＋B既完了14件）

- **何を決めるのか**:
  - B3 対象 3 件のうち実測 PASS 済みの `pg_parquet`（`redistributionNoticeComplete=false` の閉包 NOTICE 承認前提）および B 既完了 14 件の正式収録を承認するか。
  - probe 失敗の `parquet_fdw`・`parquet_s3_fdw` を深追いせず今回公開バッチから据え置き退避で確定するか。
- **選択肢**:
  - `pg_parquet`＋B既完了 14 件: **A（推奨）**: まとめて正式収録承認 ／ **B**: 個別選別・見送り
  - `parquet_fdw` / `parquet_s3_fdw`: **C（推奨）**: 深追いせず今回公開バッチから除外・据え置き退避で確定
- **根拠となる実測・証跡**:
  - **B3 対象 3 件（`pg_parquet`・`parquet_fdw`・`parquet_s3_fdw`）の確定集計**: **probe 成功 `1/3`**・**機能保証実測 `1/3`**（`pg_parquet` のみ）・**中央接続 ready `2/3`**（`pg_parquet` `#1886`＋`parquet_fdw` `#1883`、実測裏付け付きは `1/3`）・**`pg_mooncake` 据え置き判断 `0/1`**（`pg_graphql` は B4 所属のため B3 に非計上）
  - `pg_parquet`: `#1886`（HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9`）Run `52419530924` PASS・Artifact `18104311785` 検収済（`functionalAssertions: 10/10`, `httpLoopback rejected: 0`, `k4License: true`, `cleanup: true`, `redistributionNoticeComplete: false`）
  - B 既完了 14 件: `#1829`（公開文案直接入力・各候補プローブ完了済み）
  - `parquet_fdw`: `#1883`（HEAD `9f6fda2c3a70f926b3d4213466b1099b64fcdf29` 静的契約のみ）、Run `52408785312` / `52412643080` `failure`（MSVC Arrow C++20 `std::span` 失敗）
  - `parquet_s3_fdw`: `#1873` Run `52412060440` `failure`（中央契約 PR 未作成）
  - 据え置き方針根拠: 2026-12-29 09:23 JST 採用の agy 案基準（失敗時は深追いせず据え置き退避）
- **推奨とその理由**: **A＋C**。`pg_parquet` は中央接続・機能保証とも検収済みで即時承認でき、既完了 14 件も揃っている。`parquet_fdw`・`parquet_s3_fdw` は既定方針どおり据え置き退避とすることで公開バッチを止めずに確定できる。
- **判断を保留した場合の影響**: `pg_parquet` および B 既完了 14 件の正式ビルド・署名が着工できず、非収録ページ「対応中」一覧（`#1850`）の最終件数も確定しない。

## D5. 据え置き 5 件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）

- **何を決めるのか**: 5 件すべてを今回公開バッチ対象外とし、非収録ページの `out-of-scope`（対象外）維持を確定するか（B3 枠の `pg_mooncake` 据え置き判断 `0/1`、B4 枠の `zombodb` 据え置き判断 `0/1` を含む）。
- **選択肢**:
  - **A（推奨）**: 5 件すべて据え置き・`out-of-scope` 維持で確定
  - **B**: 一部を別区分へ再分類（今回公開バッチでの新規実装は行わない）
- **根拠となる実測・証跡**:
  - `#1866` および各調査 PR: `zombodb`（`#1862`、上流アーカイブ済・PG 13–15 のみ）、`pg_mooncake`（`#1861`、Windows ビルド基盤未成立・`catalog#33` 整合）、`citus` / `documentdb` / `pg_net`（`#1863`、MSVC 非対象または Linux/POSIX 専用依存）。新規準備なし・判断待ち。
- **推奨とその理由**: **選択肢 A**。いずれも Windows 版としての成立条件を欠いており、`out-of-scope` 維持で公開範囲を明確にできる。
- **判断を保留した場合の影響**: 非収録 4 分類（`#1850`）の `out-of-scope` 件数および公開説明文言が確定しない。

## D6. グループA 3 件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`）

- **何を決めるのか**: 既存検証済みの 3 件（親分子 A `0/3`）を今回公開バッチで正式ビルド・署名・正式収録するか（`pg_uuidv7` の MPL-2.0 対応ソース配置確認を含む）。
- **選択肢**:
  - **A（推奨）**: 3 件まとめて正式収録承認
  - **B**: 個別選別・見送り
- **根拠となる実測・証跡**:
  - `pg_stat_kcache`（`#1848` / `#1824`）、`pg_uuidv7`（`#1843` / `#1824`、MPL 対応ソース入力あり）、`pg_similarity`（`#1845` / `#1824`、Test Contract 直接入力あり）。既存実測済み・新規準備なし・判断待ち。
- **推奨とその理由**: **選択肢 A**。追加の技術検証が不要であり、正式ビルド・署名承認のみで公開へ進める。
- **判断を保留した場合の影響**: 検証完了済みの 3 件が今回公開バッチに乗らず、リリース反映が次回へ持ち越される。

## D7. `odbc_fdw` 1 件（PG15–19 正式収録更新）

- **何を決めるのか**: `ShutenOishi/odbc_fdw`（`626e73e9fa01b502ab18effa345309e89fd1217f`、PG15–19、親分子 `0/1`）の正式署名・レジストリ更新適用を承認するか。
- **選択肢**:
  - **A（推奨）**: 正式収録更新を承認
  - **B**: 今回は更新を見送り
- **根拠となる実測・証跡**:
  - `#1841`（Run `52308418807` PASS・5 パッケージ + 5 NOTICE ZIP 全量検証）、`#1824`、`#1751`。既存実測 PASS 済み・新規準備なし・判断待ち。
- **推奨とその理由**: **選択肢 A**。PG15–19 全枠と NOTICE ZIP まで検証済みで、残る作業は正式署名とレジストリ更新適用のみ。
- **判断を保留した場合の影響**: `odbc_fdw` の PG15–19 最新配布とレジストリ更新が今回バッチに反映されない。

## 正式収録確定後の即適用・再統合ステップ（残工程順: 第6手 → 第5手）

### 非収録ページ分類（`0/1`）→ 対応中一覧（`0/1`）［第6手即時適用最終再確認］

- **適用入力・検証結果**: `STEP6-IMMEDIATE-APPLY-FINAL-VERIFICATION.md` にて `pgextwin/catalog` `#32`（HEAD `cbfd729d`）→ `#33`（HEAD `5343284d`）の順次統合が **競合 0 件・`validate` 相当および単体テスト全件 PASS**、非収録30件4分類（`10/7/5/8`）・対応中一覧10件と現在候補状況に矛盾 0 件であることを実測確認済み。
- **正式収録判断後の適用**: 正式収録確定後（親分子 `0/1` はそれまで不変）に `#32` → `#33` の順で反映し、収録確定分 $k$ 件を非収録・対応中一覧から控除する。
- **`pgagent` 分類の適用時確認事項**: `#33` の承認4分類ベースライン（`10/7/5/8`）と `2026-12-29 00:11 JST` 正式収録見送り確定（`out-of-scope` 移行要否、`#33 reviewNotes` および `#1850` 記録済み）を、正式収録確定後の一括反映時に最終確認して適用する。

### 上流連絡の承認（`24/79`）→ 実送信（`24/79`）［第5手再統合直接入力］

- **再統合入力**: `STEP5-UPSTREAM-OUTREACH-REINTEGRATION-INPUT.md` および機械照合用 JSON `step5-upstream-outreach-reintegration-input.json`（承認 `24/79`・実送信 `24/79` 不変、送信なし）。既存の送信前最終文面 `79/79` 件は参照のみとし、再作成・転記は行わない。
- **残55件の内訳と正式収録判断3結果ごとの条件**:
  - **`defer 0/1`・`watch 0/6`・`hold 0/48`** の各区分について、正式収録判断が **収録**（配布物・NOTICE・公開URLおよび保留解除要件の充足で承認提示へ進み、前提差分があれば文面差し替え）／**据え置き**（原則は保留維持、オーナー明示承認時のみ未配布前提文面へ差し替え）／**対象外**（送信対象外・差し替え不要）の3分岐で再統合する。
- **境界ルール**: `ready 24/24` 実送信済みは完了として再送対象から除外し、`set_user` 等の上流返信対応は別チャネル管理（本入力の対象外）。個別の私的内容・許可待ち詳細は非記載。

## オーナー回答用 1 行テンプレート（コピー用）

- 推奨ベース（D3 は中央実測 2/4 先行または失敗 2 件原因確認後に判断）:
  `D1: A（#1857実測PASS後） / D2: A（pg_tokenizer PG15-18） / D3: A（pg_graphql・pg_jsonschema先行）または B（dot実測待ち） / D4: A + C / D5: A / D6: A / D7: A`
