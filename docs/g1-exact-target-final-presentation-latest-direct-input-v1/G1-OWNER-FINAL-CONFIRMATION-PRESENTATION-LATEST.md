# G1 exact target 最終確認 提示パック（最新版）

- **オーナー決定反映**: 2026-12-27 20:58 JST（一括切替方針・placeholder判断12種すべて推奨案採用）
- **残工程順序基準**: 2026-12-27 21:09 JST（10項目順序）
- **進捗分子**:
  - **G1提示 直接入力**: **`0/1 → 1/1`件 ready**
  - **G1オーナー最終確認（本体）**: **`0/1`維持**（オーナー判断未実施）
  - **完了済み土台**: NOTICE正式閉包 **`83/83`**・正式結合生産 **`296/296`**
  - **実適用・実表示（水増しなし）**: clean本適用 **`0/68`** ／ ready実測 **`14/68`**（固定値6反映見込み `20/68`） ／ 非収録実表示 **`8/29`**（実ページ切替 `0/21`） ／ Phase B実切替 **`0/2`** ／ SEO **`0/6`** ／ 上流承認 **`0/79`**・実送信 **`0/79`**

## 1. 残工程10項目 現在値と内訳（2026-12-27 21:09 JST 順序）

| 順 | 工程 | 担当レーン | 現在値・状態 | 基準PR・補足 |
| ---: | --- | --- | --- | --- |
| 1 | CLI 1.0 正式ビルド・署名フィード v1 確定 | dot / release | 未完（`null` 維持） | `cli_1_0_release` 7トークン・`signed_feed_v1` 2トークン未確定。Windows fixture 診断継続中（`#1463`/`#1465`/`#1467`/`#1473`）。 |
| 2 | 切替前 5項目点検（read-only実測・残観測） | dot | 一部実測済・未完 | `#1464`（`allFivePointsPassed=false`）・`#1469`（Build 532 blob全件accounted: eligible text 453件検証済・未検査79件、鍵/資格情報/内部メモ検出0件）。 |
| 3 | **G1 exact target 最終確認（オーナー承認）** | **owner** | **提示1/1 ready・承認0/1** | 本PR（`#1431` 最新版）。 |
| 4 | 公開ドキュメント ready14（16配置）候補適用 | Muse | パッチ14/14 ready・実適用0/68 | `#1470`（両clean候補HEADで `git apply --check` PASS済）。 |
| 5 | 公開ドキュメント 残り54文書（68配置）置換・本適用 | Muse | 統合68/68・表示確認1/1 ready・実適用0/68 | `#1462`（84配置・リンク調整28/28統合）・`#1466`（EN/JAリンク・表示確認）。 |
| 6 | clean切替 Phase B（改名・非公開化・Public化・機能有効化） | owner / release | 準備2/2・実切替0/2 | `#1417` 2系統4リポID＋Discussions/PVR有効化（`#1437`）。アーカイブ27件は対象外保持。 |
| 7 | 非収録ページ 実表示 `8/29 → 29/29` | Muse | 候補反映21/21・EN/JA確認1/1・実表示8/29 | `#1468`（候補反映直接入力）・`#1474`（EN/JA表示確認直接入力）。 |
| 8 | SEO外部6施策（GA4測定ID発行・登録含む） | owner / SEO | 入力6/6 ready・実施0/6 | GSC → Bing → GA4 → winget → Scoop → awesome-postgres（正式公開・HTTP 200後）。 |
| 9 | 上流連絡 79件 個別承認 | owner | 入力79/79 ready・承認0/79 | 貢献・報告25件（ready 24 / defer 1）＋許可取得54件（watch 6 / hold 48）。 |
| 10 | 上流連絡 実送信 | owner / outreach | 実送信0/79 | 個別承認済みのみ、既存バッチ順序・停止条件で実行。 |

## 2. Phase B exact target（build系統・catalog系統・アーカイブ27件扱い）

| 系統 | 旧リポジトリ（退避先） | ID | 可視性変化 | Clean候補（昇格先） | ID | 可視性変化 | 現行 `main` HEAD（確認済） | 切り戻し |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **build系統** | `pgextwin/build` → `pgextwin/build-dev` | `1405931353` | `public → private` | `pgextwin/build-clean-candidate` → `pgextwin/build` | `1512723678` | `public → public` | `7c0402135dfc4930f88bd1c49566ca4c1f482d02` | `BR-1〜BR-5` |
| **catalog系統** | `pgextwin/catalog` → `pgextwin/catalog-dev` | `1405939279` | `public → private` | `pgextwin/catalog-clean-candidate` → `pgextwin/catalog` | `1512723737` | `private → public` | `b78fbc6174011f611ddfffd77baa3bff1e709b8a` | `CR-1〜CR-6` |

- **アーカイブ27件の扱い**: Phase B 切替（上記2系統4リポ）の対象外として現行保持。G1前およびPhase B実行中の無断削除・改名・公開化/非公開化を禁止し、整理が必要な場合は別確認で個別に承認する。

## 3. placeholder判断12種 オーナー決定反映状態（`#1437`、2026-12-27 20:58 JST）

- **固定値確定（6種）**:
  - `{{DEPRECATION_NOTICE_WINDOW}}`: 廃止告知90日（セキュリティ緊急時例外）
  - `{{SECURITY_RESPONSE_SLA}}`: セキュリティ初回応答7日以内ベストエフォート
  - `{{SECURITY_CONTACT_EMAIL}}`: 個人メール非公開、GitHub Private Vulnerability Reporting へ集約
  - `{{CONDUCT_CONTACT_EMAIL}}` / `{{PRIVACY_CONTACT_EMAIL}}` / `{{ACCESSIBILITY_CONTACT_EMAIL}}`: 個人メール非公開、GitHub Discussions へ集約
- **実行時値（4種・現在 `null` 維持）**:
  - `{{RELEASE_DATE}}` / `{{EFFECTIVE_DATE}}` / `{{REVIEW_DATE}}`: 正式切替日に統一（切替時投入）
  - `{{GA_ID}}`: GA4有効化（測定IDはSEO工程で発行・投入）
- **Phase B実行項目（2種・現在 `null` 維持）**:
  - `{{DISCUSSIONS_URL}}`: Phase B切替時に GitHub Discussions 有効化
  - `{{SECURITY_ADVISORY_URL}}`: Phase B切替時に GitHub Private Vulnerability Reporting 有効化

## 4. CLI 1.0・署名フィード・残存 `null` トークン18件内訳（`#1462` 準拠・全件 `null` 維持）

| 条件群 | 件数 | トークン |
| --- | ---: | --- |
| `cli_1_0_release` | 7 | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{RELEASE_TAG}}` |
| `signed_feed_v1` | 2 | `{{PUBLISHED_COMBINATION_COUNT}}`, `{{SIGNED_CATALOG_SHA256}}` |
| `dates_and_policy` | 3 | `{{EFFECTIVE_DATE}}`, `{{RELEASE_DATE}}`, `{{REVIEW_DATE}}` |
| `phase_b_endpoints` | 3 | `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{SIGNED_FEED_ENDPOINT_URL}}` |
| `github_features` | 2 | `{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}` |
| `contact_emails_and_ga` | 1 | `{{GA_ID}}` |

## 5. オーナー判断事項（番号付き選択肢）

1. **G1 exact target（build系統・catalog系統4リポID、アーカイブ27件対象外）承認**
   - **A（推奨）**: `#1417`・本パック記載の4リポIDと一括切替方針でG1を通過させる（正式収録・公開・署名は別確認）
   - B: 保留（G1 `0/1` 維持）
2. **W2 公開ドキュメント68文書（84配置）の一括切替時適用**
   - **A（推奨）**: ready14パッチ（`#1470`）の先行検証を維持し、CLI 1.0・署名フィード・切替日・GA測定ID確定後に `#1462` 最終manifestを一括適用
   - B: 保留（実適用 `0/68` 維持）
3. **W4 非収録実表示 `8/29 → 29/29` 切替（`#1468`/`#1474`）**
   - **A（推奨）**: Phase B切替と同時適用し、`#1474` 検証スクリプトで29件×4サーフェス EN/JA整合を機械確認
   - B: 保留（実表示 `8/29` 維持）
4. **正式収録・公開・署名（個別明示承認）**
   - **A（推奨）**: 別確認で個別に明示承認（G1では未承認のまま維持）
   - B: 保留
5. **W5 SEO外部6施策 / W6・W7 上流連絡79件**
   - **A（推奨）**: Phase B正式公開・HTTP 200確認後に個別承認・順次実施（G1では開始しない）
   - B: 保留

## 6. 切り戻し条件
- 切替前5項目点検（`#1464`/`#1469`系）でシークレット・鍵・内部メモ混入またはNOTICE不整合を検出した場合
- ready14パッチ（`#1470`）または68文書最終manifest（`#1462`）の Preimage SHA-256不一致・`git apply --check` 失敗・EN/JAリンク切れが発生した場合
- 非収録21件（`#1468`/`#1474`）で重複・欠落・`pg_stat_kcache`・公式ウォッチ5件・`mailto:`・私的項目混入を検出した場合
- Phase B切替でリダイレクト・GitHub Pages HTTP 200・Actions・ブランチ保護に異常を検出した場合（build `BR-1〜BR-5` / catalog `CR-1〜CR-6` へ即時移行）
- CLI 1.0署名・署名フィードv1・GA測定ID等の未確定値が捏造・仮値のまま混入した場合

## 7. G1前 実施禁止事項
- リポジトリ改名・公開化・非公開化・削除（アーカイブ27件を含む）
- 正式収録・公開・署名・workflow dispatch
- マージ・clean候補への実適用・実ページ切替（実表示 `8/29`・clean本適用 `0/68` 維持）
- 上流送信・外部登録・SEO/告知の前倒し
- GitHub Discussions / Private Vulnerability Reporting のG1前有効化
- 未確定値の捏造・私的マスタ転記

## 8. 非重複宣言
- 本パックは Muse 担当の G1提示パック最新版（`0/1 → 1/1` ready）に限定し、dot担当の CLI 1.0 統合・Windows fixture・切替前点検・機械readback（`#1458`/`#1459`/`#1461`/`#1463`/`#1464`/`#1465`/`#1467`/`#1471`/`#1472`/`#1473` 等）とは重複しません。
