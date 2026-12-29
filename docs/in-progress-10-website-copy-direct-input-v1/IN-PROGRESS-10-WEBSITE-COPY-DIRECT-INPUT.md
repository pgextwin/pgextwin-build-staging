# 対応中一覧 Website 公開・反映 直接入力パック（ドラフト）

- **対象**: 対応中一覧ページ（EN / JA）Website 公開文面および `pgextwin/catalog#33` 同期適用入力
- **ステータス**: ドラフト（**未公開・未マージ・未署名・正式収録なし・上流未送信・workflow_dispatch なし**）
- **進捗管理**: 内部「対応中一覧 直接入力 ready」`0/1 → 1/1`（親分子「対応中一覧の公開・Website 反映 `0/1`」「非収録ページ分類 `0/1`」は正式収録確定後の公開反映まで不変）
- **照合元・オーナー決定反映**:
  - `pgextwin/pgextwin-build-staging#1833`（HEAD `a6f5ca18043701b0e00a12f34acb783f52a830f2`）: 最新整合 **`9 / 7 / 5 / 9`（計 30 件）**、`pgagent` は `out-of-scope` へ移行済み。
  - `pgextwin/catalog#33`（`feat/in-progress-list-page-candidate-v1`, HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`）: 現 HEAD は旧 10 件ベースラインのため、本パックの同期手順で 9 件へ更新する。
  - **オーナー決定（2026-12-29 13:14 JST）1**: `pgextwin/catalog#32` は `main` へ先行マージ済み（merge commit `146be91bf9c7f8f3546b58daefffd40d85f5ee90`）。
  - **オーナー決定（2026-12-29 13:14 JST）2**: `wrappers` は今回は正式収録見送り・対応中ステータス維持（対応中から外さない）。実データ検証により `catalog main/#33` の非収録 30 件および `#1833` の 9 件には `wrappers` が未登録であることを確認済みのため、9 件配列へ無断差し替えせず下記セクション 3 に明示保持する。

## 1. Website 公開ページ共通文面（EN / JA）

### English (EN)
- **Page Title**: `Extensions in Progress — pgextwin`
- **Heading**: `Extensions in progress`
- **Count Display**: `9 extensions currently in progress`（template: `{count} extensions currently in progress`）
- **Intro**: PostgreSQL extensions currently under active investigation or Windows packaging work, sourced from the reviewed non-included catalog records.
- **Category Label**: `In progress` — Extensions currently under active investigation, Windows build verification, or packaging work.
- **Disclaimer Note**: Listing here indicates active investigation or Windows packaging work only; it does not guarantee formal catalog inclusion or a release schedule.

### 日本語 (JA)
- **ページタイトル**: `対応中の拡張機能一覧 — pgextwin`
- **見出し**: `対応中の拡張機能`
- **件数表示**: `対応中: 9 件`（template: `対応中: {count} 件`）
- **リード文**: 審査済みの非収録項目データをもとに、Windows 向けパッケージ化や調査を進めている拡張機能をまとめた一覧です。
- **分類見出し**: `対応中` — Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **注記**: 本一覧への掲載は調査・Windows 向けパッケージ化作業中であることを示すものであり、正式収録や公開時期を保証するものではありません。

## 2. 対応中 9 件 公開文面一覧（EN / JA・`#1833` 同期済み・`pgagent` 不在）

1. **`pg_uuidv7`** — pg_uuidv7 / pg_uuidv7
   - **JA**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
   - **EN**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
   - **Official URL**: https://github.com/fboulnois/pg_uuidv7 / **Last Reviewed**: `2026-12-21`
2. **`hll`** — postgresql-hll / postgresql-hll
   - **JA**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
   - **EN**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
   - **Official URL**: https://github.com/citusdata/postgresql-hll / **Last Reviewed**: `2026-12-21`
3. **`pg_jsonschema`** — pg_jsonschema / pg_jsonschema
   - **JA**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
   - **EN**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
   - **Official URL**: https://github.com/supabase/pg_jsonschema / **Last Reviewed**: `2026-12-21`
4. **`sqlite_fdw`** — sqlite_fdw / sqlite_fdw
   - **JA**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
   - **EN**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
   - **Official URL**: https://github.com/pgspider/sqlite_fdw / **Last Reviewed**: `2026-12-21`
5. **`icu_ext`** — icu_ext / icu_ext
   - **JA**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
   - **EN**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
   - **Official URL**: https://github.com/dverite/icu_ext / **Last Reviewed**: `2026-12-21`
6. **`pg_hashids`** — pg_hashids / pg_hashids
   - **JA**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
   - **EN**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
   - **Official URL**: https://github.com/iCyberon/pg_hashids / **Last Reviewed**: `2026-12-21`
7. **`pg_statsinfo`** — pg_statsinfo（NTT） / pg_statsinfo
   - **JA**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
   - **EN**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
   - **Official URL**: https://github.com/ossc-db/pg_statsinfo / **Last Reviewed**: `2026-12-21`
8. **`pg_similarity`** — pg_similarity / pg_similarity
   - **JA**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
   - **EN**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
   - **Official URL**: https://github.com/eulerto/pg_similarity / **Last Reviewed**: `2026-12-21`
9. **`pgsodium`** — pgsodium / pgsodium
   - **JA**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
   - **EN**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
   - **Official URL**: https://github.com/michelp/pgsodium / **Last Reviewed**: `2026-12-21`

## 3. `wrappers` 対応中維持ステータス（オーナー決定 2026-12-29 13:14 JST）

- **対象**: **`wrappers`**（Supabase Wrappers (wrappers)）
- **ステータス**: **対応中維持（対応中から外さない・今回は正式収録見送り）**
- **実データ照合結果**: pgextwin/catalog main および #33 の site/data/not-included.json（全30件）ならびに staging #1833 の対応中9件には wrappers が未登録（wrappers は staging 側の Group B4 候補として管理）。そのため #1833 との整合性を保つ 9 件配列へ無断差し替え・捏造は行わず、wrappers は対応中維持項目として本フィールドに明示保持する。公開適用時に wrappers を対応中一覧へ新規追加して 10 件（not-included.json 31 件）へ拡張するか、既存の非収録 30 件由来の 9 件のまま公開するかはオーナー最終確認事項（未確認）とする。
- **公開掲載する場合の清書文面案（JA）**: Supabase Wrappers（FDW 拡張機能群）は、Windows 環境でのビルド構成および依存関係の検証を継続中のため、今回の正式収録は見送り、対応中として管理しています。
- **公開掲載する場合の清書文面案（EN）**: Supabase Wrappers (FDW suite) remains in progress while Windows build configuration and dependency checks continue, and is deferred from formal inclusion in this cycle.

## 4. `pgextwin/catalog#33` 公開適用時 同期仕様（対象パス・差分・手順）

| 対象ファイル（`pgextwin/catalog#33`） | 同期差分内容 |
|---|---|
| `site/data/not-included.json` | pgagent の category を 'in-progress' から 'out-of-scope' へ更新（10/7/5/8 -> 9/7/5/9、計30件）。正式収録確定分 k 件がある場合は同時控除。 |
| `site/data/in-progress-candidate.json` | expectedCount=9, actualCount=9 とし、inProgressIds から pgagent を除外した 9 ID へ同期（wrappers を新規追記して 10 件とするかは適用前オーナー最終確認に従う）。 |
| `docs/website/in-progress-candidate/en/in-progress.html` | python3 tools/site/render_in_progress_candidate.py で 9 件・EN 件数表示 ('9 extensions currently in progress') へ再生成。 |
| `docs/website/in-progress-candidate/ja/in-progress.html` | python3 tools/site/render_in_progress_candidate.py で 9 件・JA 件数表示 ('対応中: 9 件') へ再生成。 |
| `site/en/not-included.html` | python3 tools/site/build_site.py で 9/7/5/9 構成へ再生成。 |
| `site/ja/not-included.html` | python3 tools/site/build_site.py で 9/7/5/9 構成へ再生成。 |
| `tools/site/test_not_included_classification.py` | 期待件数を 9/7/5/9=30（pgagent は out-of-scope）へ更新。 |
| `tools/site/test_in_progress_candidate.py` | 期待件数を 9 件（pgagent 不在）へ更新。 |

### 同期適用手順（オーナー承認後に実行）

- 1. オーナー正式収録判断確定後、pgextwin/catalog #33 ブランチを main（#32 merge 146be91bf9c7f8f3546b58daefffd40d85f5ee90 適用済み）基準で競合確認する。
- 2. site/data/not-included.json の pgagent を out-of-scope へ更新し、正式収録確定分 k 件があれば同時に控除する。
- 3. site/data/in-progress-candidate.json を 9 件（pgagent 除外・正式収録確定分控除後）へ同期する。wrappers を対応中ページへ新規追記して 10 件（not-included.json 31 件）とするかはオーナー最終確認結果を反映する。
- 4. python3 tools/site/render_in_progress_candidate.py および python3 tools/site/build_site.py を実行して EN/JA HTML を再生成する。
- 5. python3 -m unittest tools/site/test_not_included_classification.py tools/site/test_in_progress_candidate.py および python3 tools/site/build_site.py --check が全件 PASS することを確認する。
- 6. オーナー承認後にのみマージ・公開反映する（本ドラフト時点では未適用）。

## 5. 未確認項目（推測禁止・公開前要確認）

1. 未確認: wrappers の公開ページ掲載扱い（2026-12-29 13:14 JST オーナー決定により対応中維持・今回見送りだが、catalog main/#33 の not-included.json 30件および #1833 の 9件に未登録。公開適用時に wrappers を対応中一覧へ新規追加して 10 件［not-included.json 31 件］とするか、既存の非収録 30 件由来の 9 件のまま公開するかオーナー最終確認が必要）
2. 未確認: Website 公開配置パスおよびナビゲーション導線（catalog PR #33 の候補出力先 docs/website/in-progress-candidate/{en,ja}/in-progress.html を本番配置先 site/{en,ja}/in-progress.html へ昇格するか、index.html・not-included.html からの相互リンクを追加するかは未確定）
3. 未確認: 正式収録移行に伴う除外件数と件数同期（対応中 9 件のうち正式収録確定分 k 件を公開同時タイミングで除外する最終件数）
4. 未確認: 各エントリの最終確認日（9 件すべて 2026-12-21 のため、公開直前に最新確認日へ更新するか未確定）
5. 未確認: 全 9 件の公式 URL に対する公開直前時点の HTTP 疎通・リダイレクト先確認（本ドラフト更新時点では未検証）
6. 未確認: catalog PR #33 の本番マージ・公開承認日時（#32 は 146be91b で先行マージ済み、#33 本番反映はオーナー最終承認待ち）

## 6. 公開直前チェックリスト

- [ ] staging #1833（9/7/5/9=30、pgagent は out-of-scope）および catalog PR #33 の site/data/not-included.json / site/data/in-progress-candidate.json の対応中 9 件が完全一致していることを確認する
- [ ] wrappers（対応中維持・今回見送り）を既存の非収録 30 件由来 9 件の枠外メモに留めるか、公開一覧へ新規追加（10 件化）するかオーナー最終確認を完了する（公開本文へ内部 hold 詳細は記載しない）
- [ ] 公開時点で正式収録へ移行済みの拡張がある場合は site/data/not-included.json と site/data/in-progress-candidate.json から同時除外し、件数表示と HTML を再生成する
- [ ] 全 9 件の公式 URL について公開直前のリンク疎通・リダイレクト先を確認する
- [ ] catalog PR #32 先行マージ済み（146be91bf9c7f8f3546b58daefffd40d85f5ee90）後の main 基準で PR #33 の競合 0・render_in_progress_candidate.py・build_site.py --check・関連テスト全件 PASS を確認する
- [ ] オーナーの最終承認を得てから公開・マージを行う
