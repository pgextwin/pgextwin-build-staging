# 公開直前一括判断 入力整理（第5手 1〜5 ＋ 据え置き 5件・`pg_parquet` receipt 検収反映版）

- 更新日: `2026-12-29`
- 目的: 正式収録・公開判断に必要な既存 PR / Run 実測・機能保証 receipt 検収・未確定事項・推奨区分を 1 パックへ集約（新規の分母・新規ゲート・未完了項目は追加しない）
- **最終整理・網羅照合結果（全7区分漏れなし）**:
  - `pg_statsinfo`（Catalog/CLI契約 `#1857`・PG18監視セット実測 `#1858` Run `52392486265` PASS・Summary dispatch-ready `#1879`・判断待ち）: **揃い**
  - `C1 3件`（機能保証 `3/3`・正式判断 `0/3`）: **揃い**
  - `B4対象4`（機能保証 `4/4`・判断待ち）: **揃い**
  - `B3 pg_parquet`（中央接続 Run `52419530924` PASS・Artifact `18104311785` receipt 検収済・B3機能保証実測 `1/3→2/3`・中央接続ready `1/3→2/3`）: **揃い**
  - `据え置き5件`（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）: **揃い**
  - `グループA 3件`（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`、新規準備なし）: **揃い**
  - `odbc_fdw 1件`（`#1841` Run `52308418807` PASS・`#1824`・`#1751`、新規準備なし）: **揃い**
- **正式収録判断タイミング（明記）**:
  - **正式収録判断は公開直前一括**で実施する（個別先行の正式収録・公開・署名・マージ・上流送信は行わない）。
- **残る技術未完の内訳（実測証跡ベース・据え置き判断のみかの明記）**:
  - **実行中・未検収の中央接続 / 機能保証 receipt Run**: **0 件**（C1 `3/3`・B4対象4 `4/4`・B3 `pg_parquet` 中央 Run `52419530924` `#1886` HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9` Artifact `18104311785` がすべて PASS・検収済み）
  - **据え置き判断のみの対象（深追いせず今回公開バッチから除外）**: B3 残り 2 件（`parquet_fdw` Run `52408785312` / `52412643080` failure、`parquet_s3_fdw` Run `52412060440` failure — 2026-12-29 09:23 JST 採用の agy 案基準）および据え置き 5 件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）
  - **据え置き判断以外に残る条件付き技術確認項目（2 件・新規分母/新規ゲートなし、公開直前一括判断の内数）**: 厳密には**据え置き判断のみではない**。
    - `pg_statsinfo`（`#1879`、HEAD `7d592bdbb0c44a96b8d8c19f7fc7add241ae567c`）: PG18 監視セット基本ビルド/スモーク（`#1858` Run `52392486265` PASS）は完了済みだが、`-r Summary` 2 スナップショット差分実測は `dispatch-ready`・**Run 0 件（未実行）**
    - `wrappers`（`#1876`、Run `52418443528` PASS・Artifact `18101929663` 検収済）: PG18 `auth0_fdw` 機能保証 21/21 PASS 済みだが、`formalFeatureScopeSelected: false` のため正式採用 FDW 範囲のオーナー決定後の PG15/16 再実行・閉包棚卸し要否が条件付きで残存
- **中央接続ready 確定値**:
  - **B4中央接続ready**: **`4/4` 完了**（`wrappers` `#1884`、`pg_jsonschema` `#1885`、`vectorscale` `#1887`、`pg_graphql` `#1872`＋`#1888`）
  - **B3中央接続ready**: **`2/3`（`1/3→2/3`）**（`pg_parquet` `#1886` HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9`、中央 Run `52419530924` PASS・Artifact `18104311785` receipt 検収済）
- **機能保証実測 receipt 検収結果（Run 緑 ＋ receipt 検収）**:
  - **C1 機能保証**: **`3/3` 完了**（`pg_jieba` Run `52416175467` PASS、`pg_tokenizer` Run `52416187266` PASS、`zhparser` Run `52420854177` PASS）
  - **B4 対象 4 機能保証**: **`4/4` 完了**（`pg_jsonschema` Run `52409062714` PASS、`vectorscale` Run `52412324972` PASS、`pg_graphql` Run `52412980044` PASS、`wrappers` Run `52418443528` PASS）
  - **B3 機能保証実測**: **`2/3`（`1/3→2/3`）**（`pg_parquet` Run `52419530924` PASS・Artifact `18104311785` 検収済）
- **parquet系 probe 切り離し・据え置き退避（2026-12-29 09:23 JST 採用の agy 案基準・公開直前一括判断の内数）**:
  - `parquet_fdw`（Run `52408785312` failure / `#1869` Run `52412643080` failure）および `parquet_s3_fdw`（Run `52412060440` failure）は深追いせず今回公開バッチから外して据え置き退避
- **正式分子（すべて不変）**:
  - グループB候補 **`14/26`**・グループB4正式 **`0/5`**・グループC1正式 **`0/3`**・`pg_statsinfo` 移植 **`0/1`**・上流承認 **`24/79`**・実送信 **`24/79`**（正式収録・公開・署名・マージ・上流送信・dispatch は未実施）

---

## 0. 機能保証実測 receipt 検収一覧（8件全件 PASS：C1 3/3・B4 4/4・B3 `pg_parquet` 検収済）

| 区分 | 対象 | 対象 PR | Run 番号 | HEAD（PR 一致） | Artifact ID（receipt のみ） | receipt 要旨 | 検収判定 |
|---|---|---|---|---|---|---|---|
| C1 | `pg_jieba` | `#1880` | `52416175467` | `caf8c4fd74eab55f657698fd409f054481f4509e` | `18099364830`（636 B） | PG18.7、`status: pass`、`smokeChecksPassed: 11`、`functionalChecksPassed: 9`（3 scenarios）、`exportsVerified: 13`、`candidateOnly: true`、`originalUpload: false`、`cleanup: true` | **PASS（C1 1/3）** |
| C1 | `pg_tokenizer` | `#1882` | `52416187266` | `6ddcbc8da13beda8de0b9125cd1762f547f58a81` | `18100058862`（472 B） | PG18、`status: pass`、`scenarios: 3`、`contractAssertions: 9`、`baselineChecks: 12`、`candidateOnly: true`、`originalUpload: false` | **PASS（C1 2/3）** |
| C1 | `zhparser` | `#1881` | `52420854177` | `8c8cbc2a0dc98a5d8ca6d02bbdf7b6ad2de9aed0` | `18103420013`（961 B） | PG18.7、`status: PASS`、`phase: complete`、`contractValidated: true`、`scenarios: 3`、`baselineSmokeChecks: 8`、`functionalSmokePassed: true`、`scwsLinkage: static`、`zipEntries: 17`、`placedFiles: 13`、`cleanup: true`、`candidateOnly: true`、`originalUpload: false` | **PASS（C1 3/3）** |
| B4 | `pg_jsonschema` | `#1871` | `52409062714` | `0f08fe2d0eb53c721ebd6886013c759e4732708f` | `18098257124`（1016 B） | PG18.7、`stage: complete`、`success: true`、`lock: 269`、`functional: 30/30 passed`、`candidateOnly: true`、`zip.uploaded: false` | **PASS（B4 1/4）** |
| B4 | `vectorscale` | `#1874` | `52412324972` | `61434d066acbeab7c199f752b81fe90bb6925040` | `18100405552`（1500 B） | PG18.7、`stage: complete`、`success: true`、`lock: 306`（`historicalMatch: true`）、`functional: 19/19 passed`、`candidateOnly: true`、`zip.uploaded: false`、`txRolledBack: true` | **PASS（B4 2/4）** |
| B4 | `pg_graphql` | `#1872` | `52412980044` | `00b6c5d257740bdcedadae74474edb1315127cbe` | `18100068492`（846 B） | PG18.7、`stage: complete`、`success: true`、`lock: 282`、`centralContract`: `smokePassed: true`・`functionalScenarios: 3`・`existingK4: true`・`exactZipPlacements: 17`、`candidateOnly: true`、`zip.uploaded: false` | **PASS（B4 3/4）** |
| B4 | `wrappers` | `#1876` | `52418443528` | `8c9463fdeb5c6f165be70eb6365743c5d099ffe8` | `18101929663`（1770 B） | PG18.7、`stage: complete`、`success: true`、`features: [pg18, auth0_fdw]`、`formalFeatureScopeSelected: false`、`lock: 1010`、`notices.licenseTexts: 121`、`representativeSqlPassed: true`、`functional: 21/21 passed`、`loopbackOnly: true`、`liveService: false`、`tlsPositiveVerified: false`、`txRolledBack: true`、`serverStopped: true`、`fixtureStopped: true`、`candidateOnly: true`、`zip.uploaded: false` | **PASS（B4 4/4）** |
| B3 | `pg_parquet` | `#1886` | `52419530924` | `a4f3872f4d6723936f8a16aadb85acd92b4b93f9` | `18104311785`（834 B） | PG18、`status: PASS`、`phase: complete`、`nativeSmoke.status: pass`、`createExtension: true`、`functionalAssertions: 10/10`、`httpLoopback`（`put:1, get:8, head:3, range:8, rejected:0, parquetMagic:true`）、`installMembers: 16`、`packageMembers: 21`、`k4License: true`、`lockUnchanged: true`、`rawPackageUploaded: false`、`signature: false`、`publication: false`、`cleanup: true`、`candidateOnly: true` | **PASS（B3 1/3→2/3）** |

---

## 1. 第5手-1: `pg_statsinfo` 移植（残工程4 / 旧5）

| 対象 | 根拠 PR / Run | 機能保証実測の有無 | 未確定事項 | 推奨 |
|---|---|---|---|---|
| `pg_statsinfo`（PG18 監視セット単枠） | `#1790` / `#1832` / `#1857`（Catalog/CLI exact monitoring install contract、HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`） / `#1858`（Run `52392486265` PASS） / `#1865` / `#1879`（Summary dispatch-ready） | **一部実測済み**（PG18 監視セットビルド・スモーク PASS。Catalog/CLI 契約 `#1857` 整備済み。`-r Summary` 2 スナップショット差分は `#1879` で dispatch-ready・未実行） | `-r Summary` 実測 PASS 確認、単一メジャー（PG18）採用範囲・Catalog/CLI 契約（`#1857`）・ライセンス/NOTICE・正式公開アセットのオーナー承認 | **条件付き正式収録**（PG18 単枠先行、`#1879` Summary PASS + 承認後） |

## 2. 第5手-2: グループC1候補 3件（中央接続ready `3/3`・機能保証実測 `3/3` 完了・正式判断 `0/3`）

| 対象 | 根拠 PR / Run | 機能保証実測の有無 | 未確定事項 | 推奨 |
|---|---|---|---|---|
| `pg_jieba` | `#1780` / `#1792` / `#1860` / `#1864` / `#1877` / `#1880`（Run `52416175467` PASS・Artifact `18099364830` 検収済） | **receipt 検収 PASS**（PG15–19 全 5 枠 + PG18 機能保証 9 checks / 3 scenarios PASS） | 正式採用版・同梱辞書 NOTICE 最終承認 | **正式収録対象（即時承認候補）** |
| `pg_tokenizer` | `#1781` / `#1860` / `#1864` / `#1878` / `#1882`（Run `52416187266` PASS・Artifact `18100058862` 検収済） | **receipt 検収 PASS**（PG15–18 全 4 枠 + PG18 中央契約 9 assertions / 3 scenarios PASS。PG19 は `pgrx =0.16.1` 非対応） | `gemma2b`/`wiki_tocken` 除外維持・実配布閉包 NOTICE・PG19 非対応注記の最終承認 | **正式収録対象（PG15–18・即時承認候補）** |
| `zhparser` | `#1782` / `#1791` / `#1860` / `#1864` / `#1877` / `#1881`（Run `52420854177` PASS・Artifact `18103420013` 検収済） | **receipt 検収 PASS**（PG15–19 基本 PASS + PG18 中央機能契約 3 scenarios / `baselineSmokeChecks: 8` / `contractValidated: true` PASS） | SCWS 同梱 NOTICE 最終承認 | **正式収録対象（即時承認候補）** |

## 3. 第5手-3: グループB候補（B4中央接続ready `4/4`・B4機能保証実測 `4/4` 完了・B3中央接続ready `2/3`・B3機能保証実測 `2/3`）

| 対象 | 根拠 PR / Run | 機能保証実測の有無 | 未確定事項 | 推奨 |
|---|---|---|---|---|
| B 既完了 14件（`14/26`） | `#1829`（公開文案直接入力） | **実測 PASS**（各候補プローブ完了済み） | 正式ビルド・署名・オーナー一括承認 | **正式収録対象（一括承認候補）** |
| `pg_graphql`（B4・中央ready `4/4`・機能保証検収済） | `#1778` / `#1798` / `#1803` / `#1807` / `#1862` / `#1872`（Run `52412980044` PASS・Artifact `18100068492` 検収済） / `#1888`（静的ライセンス 13 参照） | **receipt 検収 PASS**（PG15–18 + PG18 中央機能契約 3 scenarios / `smokePassed: true`） | 実配布閉包 NOTICE 最終承認・PG19 非対応注記要否 | **正式収録対象（即時承認候補）** |
| `pg_jsonschema`（B4・中央ready `4/4`・機能保証検収済） | `#1776` / `#1801` / `#1806` / `#1810` / `#1862` / `#1871`（Run `52409062714` PASS・Artifact `18098257124` 検収済） / `#1885`（中央契約） | **receipt 検収 PASS**（PG15–18 + PG18 機能保証 30/30 ケース PASS） | 実配布閉包 NOTICE 承認、`site/data/not-included.json` 同時削除、PG19 非対応注記 | **正式収録対象（即時承認候補）** |
| `vectorscale`（B4・中央ready `4/4`・機能保証検収済） | `#1777` / `#1804` / `#1809` / `#1816` / `#1859` / `#1862` / `#1874`（Run `52412324972` PASS・Artifact `18100405552` 検収済） / `#1887`（中央契約） | **receipt 検収 PASS**（PG15–18 + PG18 機能保証 19/19 ケース PASS・固定 lock 一致） | 実配布閉包 NOTICE・固定 `Cargo.lock`（306 crates）正式運用・`pgvector` 前提/PG19 非対応注記のオーナー承認 | **正式収録対象（即時承認候補）** |
| `wrappers`（B4・中央ready `4/4`・機能保証検収済） | `#1836` / `#1847` / `#1851` / `#1852` / `#1854` / `#1862` / `#1876`（Run `52418443528` PASS・Artifact `18101929663` 検収済） / `#1884`（中央契約） | **receipt 検収 PASS**（PG17/18/19 基本 PASS、PG18 Auth0 機能保証 21/21 ケース PASS・`loopbackOnly: true`・`formalFeatureScopeSelected: false`） | 正式採用 FDW feature 範囲のオーナー決定（候補実測は `auth0_fdw` 単枠・`tlsPositiveVerified: false`）、PG15/16 再実行、採用 FDW 閉包 1010 クレート棚卸し | **条件付き正式収録**（FDW 範囲・PG15/16 扱いのオーナー決定後） |
| `pg_parquet`（B3・中央ready `2/3`・機能保証検収済） | `#1775` / `#1794` / `#1802` / `#1817` / `#1822` / `#1861` / `#1875`（Run `52412637599` PASS） / `#1886`（HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9`・**中央 Run `52419530924` PASS・Artifact `18104311785` 検収済**） | **receipt 検収 PASS**（PG15–19 + PG18 機能保証 PASS + 中央契約 Run `52419530924` 10/10 functionalAssertions・`httpLoopback` `rejected: 0`・`k4License: true`・`cleanup: true` PASS） | 実配布閉包 NOTICE（`redistributionNoticeComplete: false`）・正式採用枠のオーナー承認 | **正式収録対象（即時承認候補）** |
| `parquet_fdw`（B3・据え置き退避） | `#1861` / `#1868` / `#1869`（Run `52412643080` failure） / `#1870`（Run `52408785312` failure） / `#1883`（中央契約） | **未 PASS**（vcpkg Arrow C++20 `std::span` 要件で MSVC ビルド失敗） | 2026-12-29 09:23 JST 採用の agy 案基準により深追い中止（公開直前一括判断の内数として据え置き退避） | **今回公開バッチから除外・据え置き退避** |
| `parquet_s3_fdw`（B3・据え置き退避） | `#1861` / `#1868` / `#1873`（Run `52412060440` failure） | **未 PASS**（PG17 probe failure） | 2026-12-29 09:23 JST 採用の agy 案基準により深追い中止（公開直前一括判断の内数として据え置き退避） | **今回公開バッチから除外・据え置き退避** |

## 4. 第5手-4: グループA 正式収録 3件（既存根拠整理のみ・新規準備なし）

| 対象 | 根拠 PR / Run | 機能保証実測の有無 | 未確定事項 | 推奨 |
|---|---|---|---|---|
| `pg_stat_kcache` | `#1848` / `#1824` | **既存実測済み**（Windows I/O adapter 検証済み・中央接続入力あり） | 正式ビルド・署名・オーナー承認 | **正式収録対象（一括承認候補）** |
| `pg_uuidv7` | `#1843` / `#1824` | **既存実測済み**（中央ビルド adapter + MPL 対応ソース入力あり） | MPL-2.0 対応ソース配置確認・正式ビルド・署名・オーナー承認 | **正式収録対象（一括承認候補）** |
| `pg_similarity` | `#1845` / `#1824` | **既存実測済み**（中央 adapter + Test Contract 直接入力あり） | 正式ビルド・署名・オーナー承認 | **正式収録対象（一括承認候補）** |

## 5. 第5手-5: `odbc_fdw` 正式収録更新（既存根拠整理のみ・新規準備なし）

| 対象 | 根拠 PR / Run | 機能保証実測の有無 | 未確定事項 | 推奨 |
|---|---|---|---|---|
| `odbc_fdw`（`ShutenOishi/odbc_fdw` `626e73e9fa01b502ab18effa345309e89fd1217f`、PG15–19） | `#1841`（Run `52308418807` PASS・5 パッケージ + 5 NOTICE ZIP 全量検証） / `#1824` / `#1751` | **実測 PASS**（PG15–19 Windows 候補ビルド・ZIP 部材検証完了） | 正式署名・レジストリ更新適用のオーナー承認のみ | **正式収録更新対象（即時承認候補）** |

## 6. 据え置き 5件（今回公開バッチ対象外・`not-included` 維持）

| 対象 | グループ | 根拠 PR | 機能保証実測の有無 | 未確定事項・据え置き理由 | 推奨 |
|---|---|---|---|---|---|
| `zombodb` | B4 | `#1862` / `#1866` | なし | 上流アーカイブ済み・PG 13–15 のみ | **据え置き（`out-of-scope` 維持）** |
| `pg_mooncake` | B3 | `#1861` / `#1866` | なし | Windows ビルド基盤未成立（`catalog#33` 整合） | **据え置き（`out-of-scope` 維持）** |
| `citus` | B6 | `#1863` / `#1866` | なし | Windows MSVC 移植非対象 | **据え置き（`out-of-scope` 維持）** |
| `documentdb` | B6 | `#1863` / `#1866` | なし | Linux 専用依存群のため Windows 非対象 | **据え置き（`out-of-scope` 維持）** |
| `pg_net` | B6 | `#1863` / `#1866` | なし | Linux `epoll` 等 POSIX 依存のため Windows 非対象 | **据え置き（`out-of-scope` 維持）** |
