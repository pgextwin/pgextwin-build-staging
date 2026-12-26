# SEO外部施策 6チャネル 提出文案・検証コマンド集（公開後即実行用）

- **前提**: 正式公開・新設リポジトリID確定（`#1090`）・オーナー承認完了後にのみ使用。すべての `{{...}}` は `#1093` の10バインディング実値へ置換して使用する（推測値・秘密情報の混入禁止）。
- **外部提出・送信**: `0/6`（本ファイルはドラフト入力のみ）

## 1. Google Search Console
- **対象**: `https://search.google.com/search-console`（プロパティ `{{SITE}}`、サイトマップ `{{SITE}}sitemap.xml`）
- **事前・事後検証コマンド**:
```bash
curl -fsSLI "{{SITE}}"
curl -fsSLI "{{SITE}}<google-verification-file>.html"
curl -fsSL "{{SITE}}sitemap.xml" | head -n 40
```

## 2. Bing Webmaster Tools
- **対象**: `https://www.bing.com/webmasters`（Search Console インポートで `{{SITE}}` のみ選択）
- **確認項目**: プロパティ一致（末尾 `/` 含む）、`{{SITE}}sitemap.xml` 成功、代表URLのURL検査取得成功。

## 3. WinGet (`microsoft/winget-pkgs`)
- **PRタイトル**: `New package: pgextwin.pgextwin version {{VERSION}}`
- **PR本文（英語）**:
```markdown
Adds portable Windows x64 CLI `pgextwin.pgextwin` version `{{VERSION}}` (ManifestVersion `1.6.0`).

- **Homepage**: {{SITE}}
- **Repository / Release**: {{CATALOG_URL}}
- **Installer URL**: {{EXE}}
- **Installer SHA256**: `{{SHA256}}`
- **License**: `{{LICENSE}}`

Validated locally on Windows x64 with `winget validate --manifest` and `winget install --manifest`.
```
- **ローカル検証コマンド（隔離 Windows x64）**:
```powershell
Get-FileHash .\pgextwin.exe -Algorithm SHA256
winget validate --manifest manifests\p\pgextwin\pgextwin\{{VERSION}}\
winget install --manifest manifests\p\pgextwin\pgextwin\{{VERSION}}\
pgextwin --help
winget uninstall --id pgextwin.pgextwin -e
# マージ後:
winget show --id pgextwin.pgextwin -e
```

## 4. Scoop (`ScoopInstaller/Main`・基準未達時は保留)
- **PRタイトル**: `pgextwin: Add version {{VERSION}}`
- **PR本文（英語）**:
```markdown
Adds `pgextwin` version `{{VERSION}}` (Windows x64 portable CLI for PostgreSQL 15–19 extensions).

- **Homepage**: {{SITE}}
- **Repository**: {{CATALOG_URL}}
- **Download URL**: {{EXE}}
- **SHA256**: `{{SHA256}}`
- **License**: `{{LICENSE}}`

Verified locally with `bin/checkver.ps1 pgextwin -Update -Force`, `scoop install .\bucket\pgextwin.json`, `pgextwin --help`, and `scoop uninstall pgextwin`.
```
- **ローカル検証コマンド（隔離 Windows x64）**:
```powershell
.\bin\checkver.ps1 pgextwin -Dir .\bucket -Update -Force
scoop install .\bucket\pgextwin.json
pgextwin --help
scoop uninstall pgextwin
# マージ後:
scoop info pgextwin
```

## 5. awesome-postgres (`dhamaniasad/awesome-postgres`)
- **挿入位置**: `README.md` の `### CLI` 節、`pgcli` と `pgfence` の間に1行のみ追加
- **追加1行**:
```markdown
* [pgextwin]({{CATALOG_URL}}) - unofficial Windows x64 CLI to list, download, verify and install PostgreSQL 15–19 extensions.
```
- **PRタイトル**: `Add pgextwin to CLI`
- **PR本文（英語）**:
```markdown
Adds [pgextwin]({{CATALOG_URL}}) under `### CLI` (alphabetical order between `pgcli` and `pgfence`).

`pgextwin` provides CLI 1.0 (`list`, `download`, `verify`, `install`) for 63 PostgreSQL extensions across 296 Windows x64 combinations (PostgreSQL 15–19), with 29 non-included items documented separately.
```

## 6. Analytics (GA4・同意ゲート付き本番ウェブストリーム)
- **適用前提**: オーナーによる採用・プライバシー通知/同意・保持期間の承認完了後のみ。
- **同意ゲート付き読込スニペット雛形（本番共通 head・1回のみ）**:
```html
<!-- Load GA4 ONLY on approved production host and ONLY after explicit user consent -->
<script>
(function () {
  var measurementId = "{{GA_ID}}";
  if (!window.__pgextwinAnalyticsConsented || location.origin + "/" !== "{{SITE}}") return;
  if (window.__pgextwinGaLoaded) return;
  window.__pgextwinGaLoaded = true;
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(measurementId);
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  function gtag(){ dataLayer.push(arguments); }
  gtag("js", new Date());
  gtag("config", measurementId, { anonymize_ip: true });
})();
</script>
```
- **検証項目**: (1) 非同意時・staging環境で `googletagmanager.com` / `google-analytics.com` への通信が0件、(2) 同意後の本番閲覧で GA4 Realtime に 1遷移あたり `page_view` が1回のみ到達、(3) 送信URL・パラメータに個人情報なし。
