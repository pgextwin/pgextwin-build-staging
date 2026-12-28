# 未カバー公開 `catalog` サイト・`build` README `install` 記述 直接適用入力パック (`cli-install-remaining-docs-direct-apply-v1`)

> **ステータス**: 公開前・直接適用入力（**CLI 本番 `install` は `0/1` のまま未完了**）。既存 PR（`#1703`・`#1705`・`#1707`）で未カバーだった公開中の `pgextwin/catalog` サイト全 12 残存ドキュメントペア・`catalog/README*`・`site/{en,ja}/index.html`・`pgextwin/build` `README*` を実地走査し、「install 未対応」「非侵襲のみ」「手動配置のみ」等の差し替え必須箇所 **全 18 箇所（EN/JA 9 ペア）** を 1 対 1 直接適用 hunk としてまとめました。

## 1. 実地走査結果と差し替え対象（全 18 箇所 / 18 ファイル・EN/JA 9 ペア）

- **差し替え対象あり（9 ペア・18 hunks）**:
  - `REMAIN-01/02`: `pgextwin/catalog` `site/{en,ja}/docs/architecture-overview.md` (L30)
  - `REMAIN-03/04`: `pgextwin/catalog` `site/{en,ja}/docs/concepts.md` (L41-43)
  - `REMAIN-05/06`: `pgextwin/catalog` `site/{en,ja}/docs/glossary.md` (L12-13)
  - `REMAIN-07/08`: `pgextwin/catalog` `site/{en,ja}/docs/recipes.md` (L17)
  - `REMAIN-09/10`: `pgextwin/catalog` `site/{en,ja}/docs/reference-catalog-feed.md` (L30-32)
  - `REMAIN-11/12`: `pgextwin/catalog` `site/{en,ja}/docs/terms.md` (L15-20)
  - `REMAIN-13/14`: `pgextwin/catalog` `site/{en,ja}/docs/use-cases.md` (L8)
  - `REMAIN-15/16`: `pgextwin/catalog` `site/{en,ja}/docs/verify.md` (L34)
  - `REMAIN-17/18`: `pgextwin/build` `README.md` / `README_ja.md` (L7)
- **実地確認済み・差し替え不要（矛盾記述 0 件）**:
  - `pgextwin/catalog`: `README.md` / `README_ja.md`、`site/{en,ja}/index.html`、`site/{en,ja}/docs/{accessibility,api-json-automation,examples,troubleshooting}.md`

## 2. 既存 PR との重複 0 の根拠

- **`#1703`** (`cli-install-public-docs-direct-apply-v1`): `catalog/site/{en,ja}/docs/{install,cli-reference,download,getting-started}.md` および `build/README{,_ja}.md:11`。本パックの `build/README*` は **L7 のみ**であり行重複 `0`、他 8 ペアはファイル重複 `0`。
- **`#1705`** (`cli-install-flow-docs-option-c-v1`): `catalog/site/{en,ja}/docs/{index,quickstart,cli-quick-reference,upgrade-uninstall,faq}.md`。本パックとファイル重複 `0`。
- **`#1707`** (`cli-install-neon-correction-direct-apply-v1`): `#1703`/`#1705` 適用後の訂正 hunk のみ。本パックとファイル・`before_string` 重複 `0`。
- **`#1686`** (`build/README*` L3・L20・L30-33、`catalog/README*`)・**`#1691`** (`catalog/site/*/docs/index.md:17`、`build/README*:16`) とも重複 `0`。

## 3. 未確定トークンと置換条件（7 件・捏造ゼロ）

| トークン | 内容 | 置換条件 |
| :--- | :--- | :--- |
| `{{CLI_INSTALL_RELEASE_TAG}}` | `install` 有効化再ビルド・再公開版タグ（`cli-v1.0.0` 再カットか `cli-v1.0.1` か未確定） | 再公開および実 Windows PG18 `hypopg` E2E 合格後に実タグへ置換 |
| `{{CLI_INSTALL_VERSION}}` | 再公開版 `pgextwin --version` 出力値 | 公開済み `pgextwin.exe` の実測出力から転記 |
| `{{CLI_INSTALL_SHA256}}` | 再公開版 `pgextwin.exe` の 64 桁 SHA-256 | 公開アセット実測値・チェックサムマニフェストから転記 |
| `{{CATALOG_GRANT_FEED_HEAD}}` | feed 再署名と `INSTALL-AUTHORIZATION` grant 署名を同一 HEAD で行った `catalog@main` 40 桁 SHA | 承認ワークフロー追加・同一 HEAD 署名完了後に転記 |
| `{{INSTALL_APPROVAL_WORKFLOW}}` | `InstallApprovalWorkflow` 固定値 | dot の実装候補確定・承認ワークフロー追加後に転記 |
| `{{INSTALL_BUILD_WORKFLOW}}` | `InstallBuildWorkflow` 固定値（現 build `1512723678` `refs/tags/<releaseTag>`） | dot の実装候補確定・新規タグ来歴発行後に転記 |
| `{{INSTALL_SEQUENCE_FLOOR}}` | `InstallSequenceFloor` 整数下限 (`>= 1`) | dot の実装候補確定後に転記 |

## 4. 検証方法

```bash
python3 -m unittest discover -s docs/cli-install-remaining-docs-direct-apply-v1 -p 'test_*.py' -v
```
