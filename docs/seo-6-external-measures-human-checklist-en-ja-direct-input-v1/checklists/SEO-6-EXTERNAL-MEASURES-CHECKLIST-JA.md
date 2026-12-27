# SEO 外部施策（6チャネル）— 人間向け実行チェックリスト（JA）

- **実施日時（UTC）**: `{{SEO_EXECUTED_AT_UTC}}`
- **公開サイト／サイトマップ URL**: `{{PUBLIC_SITE_URL}}` ／ `{{PUBLIC_SITEMAP_URL}}`
- **公開日／CLI バージョン・タグ**: `{{RELEASE_DATE}}` ／ `{{CLI_RELEASE_VERSION}}`（`{{CLI_RELEASE_TAG}}`）
- **GA4 測定 ID**: `{{GA_ID}}`（`SEO-3` で発行・投入。実施前まで厳密に `null` 維持）
- **正本参照**: `#1419`（`2b1e5a9c`）、`#1507`（`c2173a5a`）、`#1504`（`54f7f9f0`）、`#1505`（`32fe2122`）

> **厳格ゲート**: 正式 Phase B 切替（`2/2`）および公開直後外部検証（`S1-1..S3-5`、`#1507`）が全件 PASS した後にのみ実施します。正式公開前の登録・提出は一切禁止です。

---

### - [ ] `SEO-1`: Google Search Console（`google-search-console`）
- **確認対象**: 公式公開サイトプロパティ `{{PUBLIC_SITE_URL}}` およびサイトマップ `{{PUBLIC_SITEMAP_URL}}`。
- **事前条件**: `{{PUBLIC_SITE_URL}}` と `{{PUBLIC_SITEMAP_URL}}` の未ログイン HTTP 200 確認済み、かつ本番公開ページから `<meta name="robots" content="noindex">` が除去済みであること。
- **手順**: Google Search Console へプロパティを追加し、公式の所有権確認（DNS TXT または HTML 確認ファイル）を完了したうえで `{{PUBLIC_SITEMAP_URL}}` を送信する。
- **期待結果**: 所有権確認が完了し、サイトマップのステータスが「成功」（取得エラー 0 件）となること。
- **証拠の残し方**: 所有権確認完了画面（私的アカウント ID は黒塗り）とサイトマップ送信タイムスタンプを保存する。
- **中止／差し戻し時の扱い**: `noindex` や 404 が検出された場合は即時中止し、公開 Pages 出力を是正してから再送信する。

### - [ ] `SEO-2`: Bing Webmaster Tools（`bing-webmaster-tools`）
- **確認対象**: Bing Webmaster Tools 上の公式公開サイト `{{PUBLIC_SITE_URL}}` およびサイトマップ `{{PUBLIC_SITEMAP_URL}}`。
- **事前条件**: `SEO-1` の所有権確認が完了済み（または Bing 単独の確認トークン準備済み）であること。
- **手順**: `{{PUBLIC_SITE_URL}}` を登録（Search Console インポートまたは Bing XML／メタ確認）し、`{{PUBLIC_SITEMAP_URL}}` を送信する。
- **期待結果**: サイト確認が完了し、サイトマップがクロール／構文エラー 0 件で受理されること。
- **証拠の残し方**: サイト確認済みステータスとサイトマップ受理ログ（UTC タイムスタンプ付き）を保存する。
- **中止／差し戻し時の扱い**: 確認・クロール失敗時は公開サイト側の原因解消まで `SEO-3..SEO-6` を一時停止する。

### - [ ] `SEO-3`: Google Analytics（GA4）（`analytics`）
- **確認対象**: `{{PUBLIC_SITE_URL}}` 用 GA4 ウェブデータストリーム、および公開サイト／文書 2 箇所への `{{GA_ID}}` 投入（`#1504`）。
- **事前条件**: placeholder 判断12種（GA4 有効化・測定 ID は SEO 工程で発行）を確認済み、かつ `S1-5` スキャン PASS 済みであること。
- **手順**: `{{PUBLIC_SITE_URL}}` の GA4 ウェブストリームを作成して実測定 ID（`{{GA_ID}}`、`G-...` 形式）を取得し、`#1504` の fail-closed ランナーで投入して個人情報を収集しない匿名リアルタイム計測の疎通を確認する。
- **期待結果**: 公開ページに有効な `{{GA_ID}}` が反映され、未置換の `{{GA_ID}}` が 0 件でリアルタイム PV が記録されること。
- **証拠の残し方**: サニタイズ済みリアルタイム計測確認画面と未置換 `{{GA_ID}}` 0 件スキャン出力を保存する。
- **中止／差し戻し時の扱い**: タグ不正や CSP／プライバシー上の問題が生じた場合は GA4 投入コミットを即時リバートする。

### - [ ] `SEO-4`: winget（Windows Package Manager）（`winget`）
- **確認対象**: `microsoft/winget-pkgs` への `pgextwin` 提出（`{{CLI_RELEASE_VERSION}}`、`{{CLI_EXE_URL}}`、`{{CLI_SHA256}}`）。
- **事前条件**: `S2-1`・`S2-2`・`S3-1..S3-5`（`#1507`）が全件 PASS し、`{{CLI_EXE_URL}}` が匿名 HTTP 200 かつ `{{CLI_SHA256}}` 一致確認済みであること。
- **手順**: 検証済みの `{{CLI_RELEASE_VERSION}}`・`{{CLI_EXE_URL}}`・`{{CLI_SHA256}}` で winget マニフェストを作成し、`winget validate` を通過させたうえで `microsoft/winget-pkgs` へ PR を提出する。
- **期待結果**: ローカル `winget validate` および `winget-pkgs` 側の自動検証チェックがすべて PASS すること。
- **証拠の残し方**: `winget validate` 実行ログと提出した `winget-pkgs` PR URL を保存する。
- **中止／差し戻し時の扱い**: 検証またはハッシュ照合に失敗した場合は PR を即時ドラフト化／クローズし、盲目的な再提出は行わない。

### - [ ] `SEO-5`: Scoop（`scoop`）
- **確認対象**: `pgextwin` 用 Scoop アプリマニフェスト（`{{CLI_RELEASE_VERSION}}`、`{{CLI_RELEASE_TAG}}`、`{{CLI_EXE_URL}}`、`{{CLI_SHA256}}`）。
- **事前条件**: `S2-1`・`S2-2` が PASS し、公式 `{{CLI_EXE_URL}}` と `{{CLI_SHA256}}` が確定済みであること。
- **手順**: 確定した版・URL・SHA-256・ライセンス情報で Scoop JSON マニフェストを作成し、クリーンな Windows 環境で `scoop install` ／ `scoop checkver` を検証したうえで `#1419` に従い公開／提出する。
- **期待結果**: ローカル検証およびクリーンなインストール／アンインストールがハッシュ完全一致で成功すること。
- **証拠の残し方**: マニフェスト検証ログと公開バケットのコミット／PR URL を保存する。
- **中止／差し戻し時の扱い**: ハッシュやスキーマの不一致が出た場合は `SEO-6` へ進む前にマニフェストを取り下げ／復元する。

### - [ ] `SEO-6`: awesome-postgres（`awesome-postgres`）
- **確認対象**: `dhamaniasad/awesome-postgres` への掲載申請 PR（`{{AWESOME_POSTGRES_PR_URL}}`）。
- **事前条件**: `SEO-1..SEO-5` が完了し、公開サイト（`{{PUBLIC_SITE_URL}}`）とリリース（`{{CLI_RELEASE_TAG}}`）が公開検証済み（`#1507`）であること。
- **手順**: `dhamaniasad/awesome-postgres` のコントリビューション規約・カテゴリ／アルファベット順を確認し、確定事実のみ（63拡張・PostgreSQL 15–19・Windows x64・誇張なし）で 1 件の簡潔な PR を提出し、`{{AWESOME_POSTGRES_PR_URL}}` を記録する。
- **期待結果**: 上流規約に準拠した 1 件の PR が CI／lint エラー 0 件で提出されること。
- **証拠の残し方**: 提出 PR URL（`{{AWESOME_POSTGRES_PR_URL}}`）と UTC タイムスタンプを記録する（これにより上流連絡79件オーナー承認 `#1505` の前提 SEO `6/6` が揃う）。
- **中止／差し戻し時の扱い**: メンテナから修正依頼または辞退があった場合は指示に従い、重複 PR を立てない。
