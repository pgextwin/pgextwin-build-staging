# 正式公開後 互換性／対応バージョン問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークン＋解消条件のまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。互換性・対応バージョンのご相談や要望は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、対応表の記載誤りや再現性のある ABI 不具合は公開 Issue（`{{PUBLIC_CATALOG_ISSUES_URL}}`／`{{PUBLIC_BUILD_ISSUES_URL}}`）、セキュリティに関わるご連絡は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、互換性／対応バージョン問い合わせ文案には掲載しません）。

---

### CV-01: 互換性／対応バージョン 問い合わせ窓口案内・初回確認項目

pgextwin の互換性および対応バージョンについてお問い合わせいただきありがとうございます。

個人メールアドレスは公開しておらず、メールでのサポート受付は行っていません。的確に確認するため、GitHub Discussions（`{{DISCUSSIONS_URL}}`）— カタログ対応表の記載相違は `{{PUBLIC_CATALOG_ISSUES_URL}}` — にて以下の情報をご共有ください。

- **PostgreSQL 配布元・バージョン**: `SELECT version();` の出力および Windows への導入形態
- **Windows 環境**: Windows のバージョンおよび CPU アーキテクチャ（x64 / ARM64）
- **対象拡張・CLI**: `{{PUBLIC_CATALOG_SITE_URL}}` 上の拡張名および CLI リリース（`{{CLI_RELEASE_TAG}}`）
- **参照ガイド**: `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

セキュリティ脆弱性に関わるご連絡は公開スレッドへ投稿せず、**GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）をご利用ください。

---

### CV-02: 対応 PostgreSQL メジャーバージョン・マイナー更新時の ABI 互換性案内文案

PostgreSQL バージョン互換性のご確認ありがとうございます。

- **メジャーバージョン単位の境界**: pgextwin が配布する Windows 向け拡張バイナリは、特定の PostgreSQL **メジャーバージョン**ごとにビルドされています。異なるメジャーバージョン間では流用できません。
- **マイナーアップデート時の互換性**: 同一の PostgreSQL メジャーバージョン内であれば、上流拡張側の制約がない限り、標準の PostgreSQL マイナー更新間で ABI 互換性が維持されます。

拡張ごとの最新の対応マトリクスは `{{PUBLIC_CATALOG_SITE_URL}}`、互換性方針の詳細は `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` をご参照ください。

---

### CV-03: Windows OS・x64 アーキテクチャ・ARM64／32-bit 対応境界の案内文案

対応 OS および CPU アーキテクチャについてご質問ありがとうございます。

pgextwin のパッケージは **64-bit Windows（`x64` / `x86_64`）** 向け PostgreSQL 環境を対象にビルド・検証しています。
- **32-bit Windows（`x86`）**: 非対応です。
- **Windows on ARM64**: ネイティブ ARM64 ビルドは現行 x64 対象外であり、`{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` に明記されない限り x64 エミュレーション上の動作は公式サポート対象外です。
- **独自ビルド／MinGW ビルド**: 標準の MSVC ビルド版 Windows x64 PostgreSQL を前提としているため、異なるツールチェーンや独自ビルド環境では ABI 差異が生じる場合があります（`{{PUBLIC_DOCS_URL}}`）。

---

### CV-04: PostgreSQL 配布形態（EDB インストーラ・ZIP・コンテナ・WSL）ごとの互換性案内文案

Windows 上での PostgreSQL 実行形態ごとの互換性についてご質問ありがとうございます。

- **ネイティブ Windows x64 配布版（EDB インストーラ／公式 Windows ZIP 等）**: pgextwin の Windows `.dll` 拡張パッケージおよび CLI（`{{CLI_RELEASE_TAG}}`）の主たる対象環境です。
- **WSL2／Linux コンテナ（Docker）**: WSL2 や Linux コンテナ内で稼働する PostgreSQL は Windows `.dll` ではなく Linux 用 ELF バイナリ（`.so`）を使用します。これらの環境では pgextwin ではなく、Linux 向けパッケージ（PGDG apt/rpm リポジトリ等）をご利用ください。

ディレクトリ構成やパスの詳細は `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` および `{{PUBLIC_DOCS_URL}}` をご確認ください。

---

### CV-05: 新規 PostgreSQL メジャー版対応および EOL バージョン終了方針の案内文案

新規 PostgreSQL メジャーバージョンへの対応および EOL（サポート終了）方針についてご質問ありがとうございます。

- **新規メジャーバージョン対応**: 上流拡張が新しい PostgreSQL メジャーバージョンに対応し、Windows x64 ビルドと検証が完了した順に `{{PUBLIC_CATALOG_SITE_URL}}` へ反映します。
- **EOL・非推奨方針**: 公開基準日（`{{RELEASE_DATE}}`）以降、公式 PostgreSQL ライフサイクルに沿って対象バージョンを維持し、計画的な非推奨化・提供終了については原則 90 日前の事前告知を行います（緊急セキュリティ対応は例外とします）。詳細は `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` をご参照ください。

---

### CV-06: 個別拡張の互換性・他拡張との併用・未対応バージョン要望の案内文案

個別拡張の対応状況やバージョン要望についてお問い合わせいただきありがとうございます。

- **個別拡張の対応表**: 上流拡張ごとにサポートしている PostgreSQL メジャーバージョンが異なるため、`{{PUBLIC_CATALOG_SITE_URL}}` の個別ページまたは CLI（`{{CLI_RELEASE_TAG}}`）のフィルタでご確認ください。
- **対応バージョン追加要望・併用相談**: 未対応メジャーバージョンへの対応要望や複数拡張の併用相談は、GitHub Discussions（`{{DISCUSSIONS_URL}}`）へご投稿ください。
- **対応表記済み環境での不具合**: `{{PUBLIC_CATALOG_SITE_URL}}` で対応済みと記載された Windows x64＋PostgreSQL メジャーバージョンでロードできない場合は、`{{PUBLIC_BUILD_ISSUES_URL}}`（カタログ記載誤りの場合は `{{PUBLIC_CATALOG_ISSUES_URL}}`）へご報告ください。
