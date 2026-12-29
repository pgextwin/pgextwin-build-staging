# グループA（3件）＋ odbc_fdw 正式収録更新（1件）正式収録判断入力

- **位置づけ**: 収録準備1〜5を公開直前の1回判断へ提示するための、グループA 3件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`）＋ `odbc_fdw` 正式収録更新 1件の判断入力（既存証跡の棚卸しと判断材料整理のみ・新規技術準備/probe/再ビルドなし）。
- **進捗**: 内部「グループA＋odbc_fdw正式収録判断入力」 **`0/1 → 1/1`**。親の「グループA正式収録 **`0/3`**」「`odbc_fdw` 正式収録更新 **`0/1`**」はオーナー判断・適用前につき不変。
- **参照のみの上流ドラフトPR（未変更）**:
  - `pgextwin/build#8`（HEAD `aa66f61f317ef48188881d60a72516d572be0f1d` / `feat/odbc-fdw-fork-source`）: `odbc_fdw` を `CartoDB/odbc_fdw`（`dfb157dbf75c41381687608caf8fd35e2f973493`）から `ShutenOishi/odbc_fdw`（`626e73e9fa01b502ab18effa345309e89fd1217f`）へ切替え、`pg18-compat.patch` を削除（4ファイル）。
  - `pgextwin/catalog#29`（HEAD `c6035a437fe7316b12c7d37e86566eb76a8513f1` / `feat/grant-current-slsa`）: install grant 生成で `legacy-slsa` と `current-slsa`（`pgextwin/build` リリースタグ由来）を分類し、既収録63拡張の自前フォーク更新枠（`odbc_fdw` 等）の検証を通す前提変更（2ファイル、250+46=296スロット分割不変）。
- **共通公開文案**: `pgextwin/pgextwin-build-staging#1824`（HEAD `4d16a5dcc3e6756c61b272e5132fe4ce3706aed9`、EN/JA サイト要約・Discussions 告知ドラフト）。

## 1. 一括判断サマリー

| 対象 | 区分 | 版 / 参照 | 対応PG枠 | 主な技術証跡（PR / Run / Receipt） | 主な制約・注記 | 推奨判断 |
| --- | --- | --- | --- | --- | --- | --- |
| `pg_stat_kcache` | グループA 新規 | `2.3.2` (`REL2_3_2`) | PG15–19 | `#1746` Run `52308630295` PASS (5/5) / `#1848` (`1ce2eae75b`) / `#1824` | 本番 `build` Windows実行は未dispatch。`not-included.json` 外。 | **収録**（本番build・署名後適用） |
| `pg_uuidv7` | グループA 新規 | `1.8.0` (`v1.8.0`) | PG15–19 | `#1747` Run `52316684777` PASS (5/5) / `#1843` (`0eebac24dd`) / `#1824` | **MPL-2.0** 対応ソースZIP配置確認必須。本番 `build` 未dispatch。`catalog#33` 同時控除対象。 | **収録**（MPL-2.0確認・本番build後適用） |
| `pg_similarity` | グループA 新規 | `1.0` (`master`) | PG15–19 | `#1749` Run `52312086517` PASS (5/5) / `#1845` (`c624e387da`) / `#1824` | 本番 `build` 未dispatch。PG19 C11条件維持。`catalog#33` 同時控除対象。 | **収録**（本番build・署名後適用） |
| `odbc_fdw` | 正式収録更新（既収録63枠） | `0.5.2.3` (SQL `0.5.2`, `ShutenOishi/odbc_fdw`) | PG15–19 | `build#8` (`aa66f61f31`) Run `52308418807` PASS (5pkg+5NOTICE) / `#1841` (`a29e0e10ec`) / `catalog#29` (`c6035a437f`) / `#1824` | 候補SLSAはブランチ検証であり正式リリースタグ署名ではない。`catalog#29`（`current-slsa`）が適用前提。 | **収録**（`build#8`・`catalog#29`連携適用） |

## 2. 各件の詳細判断材料と収録確定後の適用手順

### 2.1 `pg_stat_kcache`（グループA 1/3）
- **対象・版・対応PG枠**: `pg_stat_kcache` `2.3.2`（`REL2_3_2`、PG15–19、PostgreSQL License、想定中央ZIP `pg_stat_kcache-REL2_3_2-pg{major}-windows-x64.zip`）。
- **技術証跡**:
  - 元実測: `staging#1746`（HEAD `ea797e33b518b0cf78815da75eec4a4671960a93`）Run `52308630295` PASS（PG15: `18055957731` / PG16: `18055149018` / PG17: `18055638526` / PG18: `18056972408` / PG19: `18054169803`、LocalService + 正の I/O カウンタ 5/5、130/130 内部メンバー照合済）。
  - 中央ビルド直接入力: `staging#1848`（HEAD `1ce2eae75b43d888da3d6c3f78e7bab9db4ebfb5`、patch SHA-256 `40eec8715f2cb9ac7833c31ce3af22b1fe81867f22ffb6ba5983f89fafcc02af`、NOTICE SHA-256 `7b15113f2c5cdae8b2c4be76ecba17e645ce7ba27668e39c90736e45b3f1debd`、K4 + `verify-license-bytes.py` 10/10 PASS、3件結合適用 `#1843→#1848→#1845` & `THIRD-PARTY-NOTICES` 66/66 PASS）。
- **制約・注記**: 本番 `pgextwin/build` での Windows ネイティブ実行（`build-extension.yml`）は未実施。`catalog#33` `not-included.json` には未掲載のため控除作業は不要。
- **判断選択肢と推奨**: 収録（**推奨**）／据え置き／見送り。
- **収録確定後の適用手順**:
  1. `pgextwin/build`（基準 `93f49fe5102a19fe524049d520467feab73571eb` 以降）へ `#1848` `candidate.patch` を適用（3件一括時は `#1843 → #1848 → #1845` 順）。
  2. `build-extension.yml`（`extension=pg_stat_kcache`, PG15–19）で正式ビルド・署名・NOTICE を確定。
  3. `pgextwin/catalog` レジストリ登録と `#1824` EN/JA 文案の確定値反映を行い、`build_site.py --check` を通過後に公開。

### 2.2 `pg_uuidv7`（グループA 2/3）
- **対象・版・対応PG枠**: `pg_uuidv7` `1.8.0`（`v1.8.0`、PG15–19、**MPL-2.0**、想定中央ZIP `pg_uuidv7-v1.8.0-pg{major}-windows-x64.zip`）。
- **技術証跡**:
  - 元実測: `staging#1747`（HEAD `b209ebd29ca7a767d9ab522fbb9c03f96489a9f6`）Run `52316684777` PASS（PG15: `18058529429` / PG16: `18059521801` / PG17: `18059376981` / PG18: `18060700634` / PG19: `18058369053`、smoke 9/9・11 DLL exports、40/40 上流 blob 一致・49/49 対応ソースZIP決定的検証済）。
  - 中央ビルド直接入力: `staging#1843`（HEAD `0eebac24dd4bbe3d4146b8ddbc67014a0198f275`、11ファイルパッチ、K4 3/3 PASS、結合適用 `#1843→#1848→#1845` PASS）。
- **制約・注記**: リリース時に MPL-2.0 対応ソース ZIP 配置の確認が必須。本番 `pgextwin/build` Windows 実行は未実施。`catalog#33` の `not-included.json`（`in-progress`）および `in-progress-candidate.json` に掲載されており、収録確定時に同時控除が必要。
- **判断選択肢と推奨**: 収録（**推奨**）／据え置き／見送り。
- **収録確定後の適用手順**:
  1. `pgextwin/build` へ `#1843` `candidate.patch` を適用（3件一括時は `#1843 → #1848 → #1845` 順）。
  2. `build-extension.yml`（`extension=pg_uuidv7`, PG15–19）で正式ビルド・署名し、MPL-2.0 対応ソース ZIP 配置と正式 SHA-256 を確定。
  3. `pgextwin/catalog` レジストリ登録・`#1824` EN/JA 文案反映と同時に `site/data/not-included.json`・`site/data/in-progress-candidate.json` から `pg_uuidv7` を控除し、`build_site.py --check` 通過後に公開。

### 2.3 `pg_similarity`（グループA 3/3）
- **対象・版・対応PG枠**: `pg_similarity` `1.0`（`master` 固定、PG15–19、上流 `COPYRIGHT` + PG別固定 `NOTICE.md`、想定中央ZIP `pg_similarity-master-pg{major}-windows-x64.zip`）。
- **技術証跡**:
  - 元実測: `staging#1749`（HEAD `3bdb6810e2b3ae4d945832b6720817ec72dc8ab9`）Run `52312086517` PASS（PG15: `18057187840` / PG16: `18056309499` / PG17: `18058586035` / PG18: `18058316056` / PG19: `18057372514`、83 DLL exports・13 smoke checks、qgram empty/short 修正 + GIN 整合、PG19 C11 条件維持）。
  - 中央ビルド直接入力: `staging#1845`（HEAD `c624e387da0041494845b90a42db12fe492758cd`、patch SHA-256 `2001f3c2f4438564d46cc441140902a1d7f1faf6e0cc1aa89aeb305493975fcf`、K4 + `verify-license-bytes.py` 10/10 PASS、結合適用 `#1843→#1848→#1845` & `THIRD-PARTY-NOTICES` 66/66 PASS）。
- **制約・注記**: 本番 `pgextwin/build` Windows 実行は未実施。`catalog#33` の `not-included.json`（`in-progress`）および `in-progress-candidate.json` に掲載されており、収録確定時に同時控除が必要。
- **判断選択肢と推奨**: 収録（**推奨**）／据え置き／見送り。
- **収録確定後の適用手順**:
  1. `pgextwin/build` へ `#1845` `candidate.patch` を適用（3件一括時は `#1843 → #1848 → #1845` 順）。
  2. `build-extension.yml`（`extension=pg_similarity`, PG15–19）で正式ビルド・署名・NOTICE を確定。
  3. `pgextwin/catalog` レジストリ登録・`#1824` EN/JA 文案反映と同時に `site/data/not-included.json`・`site/data/in-progress-candidate.json` から `pg_similarity` を控除し、`build_site.py --check` 通過後に公開。

### 2.4 `odbc_fdw`（正式収録更新 1/1・既収録63拡張の自前フォーク切替）
- **対象・版・対応PG枠**: `odbc_fdw` `0.5.2.3`（SQL `default_version` `0.5.2`、PG15–19、`CartoDB/odbc_fdw` `dfb157dbf75c41381687608caf8fd35e2f973493` → `ShutenOishi/odbc_fdw` `626e73e9fa01b502ab18effa345309e89fd1217f`、`LICENSE` SHA-256 `faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4` 不変、`pg18-compat.patch` 削除）。
- **技術証跡**:
  - 上流ビルドPR: `pgextwin/build#8`（HEAD `aa66f61f317ef48188881d60a72516d572be0f1d`）、Windows 候補 Run `52308418807` PASS（5パッケージ: PG15 `18055586891` / PG16 `18054044559` / PG17 `18056635414` / PG18 `18054783138` / PG19 `18054319324`、5 NOTICE receipt: PG15 `18055162504` / PG16 `18056515450` / PG17 `18055962408` / PG18 `18054839872` / PG19 `18055392584`）。
  - staging 全量検証: `staging#1841`（HEAD `a29e0e10ec1ea66c58ca6efac2909aa9858aea98`、10 ZIP・183,812 B・75内部メンバー・5 SPDX・5候補SLSA確認・回帰 11/11 PASS、`releaseAsset=null`・`formalBindingCount=0`）、先行資料 `staging#1751`（`fa27cf587a6fb91be8987f00fc2df06f76ad6204`）。
  - catalog 側前提PR: `pgextwin/catalog#29`（HEAD `c6035a437fe7316b12c7d37e86566eb76a8513f1`、`current-slsa` 分類対応）。
- **制約・注記**: Run `52308418807` の SLSA 検証は候補ブランチに対する確認であり、正式リリースタグ provenance や独立署名検証ではない。正式更新適用には `pgextwin/catalog#29` の先行または同時マージが必須。既収録63枠の更新のため `not-included.json` 控除は不要。
- **判断選択肢と推奨**: 収録（**推奨**：正式収録更新を承認）／据え置き（現行版維持）／見送り。
- **収録確定後の適用手順**:
  1. `pgextwin/build#8` をマージし、リリースタグから PG15–19 の 5パッケージおよび 5 NOTICE ZIP を正式ビルド・署名・`current-slsa` provenance 付きで確定。
  2. `pgextwin/catalog#29`（`feat/grant-current-slsa`）を先行または同時マージして `current-slsa` 分類を有効化。
  3. `pgextwin/catalog` のレジストリ・install grant・署名付き feed の `odbc_fdw` 5スロットを更新し、`#1824` の EN/JA 更新案内を反映。
  4. `test_build_install_grant.py` および `build_site.py --check` を含む全検証通過後に公開。

## 3. 禁止操作・非実施確認
- 正式収録・公開・署名・マージ・上流送信・workflow dispatch・新規 probe/再ビルドは未実施。
- `pgextwin/catalog`・`pgextwin/build` への変更は未実施（`build#8`・`catalog#29` は読み取り参照のみ）。
- `pg_statsinfo` Catalog/CLI 実測（完了済み）の再確認および `parquet` 系の再probeは未実施。
