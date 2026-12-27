# 正式公開後 検証／署名エラー問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークン＋解消条件のまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。証明書・環境面の検証相談は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、再現性のある検証器不具合は公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）、再取得後も解消しないハッシュ／署名不一致や改ざん疑いは GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、検証／署名エラー問い合わせ文案には掲載しません）。

---

### VS-01: 検証／署名エラー 問い合わせ窓口案内・検証バイパス禁止注意

pgextwin の検証・署名エラーについてお問い合わせいただきありがとうございます。**SHA-256、Authenticode 署名、および署名付きカタログフィードの検証は決してバイパスしないでください。**

個人メールアドレスは公開しておらず、メールでのサポート受付は行っていません。内容に応じて以下の窓口をご利用ください。
- **証明書ストア・環境面の切り分け相談**: GitHub Discussions（`{{DISCUSSIONS_URL}}`）
- **再現性のある CLI 検証器・カタログ記載不具合**: `{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`
- **再取得後も続く署名／ハッシュ不一致・改ざん疑い**: **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）
- **検証手順ガイド**: `{{PUBLIC_VERIFY_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

---

### VS-02: SHA-256 チェックサム不一致 一次対応文案

SHA-256 チェックサム不一致のご報告ありがとうございます。

まず転送途絶やファイル取り違えを切り分けるため、以下をご確認ください。
1. ダウンロードしたファイル名および対象 PostgreSQL メジャーバージョンが、`{{PUBLIC_CATALOG_SITE_URL}}` 上の該当エントリと一致しているかご確認ください。
2. 途中ファイルを削除のうえクリーンに再取得し、`{{PUBLIC_VERIFY_GUIDE_URL}}` の手順に従って `Get-FileHash -Algorithm SHA256 <ファイル>` または CLI（`{{CLI_RELEASE_TAG}}`）の `verify` を再実行してください。
3. 社内プロキシやウイルス対策ソフトによるファイル差し替え・改変が発生していないかご確認ください。

公式リリースをクリーンに再取得しても SHA-256 不一致が解消しない場合は、ファイルを使用せず **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ非公開でご報告ください。

---

### VS-03: Authenticode 署名エラー・不明な発行元・SmartScreen 警告 一次対応文案

Authenticode 署名または SmartScreen の出力をご共有いただきありがとうございます。

PowerShell で `Get-AuthenticodeSignature <ファイル>` を実行し（手順: `{{PUBLIC_VERIFY_GUIDE_URL}}`）、次の 2 パターンを切り分けてください。
- **署名は有効（`Valid`）だが SmartScreen 警告が出る場合**: 公開直後のリリース（`{{CLI_RELEASE_TAG}}`、基準日参照: `{{RELEASE_DATE}}`）では、署名が `Valid` でも一時的に SmartScreen 警告が表示されることがあります。署名者情報と SHA-256 ハッシュを `{{PUBLIC_DOCS_URL}}` の記載と照合してください。
- **署名が無効（`HashMismatch` / `NotSigned` / `UnknownError`）の場合**: バイナリを**実行・導入しないでください**。一度クリーンに再取得し、なお無効な場合は `{{SECURITY_ADVISORY_URL}}` へ非公開でご連絡ください。

---

### VS-04: 証明書チェーン・ルート証明書・タイムスタンプ・システム時刻エラー 一次対応文案

証明書チェーンまたは信頼ストアの検証エラーについてご連絡ありがとうございます。

閉域環境や長期稼働の Windows Server では、バイナリ破損ではなく OS 側の状態によって `NotTrusted` やタイムスタンプ検証エラーが発生することがあります。
1. Windows のシステム時刻およびタイムゾーンが正確であることをご確認ください。
2. Windows のルート証明書（信頼されたルート証明機関 / CTL）が最新状態であるかご確認ください。
3. オフライン／閉域ポリシーにより CRL・OCSP 失効確認が遮断されていないか確認し、`{{PUBLIC_VERIFY_GUIDE_URL}}` および `{{PUBLIC_DOCS_URL}}` のオフライン検証案内をご参照ください。

Windows Server の証明書ストア周りの切り分けは、機密情報を除いた `Get-AuthenticodeSignature` の状態出力を添えて GitHub Discussions（`{{DISCUSSIONS_URL}}`）へご相談ください。

---

### VS-05: 署名付きカタログフィード（エンベロープ）検証失敗 一次対応文案

CLI（`{{CLI_RELEASE_TAG}}`）での署名付きカタログフィード検証エラーのご報告ありがとうございます。

エンベロープ検証が拒否された場合は、以下をご確認ください。
1. ローカルのキャッシュ済みフィードファイルを削除し、公式カタログ（`{{PUBLIC_CATALOG_SITE_URL}}`）から再取得してください。
2. 社内 TLS 復号プロキシやキャプティブポータルが、署名付き JSON エンベロープの代わりに HTML エラー画面を返していないかご確認ください。
3. `{{PUBLIC_VERIFY_GUIDE_URL}}` に記載の最新 CLI リリース（`{{CLI_RELEASE_TAG}}`）をご利用かご確認ください。

改変のないネットワークから新規取得してもエンベロープ署名検証が失敗する場合は、機密情報を除いた CLI 出力を `{{PUBLIC_BUILD_ISSUES_URL}}`（改ざんが疑われる場合は非公開で `{{SECURITY_ADVISORY_URL}}`）へご報告ください。

---

### VS-06: 再取得後も解消しない署名／ハッシュ不一致の非公開セキュリティ報告案内文案

一次確認の実施ありがとうございます。公式リリース配布物（基準日参照: `{{RELEASE_DATE}}`）において再取得後も署名または SHA-256 不一致が継続する場合は、サプライチェーン・完全性インシデントの可能性として扱います。

1. 不一致となったファイルは**導入・実行せず**そのまま保全してください。
2. 取得元 URL、対象拡張／CLI バージョン（`{{CLI_RELEASE_TAG}}`）、`Get-FileHash -Algorithm SHA256` 出力、`Get-AuthenticodeSignature` 出力（機密パス・トークン除去済み）を控えてください。
3. 詳細は **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`）より非公開でご提出ください。個人メールでの受付は行っておらず、初回応答は **7日以内（ベストエフォート）** を目標に対応いたします。
