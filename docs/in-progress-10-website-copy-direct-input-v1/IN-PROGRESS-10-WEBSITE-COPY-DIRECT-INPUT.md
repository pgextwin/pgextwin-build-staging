# 対応中一覧ページ（10 件）Website 反映用 公開文言 直接入力（ドラフト）

- **対象**: 第 6 手「対応中一覧の公開・Website 反映」専用ページ（EN / JA、対応中 10 件）
- **ステータス**: ドラフト（**未公開・未正式収録・未マージ・未署名・上流未送信**）
- **PR #1833 との役割分担**: 非収録 30 件全体の 4 分類（10/7/5/8）公開文面は `staging PR #1833`（`docs/not-included-4cat-30-direct-input-v1/`）を参照し、本パックは **対応中一覧ページ単体の Website 反映用 UI 文言・分類説明・注記・10 件表示文** に特化して重複を避けています。
- **照合元**: `pgextwin/catalog` ドラフト PR `#33`（`feat/in-progress-list-page-candidate-v1`, HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`, `site/data/in-progress-candidate.json`・`site/data/not-included.json`）

## 1. Website ページ見出し・分類説明・UI 文言（EN / JA）

### English (`in-progress.html`)
- **Page Title**: `Extensions in Progress — pgextwin`
- **Heading (`<h1>`)**: `Extensions in progress`
- **Intro**: PostgreSQL extensions currently under active investigation or Windows packaging work, sourced from the reviewed non-included catalog records.
- **Category Label**: `In progress`
- **Category Description**: Extensions currently under active investigation, Windows build verification, or packaging work.
- **Count Display**: `{count} extensions currently in progress`（現行正本実数: `10`）
- **Status Disclaimer**: Listing here indicates active investigation or Windows packaging work only; it does not guarantee formal catalog inclusion or a release schedule.
- **Card Labels**: Last checked = `Last checked` / Official site = `Official site`
- **Navigation Labels**: `Catalog` · `CLI` · `Documentation Hub` · `Non-included items` · `日本語`
- **Footer**: Documentation Hub · GitHub catalog / build repositories · Support via GitHub Discussions · Security via Private Vulnerability Reporting

### 日本語 (`in-progress.html`)
- **ページタイトル**: `対応中の拡張機能一覧 — pgextwin`
- **見出し (`<h1>`)**: `対応中の拡張機能`
- **導入文**: 審査済みの非収録項目データをもとに、Windows 向けパッケージ化や調査を進めている拡張機能をまとめた一覧です。
- **分類見出し**: `対応中`
- **分類説明**: Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **件数表示**: `対応中: {count} 件`（現行正本実数: `10`）
- **注記（非保証明示）**: 本一覧への掲載は調査・Windows 向けパッケージ化作業中であることを示すものであり、正式収録や公開時期を保証するものではありません。
- **カードラベル**: 最終確認日 = `最終確認日` / 公式サイト = `公式サイト`
- **ナビゲーション**: `カタログ` · `CLI` · `ドキュメントハブ` · `非収録項目` · `English`
- **フッター**: ドキュメントハブ · GitHub（catalog / build リポジトリ） · サポート（GitHub Discussions） · セキュリティ報告（Private Vulnerability Reporting）

## 2. 対応中 10 件 各項目の表示文（EN / JA・`inProgressIds` 順）

### 1. `pgagent` — pgAgent / pgAgent
- **JA 表示文**: 上流はpgAgentの廃止方針を公表しています。審査したWindowsインストーラー全体と同梱の補助EXE 3本についても、適用条件と通知を確定できていません。
- **EN Display Copy**: Upstream has announced the discontinuation of pgAgent. Terms and notices for the reviewed Windows installer and its three helper executables remain unverified.
- **公式サイト**: https://github.com/pgadmin-org/pgagent / **最終確認日**: `2026-12-21`

### 2. `pg_uuidv7` — pg_uuidv7 / pg_uuidv7
- **JA 表示文**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
- **EN Display Copy**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
- **公式サイト**: https://github.com/fboulnois/pg_uuidv7 / **最終確認日**: `2026-12-21`

### 3. `hll` — postgresql-hll / postgresql-hll
- **JA 表示文**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
- **EN Display Copy**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
- **公式サイト**: https://github.com/citusdata/postgresql-hll / **最終確認日**: `2026-12-21`

### 4. `pg_jsonschema` — pg_jsonschema / pg_jsonschema
- **JA 表示文**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
- **EN Display Copy**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
- **公式サイト**: https://github.com/supabase/pg_jsonschema / **最終確認日**: `2026-12-21`

### 5. `sqlite_fdw` — sqlite_fdw / sqlite_fdw
- **JA 表示文**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
- **EN Display Copy**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
- **公式サイト**: https://github.com/pgspider/sqlite_fdw / **最終確認日**: `2026-12-21`

### 6. `icu_ext` — icu_ext / icu_ext
- **JA 表示文**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
- **EN Display Copy**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
- **公式サイト**: https://github.com/dverite/icu_ext / **最終確認日**: `2026-12-21`

### 7. `pg_hashids` — pg_hashids / pg_hashids
- **JA 表示文**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
- **EN Display Copy**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
- **公式サイト**: https://github.com/iCyberon/pg_hashids / **最終確認日**: `2026-12-21`

### 8. `pg_statsinfo` — pg_statsinfo（NTT） / pg_statsinfo
- **JA 表示文**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
- **EN Display Copy**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
- **公式サイト**: https://github.com/ossc-db/pg_statsinfo / **最終確認日**: `2026-12-21`

### 9. `pg_similarity` — pg_similarity / pg_similarity
- **JA 表示文**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
- **EN Display Copy**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
- **公式サイト**: https://github.com/eulerto/pg_similarity / **最終確認日**: `2026-12-21`

### 10. `pgsodium` — pgsodium / pgsodium
- **JA 表示文**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
- **EN Display Copy**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
- **公式サイト**: https://github.com/michelp/pgsodium / **最終確認日**: `2026-12-21`

## 3. 未確定／未検証項目（推測・断定禁止）

1. pgagent の分類再確認（2026-12-28 23:14 JST 確定正本では対応中 10 件に含まれているが、2026-12-29 00:11 JST に正式収録見送りが確定した記録があるため、公開前に対応中一覧から外すか分類移動するかオーナー再確認が必要。公開ページ本文には内部注記を出力しない）
2. Website 公開配置パスおよびナビゲーション導線（catalog PR #33 では候補出力先が docs/website/in-progress-candidate/{en,ja}/in-progress.html であり、本番配置先 site/{en,ja}/in-progress.html への昇格および index.html・not-included.html からの相互リンク追加は未確定）
3. 正式収録移行に伴う除外と件数同期（対応中 10 件のうち候補化・公開文面準備が進んでいる pg_uuidv7・pg_similarity・hll・sqlite_fdw・icu_ext・pg_hashids・pgsodium・pg_statsinfo について、正式収録と対応中一覧公開の先後関係に応じた件数・一覧の同期更新が未確定）
4. 各エントリの最終確認日（10 件すべて 2026-12-21 のため、公開直前に最新確認日へ更新するか未確定）
5. 全 10 件の公式 URL に対する公開直前時点の HTTP 疎通・リダイレクト先確認（本ドラフト作成時点では未検証）
6. 公開日時および catalog PR #32 → PR #33 の本番マージ・公開承認タイミング（オーナー承認待ち・未確定）

## 4. Website 反映前チェックリスト

- [ ] pgagent の扱いについてオーナー再確認を完了し、変更がある場合は site/data/not-included.json と site/data/in-progress-candidate.json を同期更新する（公開本文へ内部注記を出さない）
- [ ] 対応中一覧ページの本番配置パス（site/en/in-progress.html・site/ja/in-progress.html 等）および既存ページからのナビゲーション導線を確定する
- [ ] 公開時点で正式収録へ移行済みの項目がある場合は対応中一覧から除外し、実数表示（{count} 件）と not-included.json を同期再生成する
- [ ] 全 10 件の公式 URL について公開直前のリンク疎通・リダイレクト先を確認する
- [ ] catalog PR #32 → PR #33 の推奨順序で反映し、tools/site/render_in_progress_candidate.py・tools/site/build_site.py --check および既存テストの全件 PASS を確認する
- [ ] オーナーの最終承認を得てから公開・マージを行う
