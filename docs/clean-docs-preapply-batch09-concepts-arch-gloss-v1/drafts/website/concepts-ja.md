# 基本概念（Concepts）— pgextwin

- 言語: [English](concepts-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1328`（`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/concepts-ja.md`）

このページでは、`pgextwin` のカタログ（`pgextwin.catalog.feed/v1`）検索・ダウンロード・検証を正しく理解するための基本概念を説明します。

## 1. パッケージと枠（Slot）

Windows 向け PostgreSQL 拡張機能は、特定の PostgreSQL メジャーバージョンおよび CPU アーキテクチャごとにビルドされます。`pgextwin` における **枠（Slot）** は、次の具体的な組み合わせを指します。

- **パッケージ名**（拡張機能やドライバ等）
- **PostgreSQL メジャーバージョン**（`--pg MAJOR`: PostgreSQL 紐づきパッケージの対応メジャーは `15`〜`19`）
- **アーキテクチャ**（`--arch`: `x64` または `x86`）

一方、**standalone** ツールは特定の PostgreSQL メジャーバージョンに紐づかず、`pgextwin list` / `pgextwin download` で数値の `--pg MAJOR` を指定しない場合のみ対象に含まれます。

## 2. 配布元（Origin）とカテゴリ（Category）

カタログ内の各項目は 2 つの軸で分類されます。

- **配布元（`--origin`）**:
  - `central`: `pgextwin` の中央配布経路で提供されるパッケージ
  - `external`: カタログ上で外部配布元として管理されるパッケージ
  - `standalone`: 数値の PostgreSQL メジャーバージョンに依存しない単体ツール
  - `all`: 全配布元を対象とする指定
- **カテゴリ（`--category`）**: `extensions` / `spatial` / `tools` / `drivers`

## 3. カタログと署名付きフィード（`pgextwin.catalog.feed/v1`）

**カタログ**は、`pgextwin list` および `pgextwin download` が参照する構造化インデックスです。整合性は署名付きフィード契約 `pgextwin.catalog.feed/v1` によって担保されます（最終公開エンドポイント URL は Phase B 公開切替前は未確定）。

## 4. 出力フォルダ・受領記録（Receipt）・署名付きフィード証明

`pgextwin download` で `--output DIR` を指定すると、次の規則で動作します。
- `DIR` は既存の親ディレクトリ配下に作成する **新規フォルダ名** とし、半角英数字・ハイフン（`-`）・アンダースコア（`_`）のみ使用できます（Windows 予約デバイス名 `CON` / `PRN` / `AUX` / `NUL` / `COM1`〜`COM9` / `LPT1`〜`LPT9` は不可）。
- 各ダウンロードで元ファイルのバイト列を転送・再検証します。
- **受領記録（receipt）** と **署名付きフィード証明** は、**指定した全対象の取得が成功した場合にのみ** `DIR` 内に保存されます。
- 後から `pgextwin verify DIR` を実行すると、**アーキテクチャフィルタなしでフォルダ全体** を検証できます。

## 5. 非侵襲の設計境界および関連文書

`pgextwin` はバイナリ取得・検証とサーバー運用を意図的に分離しています。検証済み CLI 1.0 契約（`list` / `download` / `verify` / `--version` / `COMMAND --help`）の下、いずれのコマンドもインストール・アップグレード・アンインストールや PostgreSQL ファイル・Windows レジストリ・データベースの変更を行いません。

- 対訳: [Core Concepts (EN)](concepts-en.md)
- 関連概念ガイド: [アーキテクチャ概要](architecture-overview-ja.md) | [用語集](glossary-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `getting-started-ja.md` | `download-ja.md` | `verify-ja.md` | `install-ja.md` | `VERSIONING_ja.md`
