# CLI `install` 導線文書（EN/JA）案 C 最終整合・直接適用入力パック (`cli-install-flow-docs-option-c-v1`)

> **ステータス**: 公開前・直接適用入力（**CLI 本番 `install` は `0/1` のまま未完了**）。本パックは、agy 設計判定（**案 C**）に基づき、人の目に届く `install` 導線文書（EN/JA 計 10 ファイル・5 ペア）を最終整合するための 1 対 1 直接適用入力（16 hunks）です。真正 grant/provenance 本番接続と実 Windows `hypopg` PG18 install E2E（`CREATE EXTENSION`・切り戻し・`OWNERS` 台帳）が成立するまで CLI 本番 `install` は `0/1` のまま維持します（合成 fixture 成功は本番成立に数えません）。

## 1. 案 C（agy 設計判定）の前提と文面整合基準

- 既存の `InstallTrust` を維持する。
- `pgextwin/catalog` に **中央 296 枠すべて**を一括対象とする真正 grant 発行 workflow を追加する。
- 既存 296 枠の旧 build provenance identity を、新 `catalog` 署名 grant 束縛付きの閉じた凍結 legacy allowlist として明示許可（pin）する設計とする（**※下記「未確定のオーナー判断 1 件」を参照**）。
- **CLI `1.0.1`** で **proof 自動取得**＋`install` 有効化を行う（オンライン実行時は `--proof-dir` 省略可能、**`--proof-dir DIR` はオフライン用オーバーライド**）。
- 独立 policy review input の `null` 欄ゲートは過剰ゲートのため不採用。
- **再ビルド・再 Release は行わない**。
- フィードスキーマの **`installAuthorized=false` は変更しない**。
- 実 E2E 基準は **`hypopg` PG18 実 Windows E2E**（`CREATE EXTENSION`・切り戻し・`OWNERS` 台帳）。

## 2. 未確定の真正オーナー判断 1 件（虚偽なく未承認として扱う）

以下の判断 1 件は **未確定（未承認）** です。本パックおよび適用先文書では「承認済み」「決定済み」とは一切記載せず、オーナーの明示受容をもって初めて本番適用条件を満たす前提としています。

- **`OWNER-DECISION-LEGACY-PIN-01`（ステータス: 未確定 / 未承認）**:
  旧 build repo ID `1405931353` / `central-extension-attested.yml` / `refs/heads/main` を、新 catalog repo ID `1512723737` / `refs/heads/main` の真正 Sigstore 署名 grant と完全一致する場合に限り、閉じた凍結 legacy allowlist として pin する方針の受容。

## 3. 対象文書と修正規模（16 hunks / 10 ファイル・EN/JA 5 ペア）

| ペア | 対象リポジトリ | ファイル (EN / JA) | Hunk ID | 整合内容 |
| :--- | :--- | :--- | :--- | :--- |
| `FLOW-PAIR-01` | `pgextwin/catalog` | `site/{en,ja}/docs/index.md` (L4) | `FLOW-DOC-01` / `FLOW-DOC-02` | ドキュメントハブ冒頭の CLI リリース表記を `cli-v1.0.1` へ整合 |
| `FLOW-PAIR-02` | `pgextwin/catalog` | `site/{en,ja}/docs/index.md` (L8) | `FLOW-DOC-03` / `FLOW-DOC-04` | ハブ導入文を案 C（CLI `1.0.1`・中央 296 枠・オンライン proof 自動取得・`--proof-dir` オフライン上書き・既存 `InstallTrust`・feed `installAuthorized=false` 維持）へ整合 |
| `FLOW-PAIR-03` | `pgextwin/catalog` | `site/{en,ja}/docs/quickstart.md` (L8-12) | `FLOW-DOC-05` / `FLOW-DOC-06` | 注意書きの安全境界およびバイナリ取得先を `cli-v1.0.1`（`{{CLI_101_SHA256}}` 付き）へ整合 |
| `FLOW-PAIR-04` | `pgextwin/catalog` | `site/{en,ja}/docs/quickstart.md` (L48-50) | `FLOW-DOC-07` / `FLOW-DOC-08` | 手順 5 として `hypopg` PG18 基準の `pgextwin install`（オンライン proof 自動取得・ドライラン→停止→`--apply`・`CREATE EXTENSION hypopg;`・`OWNERS.json`／ロールバック導線）を追加 |
| `FLOW-PAIR-05` | `pgextwin/catalog` | `site/{en,ja}/docs/cli-quick-reference.md` (L10-17) | `FLOW-DOC-09` / `FLOW-DOC-10` | コマンド一覧に `--cache DIR` および CLI `1.0.1` の `pgextwin install`（オンライン `[--proof-dir DIR]` 任意／オフライン `--proof-dir DIR` 必須）を追加 |
| `FLOW-PAIR-06` | `pgextwin/catalog` | `site/{en,ja}/docs/cli-quick-reference.md` (L27-36) | `FLOW-DOC-11` / `FLOW-DOC-12` | オプション早見表に `--proof-dir DIR`（オフライン用オーバーライド）と `--apply`/`--replace` を追加し、初回チェックリストを CLI `1.0.1`・中央 296 枠・`hypopg` PG18 E2E 基準へ更新 |
| `FLOW-PAIR-07` | `pgextwin/catalog` | `site/{en,ja}/docs/upgrade-uninstall.md` (L6) | `FLOW-DOC-13` / `FLOW-DOC-14` | 冒頭重要注記を CLI `1.0.1` の `pgextwin install --apply --replace`（中央 296 枠・`OWNERS.json` 管理下ファイル置換）と手動 SQL 更新／削除の分担へ整合 |
| `FLOW-PAIR-08` | `pgextwin/catalog` | `site/{en,ja}/docs/faq.md` (L7-15) | `FLOW-DOC-15` / `FLOW-DOC-16` | FAQ の概要・対応バージョン（中央 296 枠）・PostgreSQL 書き換え可否を CLI `1.0.1` 案 C 契約へ整合 |

## 4. 既存 PR（`#1703` 含む）との重複 0 の根拠

- **`#1703`** (`cli-install-public-docs-direct-apply-v1`, HEAD `180ba74fa36bf1690570f3c3b0988ea9526d880b`): 対象は `catalog/site/{en,ja}/docs/{install,cli-reference,download,getting-started}.md` および `build/README{,_ja}.md:11` の 10 ファイル（18 hunks）。本パックの対象 10 ファイル（`index.md` / `quickstart.md` / `cli-quick-reference.md` / `upgrade-uninstall.md` / `faq.md`）とは **対象ファイル重複 0**。
  - なお、`#1703` 側 4 文書（`install.md` / `cli-reference.md` / `download.md` / `getting-started.md`）を案 C で最終適用する際は、`#1703` の必須 `--proof-dir` 表記を「オンライン自動取得／`--proof-dir` はオフライン用オーバーライド」、リリースプレースホルダを `cli-v1.0.1`、例示拡張を `hypopg` PG18 基準へ合わせて差し替えてください（本パックでは `#1703` の hunk を重複作成していません）。
- **`#1691`** (`cli_download_origin_mismatch_fix_pack`): `catalog/site/{en,ja}/docs/index.md` は **L17 のみ**。本パックの `index.md` 変更は **L4・L8 のみ**であり行重複 0。
- **`#1686`** (`site_readme_defect_direct_apply_pack`): `catalog/README*` および `build/README*` のみであり重複 0。
- **`#1704`**: 実行・E2E スクリプト／コード候補であり、公開文書との重複 0。

## 5. 未確定値と置換条件（捏造ゼロ）

| トークン | 内容 | 置換条件 |
| :--- | :--- | :--- |
| `{{CLI_101_SHA256}}` | 公開版 `cli-v1.0.1/pgextwin.exe` の 64 桁 SHA-256 | `OWNER-DECISION-LEGACY-PIN-01` のオーナー受容・実 Windows `hypopg` PG18 E2E（`CREATE EXTENSION`・切り戻し・`OWNERS` 台帳）合格・`cli-v1.0.1` 公開後に実測値へ置換 |
| `{{HYPOPG_PG18_VERSION}}` | 中央ビルド `hypopg`（PG18）のバージョン文字列 | 署名済み `pgextwin.catalog.feed/v1` および実 Windows `hypopg` PG18 E2E ログからそのまま転記 |
| `{{HYPOPG_PG18_REVISION}}` | 中央ビルド `hypopg`（PG18）の整数リビジョン | 署名済み `pgextwin.catalog.feed/v1` および実 Windows `hypopg` PG18 E2E ログからそのまま転記 |

## 6. 検証方法

```bash
python3 -m unittest discover -s docs/cli-install-flow-docs-option-c-v1 -p 'test_*.py' -v
```
