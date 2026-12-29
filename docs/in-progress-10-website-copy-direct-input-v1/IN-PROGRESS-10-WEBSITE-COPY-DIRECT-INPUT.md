# 対応中一覧の公開・Website 反映 最終直接入力パック（ドラフト）

- **対象**: 残工程 7「対応中一覧の公開・Website 反映（0/1）」向け最終直接入力（`pgextwin/catalog#33` 最新 HEAD 基準）
- **ステータス**: ドラフト（**未公開・未マージ・未署名・正式収録なし・上流未送信・workflow_dispatch なし**）
- **進捗管理**: 内部「対応中一覧 公開・Website 反映 直接入力」`0/1 → 1/1`（親分子「対応中一覧の公開・Website 反映 `0/1`」「非収録ページ分類 `0/1`」は正式収録確定後の公開適用まで不変）
- **基準アンカー**:
  - `pgextwin/catalog#33`（`feat/in-progress-list-page-candidate-v1`, HEAD `030f20ae684f092b06c08577edd87559c50dc949`）: 非収録 `10 / 7 / 5 / 9 = 31 件`、対応中 **10 件**（`wrappers` 追加、`pgagent` は `out-of-scope`）
  - `pgextwin/pgextwin-build-staging#1904`（HEAD `e25c8bca3910bdb5562b589853348bf31801e494`）: `wrappers` 対応中 10 件目登録直接入力
  - `pgextwin/catalog#32`: `main` へ先行マージ済み（merge commit `146be91bf9c7f8f3546b58daefffd40d85f5ee90`）

## 1. Website 公開ページ共通文面（EN / JA）

### 日本語（JA）
- **ページタイトル**: `対応中の拡張機能一覧 — pgextwin`
- **見出し**: `対応中の拡張機能`
- **件数表示**: `対応中: 10 件`（template: `対応中: {count} 件`）
- **リード文**: 審査済みの非収録項目データをもとに、Windows 向けパッケージ化や調査を進めている拡張機能をまとめた一覧です。
- **分類見出し**: `対応中` — Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **注記**: 本一覧への掲載は調査・Windows 向けパッケージ化作業中であることを示すものであり、正式収録や公開時期を保証するものではありません。

### English (EN)
- **Page Title**: `Extensions in Progress — pgextwin`
- **Heading**: `Extensions in progress`
- **Count Display**: `10 extensions currently in progress`（template: `{count} extensions currently in progress`）
- **Intro**: PostgreSQL extensions currently under active investigation or Windows packaging work, sourced from the reviewed non-included catalog records.
- **Category Label**: `In progress` — Extensions currently under active investigation, Windows build verification, or packaging work.
- **Disclaimer Note**: Listing here indicates active investigation or Windows packaging work only; it does not guarantee formal catalog inclusion or a release schedule.

## 2. 対応中 10 件 一覧表（id・表示名・状態・最終確認日）

| # | id | 表示名（JA） | Display Name (EN) | 状態（JA / EN） | 最終確認日 | Official URL |
|---:|---|---|---|---|---|---|
| 1 | `pg_uuidv7` | pg_uuidv7 | pg_uuidv7 | 対応中 / In progress | `2026-12-21` | https://github.com/fboulnois/pg_uuidv7 |
| 2 | `hll` | postgresql-hll | postgresql-hll | 対応中 / In progress | `2026-12-21` | https://github.com/citusdata/postgresql-hll |
| 3 | `pg_jsonschema` | pg_jsonschema | pg_jsonschema | 対応中 / In progress | `2026-12-21` | https://github.com/supabase/pg_jsonschema |
| 4 | `sqlite_fdw` | sqlite_fdw | sqlite_fdw | 対応中 / In progress | `2026-12-21` | https://github.com/pgspider/sqlite_fdw |
| 5 | `icu_ext` | icu_ext | icu_ext | 対応中 / In progress | `2026-12-21` | https://github.com/dverite/icu_ext |
| 6 | `pg_hashids` | pg_hashids | pg_hashids | 対応中 / In progress | `2026-12-21` | https://github.com/iCyberon/pg_hashids |
| 7 | `pg_statsinfo` | pg_statsinfo（NTT） | pg_statsinfo | 対応中 / In progress | `2026-12-21` | https://github.com/ossc-db/pg_statsinfo |
| 8 | `pg_similarity` | pg_similarity | pg_similarity | 対応中 / In progress | `2026-12-21` | https://github.com/eulerto/pg_similarity |
| 9 | `pgsodium` | pgsodium | pgsodium | 対応中 / In progress | `2026-12-21` | https://github.com/michelp/pgsodium |
| 10 | `wrappers` | Supabase Wrappers（wrappers） | Supabase Wrappers (wrappers) | 対応中 / In progress | `2026-12-29` | https://github.com/supabase/wrappers |

### 各 10 件 公開理由文面（JA / EN）

1. **`pg_uuidv7`** — pg_uuidv7 / pg_uuidv7（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
   - **EN**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
2. **`hll`** — postgresql-hll / postgresql-hll（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
   - **EN**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
3. **`pg_jsonschema`** — pg_jsonschema / pg_jsonschema（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
   - **EN**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
4. **`sqlite_fdw`** — sqlite_fdw / sqlite_fdw（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
   - **EN**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
5. **`icu_ext`** — icu_ext / icu_ext（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
   - **EN**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
6. **`pg_hashids`** — pg_hashids / pg_hashids（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
   - **EN**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
7. **`pg_statsinfo`** — pg_statsinfo（NTT） / pg_statsinfo（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
   - **EN**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
8. **`pg_similarity`** — pg_similarity / pg_similarity（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
   - **EN**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
9. **`pgsodium`** — pgsodium / pgsodium（対応中 / In progress、最終確認日 `2026-12-21`）
   - **JA**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
   - **EN**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
10. **`wrappers`** — Supabase Wrappers（wrappers） / Supabase Wrappers (wrappers)（対応中 / In progress、最終確認日 `2026-12-29`）
   - **JA**: 複数の外部データラッパーを提供する拡張機能群です。Windows x64 向けのビルド構成および依存関係の検証を現在進めています。
   - **EN**: A suite of foreign data wrapper extensions for PostgreSQL. Windows x64 build configuration and dependency verification are currently in progress.

## 3. Website 側 反映先ファイル・差分案（`pgextwin/catalog`）

| 反映先ファイル | 差分案 |
|---|---|
| `site/data/not-included.json` | catalog #33 HEAD 030f20ae（10/7/5/9=31、wrappers 登録済み・pgagent out-of-scope）をベースとし、収録確定分 k 件を同時控除する。 |
| `site/data/in-progress-candidate.json` | catalog #33 HEAD 030f20ae（inProgressIds 10 件）から収録確定分 k 件を同時控除し、expectedCount / actualCount を 10 - k へ同期する。 |
| `tools/site/build_site.py` | (1) L282 の非収録件数アサーションを収録確定後の実数（31 - k）へ整合、(2) L319 の index.html 固定表記 (30) を動的件数 len(non) へ修正し in-progress.html 導線を追加、(3) site/{en,ja}/in-progress.html 生成（CSS 相対パス ../assets/styles.css）と site/sitemap.xml（en/in-progress.html, ja/in-progress.html）出力を追加、(4) L179 ナビまたは非収録ページ冒頭から in-progress.html への相互リンクを追加。 |
| `site/en/in-progress.html & site/ja/in-progress.html` | docs/website/in-progress-candidate/{en,ja}/in-progress.html を本番 site/{en,ja}/in-progress.html へ昇格生成（対応中 10 - k 件、EN/JA 件数・状態・最終確認日・公式リンク）。 |
| `site/en/index.html & site/ja/index.html` | build_site.py 再生成により非収録件数リンクおよび対応中一覧リンクを反映。 |
| `site/en/not-included.html & site/ja/not-included.html` | build_site.py 再生成により 4 分類（控除前 10/7/5/9=31）および対応中一覧への相互リンクを反映。 |
| `site/sitemap.xml` | en/in-progress.html および ja/in-progress.html の hreflang 対訳エントリを追加。 |
| `tools/site/test_not_included_classification.py & tools/site/test_in_progress_candidate.py` | 控除後件数・site/{en,ja}/in-progress.html 生成確認を含め unittest および build_site.py --check 全件 PASS を検証。 |

### 公開適用手順（収録確定・オーナー承認後に実行）

- 1. オーナー正式収録判断確定後、pgextwin/catalog #33（HEAD 030f20ae）を main（#32 merge 146be91b 適用済み）基準で競合確認する。
- 2. 正式収録確定分 k 件を site/data/not-included.json と site/data/in-progress-candidate.json から同時控除する。
- 3. tools/site/build_site.py へ site/{en,ja}/in-progress.html・index.html 動的件数・sitemap.xml 出力を組み込み、python3 tools/site/build_site.py を実行する。
- 4. python3 tools/site/build_site.py --check、python3 tools/site/render_in_progress_candidate.py --check、および python3 -m unittest tools/site/test_not_included_classification.py tools/site/test_in_progress_candidate.py が全件 PASS することを確認する。
- 5. オーナー承認後にのみマージ・Website 公開反映を実施する（本ドラフト時点では未適用）。

## 4. 未確認項目

1. 未確認: 公開適用時点での正式収録確定分 k 件の同時控除後件数（本直接入力は catalog #33 HEAD 030f20ae の控除前ベースライン対応中 10 件／非収録 31 件を定義）
2. 未確認: 各エントリの最終確認日（10 件中 9 件が 2026-12-21、wrappers が 2026-12-29。公開直前に最新化するかオーナー確認）
3. 未確認: 全 10 件の公式 URL に対する公開直前時点の HTTP 疎通・リダイレクト先確認
4. 未確認: catalog #33 の本番マージおよび Website 公開承認日時（#32 は 146be91b で先行マージ済み、#33 本番反映はオーナー最終承認待ち）

## 5. 公開直前チェックリスト

- [ ] catalog #33（HEAD 030f20ae、10/7/5/9=31）から正式収録確定分 k 件を site/data/not-included.json と site/data/in-progress-candidate.json から同時控除する
- [ ] tools/site/build_site.py L319 の固定表記 (30) を動的件数へ修正し、site/{en,ja}/in-progress.html と site/sitemap.xml を生成する
- [ ] 全 10 件（控除後 10 - k 件）の公式 URL 疎通・リダイレクト先を確認する
- [ ] build_site.py --check・render_in_progress_candidate.py --check・関連 unittest が全件 PASS することを確認する
- [ ] 公開文面へ内部保留詳細・私的情報・文字化けが混入していないことを確認する
- [ ] オーナーの最終承認を得てからマージ・Website 公開反映を行う
