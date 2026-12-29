# 公開直前一括判断 オーナー提示用サマリー（1回判断用）

- 作成日: `2026-12-29`
- 対象パック: `pre-release-consolidated-decision-input-v1`（staging ドラフトPR `#1889`）
- 目的: 公開直前にまとめて行う正式収録・据え置き判断を、オーナーが **1回で判断できる形** に整理した提示文面（判断そのもの・正式収録・公開・署名・マージ・上流送信・dispatch は未実施）
- 正式分子（すべて不変）: グループB候補 `14/26`・グループB4正式 `0/5`・グループC1正式 `0/3`・`pg_statsinfo` 移植 `0/1`・上流承認 `24/79`・実送信 `24/79`（新規分母・新規ゲート追加なし）

## 全体の到達状況と「残る技術未完」の内訳（実測証跡ベース）

- **実行中・未検収の中央接続 / 機能保証 receipt Run**: **0 件**
  - C1 機能保証 `3/3`・B4対象4 機能保証 `4/4`・B3 機能保証実測 `2/3`（B3中央接続ready `2/3`）まで全件 PASS・検収済み（`pg_parquet` 中央 Run `52419530924` PASS・Artifact `18104311785` 反映済み）。
- **据え置き判断のみの対象（深追いせず今回公開バッチから除外）**:
  - B3 残り 2 件（`parquet_fdw`・`parquet_s3_fdw`、2026-12-29 09:23 JST 採用の agy 案基準）＋据え置き 5 件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）。
- **据え置き判断以外に残る条件付き技術確認項目（2 件）**: 厳密には **据え置き判断のみではない**（いずれも公開直前一括判断の内数であり、新規分母・新規ゲートではない）。
  1. **`pg_statsinfo`（`#1879`）**: PG18 監視セット基本ビルド・スモーク（`#1858` Run `52392486265`）は PASS 済みだが、`-r Summary` 2 スナップショット差分実測は `dispatch-ready`・**Run 0 件（未実行）**。
  2. **`wrappers`（`#1876`）**: PG18 `auth0_fdw` 単枠の機能保証 21/21 PASS（Run `52418443528`・Artifact `18101929663`）は検収済みだが、`formalFeatureScopeSelected: false` のため、オーナーによる正式採用 FDW 範囲決定後の PG15/16 再実行・閉包棚卸し要否が条件付きで残存。

## クイック判断一覧（D1〜D7）

| 判断ID | 対象 | 推奨 | 性質 |
|---|---|---|---|
| **D1** | `pg_statsinfo`（PG18 監視セット単枠） | **A: 条件付き正式収録**（`#1879` Summary PASS + 承認後） | 条件付き確認あり |
| **D2** | グループC1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`） | **A: 3件まとめて正式収録** | 即時承認候補 |
| **D3** | グループB4対象4件（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`） | **A1: 3件即時正式収録** ＋ **`wrappers` は B1: 条件付き（範囲決定）または B2: 次バッチ** | 3件即時＋1件条件付き |
| **D4** | グループB3（`pg_parquet`・B既完了14件・`parquet_fdw`/`parquet_s3_fdw`） | **A: `pg_parquet`＋既完了14件を正式収録** ＋ **C: parquet系2件は据え置き退避確定** | 即時承認＋据え置き確定 |
| **D5** | 据え置き 5件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`） | **A: 5件すべて据え置き（`out-of-scope` 維持）確定** | 据え置き確認のみ |
| **D6** | グループA 3件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`） | **A: 3件まとめて正式収録** | 即時承認候補 |
| **D7** | `odbc_fdw` 1件（PG15–19 正式収録更新） | **A: 正式収録更新を承認** | 即時承認候補 |

## D1. `pg_statsinfo`（PG18 監視セット単枠）

- **何を決めるのか**: PG18 単枠先行での条件付き正式収録を認めるか（`#1879` の `-r Summary` 実測 PASS と Catalog/CLI 契約 `#1857`・NOTICE 承認を前提とするか）、今回バッチは見送るか。
- **選択肢**:
  - **A（推奨）**: 条件付き正式収録（`#1879` の `-r Summary` 2 スナップショット差分実測 PASS 確認、Catalog/CLI 契約 `#1857`、ライセンス/NOTICE・正式公開アセット承認を条件に PG18 単枠先行で収録）
  - **B**: 今回は見送り（次バッチへ繰越）
- **根拠となる実測・証跡**:
  - `#1857`（HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`、Catalog/CLI exact monitoring install contract）
  - `#1858`（Run `52392486265` PASS、PG18 監視セットビルド・スモーク）
  - `#1879`（HEAD `7d592bdbb0c44a96b8d8c19f7fc7add241ae567c`、`-r Summary` 2 スナップショット差分 dispatch-ready・**Run 0 件未実行**）
  - 関連経緯: `#1790` / `#1832` / `#1865`
- **推奨とその理由**: **選択肢 A**。PG18 監視セット本体のビルド・スモークおよび Catalog/CLI 契約は揃っており、残る `-r Summary` 実測も `#1879` で即 dispatch 可能な状態のため、PASS 確認を条件にすれば品質を担保したまま PG18 単枠先行で収録できる。
- **判断を保留した場合の影響**: `pg_statsinfo`（移植 `0/1`）の採否と非収録ページ「対応中」一覧（`#1850`）からの切替が決まらず、今回公開バッチから外れるか公開判断自体が後ろ倒しになる。

## D2. グループC1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`）

- **何を決めるのか**: 機能保証実測 `3/3` 完了済みの C1 3 件を今回公開バッチで正式収録するか（同梱辞書・SCWS の NOTICE、および `pg_tokenizer` の PG19 非対応注記・`gemma2b`/`wiki_tocken` 除外維持の最終承認を含む）。
- **選択肢**:
  - **A（推奨）**: 3 件まとめて正式収録（`pg_jieba` PG15–19、`pg_tokenizer` PG15–18、`zhparser` PG15–19）
  - **B**: 個別に選別して一部のみ正式収録
  - **C**: 3 件とも今回は見送り
- **根拠となる実測・証跡**:
  - `pg_jieba`: `#1880` Run `52416175467` PASS（HEAD `caf8c4fd74eab55f657698fd409f054481f4509e`、Artifact `18099364830`、PG18.7 9 checks / 3 scenarios、`candidateOnly: true`、`cleanup: true`）、PG15–19 全 5 枠確認済み（`#1780`/`#1792`/`#1860`/`#1864`/`#1877`）
  - `pg_tokenizer`: `#1882` Run `52416187266` PASS（HEAD `6ddcbc8da13beda8de0b9125cd1762f547f58a81`、Artifact `18100058862`、PG18 9 assertions / 3 scenarios、`candidateOnly: true`）、PG15–18 全 4 枠確認済み（PG19 は `pgrx =0.16.1` 非対応、`#1781`/`#1860`/`#1864`/`#1878`）
  - `zhparser`: `#1881` Run `52420854177` PASS（HEAD `8c8cbc2a0dc98a5d8ca6d02bbdf7b6ad2de9aed0`、Artifact `18103420013`、PG18.7 3 scenarios / `baselineSmokeChecks: 8` / `scwsLinkage: static` / `cleanup: true`）、PG15–19 基本 PASS（`#1782`/`#1791`/`#1860`/`#1864`/`#1877`）
- **推奨とその理由**: **選択肢 A**。中央接続 ready `3/3`・機能保証 receipt 検収 `3/3` がすべて完了しており、技術未完は 0 件。
- **判断を保留した場合の影響**: 全文検索系 3 件（C1 正式 `0/3`）が今回公開に含まれず、非収録ページ「対応中」に滞留したままとなる。

## D3. グループB4対象4件（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`）

- **何を決めるのか**:
  - 即時承認候補 3 件（`pg_graphql`・`pg_jsonschema`・`vectorscale`）を PG15–18 で正式収録するか（実配布閉包 NOTICE、PG19 非対応注記、`pg_jsonschema` の `site/data/not-included.json` 同時削除、`vectorscale` の固定 `Cargo.lock` 306 crates・`pgvector` 前提注記の承認を含む）。
  - 条件付き 1 件（`wrappers`）について、正式採用する FDW feature 範囲（`auth0_fdw` 単枠先行か他 FDW 追加か）と PG15/16 の扱い（再実行待ちか PG17–19 先行か）をどう決めるか。
- **選択肢**:
  - 3 件（`pg_graphql`・`pg_jsonschema`・`vectorscale`）: **A1（推奨）**: 3 件まとめて正式収録（PG15–18） ／ **A2**: 個別選別・見送り
  - `wrappers`: **B1（推奨・範囲確定時）**: 正式採用 FDW 範囲と PG15/16 方針を指定した上で条件付き正式収録 ／ **B2（推奨・範囲未定時）**: 今回は見送り（次バッチへ繰越）
- **根拠となる実測・証跡**:
  - B4 中央接続 ready `4/4`（`#1884`・`#1885`・`#1887`・`#1872`＋`#1888`）、B4 機能保証 `4/4` 完了
  - `pg_graphql`: `#1872` Run `52412980044` PASS（HEAD `00b6c5d257740bdcedadae74474edb1315127cbe`、Artifact `18100068492`、3 scenarios / `smokePassed: true`）＋`#1888`（静的ライセンス 13 参照）
  - `pg_jsonschema`: `#1871` Run `52409062714` PASS（HEAD `0f08fe2d0eb53c721ebd6886013c759e4732708f`、Artifact `18098257124`、30/30 passed）＋`#1885`
  - `vectorscale`: `#1874` Run `52412324972` PASS（HEAD `61434d066acbeab7c199f752b81fe90bb6925040`、Artifact `18100405552`、19/19 passed、固定 lock 306 crates）＋`#1887`・`#1859`
  - `wrappers`: `#1876` Run `52418443528` PASS（HEAD `8c9463fdeb5c6f165be70eb6365743c5d099ffe8`、Artifact `18101929663`、PG18 `auth0_fdw` 21/21 passed、`loopbackOnly: true`、`formalFeatureScopeSelected: false`、`tlsPositiveVerified: false`、`lock: 1010`）＋`#1884`
- **推奨とその理由**: **3 件は A1（即時正式収録）、`wrappers` は B1（範囲決定できる場合）または B2（今回見送り）**。前 3 件は技術未完 0 件で即時公開可能。`wrappers` は PG18 `auth0_fdw` 単枠の候補実測は通っているが、正式採用 FDW 範囲（`formalFeatureScopeSelected: false`）が決まらない限り PG15/16 再実行と 1010 クレート閉包棚卸しの範囲が確定しないため。
- **判断を保留した場合の影響**: B4 正式 `0/5` のまま公開できず、`pg_jsonschema` の `not-included.json` 同時削除や非収録ページの件数確定（`#1850`）が止まる。

## D4. グループB3（`pg_parquet`・B既完了14件・`parquet_fdw` / `parquet_s3_fdw` 据え置き退避）

- **何を決めるのか**:
  - `pg_parquet` の正式収録（実配布閉包 NOTICE の完了承認を前提）および B 既完了 14 件の正式ビルド・署名・一括収録を承認するか。
  - B3 残り 2 件（`parquet_fdw`・`parquet_s3_fdw`）を今回公開バッチから除外・据え置き退避として確定するか。
- **選択肢**:
  - `pg_parquet`＋B既完了 14 件: **A（推奨）**: まとめて正式収録承認 ／ **B**: 個別選別・見送り
  - `parquet_fdw` / `parquet_s3_fdw`: **C（推奨）**: 深追いせず今回公開バッチから除外・据え置き退避で確定
- **根拠となる実測・証跡**:
  - `pg_parquet`: `#1886`（HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9`）中央 Run `52419530924` PASS・Artifact `18104311785` 検収済（`functionalAssertions: 10/10`、`httpLoopback rejected: 0`、`k4License: true`、`cleanup: true`、`redistributionNoticeComplete: false`）、`#1875` Run `52412637599` PASS → B3 機能保証実測 `2/3`・B3 中央接続 ready `2/3`
  - B 既完了 14 件: `#1829`（公開文案直接入力・各候補プローブ完了済み）
  - `parquet_fdw`: Run `52408785312` failure / `#1869` Run `52412643080` failure（MSVC Arrow C++20 `std::span` 要件で失敗）
  - `parquet_s3_fdw`: `#1873` Run `52412060440` failure（PG17 probe failure）
  - 据え置き方針根拠: 2026-12-29 09:23 JST 採用の agy 案基準（失敗時は深追いせず今回公開バッチから除外・据え置き退避）
- **推奨とその理由**: **A＋C**。`pg_parquet` は中央接続・機能保証とも検収済みで即時承認でき、既完了 14 件も揃っている。一方 `parquet_fdw` 系 2 件は既定方針どおり据え置き退避とすることで今回公開バッチを止めずに確定できる。
- **判断を保留した場合の影響**: `pg_parquet` および B 既完了 14 件の正式ビルド・署名が着工できず、非収録ページ「対応中」一覧（`#1850`）の最終件数も確定しない。

## D5. 据え置き 5 件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）

- **何を決めるのか**: 5 件すべてを今回公開バッチ対象外とし、非収録ページの `out-of-scope`（対象外）維持を確定するか。
- **選択肢**:
  - **A（推奨）**: 5 件すべて据え置き・`out-of-scope` 維持で確定
  - **B**: 一部を別区分へ再分類（今回公開バッチでの新規実装は行わない）
- **根拠となる実測・証跡**:
  - `#1866` および各調査 PR: `zombodb`（`#1862`、上流アーカイブ済・PG 13–15 のみ）、`pg_mooncake`（`#1861`、Windows ビルド基盤未成立・`catalog#33` 整合）、`citus` / `documentdb` / `pg_net`（`#1863`、MSVC 非対象または Linux/POSIX 専用依存）
- **推奨とその理由**: **選択肢 A**。いずれも Windows 版としての成立条件を欠いており、`out-of-scope` 維持で公開範囲を明確にできる。
- **判断を保留した場合の影響**: 非収録 4 分類（`#1850`）の `out-of-scope` 件数および公開説明文言が確定しない。

## D6. グループA 3 件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`）

- **何を決めるのか**: 既存検証済みの 3 件を今回公開バッチで正式ビルド・署名・正式収録するか（`pg_uuidv7` の MPL-2.0 対応ソース配置確認を含む）。
- **選択肢**:
  - **A（推奨）**: 3 件まとめて正式収録承認
  - **B**: 個別選別・見送り
- **根拠となる実測・証跡**:
  - `pg_stat_kcache`（`#1848` / `#1824`）、`pg_uuidv7`（`#1843` / `#1824`、MPL 対応ソース入力あり）、`pg_similarity`（`#1845` / `#1824`、Test Contract 直接入力あり）。いずれも既存実測済み・新規準備なし。
- **推奨とその理由**: **選択肢 A**。追加の技術検証が不要であり、正式ビルド・署名承認のみで公開へ進める。
- **判断を保留した場合の影響**: 検証完了済みの 3 件が今回公開バッチに乗らず、リリース反映が次回へ持ち越される。

## D7. `odbc_fdw` 1 件（PG15–19 正式収録更新）

- **何を決めるのか**: `ShutenOishi/odbc_fdw`（`626e73e9fa01b502ab18effa345309e89fd1217f`、PG15–19）の正式署名・レジストリ更新適用を承認するか。
- **選択肢**:
  - **A（推奨）**: 正式収録更新を承認
  - **B**: 今回は更新を見送り
- **根拠となる実測・証跡**:
  - `#1841`（Run `52308418807` PASS・5 パッケージ + 5 NOTICE ZIP 全量検証）、`#1824`、`#1751`。既存実測 PASS 済み・新規準備なし。
- **推奨とその理由**: **選択肢 A**。PG15–19 全枠と NOTICE ZIP まで検証済みで、残る作業は正式署名とレジストリ更新適用のみ。
- **判断を保留した場合の影響**: `odbc_fdw` の PG15–19 最新配布とレジストリ更新が今回バッチに反映されない。

## オーナー回答用 1 行テンプレート（コピー用）

- 全件推奨どおり進める場合（`wrappers` 範囲未定なら B2）:
  `D1: A / D2: A / D3: A1 + B2（または B1: 採用FDW範囲=___, PG15/16=___） / D4: A + C / D5: A / D6: A / D7: A`
