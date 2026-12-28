# CLI Install Entry-Point Documents (EN/JA) Direct-Apply Input Pack (`v1`)

本パックは、`pgextwin/catalog` および `pgextwin/build` の公開入口文書のうち、既存 staging PR（`#1686` / `#1691` / `#1703` / `#1705` / `#1707` / `#1708` / `#1710` / `#1711`）のいずれとも重複しない未カバー入口文書を対象とした **EN/JA 対称・1対1差し替え direct-apply 入力** です。

> **重要（未完了状態の維持）**:
> 本パックは **直接適用入力（direct-apply input）のみ** であり、`CLI 本番 install` の完了を意味しません。
> 現時点の実態は **CLI 本番動作 5/6 件・install 0/1 件（未完了）** のままです。真正 provenance（`pgextwin/build` repo ID `1512723678`・`refs/tags/<releaseTag>`）＋同一 `catalog@main` HEAD の署名済み feed/grant＋install 有効化再ビルド EXE＋実 Windows PG18 `hypopg` E2E の成立後に、下記トークンを実測値へ置換してから公開リポジトリへ適用してください（合成 fixture は本番完了に計上しません）。

## 1. 既存 PR でカバー済みの入口文書を除外した根拠（重複 0）

以下の主要入口文書は既存 staging PR で既にカバー済みのため、本パックでは一切編集していません。

| 既にカバー済みの入口文書 | カバー済み PR |
|---|---|
| `pgextwin/catalog:README.md` / `README_ja.md` | `#1686` |
| `pgextwin/build:README.md` / `README_ja.md` | `#1686`, `#1703`, `#1708` |
| `pgextwin/catalog:site/{en,ja}/docs/index.md` | `#1705`, `#1707` |
| `pgextwin/catalog:site/{en,ja}/docs/getting-started.md` | `#1703` |
| `pgextwin/catalog:site/{en,ja}/docs/quickstart.md` | `#1705`, `#1707` |
| `pgextwin/catalog:site/{en,ja}/docs/{install,cli-reference,download}.md` | `#1691`, `#1703`, `#1707`, `#1710` |
| `pgextwin/catalog:site/{en,ja}/docs/troubleshooting.md`, `pgextwin/build:SUPPORT{,_ja}.md` | `#1711` |

代わりに、全 8 件の既存 PR で完全未接触だった **入口文書 4 ファイル（2 EN/JA ペア・計 6 hunks）** を選定しています。

## 2. 対象ファイルと 6 Hunks（3 EN/JA ペア）

| Hunk ID | ペア | 対象リポジトリ・パス | 行範囲 | 修正内容 |
|---|---|---|---|---|
| `ENTRY-01` | `ENTRY-PAIR-01` (EN) | `pgextwin/catalog:docs/website/website-copy-en.md` | L7–15 | サイトトップ入口コピーへ `pgextwin install`、`--apply` / `--proof-dir DIR` / `OWNERS.json`、`pgextwin/build` repo ID `1512723678` タグ provenance 検証を反映し、`cli-v1.0.0` / 旧 SHA-256 をトークン化 |
| `ENTRY-02` | `ENTRY-PAIR-01` (JA) | `pgextwin/catalog:docs/website/website-copy-ja.md` | L7–15 | `ENTRY-01` の日本語対訳 |
| `ENTRY-03` | `ENTRY-PAIR-02` (EN) | `pgextwin/catalog:docs/website/website-copy-en.md` | L23 | 公式リンク欄へ `site/en/docs/install.md` への直接導線を追加 |
| `ENTRY-04` | `ENTRY-PAIR-02` (JA) | `pgextwin/catalog:docs/website/website-copy-ja.md` | L23 | 公式リンク欄へ `site/ja/docs/install.md` への直接導線を追加 |
| `ENTRY-05` | `ENTRY-PAIR-03` (EN) | `pgextwin/build:docs/releases/release-notes-en.md` | L8–35 | リリースノート（`build/README.md` 直結）の `cli-v1.0.0`・旧 CLI/feed SHA-256 をトークン化し、未検出だった `postgis --origin central --pg 17` 不整合を `hypopg --origin central --pg 18` へ是正、`pgextwin install` ドライラン／`--apply`（`--proof-dir DIR`）例と `site/en/docs/install.md` リンクを追加 |
| `ENTRY-06` | `ENTRY-PAIR-03` (JA) | `pgextwin/build:docs/releases/release-notes-ja.md` | L8–35 | `ENTRY-05` の日本語対訳 |

## 3. 未解決トークンと置換条件（7件・捏造禁止）

| トークン | 置換条件 |
|---|---|
| `{{CLI_INSTALL_RELEASE_TAG}}` | install 有効化 CLI を再ビルドし、`pgextwin/catalog` の正式 GitHub Release として公開した確定タグ（オーナー確定値。`cli-v1.0.1` と決め打ちしない） |
| `{{CLI_INSTALL_VERSION}}` | 実 Windows PG18 `hypopg` E2E PASS 済みの install 有効化 `pgextwin.exe` で `pgextwin --version` が出力する実測文字列 |
| `{{CLI_INSTALL_SHA256}}` | 正式公開された install 有効化 `pgextwin.exe` の小文字 64 桁 SHA-256 |
| `{{SIGNED_FEED_SHA256}}` | `{{CATALOG_GRANT_FEED_HEAD}}` で同時公開される署名済み `pgextwin.catalog.feed/v1` の小文字 64 桁 SHA-256 |
| `{{CATALOG_GRANT_FEED_HEAD}}` | 署名済み feed と真正 install grant を同一コミットで同時公開した `pgextwin/catalog@main` の 40 桁 commit SHA |
| `{{HYPOPG_PG18_VERSION}}` | `pgextwin/build`（repo ID `1512723678`・`refs/tags/<releaseTag>`）で真正 provenance 発行済みかつ実 Windows PG18 E2E PASS 済みの `hypopg` バージョン |
| `{{HYPOPG_PG18_REVISION}}` | 同上 `hypopg` パッケージのリビジョン（例: `windows.2` 以降の新規タグリビジョン） |

## 4. 検証テストの実行方法

```bash
python3 -m unittest discover -s docs/cli-install-entry-docs-direct-apply-v1 -p 'test_*.py' -v
```
