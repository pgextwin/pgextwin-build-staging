# リファレンス: カタログ・署名付きフィード — pgextwin

- 言語: [English](reference-catalog-feed-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・最終公開フィードエンドポイント URL・公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1331`（`docs/clean-website-reference-api-cli-pack-v1/drafts/website/reference-catalog-feed-ja.md`）

`pgextwin` のカタログ分類軸、出力フォルダ生成物、および署名付きフィード証明仕様（`pgextwin.catalog.feed/v1`、CLI `{{CLI_RELEASE_VERSION}}`）の技術リファレンスです。

## 1. カタログ分類軸

| 分類軸 | オプション | 指定可能な値 | 規則 |
| --- | --- | --- | --- |
| 配布元（Origin） | `--origin` | `central`, `external`, `standalone`, `all` | `pgextwin download --all` では明示指定が必須。 |
| カテゴリ（Category） | `--category` | `extensions`, `spatial`, `tools`, `drivers` | `pgextwin list` および `pgextwin download --all` の任意フィルタ。 |
| PostgreSQL メジャー | `--pg` | `15`, `16`, `17`, `18`, `19`, `all` | 単体 PG 紐づきパッケージの `download NAME` では数値指定が必須。`standalone` ツールは数値メジャー未指定時のみ対象。 |
| アーキテクチャ | `--arch` | `x64`, `x86`, `all` | `pgextwin download --all` では明示指定が必須。 |

## 2. 出力フォルダ（`--output DIR`）仕様

- `DIR` は既存の親ディレクトリ配下に作成する **新規フォルダ名** であること。
- 使用可能文字は半角英字（`A–Z`, `a–z`）、半角数字（`0–9`）、ハイフン（`-`）、アンダースコア（`_`）のみ。
- Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は不可。

## 3. 受領記録（Receipt）と署名付きフィード証明（`pgextwin.catalog.feed/v1`）

- 各ダウンロードは元ファイルのバイト列を転送・再検証します。
- **受領記録（receipt）** および **署名付きフィード証明** は、**指定した全対象の取得が成功した場合にのみ** `DIR` 内に保存されます。
- 検証済みカタログフィード形式識別子は `pgextwin.catalog.feed/v1` です。最終公開エンドポイント URL（`{{SIGNED_FEED_ENDPOINT_URL}}`）は Phase B 公開切替前まで未確定です。
- `pgextwin verify DIR` は **アーキテクチャフィルタなし** で出力フォルダ全体を検証します。

## 4. 非侵襲契約および関連文書

検証済み CLI 1.0 契約（`list` / `download` / `verify` / `--version` / `COMMAND --help`）の下、`pgextwin` のいずれの操作もインストール・アップグレード・アンインストールや PostgreSQL ファイル・Windows レジストリ・データベースの変更を行わず、外部設定ファイルや独自の `PGEXTWIN_*` 環境変数も定義しません。

- 対訳: [Reference: Catalog & Signed Feed (EN)](reference-catalog-feed-en.md)
- 関連リファレンス: [API リファレンス: JSON 出力・自動化連携](api-json-automation-ja.md) | [CLI 1.0 完全リファレンス](cli-reference-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `concepts-ja.md` | `architecture-overview-ja.md` | `download-ja.md` | `verify-ja.md` | `VERSIONING_ja.md`
