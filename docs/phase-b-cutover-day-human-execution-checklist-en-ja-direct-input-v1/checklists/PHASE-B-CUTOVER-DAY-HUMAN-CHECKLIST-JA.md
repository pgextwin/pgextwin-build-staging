# Phase B 切替日 人間向け実行チェックリスト（JA）

- **位置づけ**: **clean切替 Phase B**（build 系統・catalog 系統）の切替当日に人間が時系列で実行・確認するためのチェックリスト文案（JA版）。
- **基準PR（重複回避・参照統合）**: `#1499`（`a03a6acb`、Phase B 実行直前 runbook `B-1..B-7` / `C-1..C-8` / `BR-1..BR-5` / `CR-1..CR-6`）、`#1497`（`cd2804ee`）・`#1501`（`383a162d`、G1提示パック）、`#1495`（`edc3ec1e`、切替前点検5区分＋`null`台帳）、`#1511`（`e1ad8853`、公開68文書 EN/JAチェックリスト）、`#1512`（`0d582e8e`、CLI 1.0 Windows E2Eチェックリスト）。
- **進捗分子**: Phase B 切替日チェックリスト直接入力 **`0/1 → 1/1`件 ready**（Phase B 実切替 **`0/2` リポ**・G1 実確認 **`0/1`** 維持）。
- **未確定値方針**: 実リポジトリ名・実数値ID・実HEAD SHA・正式切替日（`{{CUTOVER_RELEASE_DATE}}`）・確認者サインオフ（`{{PHASE_B_OPERATOR_SIGN_OFF}}`）は実行直前の再実測まで捏造せず、すべて `null` 維持とします。

## 1. 切替当日 時系列チェックリスト（`PB-1`〜`PB-6`）

### PB-1: G1 exact target 最終確認・実行直前再実測ゲート（`G1` / `B-1` / `C-1`）
- **確認対象**: G1 オーナー最終確認（`#1497`/`#1501`）、切替前点検5区分（`#1495`、管理者 read-only 5項目含む）、アーカイブ27件の対象外保護、および4リポの実行直前再実測値：
  - 旧 build: `{{LEGACY_BUILD_REPO_NAME}}`（ID `{{LEGACY_BUILD_REPO_ID}}`、HEAD `{{LEGACY_BUILD_HEAD_SHA}}`）
  - clean build 候補: `{{CLEAN_BUILD_REPO_NAME}}`（ID `{{CLEAN_BUILD_REPO_ID}}`、HEAD `{{CLEAN_BUILD_HEAD_SHA}}`）
  - 旧 catalog: `{{LEGACY_CATALOG_REPO_NAME}}`（ID `{{LEGACY_CATALOG_REPO_ID}}`）
  - clean catalog 候補: `{{CLEAN_CATALOG_REPO_NAME}}`（ID `{{CLEAN_CATALOG_REPO_ID}}`）
- **手順**: 実行直前にオーナー権限で4リポの名称・数値ID・HEAD・visibility を再実測し、予期しないコミットや秘密情報／個人メール混入（`mailto:` 0件）がないこと、およびアーカイブ27件が全操作の対象外であることを確認する。
- **合格条件**: G1 承認済み、切替前点検5区分すべて PASS、4リポ再実測記録完了、アーカイブ27件保護確認済み。
- **証跡の残し方**: 切替直前スナップショット（リポID・HEAD・visibility・保護・Actions権限、秘密値除外）を非公開ログへ保存する。
- **不合格時の停止条件**: G1 未承認、予期しない HEAD 変動、機密混入、管理者 `null` 項目未解決が1件でもあれば改名着手前に即時停止する。

### PB-2: 旧 build / catalog の `-dev` 改名・private化（`B-2` / `C-2`）
- **確認対象**: 旧 build（`{{LEGACY_BUILD_REPO_NAME}}`）および旧 catalog（`{{LEGACY_CATALOG_REPO_NAME}}`）。
- **手順**:
  1. `{{LEGACY_BUILD_REPO_NAME}}` で不要な Actions 実行がないことを確認し、`-dev` へ改名して **private化** する（`B-2`）。
  2. `{{LEGACY_CATALOG_REPO_NAME}}` の GitHub Pages 配信を停止したうえで、`-dev` へ改名して **private化** する（`C-2`）。
- **合格条件**: 旧2リポが `-dev` へ改名され、匿名アクセスで HTTP 404（private）、旧 catalog の公開 Pages 配信が完全停止していること。
- **証跡の残し方**: `{{CUTOVER_RELEASE_DATE}}` の改名時刻、匿名 404 確認結果、private 化確認ログを保存する。
- **不合格時の停止条件**: 改名衝突・private化失敗・旧 Pages 残存が発生した場合は `PB-3` へ進まず即時停止する。

### PB-3: clean候補 build / catalog の改名・public化（`B-3` / `C-3`）
- **確認対象**: clean build 候補（`{{CLEAN_BUILD_REPO_NAME}}`）および clean catalog 候補（`{{CLEAN_CATALOG_REPO_NAME}}`）。
- **手順**:
  1. `{{CLEAN_BUILD_REPO_NAME}}` を承認済み公開 build 名へ改名し、**public** 状態を確認する（`B-3`）。
  2. `{{CLEAN_CATALOG_REPO_NAME}}` を承認済み公開 catalog 名へ改名し、**public** 状態を確認する（`C-3`）。
- **合格条件**: 新公開2リポがいずれも匿名 HTTP 200 で到達でき、切替直前と同一の HEAD SHA（`{{CLEAN_BUILD_HEAD_SHA}}` 等）および数値リポID（`{{CLEAN_BUILD_REPO_ID}}` / `{{CLEAN_CATALOG_REPO_ID}}`）を維持していること。
- **証跡の残し方**: 匿名 HTTP 200 確認ログと改名後リポID・HEAD一致記録を保存する。
- **不合格時の停止条件**: 404/5xx、HEAD 不一致、リポID相違が1件でも出た場合は即時凍結し `PB-6` 切り戻し判断へ移行する。

### PB-4: GitHub Pages・Discussions・Private Vulnerability Reporting 有効化（`B-5` / `C-4` / `C-6`）
- **確認対象**: placeholder判断12種に基づく公開2リポの機能設定。
- **手順**:
  1. 公開 build（`B-5`）および公開 catalog（`C-6`）で **Private Vulnerability Reporting** を有効化する（個人メール非公開・`mailto:` 0件維持）。
  2. 公開 catalog（`C-4`）で **GitHub Pages** 配信ソースを設定し、ライブ配信開始を確認する。
  3. 公開 catalog（`C-6`）で **GitHub Discussions** を有効化し、実URLを記録して `#1504` の `null` トークン（`{{DISCUSSIONS_URL}}` / `{{SECURITY_ADVISORY_URL}}`）解消へ連携する。
- **合格条件**: 公開 build は `hasPages=false`＋PVR有効、公開 catalog は Pages HTTP 200＋Discussions有効＋PVR有効であること。
- **証跡の残し方**: 機能有効化後の readback 記録と Pages／Discussions の匿名 HTTP 200 確認ログを保存する。
- **不合格時の停止条件**: Pages ビルド失敗・404継続・PVR／Discussions 有効化失敗時は後続の外部検証・告知を停止する。

### PB-5: 切替後設定確認・後続チェックリスト（`#1511`/`#1512`等）引継ぎ（`B-4`, `B-6..B-7`, `C-5`, `C-7..C-8`）
- **確認対象**: `main` branch protection、required checks、Actions 最小権限、および後続確認への引継ぎ状態。
- **手順**:
  1. 公開 build（`B-4`）・公開 catalog（`C-5`）双方で `main` branch protection・required checks・Actions 最小権限を確認する。
  2. readback（`B-7`/`C-8`）完了後、`#1508`（SEO）や `#1496`（告知）へ進む前に、`#1511`（公開68文書 EN/JAチェックリスト）・`#1512`（CLI 1.0 Windows E2Eチェックリスト）・`#1509`（非収録29件チェックリスト）・`#1507`（公開直後外部検証）へ順に引き継ぐ。
- **合格条件**: 公開2/2リポで保護・Actions権限が設計通り適用され、未置換 `{{...}}` 露出 0件、後続引継ぎ準備完了。
- **証跡の残し方**: `{{CUTOVER_RELEASE_DATE}}` 時点の read-only 設定確認ログと引継ぎ記録を保存する。
- **不合格時の停止条件**: `main` 無保護・過剰な Actions 書込権限・未置換トークン露出が見つかった場合は後続工程を全面凍結する。

### PB-6: 切り戻し判断ゲート・アーカイブ27件無傷 readback（`BR-1..BR-5` / `CR-1..CR-6`）
- **確認対象**: 切替当日の最終 Go/No-Go 判断および異常時の一括切り戻し。
- **手順**:
  - **`PB-1`〜`PB-5` 全項目 PASS 時**: アーカイブ27件が一切変更されていないことを readback 確認し、`{{PHASE_B_OPERATOR_SIGN_OFF}}` を記入して Phase B 完了とする。
  - **いずれかで FAIL 時**: 後続工程（`#1507` 外部検証・`#1508` SEO・`#1496` 告知・上流連絡）を全面凍結し、`#1499` の切り戻し手順（build 系統 `BR-1..BR-5`、catalog 系統 `CR-1..CR-6`、文書適用済みの場合は `#1493` の `git apply -R`）を実行して4リポ状態とアーカイブ27件無傷を readback 確認する。
- **合格条件**: `PB-1`〜`PB-5` 全 PASS＋アーカイブ27件無傷＋サインオフ完了、または切り戻し完了・異常公開残存 0件。
- **証跡の残し方**: サインオフ済みチェックリストおよび readback ログを切替証跡束へ保管する。
- **不合格時の停止条件**: `PB-1`〜`PB-5` に未解決 FAIL が残る状態では SEO・告知・上流連絡へ一切進まない。

## 2. 本チェックリスト内の未確定 `null` トークン一覧（12件）

*（あわせて `#1499`/`#1504` の文書トークン18種および `#1472`/`#1495` の管理者 read-only 5項目も `null` 維持。）*

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Phase B 正式切替日（YYYY-MM-DD）。 |
| `{{LEGACY_BUILD_REPO_NAME}}` | `null` | 改名直前に再実測した旧 build リポジトリ名。 |
| `{{LEGACY_BUILD_REPO_ID}}` | `null` | 実行直前に再実測した旧 build 数値リポジトリID。 |
| `{{LEGACY_BUILD_HEAD_SHA}}` | `null` | 実行直前に再実測した旧 build デフォルトブランチ HEAD SHA。 |
| `{{CLEAN_BUILD_REPO_NAME}}` | `null` | 改名直前に再実測した clean build 候補リポジトリ名。 |
| `{{CLEAN_BUILD_REPO_ID}}` | `null` | 実行直前に再実測した clean build 候補の数値リポジトリID。 |
| `{{CLEAN_BUILD_HEAD_SHA}}` | `null` | 実行直前に再実測した clean build 候補の HEAD SHA。 |
| `{{LEGACY_CATALOG_REPO_NAME}}` | `null` | 改名直前に再実測した旧 catalog リポジトリ名。 |
| `{{LEGACY_CATALOG_REPO_ID}}` | `null` | 実行直前に再実測した旧 catalog 数値リポジトリID。 |
| `{{CLEAN_CATALOG_REPO_NAME}}` | `null` | 改名直前に再実測した clean catalog 候補リポジトリ名。 |
| `{{CLEAN_CATALOG_REPO_ID}}` | `null` | 実行直前に再実測した clean catalog 候補の数値リポジトリID。 |
| `{{PHASE_B_OPERATOR_SIGN_OFF}}` | `null` | PB-1〜PB-6 完了時に記録するオーナー／実行者ハンドルと UTC 完了時刻。 |
