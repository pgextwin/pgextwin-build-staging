# 公開ドキュメント68文書 改訂ドラフト統合照合・clean本適用 直接入力束（v1）

- **生成時刻**: `2026-12-27T22:13:40+09:00`
- **進捗分子**: 公開ドキュメント改訂ドラフト統合照合 **`0/1 → 1/1`件**
- **現状維持**: `ready実測 14/68`・`ready見込み 20/68`・`clean本適用 0/68`（実適用・マージ・公開・署名・dispatch・リポ操作・上流送信・外部登録・GitHub機能有効化は未実施）
- **公開方針**: 一括切替（段階公開なし）・2026-12-27 20:58 JST オーナー決定12種準拠

## 1. 68文書・84書込配置 統合照合サマリ

| 区分 | ソースPR | 文書数 | 書込配置数 | 改訂ドラフト状況 |
| --- | --- | ---: | ---: | --- |
| `ready` 14文書 | `#1415` | 14 | 16 | 実適用準備完了（残存トークン 0） |
| 固定値6文書（`ready` 見込み +6） | `#1439` | 6 | 10 | 改訂ドラフト完了（残存トークン 0） |
| `cli_1_0_release` 単独28文書 | `#1440`/`#1442`/`#1447`/`#1450` | 28 | 36 | 改訂ドラフト完了（CLI 1.0実値投入待ち） |
| 複数群16文書 | `#1451`/`#1453` | 16 | 18 | 改訂ドラフト完了（複数条件実値投入待ち） |
| **統合済み小計** | **上記8 PR** | **64** | **80** | **重複 0件（docId/slotId完全一意）** |
| **改訂ドラフト不足分（原本テンプレートのみ）** | `#1416`（入力パック `#1432`/`#1435`） | **4** | **4** | **オーナー決定反映済み改訂ドラフト未作成** |
| **全68文書・84書込配置 合計** | — | **68** | **84** | `build-clean-candidate` 24配置 / `catalog-clean-candidate` 60配置 |

## 2. 不足4文書（4書込配置）の内訳

1. **`terms-en`**（`dates_and_policy` 単独、`pgextwin/catalog-clean-candidate:site/en/docs/terms.md`）— 残存 `{{EFFECTIVE_DATE}}`（正式切替日・実行時値待ち）。直接入力パック `#1435`・原本テンプレート `#1416`。
2. **`terms-ja`**（`dates_and_policy` 単独、`pgextwin/catalog-clean-candidate:site/ja/docs/terms.md`）— 残存 `{{EFFECTIVE_DATE}}`（正式切替日・実行時値待ち）。直接入力パック `#1435`・原本テンプレート `#1416`。
3. **`troubleshooting-en`**（`github_features` 単独、`pgextwin/catalog-clean-candidate:site/en/docs/troubleshooting.md`）— 残存 `{{DISCUSSIONS_URL}}`（Phase B Discussions有効化待ち）。直接入力パック `#1432`・原本テンプレート `#1416`。
4. **`troubleshooting-ja`**（`github_features` 単独、`pgextwin/catalog-clean-candidate:site/ja/docs/troubleshooting.md`）— 残存 `{{DISCUSSIONS_URL}}`（Phase B Discussions有効化待ち）。直接入力パック `#1432`・原本テンプレート `#1416`。

## 3. 残存 `null` トークン一覧（全18種・捏造ゼロ）

全18種とも現在値は `null` 維持です（詳細は `null-tokens-resolution-ledger.json`）。

- **`cli_1_0_release`（7種）**: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{RELEASE_TAG}}`
- **`signed_feed_v1`（2種）**: `{{PUBLISHED_COMBINATION_COUNT}}`, `{{SIGNED_CATALOG_SHA256}}`
- **`dates_and_policy` 実行時値（3種）**: `{{RELEASE_DATE}}`, `{{EFFECTIVE_DATE}}`, `{{REVIEW_DATE}}`
- **`contact_emails_and_ga` SEO工程値（1種）**: `{{GA_ID}}`
- **`github_features` Phase B有効化値（2種）**: `{{DISCUSSIONS_URL}}`, `{{SECURITY_ADVISORY_URL}}`
- **`phase_b_endpoints` Phase B実測値（3種）**: `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{EXIT_CODE_SPEC_URL}}`

## 4. EN/JA対訳・相互リンク機械監査結果

- **EN/JA対訳欠落**: **0件**（34/34テーマ・68/68文書で対訳ペア成立、84/84配置で同一リポ内対訳リンクを確認）
- **重複配置・欠落配置**: **0件**（84配置すべて一意にマッピング）
- **既存リポ相対リンク検証**: `build-clean-candidate` の `LICENSE` / `THIRD-PARTY-NOTICES.md`、`catalog-clean-candidate` の `README{,_ja}.md` / `site/{en,ja}/index.html`（計 26 箇所）は現行clean候補リポ実体と一致。
- **clean本適用前に要調整のクロスリポ相対リンク（28 箇所）**:
  - `build-clean-candidate` 内は **0箇所**（破損なし）。
  - `catalog-clean-candidate` へ配置される `shared-2repo` 4テーマ（`CHANGELOG{,_ja}.md`、`CODE_OF_CONDUCT{,_ja}.md`、`docs/DEPRECATION{,_ja}.md`、`docs/VERSIONING{,_ja}.md` の8配置）内に、`build` 専用文書（`SECURITY{,_ja}.md`、`SUPPORT{,_ja}.md`、`CONTRIBUTING{,_ja}.md`、`docs/releases/release-notes-{en,ja}.md`）への相対リンクが計 **28 箇所** 含まれます。clean本適用時に `https://github.com/pgextwin/build/blob/main/...` の絶対URLへ揃えることで解消可能です（全件の配置・対象パスは `integrated-68-docs-84-slots-direct-input-manifest.json` の `auditChecks.crossRepoBrokenRelativeLinks` に記録済み）。
