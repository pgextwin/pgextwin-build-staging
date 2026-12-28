# Public Docs Wave B（GA4 発行後の 2文書・2配置）EN/JA 最終清書・直接適用入力パック

- **対象範囲**: 公開ドキュメント Wave B（GA4 測定 ID 発行後適用分 **2文書・2配置**）
  - `pgextwin/catalog`（2配置）: `site/en/docs/privacy.md`（`privacy-en`）、`site/ja/docs/privacy.md`（`privacy-ja`）
- **重複確認・参照**:
  - 既存 PR `#1614`（Wave A/B 直接適用入力）・`#1668`（Wave A changelog 機械修正）・`#1669`（Wave A 6文書・8配置 最終清書）と非重複。元ドラフト `#1402` の矛盾を解消し、Wave B 専用の最終清書済み 2 配置ファイルと直接適用マニフェストを提供。
- **適用可能になる分子**:
  - Wave A 適用後の `66/68文書・82/84配置` から、GA4 測定 ID 発行後に **`68/68文書・84/84配置`** へ進める直接入力が完結（現時点の候補適用 `60/68文書・74/84配置`・clean 本適用 `0/68文書` は維持）。

## 未発行の真正値プレースホルダ（捏造禁止）

| プレースホルダ | 形式 | 状態 |
| --- | --- | --- |
| `{{GA_ID}}` | `^G-[A-Z0-9]+$` | 未発行（GA4 測定 ID 発行後に実値へ置換） |
| `{{EFFECTIVE_DATE}}` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` | 未確定（Wave B 適用・施行日に実値へ置換） |

## 元ドラフト（#1402）からの主な清書・方針矛盾解消ポイント

1. **個人メール窓口矛盾の解消**: `#1402` に残っていた `{{PRIVACY_CONTACT_EMAIL}}` を撤去し、Wave A（`terms.md` / `index.md` / `CHANGELOG.md`）と統一された「個人メールアドレス非公開・一般問い合わせは GitHub Discussions・脆弱性報告は `pgextwin/build` の `SECURITY*.md` に定める GitHub Private Vulnerability Reporting（7 日以内のベストエフォート初回応答）」へ整合。
2. **GA4 発行後適用文面への整合**: `#1402` の「有効化されるまで無効・未確定」という適用前表現を、GA4 測定 ID 置換後にそのまま公開できる「GA4（測定 ID: `{{GA_ID}}`）による集計指標取得・PII 非送信・オプトアウト手段の明記」へ清書。
3. **リンクとリポジトリ名の正式化**: 旧プレースホルダ `{{SITE_BASE_URL}}` および旧ファイル名 `docs-hub-{en,ja}.md` を `[Documentation Hub](index.md)`（`https://pgextwin.github.io/catalog`）および Phase B 後の公開リポジトリ名 `pgextwin/build` / `pgextwin/catalog` へ統一。
4. **CLI 非侵襲説明の統一**: `index.md`・`terms.md` と完全に一致する EN/JA 表現（Windows サービス・レジストリ非改変、外部設定ファイル・独自 `PGEXTWIN_*` 環境変数非依存）へ整合。

## 収録ファイル

- `wave-b-direct-apply-manifest.json`
- `files/catalog/site/en/docs/privacy.md`
- `files/catalog/site/ja/docs/privacy.md`
- `test_wave_b_final_polish_pack.py`
