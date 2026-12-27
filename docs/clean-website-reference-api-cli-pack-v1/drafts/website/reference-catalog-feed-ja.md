# リファレンス: カタログ・署名付きフィード

`pgextwin` のカタログ分類軸、出力フォルダ生成物、および署名付きフィード証明仕様（`{{CLI_RELEASE_VERSION}}`）の技術リファレンスです。

## 1. カタログ分類軸

| 分類軸 | オプション | 指定可能な値 | 規則 |
|---|---|---|---|
| 配布元（Origin） | `--origin` | `central`, `external`, `standalone`, `all` | `pgextwin download --all` では明示指定が必須。 |
| カテゴリ（Category） | `--category` | `extensions`, `spatial`, `tools`, `drivers` | `pgextwin list` および `pgextwin download --all` の任意フィルタ。 |
| PostgreSQL メジャー | `--pg` | `15`, `16`, `17`, `18`, `19`, `all` | 単体 PG 紐づきパッケージの `download NAME` では数値指定が必須。`standalone` ツールは数値メジャー未指定時のみ対象。 |
| アーキテクチャ | `--arch` | `x64`, `x86`, `all` | `pgextwin download --all` では明示指定が必須。 |

## 2. 出力フォルダ（`--output DIR`）仕様

- `DIR` は既存の親ディレクトリ配下に作成する **新規フォルダ名** であること。
- 使用可能文字は半角英字（`A–Z`, `a–z`）、半角数字（`0–9`）、ハイフン（`-`）、アンダースコア（`_`）のみ。
- Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9` 等）は不可。

## 3. 受領記録（Receipt）と署名付きフィード証明

- 各ダウンロードは元ファイルのバイト列を転送・再検証します。
- **受領記録（receipt）** および **署名付きフィード証明** は、**指定した全対象の取得が成功した場合にのみ** `DIR` 内に保存されます。
- 公開フィードスキーマ版（`{{FEED_SCHEMA_VERSION}}`）および最終公開エンドポイント URL（`{{SIGNED_FEED_ENDPOINT_URL}}`）は G1 完了後に確定します。
- `pgextwin verify DIR` は **アーキテクチャフィルタなし** で出力フォルダ全体を検証します。

## 4. 非侵襲契約

`pgextwin` のいずれの操作も、ソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL ファイル・データベースの変更を行いません。関連: API リファレンス（`{{WEBSITE_API_JA_URL}}`）、CLI リファレンス（`{{WEBSITE_CLI_REFERENCE_JA_URL}}`）。
