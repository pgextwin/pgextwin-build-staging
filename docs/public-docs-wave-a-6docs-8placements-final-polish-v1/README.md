# Public Docs Wave A（6文書・8配置）EN/JA 最終清書・直接適用入力パック

- **対象範囲**: 公開ドキュメント Wave A（切替時適用分 **6文書・8配置**）
  - `pgextwin/build`（2配置）: `CHANGELOG.md`, `CHANGELOG_ja.md`
  - `pgextwin/catalog`（6配置）: `CHANGELOG.md`, `CHANGELOG_ja.md`, `site/en/docs/index.md`, `site/ja/docs/index.md`, `site/en/docs/terms.md`, `site/ja/docs/terms.md`
- **参照・非重複**:
  - 参照正本: staging PR `#1614`（Wave A/B 直接適用入力）、および元パッチ `#1489` / `#1491`
  - dot 並行 PR `#1668`（`docs/remaining8-docs-direct-apply-input-v1/` の changelog リンク機械修正）とは非重複。本パックは別ディレクトリで EN/JA 文面の最終清書と真正値整合を完結させている。
- **適用可能になる分子**:
  - 公開ドキュメント candidate 適用済み: **60/68文書・74/84配置 → 66/68文書・82/84配置**（Muse が本パックを適用することで即時反映可能）
- **Wave B（未着手・非改変）**:
  - `privacy-en`（`site/en/docs/privacy.md`）および `privacy-ja`（`site/ja/docs/privacy.md`）の 2文書・2配置は GA4 測定 ID 未発行のため対象外とし、ID の捏造も一切行っていない。

## 反映済み真正値と未発行プレースホルダ

| トークン | 扱い | 適用値 / 状態 |
| --- | --- | --- |
| `{{RELEASE_DATE}}` | 真正値反映済み | `2026-12-28`（一括切替日） |
| `{{REVIEW_DATE}}` | 真正値反映済み | `2026-12-28`（一括切替日） |
| `{{EFFECTIVE_DATE}}` | 真正値反映済み | `2026-12-28`（一括切替日） |
| リポジトリ名 | Phase B 切替完了済み整合 | `pgextwin/build` / `pgextwin/catalog` |
| `{{CLI_VERSION}}` | 未発行（捏造禁止） | 正式 CLI リリース確定時に置換（`CHANGELOG*.md` 4配置） |
| `{{RELEASE_TAG}}` | 未発行（捏造禁止） | 正式公開タグ確定時に置換（`CHANGELOG*.md` 4配置） |
| `{{CLI_RELEASE_TAG}}` | 未発行（捏造禁止） | 正式 CLI タグ確定時に置換（`docs/index.md` 2配置） |
| `{{GA_ID}}` | Wave B 対象外 | 本パックには含めない（未発行） |

※ `terms-en`（`site/en/docs/terms.md`）および `terms-ja`（`site/ja/docs/terms.md`）は残存プレースホルダ **0件** であり、そのまま即配置可能。

## 主な EN/JA 最終清書・整合点検ポイント

1. **`docs-hub-en` / `docs-hub-ja`（`site/{en,ja}/docs/index.md`）**:
   - EN の非侵襲説明で `without modifying ... custom PGEXTWIN_* environment variables` となっていた不自然な動詞係り受けを `without modifying PostgreSQL installations, Windows services, or the Windows Registry, and without relying on external configuration files or custom PGEXTWIN_* environment variables` に修正（JA の「依存せず」と完全整合）。
   - テーマ 22 / 26 / 27 / 28 の参照先表記を曖昧な `in build repository` / `ビルド側リポジトリ` から Phase B 切替後の正式リポジトリ名 `` `pgextwin/build` `` へ明記。
   - JA 冒頭の公開時制を切替日 `2026-12-28` に合わせて自然化。なおコマンド例の `C:\pgextwin-staging\pg17_x64_run01` は利用者ローカルの出力先ディレクトリ例であり、内部リポジトリ名ではないため維持。
2. **`changelog-en` / `changelog-ja`（`build` 2配置 + `catalog` 2配置）**:
   - `build` 側（ローカル相対リンク）と `catalog` 側（`https://github.com/pgextwin/build/blob/main/...` クロスリポリンク）の差異を維持しつつ、`2026-12-28` を反映。
   - JA の用語揺れ（「廃止告知」→「非推奨化告知」）と箇条書きの文末を統一。
   - `website-copy-{en,ja}.md` の内部ファイル名参照をカタログ Web サイト上の掲載参照へ自然化。
3. **`terms-en` / `terms-ja`（`site/{en,ja}/docs/terms.md`）**:
   - `{{EFFECTIVE_DATE}}` を `2026-12-28` へ置換し、残存プレースホルダ 0 件化。
   - CLI の出力先表現を `user-specified staging directory (--output DIR)` / `利用者が指定した出力先ディレクトリ（--output DIR）` へ明確化。
4. **GA4 記述の非矛盾化（全対象文書）**:
   - GA4 測定 ID 未発行（Wave B 待機中）の現状と矛盾しないよう、プライバシー方針上のアクセス解析開示への参照表現に統一（ID 捏造なし）。

## 収録ファイル

- `wave-a-direct-apply-manifest.json`: 6文書・8配置の対応表、SHA-256、解決済み真正値、残存未発行トークン一覧
- `files/build/CHANGELOG.md`
- `files/build/CHANGELOG_ja.md`
- `files/catalog/CHANGELOG.md`
- `files/catalog/CHANGELOG_ja.md`
- `files/catalog/site/en/docs/index.md`
- `files/catalog/site/ja/docs/index.md`
- `files/catalog/site/en/docs/terms.md`
- `files/catalog/site/ja/docs/terms.md`
- `test_wave_a_final_polish_pack.py`: 自動検証ユニットテスト
