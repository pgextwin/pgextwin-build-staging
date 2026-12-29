# 正式収録一括判断 統合提示入力（オーナー1回判断用）

- **目的**: 既存の個別判断入力3件（`staging#1917` `pg_statsinfo`＋C1、`staging#1919` グループB、`staging#1920` グループA＋`odbc_fdw`）を1件に統合し、オーナーが1回で全24項目（収録候補16件＋見送り1件＋据え置き7件）を一括判断できる提示入力を提供する。
- **参照元の個別判断入力PR（既存証拠参照のみ・新規準備なし）**:
  - `staging#1917`（HEAD `3c470c3d29c5a1c9c00746694757c2f92d278f9b`）: `pg_statsinfo`（1）＋ グループC1（3）
  - `staging#1919`（HEAD `9ac8ee744f88411a3c0291f657f71aae39f1fe11`）: グループB（B4 4＋中央契約4＋B3 `pg_parquet` 1＋据え置き7）
  - `staging#1920`（HEAD `feb9baf01f9949d337d56d21a205dca777604e35`）: グループA（3）＋ `odbc_fdw` 正式収録更新（1、`pgextwin/build#8`・`pgextwin/catalog#29` 参照）
- **進捗**: 内部「正式収録一括判断 統合提示入力」 **`0/1 → 1/1`**。親分子（`pg_statsinfo` `0/1`・グループB候補 `14/26`・B4 `0/5`・グループC1 `0/3`・グループA `0/3`・`odbc_fdw` `0/1`・非収録分類 `0/1`・対応中一覧 `0/1`）はいずれも判断・適用前につき不変。

## 1. オーナー1回判断サマリー（全24項目）

### D1. `pg_statsinfo` 移植（1件・親 `0/1` / 出典 `#1917`）

| 対象 | 対応PG枠 | 推奨判断 | 主な根拠（PR / Run / Receipt） | 制約・確認点 | `catalog#33` 控除 |
| --- | --- | --- | --- | --- | --- |
| `pg_statsinfo` | PG18（単枠先行） | **収録**（PG18単枠先行） | `#1858` Run `52392486265` PASS (`18090283787`) / Catalog・CLI `#1857` Run `52399060195` PASS (`18092643053`) / `#1879`・`#1865` | 6ファイル監視セット。PG19実験枠（`#1790` Run `52352963762`）は分離。NOTICE 最終承認。 | 要 |

### D2. グループC1（3件・親 `0/3` / 出典 `#1917`）

| 対象 | 対応PG枠 | 推奨判断 | 主な根拠（PR / Run / Receipt） | 制約・確認点 | `catalog#33` 控除 |
| --- | --- | --- | --- | --- | --- |
| `pg_jieba` | PG15–19 | **収録** | `#1892` Run `52446142742` PASS (`18113062396`) / `#1880` Run `52416175467` PASS | BSD-3-Clause＋同梱辞書 NOTICE 最終承認。 | 不要 |
| `pg_tokenizer` | PG15–18 | **収録**（PG19非対応注記） | `#1900` Run `52452660026` PASS (`18117770748`) / `#1890` Run `52424611795` PASS / `#1882` | PG19非対応（`pgrx =0.16.1`）、`gemma2b`/`wiki_tocken` 除外維持、閉包 NOTICE 承認。 | 不要 |
| `zhparser` | PG15–19 | **収録** | `#1891` Run `52446900576` PASS (`18113877085`) / `#1881` Run `52420854177` PASS | SCWS 1.2.3 静的リンク同梱 NOTICE 最終承認。 | 不要 |

### D3. グループB（B4 4件＋中央契約4件＋B3 `pg_parquet` 1件・親 `14/26` / B4 `0/5` / 出典 `#1919`）

| 対象 | 区分 | 推奨判断 | 主な根拠（PR / Run / Receipt） | 制約・確認点 | `catalog#33` 控除 |
| --- | --- | --- | --- | --- | --- |
| `pg_graphql` | B4 | **収録**（PG15–18・NOTICE条件） | `#1888` Run `52436396402` PASS (`18110121322`) / `#1872` | 実配布閉包 NOTICE 承認・PG19 非対応注記確認。 | 不要 |
| `pg_jsonschema` | B4 | **収録**（PG15–18・NOTICE＋控除条件） | `#1896` Run `52438320423` PASS (`18111151832`) / `#1871` (30/30) | 閉包 NOTICE 承認・PG19 非対応注記・非収録同時控除。 | 要 |
| `vectorscale` | B4 | **条件付き収録**（恒久集約NOTICE条件） | `#1898` Run `52445004534` PASS (`18112603604`) / Run `52439587391` / `#1874` (19/19) | 恒久集約 NOTICE 未供給（`formalPackageReady=false`）。厳格条件時は次バッチ分離可。 | 不要 |
| `wrappers` | B4 | **見送り**（オーナー決定2A） | `#1897` Run `52443758740` PASS (`18113132974`) / `#1904`・`catalog#33` | オーナー決定 2A 反映済み（対応中10件目維持）。 | 不要（維持） |
| `icu_ext` | B 中央契約 | **収録** | `#1914` Run `52457307923` PASS (`18116634296`) / `#1829` | 同梱 ICU NOTICE 承認・非収録同時控除。 | 要 |
| `hll` | B 中央契約 | **収録** | `#1911` Run `52456006250` PASS (`18116284127`) / `#1829` | 正式ビルド・署名・非収録同時控除。 | 要 |
| `pg_hashids` | B 中央契約 | **収録**（Run `52461206009` PASS・receipt検収済） | `#1913`（`d7cbe98fa0`）Run `52461206009` PASS（HEAD `2e4ccf6e90`, Artifact `18120126981`, 独立照合23/23；旧Run `52454301327` 置換） / `#1829` | 正式ビルド・署名・非収録同時控除。 | 要 |
| `sqlite_fdw` | B 中央契約 | **収録** | `#1916` Run `52457303371` PASS (`18118840243`) / `#1829` | 静的 SQLite NOTICE 承認・非収録同時控除。 | 要 |
| `pg_parquet` | B3 | **収録**（閉包NOTICE条件） | `#1886` Run `52419530924` PASS (`18104311785` 検収済・10/10) | 実配布閉包 NOTICE（`redistributionNoticeComplete=false`）最終承認。 | 不要 |

### D4. グループA（3件・親 `0/3` / 出典 `#1920`）

| 対象 | 対応PG枠 | 推奨判断 | 主な根拠（PR / Run / Receipt） | 制約・確認点 | `catalog#33` 控除 |
| --- | --- | --- | --- | --- | --- |
| `pg_stat_kcache` | PG15–19 | **収録**（本番build後適用） | `#1746` Run `52308630295` PASS (5/5) / `#1848` (`1ce2eae75b`) / `#1824` | 本番 `build` 未dispatch。`#1843→#1848→#1845` 結合適用検証済。 | 不要 |
| `pg_uuidv7` | PG15–19 | **収録**（MPL-2.0確認後適用） | `#1747` Run `52316684777` PASS (5/5) / `#1843` (`0eebac24dd`) / `#1824` | **MPL-2.0** 対応ソース ZIP 配置確認必須。本番 `build` 未dispatch。 | 要 |
| `pg_similarity` | PG15–19 | **収録**（本番build後適用） | `#1749` Run `52312086517` PASS (5/5) / `#1845` (`c624e387da`) / `#1824` | 本番 `build` 未dispatch。PG19 C11 条件維持。 | 要 |

### D5. `odbc_fdw` 正式収録更新（1件・親 `0/1` / 出典 `#1920`）

| 対象 | 対応PG枠 | 推奨判断 | 主な根拠（PR / Run / Receipt） | 制約・確認点 | `catalog#33` 控除 |
| --- | --- | --- | --- | --- | --- |
| `odbc_fdw` | PG15–19 | **収録**（正式収録更新） | `pgextwin/build#8` (`aa66f61f31`) Run `52308418807` PASS (5pkg+5NOTICE) / `#1841` (`a29e0e10ec` 11/11 PASS) / `pgextwin/catalog#29` (`c6035a437f`) / `#1824` | 候補SLSAはブランチ検証。適用には `pgextwin/catalog#29`（`current-slsa` 分類）が前提。 | 不要（既収録63枠） |

### D6. 据え置き 7件（親分子不変 / 出典 `#1919`）

| 対象 | 区分 | 推奨判断 | 根拠PR / Run | 据え置き理由 |
| --- | --- | --- | --- | --- |
| `zombodb` | B4 | **据え置き**（対象外維持） | `#1862` / `#1866` | 上流アーカイブ済み・PG 13–15 のみ対応。 |
| `parquet_fdw` | B3 | **据え置き**（深追いなし） | `#1883` / `#1868` (Run `52408785312` / `52412643080` fail) | vcpkg Arrow C++20 `std::span` 要件で MSVC ビルド失敗。既定方針により深追い再probeせず退避。 |
| `parquet_s3_fdw` | B3 | **据え置き**（深追いなし） | `#1873` / `#1868` (Run `52412060440` fail) | PG17 probe failure。既定方針により深追い再probeせず退避。 |
| `pg_mooncake` | B3 | **据え置き**（対象外維持） | `#1861` / `#1866` | Windows ビルド基盤未成立。 |
| `citus` | B6 | **据え置き**（対象外維持） | `#1863` / `#1866` | Windows MSVC 移植非対象。 |
| `documentdb` | B6 | **据え置き**（対象外維持） | `#1863` / `#1866` | Linux 専用依存群のため Windows 非対象。 |
| `pg_net` | B6 | **据え置き**（対象外維持） | `#1863` / `#1866` | POSIX/libcurl 非同期ワーカー依存のため Windows 非対象。 |

## 2. 判断確定後の適用手順（全体順序）

1. **一括判断の確定**: オーナーが D1〜D6（全24項目）の「収録／条件付き収録／見送り／据え置き」を確定する。
2. **Build 側適用（`pgextwin/build`）**:
   - `pg_statsinfo`（PG18 監視セット6ファイル）・C1 3件（`#1892`/`#1900`+`#1890`/`#1891`）・Group B 承認枠・Group A 3件（`#1843 → #1848 → #1845` 結合適用）を正式ビルド・署名・NOTICE（および `pg_uuidv7` MPL-2.0 対応ソース ZIP 配置）確定。
   - `odbc_fdw` は `pgextwin/build#8` をマージし、リリースタグから PG15–19 の 5pkg＋5NOTICE を `current-slsa` provenance 付きで確定。
3. **Catalog・Grant・公開文案適用（`pgextwin/catalog`）**:
   - `pgextwin/catalog#29`（`current-slsa` 分類）を先行または同時適用し、`odbc_fdw` 5スロットおよび新規承認拡張のレジストリ・install grant・signed feed・`#1824`/`#1829` EN/JA 文案を反映。
4. **非収録・対応中一覧の同期反映（`staging#1912` 手順・`catalog#33` 基準）**:
   - 収録確定した項目（`pg_statsinfo`, `pg_jsonschema`, `icu_ext`, `hll`, `pg_hashids`, `sqlite_fdw`, `pg_uuidv7`, `pg_similarity` のうち確定分）を `site/data/not-included.json` と `site/data/in-progress-candidate.json` から同時控除し、`wrappers`（決定2A）および据え置き7件を維持。`build_site.py --check` を含む全検証通過後に公開。
5. **上流連絡の再統合（`staging#1915` 基準）**:
   - 確定した正式収録結果に基づき、残り宛先（`defer 0/1`・`watch 0/6`・`hold 0/48`）の送信可否・文面差し替え・保留継続を反映し、オーナー承認後にのみ実送信する。

## 3. 非実施・制約確認
- 既存証拠の参照・統合のみ（新規技術準備・再probe・`parquet` 深追い・`pg_statsinfo` Catalog/CLI 再確認は未実施）。
- 正式収録・公開・署名・マージ・上流送信・workflow dispatch・`pgextwin/catalog`/`pgextwin/build` への変更はいずれも未実施。

## 4. 鮮度照合結果（2026-12-29 15:14 JST 時点・read-only）
- **出典PR・上流参照PR**: `#1917`（`3c470c3d29`）・`#1919`（最新HEAD `9ac8ee744f`）・`#1920`（`feb9baf01f`）、および `pgextwin/build#8`（`aa66f61f31`）・`pgextwin/catalog#29`（`c6035a437f`）・`pgextwin/catalog#33`（`030f20ae68`）はいずれも OPEN / Draft で一致。
- **最新実測の反映点**:
  - `pg_hashids`（`#1913` HEAD `d7cbe98fa0565bf58e26f408c15398b8f6d0bb5a`）: 新 Run `52461206009`（HEAD `2e4ccf6e90a9c5de7bfa213e802b4ac957081c85`）が **`completed / success`**（Artifact `18120126981`、実receipt検収PASS・独立照合23/23、`#1919` HEAD `9ac8ee744f` へ成功8/8反映済み；旧Run `52454301327` failure を置換）となったため、推奨を **「収録」** へ更新。
  - `plv8`（`#1910` `90fbc5a3ff`、グループB既完了14内数の中央接続候補）: Run `52452008897` は引き続き **`in_progress`**（`conclusion: null`、唯一の未完了Run・PASS計上しない）。
- **補足（最新HEAD注記）**: `#1914`（`icu_ext`、最新HEAD `0e4971d1b3`）・`#1916`（`sqlite_fdw`、最新HEAD `9456db345c`）は既取得 PASS Run（`52457307923`・`52457303371`）を維持しつつ最新 HEAD を記録。
