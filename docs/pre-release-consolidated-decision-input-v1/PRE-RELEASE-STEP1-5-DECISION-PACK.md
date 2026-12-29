# 収録準備 1〜5 公開直前一括判断入力パック（最新実測・適用手順統合版）

- 作成日: `2026-12-29`
- 目的: 収録準備 1〜5（`pg_statsinfo` 移植／グループB候補 `14/26`／グループC1候補 `0/3`／グループA正式収録 `0/3`／`odbc_fdw` 正式収録更新 `0/1`）の公開直前一括判断に必要な既存根拠・判断選択肢（収録／据え置き／見送り）・推奨・収録確定後の適用手順を 1 件に整理。
- 制約遵守: グループA・`odbc_fdw`・据え置き5件は新規準備なしの判断待ち整理のみ。`parquet` 系（`parquet_fdw`・`parquet_s3_fdw`）の深追い再 probe なし。新規の分母・ゲート・未完了項目の追加なし。正式収録・公開・マージ・署名・上流送信・`workflow_dispatch` はすべて未実施。
- 参照アンカー: `#1895`（HEAD `fd4c50a23f9b1007af47c321b5b58412fc1ee00a`）、`catalog#32`（merge `146be91bf9c7f8f3546b58daefffd40d85f5ee90`）、`catalog#33`（HEAD `030f20ae684f092b06c08577edd87559c50dc949`）、`#1833`（HEAD `b6390fd38bc7aa199db23734332a9d73f8d4356c`）、`#1834`（HEAD `8593ff916e49a54be60890ac801fd7d3d274c285`）、`#1904`（HEAD `e25c8bca3910bdb5562b589853348bf31801e494`）。
- 進捗分子: 内部「一括判断入力整理」**`0/1 → 1/1`**。親項目（`pg_statsinfo` `0/1`・グループB候補 `14/26`［B4 `0/5`］・グループC1候補 `0/3`・グループA正式収録 `0/3`・`odbc_fdw` 正式収録更新 `0/1`・非収録ページ分類 `0/1`・対応中一覧 `0/1`）は判断・公開適用まで不変。

## オーナー提示用サマリー文面（JA / EN）

- **JA**: 収録準備1〜5（pg_statsinfo移植・グループB候補・グループC1候補・グループA正式収録・odbc_fdw正式収録更新）について、既存の実測結果・PR根拠・判断選択肢（収録／据え置き／見送り）と収録確定後の適用手順を1件に整理しました。本資料は判断入力専用であり、正式収録・公開・署名・マージ・上流送信は未実施です。
- **EN**: This single decision pack consolidates existing staging evidence, PR and workflow run references, decision options (include / defer / skip), recommendations, and post-approval apply steps for Release Preparation tracks 1 to 5 (pg_statsinfo, Group B, Group C1, Group A, and odbc_fdw). It is a draft decision input only; no formal inclusion, publication, signing, merge, or upstream outreach has been performed.

## 収録準備 1〜5 一覧（クイック比較）

| # | 項目 | 親分子（不変） | 対象拡張数 | 推奨判断 | 新規準備 |
|---|---|---|---:|---|---|
| 1 | pg_statsinfo 移植 | `0/1` | 1 | 収録（条件付き・PG18 単枠先行） | なし |
| 2 | グループB候補 | `14/26` | 26 | 収録（既完了14件+pg_parquet+pg_graphql+pg_jsonschema+vectorscale）＋据え置き（parquet系2件＋据え置き5件）＋見送り（wrappers） | なし |
| 3 | グループC1候補 | `0/3` | 3 | 収録（3件まとめて；pg_tokenizer 閉包 NOTICE を厳格条件とする場合は pg_jieba・zhparser 先行） | なし |
| 4 | グループA正式収録 | `0/3` | 3 | 収録（3件まとめて・新規準備なし） | なし |
| 5 | odbc_fdw 正式収録更新 | `0/1` | 1 | 収録（正式収録更新を承認・新規準備なし） | なし |

## 1. pg_statsinfo 移植（親分子 `0/1` 不変）

- **対象拡張（1件）**: `pg_statsinfo`
- **範囲メモ**: PG18 監視セット単枠先行。PG19 実験枠（#1790 Run 52352963762）は対象外分離。

### 実測根拠（PR・HEAD・Run）

| PR | HEAD | Run | 状態 | 要旨 |
|---|---|---|---|---|
| `#1858` | `5bdcb426ade9f920ac276d709fb6594115174be8` | `52392486265` | `PASS` | PG18 監視セット本体・-r Summary 2スナップショット差分実測 PASS（Artifact 18090283787） |
| `#1879` | `db353003fd45e8a15b736cf6a04c9e7aa1cc768a` | — | `READY` | -r Summary dispatch-ready 契約整備済み |
| `#1865` | `2927b7aa9d45c3e30835b4ea13d8134335a69e9e` | — | `READY` | 正式収録 dispatch 入力整理済み |
| `#1857` | `ad9393f7fca788703c1bf386ebfa32071e708ab9` | — | `PENDING_WINDOWS_NATIVE` | Catalog/CLI 監視セット導入契約（静的検証済み、Windows ネイティブ実測 0/1 待ち） |

### 判断選択肢と推奨

- **収録**: 条件付き収録（#1857 Catalog/CLI Windows ネイティブ実測 PASS とライセンス/NOTICE・公開アセット承認を条件に PG18 単枠先行）
- **据え置き**: 据え置き（非収録「対応中」維持のまま次バッチへ繰越）
- **見送り**: 見送り（今回公開バッチから除外）
- **推奨**: 収録（条件付き・PG18 単枠先行）

### 収録確定後に必要な適用手順

1. #1857 Catalog/CLI Windows ネイティブ実測 PASS を確認する。
2. 本番 build（pgextwin/build）で PG18 監視セットの正式ビルド・署名・NOTICE を確定する。
3. pgextwin/catalog へレジストリ登録し、site/data/not-included.json から pg_statsinfo を控除する。
4. build_site.py --check で生成差分を検証し公開反映する。

## 2. グループB候補（親分子 `14/26` 不変）

- **対象拡張（26件）**: `hll`, `pg_hashids`, `icu_ext`, `pgauditlogtofile`, `pgextwlist`, `sqlite_fdw`, `mongo_fdw`, `mysql_fdw`, `redis_fdw`, `tds_fdw`, `pg_clickhouse`, `pljava`, `plv8`, `pgsodium`, `pg_parquet`, `parquet_fdw`, `parquet_s3_fdw`, `pg_graphql`, `pg_jsonschema`, `vectorscale`, `wrappers`, `zombodb`, `pg_mooncake`, `citus`, `documentdb`, `pg_net`
- **範囲メモ**: 既完了14件 + B3 3件（pg_parquet PASS / parquet_fdw・parquet_s3_fdw 深追いせず据え置き）+ B4 4件（wrappers はオーナー決定2Aで見送り・対応中維持確定済み）+ 据え置き5件（新規準備なし・判断待ち整理のみ）。

### 実測根拠（PR・HEAD・Run）

| PR | HEAD | Run | 状態 | 要旨 |
|---|---|---|---|---|
| `#1829` | `154a735dba` | — | `READY` | 既完了14件の公開文案直接入力（hll/pg_hashids/icu_ext/pgauditlogtofile/pgextwlist/sqlite_fdw/mongo_fdw/mysql_fdw/redis_fdw/tds_fdw/pg_clickhouse/pljava/plv8/pgsodium） |
| `#1901` | `14b2b1c0e0` | `52448239649` | `PASS` | pgsodium PG17 中央アダプタ・共有パッケージ実測 PASS |
| `#1902` | `4268b1e6f0` | `52448499217` | `PASS` | redis_fdw PG18 中央契約実測 PASS |
| `#1907` | `6dbb2122bf` | `52451015028` | `PASS` | mysql_fdw PG18 中央契約実測 PASS |
| `#1909` | `50a1db33df` | `52451179571` | `PASS` | pg_clickhouse PG18 中央契約実測 PASS |
| `#1910` | `90fbc5a3ff` | — | `READY` | plv8 PG18 中央アダプタ・共有パッケージ候補 |
| `#1886` | `a4f3872f4d` | `52419530924` | `PASS` | B3 pg_parquet PG18 中央契約・機能保証 10/10 PASS（Artifact 18104311785） |
| `#1883` | `9f6fda2c3a` | `52412643080` | `DEFERRED_FAILURE` | B3 parquet_fdw probe failure（Run 52408785312 / 52412643080）。深追い再probeせず据え置き退避 |
| `#1873` | `09d5539e` | `52412060440` | `DEFERRED_FAILURE` | B3 parquet_s3_fdw probe failure。深追い再probeせず据え置き退避 |
| `#1888` | `ee4a424872` | `52436396402` | `PASS` | B4 pg_graphql PG18 中央契約実測 PASS（Artifact 18110121322） |
| `#1896` | `3b0c7b3e58` | `52438320423` | `PASS` | B4 pg_jsonschema PG18 中央契約・30/30 PASS（Artifact 18111151832） |
| `#1898` | `a5f9ea95a3` | `52445004534` | `PASS` | B4 vectorscale PG18 中央候補実測 PASS（前 Run 52439587391 PASS・#1895 fd4c50a23f 参照、恒久集約 NOTICE 未供給） |
| `#1897` | `277054c391` | `52443758740` | `SKIPPED_BY_OWNER_2A` | B4 wrappers（#1904 e25c8bca39・catalog#33 030f20ae68 にて今回見送り・対応中維持へ反映済み） |
| `#1866` | `e240040e97` | — | `DEFERRED_OUT_OF_SCOPE` | 据え置き5件（zombodb #1862・pg_mooncake #1861・citus/documentdb/pg_net #1863、新規準備なし・判断待ち） |

### 判断選択肢と推奨

- **収録**: 既完了14件 + pg_parquet + pg_graphql + pg_jsonschema + vectorscale を正式収録（閉包 NOTICE・PG19 非対応注記承認条件；vectorscale は恒久集約 NOTICE 条件付き分離も可）
- **据え置き**: parquet_fdw・parquet_s3_fdw（深追いなし）および据え置き5件（zombodb/pg_mooncake/citus/documentdb/pg_net）は据え置き／対象外維持で確定
- **見送り**: wrappers はオーナー決定に従い今回見送り・対応中維持（#1904 / catalog#33 整合済み）
- **推奨**: 収録（既完了14件+pg_parquet+pg_graphql+pg_jsonschema+vectorscale）＋据え置き（parquet系2件＋据え置き5件）＋見送り（wrappers）

### 収録確定後に必要な適用手順

1. 承認確定リストの対応 PG 枠・実配布閉包 NOTICE（pg_parquet / pg_graphql / pg_jsonschema / vectorscale）を確定する。
2. 本番 build（pgextwin/build）で正式ビルド・署名・配布 ZIP を生成する。
3. pgextwin/catalog へレジストリ追加・#1829 公開文案反映を行い、収録確定分を site/data/not-included.json から同時控除する（#1833 / #1834 基準）。
4. build_site.py --check と非収録分類テスト全件 PASS を確認し公開反映する。

## 3. グループC1候補（親分子 `0/3` 不変）

- **対象拡張（3件）**: `pg_jieba`, `pg_tokenizer`, `zhparser`
- **範囲メモ**: 全文検索系3件。pg_jieba・zhparser は PG15–19、pg_tokenizer は PG15–18（PG19 は上流 pgrx =0.16.1 固定のため非対応）。

### 実測根拠（PR・HEAD・Run）

| PR | HEAD | Run | 状態 | 要旨 |
|---|---|---|---|---|
| `#1892` | `d7a9d0e67c` | `52446142742` | `PASS` | pg_jieba（2.0.1, PG15–19）中央静的 K4・機能保証 PASS（#1880 Run 52416175467 / #1892 Run 52427035054 PASS 含む） |
| `#1890` | `50fbc88adc` | `52424611795` | `PASS` | pg_tokenizer（0.1.1, PG15–18）静的ライセンス参照 PASS（#1882 Run 52416187266 PASS；#1900 b5a6666820 Run 52444782600 実行中、gemma2b/wiki_tocken 除外維持） |
| `#1891` | `8a775a0347` | `52446900576` | `PASS` | zhparser（2.3, PG15–19）中央静的 SCWS・機能保証 PASS（#1881 Run 52420854177 / #1891 Run 52427030368 PASS 含む） |

### 判断選択肢と推奨

- **収録**: 3件まとめて正式収録（pg_jieba PG15–19、zhparser PG15–19、pg_tokenizer PG15–18・PG19 非対応注記付き）
- **据え置き**: pg_jieba・zhparser のみ先行収録し、pg_tokenizer は #1900 完了・閉包 NOTICE 最終確認後へ据え置き
- **見送り**: 3件とも今回バッチは見送り
- **推奨**: 収録（3件まとめて；pg_tokenizer 閉包 NOTICE を厳格条件とする場合は pg_jieba・zhparser 先行）

### 収録確定後に必要な適用手順

1. 同梱辞書（pg_jieba）・SCWS 静的リンク（zhparser）・pg_tokenizer 閉包 NOTICE（gemma2b/wiki_tocken 除外維持）を承認する。
2. 本番 build（pgextwin/build）で正式ビルド・署名を実施する。
3. pgextwin/catalog へレジストリ追加（pg_tokenizer の PG19 非対応注記含む）を行う。
4. build_site.py --check で生成差分を検証し公開反映する。

## 4. グループA正式収録（親分子 `0/3` 不変）

- **対象拡張（3件）**: `pg_stat_kcache`, `pg_uuidv7`, `pg_similarity`
- **範囲メモ**: 新規準備なし・既存実測根拠の整理と判断待ちのみ。

### 実測根拠（PR・HEAD・Run）

| PR | HEAD | Run | 状態 | 要旨 |
|---|---|---|---|---|
| `#1848` | `1ce2eae75b` | — | `READY` | pg_stat_kcache Windows I/O 中央ビルド接続入力（#1824 4d16a5dcc3 公開文案あり） |
| `#1843` | `0eebac24dd` | — | `READY` | pg_uuidv7 中央ビルド接続・MPL-2.0 対応ソース入力（#1824 4d16a5dcc3 公開文案あり） |
| `#1845` | `c624e387da` | — | `READY` | pg_similarity 中央アダプタ・Test Contract 直接入力（#1824 4d16a5dcc3 公開文案あり） |

### 判断選択肢と推奨

- **収録**: 3件まとめて正式収録（pg_uuidv7 の MPL-2.0 対応ソース配置確認を含む）
- **据え置き**: 次バッチへ据え置き
- **見送り**: 今回公開バッチから見送り
- **推奨**: 収録（3件まとめて・新規準備なし）

### 収録確定後に必要な適用手順

1. 本番 build（pgextwin/build）で3件の正式ビルド・署名および pg_uuidv7 MPL-2.0 対応ソース配置を確認する。
2. #1824 の EN/JA 公開文案と pgextwin/catalog レジストリへ反映する。
3. site/data/not-included.json から pg_uuidv7・pg_similarity を同時控除する（#1833 / #1834 基準）。
4. build_site.py --check で検証し公開反映する。

## 5. odbc_fdw 正式収録更新（親分子 `0/1` 不変）

- **対象拡張（1件）**: `odbc_fdw`
- **範囲メモ**: ShutenOishi/odbc_fdw（626e73e9fa01b502ab18effa345309e89fd1217f、PG15–19）。新規準備なし・判断待ち整理のみ。

### 実測根拠（PR・HEAD・Run）

| PR | HEAD | Run | 状態 | 要旨 |
|---|---|---|---|---|
| `#1841` | `a29e0e10ec` | `52308418807` | `PASS` | PG15–19 5パッケージ + 5 NOTICE ZIP 全量検証 PASS |
| `#1824` | `4d16a5dcc3` | — | `READY` | EN/JA 公開文案直接入力済み（既存根拠 #1751） |

### 判断選択肢と推奨

- **収録**: 正式収録更新を承認（PG15–19 署名・レジストリ更新適用）
- **据え置き**: 現行版維持のまま次バッチへ据え置き
- **見送り**: 今回更新を見送り
- **推奨**: 収録（正式収録更新を承認・新規準備なし）

### 収録確定後に必要な適用手順

1. PG15–19 の 5 パッケージおよび 5 NOTICE ZIP を正式署名し SHA-256 を確定する。
2. pgextwin/catalog レジストリを更新し、#1824 の EN/JA 更新案内を反映する。
3. build_site.py --check で生成差分を検証し公開反映する。

## オーナー一括回答用テンプレート（1行コピー用）

- `1(pg_statsinfo): 収録(#1857実測PASS条件) / 2(B): 既完了14+pg_parquet+pg_graphql+pg_jsonschema+vectorscale収録・parquet系2件+据え置き5件据え置き・wrappers見送り / 3(C1): 3件収録(pg_tokenizer PG15-18) / 4(A): 3件収録 / 5(odbc_fdw): 更新収録`
